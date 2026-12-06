"""Medición de uso mínima, anónima y en memoria. Sin dependencias.

Qué guarda: contadores de eventos con etiquetas de una lista CERRADA (EVENTOS) y tiempos de respuesta por ruta.
Qué no guarda, por diseño: RUT, nombres, teléfonos, correos, textos libres, IP, comuna, códigos de caso,
identificadores de visita ni de sesión. Un valor que no esté en la lista no se guarda: se rechaza el evento
entero. Por eso no hay nada que «limpiar» después: lo que no es una categoría conocida nunca entra.

Volcado opcional: con HABITA_METRICAS_JSONL=1 cada evento aceptado se agrega como una línea a
datos_locales/metricas.jsonl (carpeta fuera de git), con la hora truncada al minuto para que no se pueda
cruzar con la hora exacta de un caso guardado.

Uso desde server.py:  metricas.registrar("uf_sin_valor")  ·  app.add_middleware(metricas.Middleware)
"""
import json
import os
import threading
import time
from collections import Counter, deque
from datetime import datetime
from pathlib import Path

AQUI = Path(__file__).resolve().parent.parent
ARCHIVO = AQUI / "datos_locales" / "metricas.jsonl"

SI_NO = ("si", "no")
# Las mismas claves de PREGUNTAS y GLOSARIO en web/src/habita/datos.js (tests/test_metricas.py revisa que calcen).
PREGUNTAS = ("cut", "necesidad", "tipo_mejora", "sitio_familiar", "zona", "prioridad", "age", "family_size", "rsh_percent",
             "savings_uf", "savings_account_months", "monthly_income_uf", "owns_home")
GLOSARIO = ("rsh", "uf", "ahorro", "cuenta", "serviu", "ep", "cobros", "cumple", "ds49", "ds1", "ds52", "ds27",
            "banco", "ds10", "sitio", "rural", "llamado", "allegado", "demanda", "vence")
# Las mismas de motor/rutas_catalogo.json, más «ninguna» (sin ruta sugerida o una ruta que no está en el catálogo).
RUTAS = ("sitio_familiar", "otra_vivienda", "arriendo", "mejorar", "proyecto_nuevo", "mejoramiento", "ampliacion",
         "adecuacion", "diagnostico_reconstruccion", "ninguna")
RESULTADOS = ("ok", "inactiva", "rechazada", "error")
MODOS_CHAT = ("respuesta_verificada", "elegibilidad", "seguimiento", "comuna", "fragmentos", "sin_respaldo",
              "rechazada", "llamados", "limite", "otro")
CHAT_SIN_RESPUESTA = ("sin_respaldo", "rechazada")  # el asistente se abstuvo: no encontró respaldo o no pasó el verificador

# nombre del evento -> {etiqueta: valores permitidos}. Las etiquetas son obligatorias y no se acepta ninguna otra.
EVENTOS = {
    # --- los envía el navegador (POST /api/evento) ---
    "inicio": {},
    "pregunta_respondida": {"pregunta": PREGUNTAS, "ns": SI_NO},   # ns = eligió «No lo sé todavía»
    "resultado_visto": {},
    "guia_abierta": {},
    "guia_impresa": {},
    "envio_abierto": {},
    "uf_conversor_usado": {"campo": ("savings_uf", "monthly_income_uf")},
    "glosario_abierto": {"termino": GLOSARIO},
    # --- solo los registra el servidor, donde el hecho ocurre: el navegador no puede enviarlos ---
    "chequeo_hecho": {"necesidad": ("independencia", "mejorar", "arriendo", "ns"), "zona": ("urbana", "rural", "ns"),
                      "ruta": RUTAS, "cumple": ("0", "1", "2", "3+"), "llamado": SI_NO},
    "caso_enviado": {"lista": ("listo", "falta_dato", "falta_poco", "no_cumple"), "ruta": RUTAS},
    "caso_orientado": {"decision": ("aprobada", "modificada"), "ruta": RUTAS, "primera": SI_NO},
    "chat_preguntado": {},
    "chat_respondido": {"modo": MODOS_CHAT},
    "voz_usada": {"resultado": RESULTADOS},
    "lectura_usada": {"resultado": RESULTADOS},
    "uf_sin_valor": {},
    "validacion_error": {"campo": ("age", "family_size", "rsh_percent", "savings_uf", "savings_account_months",
                                   "monthly_income_uf", "owns_home", "has_disability", "is_widow", "is_indigenous",
                                   "foreigner_without_permanent_residence", "cut", "otro")},
}
DEL_NAVEGADOR = frozenset(("inicio", "pregunta_respondida", "resultado_visto", "guia_abierta", "guia_impresa",
                           "envio_abierto", "uf_conversor_usado", "glosario_abierto"))
# Embudo del vecino: (paso, evento, filtro de etiquetas, quién lo cuenta).
EMBUDO = (("inicio", "inicio", {}, "navegador"), ("resultado", "resultado_visto", {}, "navegador"),
          ("guia", "guia_abierta", {}, "navegador"), ("envio_abierto", "envio_abierto", {}, "navegador"),
          ("caso_enviado", "caso_enviado", {}, "servidor"), ("orientado", "caso_orientado", {"primera": "si"}, "servidor"))

MAX_CUERPO = 200       # bytes de un evento del navegador: el más largo de la lista mide menos de 90
BALDE = 200            # eventos del navegador que se aceptan de golpe…
RITMO = 50.0           # …y los que se reponen por segundo. Sobre eso se descartan (y se cuentan).
MUESTRAS = 1000        # tiempos que se recuerdan por ruta para p50 y p95
TRAMO = 5              # segundos de cada barra de «tráfico en vivo»
TRAMOS = 36            # barras que se recuerdan (3 minutos)


def percentil(valores, p):
    """Percentil por rango más cercano (p entre 0 y 100) sobre una lista; None si está vacía."""
    if not valores:
        return None
    orden = sorted(valores)
    return orden[min(len(orden) - 1, max(0, -(-len(orden) * p // 100) - 1))]


class Registro:
    def __init__(self, archivo=None, reloj=time.time):
        self.archivo, self.reloj = (Path(archivo) if archivo else None), reloj
        self.candado = threading.Lock()
        self.reiniciar()

    def reiniciar(self):
        with self.candado:
            self.desde = self.reloj()
            self.eventos = Counter()                 # (nombre, valores de sus etiquetas en orden) -> veces
            self.rechazados = Counter()              # motivo -> veces (eventos del navegador que no entraron)
            self.rutas = {}                          # «POST /api/chequeo» -> {n, e4, e5, ms}
            self.tramos = {}                         # número de tramo de 5 s -> peticiones
            self.fichas, self.repuesto = float(BALDE), self.reloj()

    # ---------- eventos ----------
    def registrar(self, nombre, /, **etiquetas):
        """Suma 1 al evento si el nombre y TODAS sus etiquetas están en la lista cerrada. Devuelve si entró."""
        permitido = EVENTOS.get(nombre) if isinstance(nombre, str) else None
        if permitido is None or etiquetas.keys() != permitido.keys():
            return False
        valores = tuple(etiquetas[k] for k in permitido)
        if any(not isinstance(v, str) or v not in permitido[k] for k, v in zip(permitido, valores)):
            return False
        with self.candado:
            self.eventos[(nombre, valores)] += 1
            if self.archivo:
                self._volcar({"t": datetime.fromtimestamp(self.reloj()).isoformat(timespec="minutes"),
                              "e": nombre, **dict(zip(permitido, valores))})
        return True

    def _volcar(self, linea):
        try:
            self.archivo.parent.mkdir(parents=True, exist_ok=True)
            with open(self.archivo, "a", encoding="utf-8") as f:
                f.write(json.dumps(linea, ensure_ascii=False) + "\n")
        except OSError:  # disco lleno o de solo lectura: se sigue contando en memoria
            self.archivo = None

    def del_navegador(self, cuerpo):
        """Evento que llega por POST /api/evento. Devuelve (aceptado, código HTTP). Solo acepta un objeto JSON
        chico cuyo nombre sea uno de DEL_NAVEGADOR y cuyas etiquetas sean exactamente las de la lista."""
        motivo, estado = None, 400
        try:
            if len(cuerpo) > MAX_CUERPO:
                motivo = "muy_largo"
            else:
                datos = json.loads(cuerpo)
                if not isinstance(datos, dict) or datos.get("e") not in DEL_NAVEGADOR:
                    motivo = "nombre"
        except (ValueError, TypeError, RecursionError):
            motivo = "formato"
        if motivo is None and not self._hay_ficha():
            motivo, estado = "ritmo", 429
        if motivo is None:
            nombre = datos.pop("e")
            if self.registrar(nombre, **{str(k): v for k, v in datos.items()}):
                return True, 200
            motivo = "etiquetas"
        with self.candado:
            self.rechazados[motivo] += 1
        return False, estado

    def _hay_ficha(self):
        """Tope global de eventos del navegador (no se mira la IP): limita cuánto se puede inflar por segundo."""
        with self.candado:
            ahora = self.reloj()
            self.fichas = min(float(BALDE), self.fichas + (ahora - self.repuesto) * RITMO)
            self.repuesto = ahora
            if self.fichas < 1:
                return False
            self.fichas -= 1
            return True

    # ---------- peticiones HTTP ----------
    def peticion(self, ruta, estado, ms):
        """`ruta` es el método más la plantilla de la ruta («POST /api/casos/{codigo}»), nunca la dirección real."""
        with self.candado:
            r = self.rutas.get(ruta)
            if r is None:
                r = self.rutas[ruta] = {"n": 0, "e4": 0, "e5": 0, "ms": deque(maxlen=MUESTRAS)}
            r["n"] += 1
            r["e4"] += 400 <= estado < 500
            r["e5"] += estado >= 500
            r["ms"].append(ms)
            tramo = int(self.reloj() // TRAMO)
            self.tramos[tramo] = self.tramos.get(tramo, 0) + 1
            if len(self.tramos) > TRAMOS * 2:
                for viejo in [t for t in self.tramos if t <= tramo - TRAMOS]:
                    del self.tramos[viejo]

    # ---------- lectura ----------
    def total(self, nombre, **filtro):
        claves = list(EVENTOS[nombre])
        return sum(n for (e, valores), n in self.eventos.items()
                   if e == nombre and all(valores[claves.index(k)] == v for k, v in filtro.items()))

    def por(self, nombre, etiqueta):
        """{valor de la etiqueta: veces}, con todos los valores posibles (también los que van en 0)."""
        i = list(EVENTOS[nombre]).index(etiqueta)
        salida = dict.fromkeys(EVENTOS[nombre][etiqueta], 0)
        for (e, valores), n in self.eventos.items():
            if e == nombre:
                salida[valores[i]] += n
        return salida

    def resumen(self):
        """Todo lo que muestra el panel. Solo números y categorías de la lista cerrada."""
        with self.candado:
            ahora = self.reloj()
            copia = Registro.__new__(Registro)
            copia.eventos = Counter(self.eventos)
            rechazados = dict(self.rechazados)
            rutas = {k: {**r, "ms": list(r["ms"])} for k, r in self.rutas.items()}
            tramos, desde = dict(self.tramos), self.desde
        tasa = lambda a, b: round(a / b, 4) if b else None  # noqa: E731
        inicio = copia.total("inicio")
        embudo = []
        for paso, evento, filtro, origen in EMBUDO:
            n = copia.total(evento, **filtro)
            embudo.append({"paso": paso, "n": n, "de_inicio": tasa(n, inicio), "origen": origen})
        ns = {k: copia.total("pregunta_respondida", pregunta=k, ns="si") for k in PREGUNTAS}
        respondidas = copia.por("pregunta_respondida", "pregunta")
        preguntas = [{"pregunta": k, "respondidas": respondidas[k], "ns": ns[k], "tasa_ns": tasa(ns[k], respondidas[k]),
                      "de_inicio": tasa(respondidas[k], inicio)} for k in PREGUNTAS]
        chequeos = copia.total("chequeo_hecho")
        sin_programa = copia.total("chequeo_hecho", cumple="0")
        con_llamado = copia.total("chequeo_hecho", llamado="si")
        modos = copia.por("chat_respondido", "modo")
        respondido = sum(modos.values())
        abstenido = sum(modos[m] for m in CHAT_SIN_RESPUESTA)
        todas = [ms for r in rutas.values() for ms in r["ms"]]
        n_http = sum(r["n"] for r in rutas.values())
        e4, e5 = sum(r["e4"] for r in rutas.values()), sum(r["e5"] for r in rutas.values())
        actual = int(ahora // TRAMO)
        return {
            "desde": datetime.fromtimestamp(desde).isoformat(timespec="seconds"),
            "segundos": round(ahora - desde),
            "eventos": {nombre: copia.total(nombre) for nombre in EVENTOS},
            "embudo": embudo,
            "preguntas": preguntas,
            "chequeos": {"total": chequeos, "con_programa": chequeos - sin_programa,
                         "tasa_con_programa": tasa(chequeos - sin_programa, chequeos),
                         "con_llamado": con_llamado, "tasa_con_llamado": tasa(con_llamado, chequeos),
                         "rutas": copia.por("chequeo_hecho", "ruta"), "necesidad": copia.por("chequeo_hecho", "necesidad"),
                         "zona": copia.por("chequeo_hecho", "zona"), "cumple": copia.por("chequeo_hecho", "cumple")},
            "casos": {"enviados": copia.total("caso_enviado"), "lista": copia.por("caso_enviado", "lista"),
                      "orientados": copia.total("caso_orientado", primera="si"),
                      "revisiones": copia.total("caso_orientado"),
                      "decision": copia.por("caso_orientado", "decision")},
            "chat": {"preguntado": copia.total("chat_preguntado"), "respondido": respondido, "modos": modos,
                     "abstenido": abstenido, "tasa_abstenido": tasa(abstenido, respondido)},
            "voz": copia.por("voz_usada", "resultado"),
            "lectura": copia.por("lectura_usada", "resultado"),
            "uf": {"sin_valor": copia.total("uf_sin_valor"), "conversor": copia.por("uf_conversor_usado", "campo")},
            "glosario": {k: n for k, n in copia.por("glosario_abierto", "termino").items() if n},
            "validacion": {k: n for k, n in copia.por("validacion_error", "campo").items() if n},
            "navegador_rechazados": rechazados,
            "http": {"total": n_http, "errores_4xx": e4, "errores_5xx": e5, "tasa_5xx": tasa(e5, n_http),
                     "p50_ms": _ms(percentil(todas, 50)), "p95_ms": _ms(percentil(todas, 95)),
                     "rutas": sorted(({"ruta": k, "n": r["n"], "errores_4xx": r["e4"], "errores_5xx": r["e5"],
                                       "p50_ms": _ms(percentil(r["ms"], 50)), "p95_ms": _ms(percentil(r["ms"], 95))}
                                      for k, r in rutas.items()), key=lambda r: -r["n"]),
                     # del más antiguo al actual; el último tramo todavía se está llenando
                     "trafico": {"segundos_por_tramo": TRAMO,
                                 "tramos": [tramos.get(t, 0) for t in range(actual - TRAMOS + 1, actual + 1)]}},
        }


def _ms(valor):
    return None if valor is None else round(valor, 2)


REGISTRO = Registro(ARCHIVO if os.environ.get("HABITA_METRICAS_JSONL") == "1" else None)


def _seguro(funcion):
    """Medir nunca puede botar una petición: cualquier error al contar se ignora."""
    def envuelta(*args, **kwargs):
        try:
            return funcion(*args, **kwargs)
        except Exception:
            return False
    return envuelta


@_seguro
def registrar(nombre, /, **etiquetas):
    return REGISTRO.registrar(nombre, **etiquetas)


def _ruta(identificador):
    return identificador if identificador in RUTAS else "ninguna"


# ---------- eventos de dominio: reciben lo que el servidor ya calculó y sacan solo categorías ----------
@_seguro
def chequeo_hecho(salida):
    e = salida.get("evaluacion") or {}
    s = e.get("situacion") or {}
    cumple = (salida.get("resumen") or {}).get("cumple") or 0
    return REGISTRO.registrar(
        "chequeo_hecho", necesidad=s.get("necesidad") or "ns", zona=s.get("zona") or "ns", ruta=_ruta(e.get("sugerida")),
        cumple=str(cumple) if cumple < 3 else "3+", llamado="si" if any((salida.get("llamados") or {}).values()) else "no")


@_seguro
def caso_enviado(lista, evaluacion):
    return REGISTRO.registrar("caso_enviado", lista=lista, ruta=_ruta((evaluacion or {}).get("sugerida")))


@_seguro
def caso_orientado(decision, ruta_id, revision):
    return REGISTRO.registrar("caso_orientado", decision=decision, ruta=_ruta(ruta_id), primera="si" if revision == 1 else "no")


@_seguro
def chat_respondido(respuesta):
    modo = (respuesta or {}).get("modo")
    return REGISTRO.registrar("chat_respondido", modo=modo if modo in MODOS_CHAT else "otro")


@_seguro
def validacion(exc):
    """Un error por cada campo del hogar que no pasó la validación; cualquier otro rechazo cuenta como «otro»."""
    campos = getattr(exc, "campos", None) or {"otro": ""}
    permitidos = EVENTOS["validacion_error"]["campo"]
    for campo in campos:
        REGISTRO.registrar("validacion_error", campo=campo if campo in permitidos else "otro")
    return True


# ---------- middleware: cuenta, errores y tiempo por ruta ----------
SIN_MEDIR = ("/api/metricas",)   # el panel se consulta a sí mismo cada pocos segundos: no es tráfico de vecinos
USO_POR_RUTA = {"/api/voz": "voz_usada", "/api/habla": "lectura_usada"}


def _resultado(estado):
    return "ok" if estado < 400 else "inactiva" if estado == 503 else "error" if estado >= 500 else "rechazada"


@_seguro
def _anotar(scope, estado, ms):
    plantilla = getattr(scope.get("route"), "path", None)
    if plantilla in SIN_MEDIR:
        return False
    if plantilla in USO_POR_RUTA:
        REGISTRO.registrar(USO_POR_RUTA[plantilla], resultado=_resultado(estado))
    metodo = scope.get("method") if scope.get("method") in ("GET", "POST") else "OTRO"
    if plantilla is None:           # archivos de /assets o una dirección que no existe
        plantilla = "(estático u otra)"
    elif "{resto" in plantilla:     # /api/… que no existe
        plantilla = "/api/(no existe)"
    REGISTRO.peticion(f"{metodo} {plantilla}", estado, ms)
    return True


class Middleware:
    """ASGI puro (sin BaseHTTPMiddleware, que agrega una tarea por petición). Usa la plantilla de la ruta que
    FastAPI deja en scope["route"], así un código de caso o un parámetro nunca llegan a las métricas."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        t0, estado = time.perf_counter(), [500]  # si la aplicación revienta sin responder, cuenta como 500

        async def enviar(mensaje):
            if mensaje["type"] == "http.response.start":
                estado[0] = mensaje["status"]
            await send(mensaje)

        try:
            await self.app(scope, receive, enviar)
        finally:
            _anotar(scope, estado[0], (time.perf_counter() - t0) * 1000)
