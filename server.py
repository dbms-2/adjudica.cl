"""Demo: orientador de subsidios de vivienda. API con FastAPI; el frontend React vive en web/.

Tres piezas, separadas a propósito:
  /api/chequeo   reglas en código (motor/rules.py): qué requisitos cumple el hogar y qué le falta; las
                 alternativas del catálogo (motor/rutas.py) y los llamados abiertos hoy por ruta (motor/llamados.py).
  /api/pregunta  búsqueda en decretos y fichas oficiales; si hay modelo, redacta y un verificador
                 comprueba que cada cita exista literal en la fuente. Sin modelo, muestra los fragmentos.
  /api/comuna    cifras y proyectos de la comuna desde tablas (datos_demo/territorio.json).
  /api/catastro  catastro SINTÉTICO de hogares de una comuna, clasificado con las mismas reglas y plazos
                 (motor/catastro.py): listas de trabajo para la oficina de vivienda.
  /api/plazo     subsidio ya ganado: vencimiento, días restantes y qué se puede pedir, con reglas
                 guardadas como datos (motor/plazos.json) y la cita literal de cada plazo.
  /api/casos     casos que los vecinos envían desde su diagnóstico (POST) y bandeja de la oficina (GET).
                 Se guardan en datos_locales/casos.json, que no se sube al repositorio.
  /api/oficina/sesion             ingreso del funcionario: la bandeja y sus cambios exigen esa sesión.
  /api/casos/{codigo}             la oficina anota estado y notas.
  /api/casos/{codigo}/orientacion la oficina aprueba o modifica la orientación, con motivo y responsable.
  /api/casos/{codigo}/gestion     la oficina registra antecedentes revisados y el siguiente paso (motor/gestion.py).
  /api/casos/{codigo}/evaluacion  la oficina actualiza las alternativas de un expediente antiguo, sin borrar su historial.
  /api/casos/{codigo}/consulta    la familia ve su orientación con el código y los 4 últimos dígitos del teléfono.
  /api/evento    pasos del recorrido que cuenta el navegador; /api/metricas  agregados de uso para la oficina.
                 Solo contadores y categorías de una lista cerrada, sin datos de personas (motor/metricas.py).

  /api/salud     qué está activo en este servidor (modelo, voz, UF, llamados, corpus, casos), sin secretos.

Uso: python server.py [--puerto 8000]   (o: uvicorn server:app --reload)
     python server.py --revisar         imprime en una pantalla qué está activo y termina (0 = listo para la demo)
Documentación interactiva de la API en /docs.
Variables de operación (todas opcionales): HABITA_CASOS (archivo de la bandeja), HABITA_LLAMADOS (archivo de
llamados), UF_URL (proveedor de la UF) y HABITA_HOY=AAAA-MM-DD (fija el «hoy» de llamados, plazos y catastro
para ensayar o grabar la demo otro día; el servidor lo avisa al arrancar y en /api/salud).
Modelo (opcional): MISTRAL_API_KEY (o INKLING_API_KEY) en el entorno o en el .env de la raíz; ver .env.example.
"""
import argparse
import hmac
import json
import math
import os
import secrets
import socket
import tempfile
import threading
from datetime import date, datetime
import re
import sys
import time
import traceback
import unicodedata
import urllib.request
from collections import OrderedDict
from dataclasses import fields
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, FastAPI, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import FileResponse, Response
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / "motor"))
import answer as A  # noqa: E402
import catastro  # noqa: E402
import llamados  # noqa: E402
import metricas  # noqa: E402
import modelo as M  # noqa: E402
import plazos  # noqa: E402
import retrieval as R  # noqa: E402
import rules  # noqa: E402
import rutas  # noqa: E402
import gestion  # noqa: E402

DATOS = AQUI / "datos_demo"
CHUNKS = R.load_chunks(str(DATOS / "chunks.jsonl"))
BY_ID = {c["id"]: c for c in CHUNKS}
BM25 = R.Bm25(CHUNKS)
TERRITORIO = json.load(open(DATOS / "territorio.json", encoding="utf-8"))
LLM_URL, LLM_MODEL, LLAVE = M.LLM_URL, M.LLM_MODEL, M.LLAVE  # llaves, URL y modelos viven en motor/modelo.py
RUT_RE = re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}\s*-\s*[\dkK]\b")


GRAFO = None  # se construye al final, cuando ya existen las funciones que usa

# «Hoy» fijo, solo para ensayar o grabar la demo en otra fecha: los llamados abiertos dependen del calendario.
# Vacío (lo normal) = la fecha real. Vale para los llamados de /api/chequeo, la bandeja y la consulta de la familia,
# /api/plazo, /api/catastro y lo que el asistente dice de llamados y plazos. Nunca se activa solo y se avisa al
# arrancar y en /api/salud.
HOY_FIJO = (os.environ.get("HABITA_HOY") or "").strip() or None
if HOY_FIJO and llamados.fecha(HOY_FIJO) is None:
    sys.exit(f"HABITA_HOY debe tener la forma AAAA-MM-DD (por ejemplo 2026-12-06); llegó «{HOY_FIJO}».")


def recuperar(pregunta, k=6):
    consulta = R.expand(pregunta)
    puntajes = BM25.scores(consulta) * R.prior(CHUNKS, pregunta)
    mascara = R.program_mask(CHUNKS, pregunta)
    orden = R.rank(puntajes, mascara)[:k]
    if mascara is not None:  # red de seguridad si el filtro por programa enrutó mal
        orden += [i for i in R.rank(puntajes)[:2] if i not in orden]
    return [CHUNKS[i] for i in orden]


PIDE_CIFRA_RE = re.compile(r"cu[aá]nt|qu[eé] (edad|tramo|porcentaje|monto|plazo)|hasta (qu[eé]|cu[aá]ndo)|desde (qu[eé]|cu[aá]ndo)", re.I)


VISIBLE = 220  # caracteres de la cita que pinta la página (web/src/habita/App.jsx)
CANTIDAD_RE = re.compile(r"\d|\b(un|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|doce|quince|veinte) (años|meses|días)", re.I)
DEPENDE_RE = re.compile(r"(No obstante|Sin embargo|En estos casos|Lo anterior|En ambos casos|En los casos)\b")  # frases que no se entienden solas


def mejor_pasaje(texto, pregunta, largo=320, cabecera=""):
    """La frase del fragmento que mejor contesta: suma el peso (IDF) de las palabras que comparte con la pregunta
    (ya ampliada con el glosario); las palabras raras pesan más que «subsidio». Si se pregunta por una cantidad,
    una frase con cifras vale más. La cabecera del fragmento (título de la norma y de la sección, que repite las
    palabras de la pregunta sin contestar nada) no cuenta como frase."""
    titulo = set(R.tokenize(cabecera))
    todas = set(R.tokenize(R.expand(pregunta)))
    claves = (todas - titulo) or todas  # «subsidio de arriendo» está en todo el fragmento: no distingue una frase de otra
    frases = [f.strip() for f in re.split(r"(?<=[.;:])\s+|\n+", texto) if len(f.strip()) > 25]
    if titulo:  # frase hecha casi solo con palabras del título, o que cita el nombre de la norma: es cabecera
        utiles = [f for f in frases if len(set(R.tokenize(f)) - titulo) >= 3 and "(continuación" not in f]
        frases = utiles or frases
    if not frases:
        return texto[:largo]
    idf, cifra = BM25.bm25.idf, bool(PIDE_CIFRA_RE.search(pregunta))

    def puntaje(frase):
        comunes = claves & set(R.tokenize(frase))
        peso = 1.3 if cifra and comunes and CANTIDAD_RE.search(frase) else 1.0
        return sum(max(idf.get(t, 0.0), 0.1) for t in comunes) * peso * (0.6 if DEPENDE_RE.match(frase) else 1.0)

    mejor = max(range(len(frases)), key=lambda i: puntaje(frases[i]))
    # La frase anterior entra si también habla de lo preguntado o si la elegida depende de ella («No obstante lo anterior…»)
    if mejor and len(frases[mejor - 1]) <= 200 and (puntaje(frases[mejor - 1]) > 0 or DEPENDE_RE.match(frases[mejor])):
        return (frases[mejor - 1] + " " + frases[mejor])[:largo] + ("…" if len(frases[mejor - 1]) + len(frases[mejor]) + 1 > largo else "")
    pasaje = frases[mejor]
    if len(pasaje) > VISIBLE:  # frase larga: se muestra el tramo donde está la palabra más rara de la pregunta
        llano = "".join(unicodedata.normalize("NFD", ch)[0] for ch in pasaje).lower()
        comunes = sorted(claves & set(R.tokenize(pasaje)), key=lambda t: -idf.get(t, 0.0))
        donde = llano.find(comunes[0]) if comunes else -1
        if donde > VISIBLE - 60:
            inicio = pasaje.find(" ", max(0, donde - 110)) + 1
            return "…" + pasaje[inicio:inicio + largo] + ("…" if len(pasaje) > inicio + largo else "")
    if len(pasaje) < 140 and mejor + 1 < len(frases):
        pasaje += " " + frases[mejor + 1]
    return pasaje[:largo] + ("…" if len(pasaje) > largo else "")


def pasaje_de(c, pregunta):
    return mejor_pasaje(c["text"], pregunta, cabecera=f"ChileAtiende {c['doc_title']} {c['article']} {c['path']}")


def fuente(c, cita):
    return {"doc": c["doc_title"], "article": c["article"], "url": c["url"], "version": c["version_date"],
            "quote": cita}


def llamar_modelo(contexto, pregunta):
    """Personalidad del asistente (motor/prompts/asistente.md) + reglas de cita y formato (answer.SYSTEM).
    Lo que devuelva pasa después por answer.verify: sin cita literal, no se muestra."""
    return M.chat_json(M.PERSONA + "\n\n" + A.SYSTEM + "\n\nFRAGMENTOS:\n" + contexto, pregunta)


def preguntar(pregunta):
    t0 = time.time()
    pregunta = RUT_RE.sub("[RUT omitido]", pregunta.strip())[:500]  # el RUT no sale de este computador
    if not pregunta:
        return {"modo": "vacio", "texto": "Escribe una pregunta.", "fuentes": []}
    seleccion = recuperar(pregunta.replace("[RUT omitido]", ""))
    fragmentos = [fuente(c, pasaje_de(c, pregunta)) for c in seleccion[:3]]
    salida = {"modo": "fragmentos", "fuentes": fragmentos, "aviso": A.DISCLAIMER,
              "texto": "Estos son los textos oficiales más cercanos a tu pregunta. Léelos en su fuente antes de decidir."}
    if LLAVE:
        try:
            v = A.verify(llamar_modelo(A.build_context(seleccion), pregunta), BY_ID)
            if v["ok"]:
                salida = {"modo": "respuesta_verificada", "texto": v["text"], "fuentes": v["sources"], "aviso": ""}
            else:
                salida = {"modo": "sin_respaldo", "texto": A.FALLBACK, "motivo": v["reason"],
                          "fuentes": fragmentos if v["reason"] != "sin respaldo" else [], "aviso": A.DISCLAIMER}
        except Exception as exc:  # la demo no se cae si el modelo falla: quedan los fragmentos
            salida["motivo"] = f"modelo no disponible ({type(exc).__name__})"
    salida["ms"] = round((time.time() - t0) * 1000)
    salida["pregunta"] = pregunta
    return salida


# Lo que el formulario puede declarar del hogar. El contexto del caso (zona, terreno, querer mejorar) no entra
# por aquí: chequear() lo deriva de `situacion`, que rutas.normalizar ya validó contra su catálogo.
CAMPOS = {f.name: f.type for f in fields(rules.Household) if f.name not in rules.CONTEXT_FIELDS}

# Límites de lo que un hogar puede declarar: (mínimo, máximo, ¿entero?, mensaje en simple).
# Fuera de estos rangos el dato es imposible o un error de tipeo y se rechaza con 400.
# Dentro del rango nunca se rechaza: un menor de 18 o un ahorro bajo reciben «no cumple» con su explicación.
# Los mismos números están en web/src/habita/datos.js (PREGUNTAS): si cambias uno, cambia el otro.
LIMITES_HOGAR = {
    "age": (1, 120, True, "la edad debe ser un número entero entre 1 y 120 años"),
    "family_size": (1, 20, True, "las personas del hogar deben ser un número entero entre 1 y 20, contándote"),
    "savings_uf": (0, 10000, False, "el ahorro debe ser un número entre 0 y 10.000 UF (en UF, no en pesos); si no tienes ahorro, escribe 0"),
    "savings_account_months": (0, 720, True, "la antigüedad de la cuenta debe ser un número entero entre 0 y 720 meses; si no tienes cuenta, escribe 0"),
    "monthly_income_uf": (0, 1000, False, "el ingreso mensual debe ser un número entre 0 y 1.000 UF (en UF, no en pesos)"),
}
TRAMOS_RSH = (40, 50, 60, 70, 80, 90, 100)
MENSAJE_TRAMO = "el tramo del Registro Social de Hogares debe ser 40, 50, 60, 70, 80, 90 o 100; si no lo sabes, déjalo sin responder"
SI_O_NO = {"owns_home": "si tienes vivienda propia", "has_disability": "si hay una persona con discapacidad",
           "is_widow": "si eres viudo o viuda", "is_indigenous": "si perteneces a un pueblo indígena",
           "foreigner_without_permanent_residence": "si eres extranjero sin residencia definitiva"}
NUMERO_RE = re.compile(r"-?\d+(?:[.,]\d+)?")


class HogarNoValido(ValueError):
    """Lleva un mensaje en español por cada campo que no sirve, para mostrarlo junto a la pregunta."""

    def __init__(self, campos):
        super().__init__("; ".join(campos.values()))
        self.campos = campos


def numero(valor):
    """Número finito desde JSON o desde texto («7,5» o «7.5»); None si no es un número."""
    if isinstance(valor, bool):
        return None
    if isinstance(valor, str):
        valor = valor.strip()
        if not NUMERO_RE.fullmatch(valor):
            return None
        valor = float(valor.replace(",", "."))
    if isinstance(valor, int):
        return valor
    return valor if isinstance(valor, float) and math.isfinite(valor) else None


def validar_hogar(datos):
    """Revisa lo que llega del formulario antes de aplicar las reglas. Devuelve solo datos limpios
    (hogar, cut y situacion) o lanza HogarNoValido con todos los problemas juntos."""
    limpio, errores = {}, {}
    for nombre in CAMPOS:
        v = datos.get(nombre)
        if v is None or v == "":
            continue  # sin respuesta o «no lo sé»: las reglas piden el dato
        if nombre in LIMITES_HOGAR:
            minimo, maximo, entero, mensaje = LIMITES_HOGAR[nombre]
            n = numero(v)
            if n is None or not minimo <= n <= maximo or (entero and n != int(n)):
                errores[nombre] = mensaje
            else:
                limpio[nombre] = int(n) if entero else n
        elif nombre == "rsh_percent":
            n = numero(v)
            if n not in TRAMOS_RSH:
                errores[nombre] = MENSAJE_TRAMO
            else:
                limpio[nombre] = int(n)
        elif isinstance(v, bool):
            limpio[nombre] = v
        else:
            errores[nombre] = f"responde sí o no {SI_O_NO.get(nombre, 'en ' + nombre)}"
    cut = str(datos.get("cut") or "").strip()
    if cut and cut not in TERRITORIO["comunas"]:
        errores["cut"] = "no tenemos datos de esa comuna; elige una comuna de la lista"
    if errores:
        raise HogarNoValido(errores)
    return {**limpio, "cut": cut, "situacion": rutas.normalizar(datos.get("situacion"))}


def contexto_del_caso(situacion):
    """Lo que las reglas necesitan saber de la situación declarada para decidir qué programas aplican."""
    zona, sitio = situacion["zona"], situacion["sitio_familiar"]
    return {"rural": None if zona is None else zona == "rural",
            "has_land": None if sitio is None else sitio in ("propio", "si"),
            "wants_improvement": situacion["necesidad"] == "mejorar"}


def chequear(datos):
    hogar = {}
    for nombre in CAMPOS:
        v = datos.get(nombre)
        if v in (None, ""):
            continue
        hogar[nombre] = bool(v) if isinstance(v, bool) else float(v) if "savings_uf" in nombre or "income" in nombre else int(v)
    situacion = rutas.normalizar(datos.get("situacion"))
    h = rules.Household(**hogar, **contexto_del_caso(situacion))
    resultados = rules.check_all(h)
    cumple = [r for r in resultados if r["status"] == "cumple_requisitos_basicos"]
    return {"programas": resultados, "evaluacion": rutas.evaluar(situacion, resultados), "resumen": {
        "cumple": len(cumple), "total": len(resultados),
        "aviso": "Cumplir los requisitos básicos no asegura el subsidio: la selección depende del puntaje y de los cupos de cada llamado."},
        "comuna": comuna(datos.get("cut"))}


def comuna(cut):
    c = TERRITORIO["comunas"].get(str(cut or ""))
    if not c:
        return None
    proyectos = sorted((p for p in TERRITORIO["proyectos"] if p["cut"] == c["cut"]),
                       key=lambda p: -(p["anio"] or 0))
    return {"datos": c, "proyectos": proyectos, "oficinas": TERRITORIO["oficinas"], "fuente": TERRITORIO["fuente"]}


class AlmacenNoDisponible(RuntimeError):
    """El archivo de casos no se puede leer o escribir (carpeta sin permiso, disco lleno…). Responde 503."""


class Json(Response):
    """JSON con tildes legibles y el mismo formato que antes de migrar a FastAPI."""
    media_type = "application/json; charset=utf-8"

    def render(self, contenido):
        return json.dumps(contenido, ensure_ascii=False).encode()


app = FastAPI(title="adjudica.cl", description="Orientador de subsidios de vivienda y panel municipal.",
              default_response_class=Json)
app.add_middleware(metricas.Middleware)  # cuenta, errores y tiempo por ruta; sin datos de personas (motor/metricas.py)
api = APIRouter(prefix="/api")
# Compresión para quien la acepte (el JS y el CSS bajan a un tercio en un teléfono con mala señal).
app.add_middleware(GZipMiddleware, minimum_size=1000)


class CacheEstaticos:
    """Los archivos de /assets llevan un hash en el nombre: se guardan un año. Las páginas HTML se revalidan
    siempre, así una versión nueva se ve al recargar. Las respuestas de /api pasan sin tocarse."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        ruta = scope.get("path", "") if scope["type"] == "http" else ""
        valor = (b"public, max-age=31536000, immutable" if ruta.startswith("/assets/")
                 else b"no-cache" if ruta in PAGINAS else None)
        if valor is None:
            return await self.app(scope, receive, send)

        async def enviar(mensaje):
            if mensaje["type"] == "http.response.start" and mensaje["status"] in (200, 304):
                mensaje["headers"] = [*mensaje.get("headers", []), (b"cache-control", valor)]
            await send(mensaje)

        await self.app(scope, receive, enviar)


app.add_middleware(CacheEstaticos)


# ---------- defensas comunes: límites de frecuencia, tamaño del cuerpo, cabeceras y errores ----------
# Límites en memoria, por proceso y sin dependencias: «cuántas / en cuántos segundos». Cada uno se cambia con
# una variable de entorno LIMITE_<NOMBRE>="cuántas/segundos" (por ejemplo LIMITE_CHAT=10/60); con 0 se apaga.
# Los valores por defecto dejan pasar la demo y las pruebas y cortan el uso automático desde una conexión.
def leer_limite(nombre, defecto):
    m = re.fullmatch(r"\s*(\d+)\s*/\s*(\d+)\s*", os.environ.get("LIMITE_" + nombre.upper(), ""))
    return (int(m.group(1)), max(1, int(m.group(2)))) if m else defecto


LIMITES = {nombre: leer_limite(nombre, defecto) for nombre, defecto in {
    "chat": (30, 60),              # preguntas al asistente por conexión (/api/chat y /api/pregunta)
    "chat_dia": (5000, 86400),     # todas las conexiones juntas: techo diario del gasto en el modelo
    "voz": (10, 60),               # dictados por conexión
    "voz_dia": (600, 86400),
    "documento": (6, 60),          # cartolas leídas por conexión
    "documento_dia": (300, 86400),
    "habla": (60, 60),             # lecturas en voz alta por conexión
    "habla_letras": (20000, 86400),  # caracteres leídos por conexión y día: nadie agota solo el presupuesto diario
    "casos": (60, 600),            # casos enviados por conexión
    "consulta": (30, 60),          # consultas de un caso por conexión
    "consulta_fallos": (10, 600),  # códigos o teléfonos equivocados por conexión
    "consulta_codigo": (10, 3600),  # teléfonos equivocados para un mismo código, desde cualquier conexión
    "ingreso_fallos": (5, 900),    # claves equivocadas por conexión
    "ingreso_usuario": (20, 900),  # claves equivocadas para un mismo usuario, desde cualquier conexión
}.items()}
_cuentas = {}
_cuentas_candado = threading.Lock()


class DemasiadasSolicitudes(Exception):
    def __init__(self, espera):
        super().__init__("demasiadas solicitudes")
        self.espera = espera


def cupo(cubo, quien, costo=1, gastar=True):
    """Segundos que faltan para volver a intentar; 0 si la solicitud cabe (y, con `gastar`, la descuenta)."""
    maximo, ventana = LIMITES[cubo]
    if maximo <= 0:
        return 0
    ahora_s = time.time()
    with _cuentas_candado:
        if len(_cuentas) > 20000:  # memoria acotada: se olvidan las ventanas que ya terminaron
            for clave in [k for k, (inicio, _n) in _cuentas.items() if ahora_s - inicio >= LIMITES[k[0]][1]]:
                del _cuentas[clave]
        inicio, usados = _cuentas.get((cubo, quien), (ahora_s, 0))
        if ahora_s - inicio >= ventana:
            inicio, usados = ahora_s, 0
        if usados + (costo if gastar else 1) > maximo:
            return max(1, math.ceil(inicio + ventana - ahora_s))
        if gastar:
            _cuentas[(cubo, quien)] = (inicio, usados + costo)
    return 0


def exigir(cubo, quien, costo=1, gastar=True):
    espera = cupo(cubo, quien, costo, gastar)
    if espera:
        raise DemasiadasSolicitudes(espera)


def conexion(request: Request) -> str:
    """De dónde viene la solicitud. Detrás de un proxy propio (HABITA_PROXY=1) vale el último salto de
    X-Forwarded-For, que es el que escribe ese proxy; sin proxy esa cabecera la inventa el cliente y no se usa."""
    if os.environ.get("HABITA_PROXY") == "1":
        saltos = [x.strip() for x in request.headers.get("x-forwarded-for", "").split(",") if x.strip()]
        if saltos:
            return saltos[-1][:64]
    return request.client.host if request.client else "desconocida"


@app.exception_handler(DemasiadasSolicitudes)
async def demasiadas_solicitudes(_: Request, exc: DemasiadasSolicitudes):
    minutos = math.ceil(exc.espera / 60)
    cuanto = "un momento" if exc.espera <= 60 else f"unos {minutos} minutos"
    return Json({"error": f"Hay muchas solicitudes seguidas desde tu conexión. Espera {cuanto} e intenta de nuevo."},
                status_code=429, headers={"Retry-After": str(exc.espera)})


# Tamaño máximo del cuerpo. Un formulario o una pregunta caben de sobra en 64 KB; los archivos traen su tope.
MAX_CUERPO = int(os.environ.get("MAX_CUERPO_KB") or 64) * 1024
MAX_CUERPO_DOCUMENTO = M.MAX_BYTES * 4 // 3 + 4096   # el archivo viaja en base64 dentro del JSON
MAX_CUERPO_VOZ = M.MAX_AUDIO * 4 // 3 + 4096


class CuerpoMuyGrande(Exception):
    pass


@app.exception_handler(CuerpoMuyGrande)
async def cuerpo_muy_grande(_: Request, exc: CuerpoMuyGrande):
    return Json({"error": "lo que enviaste es demasiado grande"}, status_code=413)


# Cabeceras de seguridad. La política de contenido permite solo lo que las páginas usan: sus propios archivos,
# las tipografías de Google y las teselas del mapa. HABITA_CSP la reemplaza; HABITA_CSP=off la quita.
CSP = os.environ.get("HABITA_CSP") or (
    "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' data: https://fonts.gstatic.com; img-src 'self' data: blob: https://tile.openstreetmap.org; "
    "media-src 'self' blob:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; "
    "frame-ancestors 'none'")
SIN_CSP = ("/docs", "/redoc", "/openapi.json")  # la documentación interactiva carga su visor desde un CDN


@app.middleware("http")
async def cabeceras_y_errores(request: Request, call_next):
    try:
        respuesta = await call_next(request)
    except Exception as exc:  # nada interno llega al cliente; al registro va dónde falló, sin el mensaje ni los datos
        print(f"error interno en {request.method} {request.url.path}: {type(exc).__name__}\n"
              + "".join(traceback.format_tb(exc.__traceback__)[-3:]), file=sys.stderr)
        respuesta = Json({"error": "Tuvimos un problema al procesar tu solicitud. Intenta de nuevo."}, status_code=500)
    ruta = request.url.path
    respuesta.headers["X-Content-Type-Options"] = "nosniff"
    respuesta.headers["Referrer-Policy"] = "no-referrer"
    respuesta.headers["X-Frame-Options"] = "DENY"
    respuesta.headers["Permissions-Policy"] = "microphone=(self), camera=(), geolocation=()"
    if CSP != "off" and not ruta.startswith(SIN_CSP):
        respuesta.headers["Content-Security-Policy"] = CSP
    if ruta.startswith("/api/"):  # respuestas con datos de una familia: ni el navegador ni un proxy las guardan
        respuesta.headers["Cache-Control"] = "no-store"
    return respuesta


@app.exception_handler(ValueError)
@app.exception_handler(TypeError)
async def datos_no_validos(_: Request, exc: Exception):
    metricas.validacion(exc)
    if isinstance(exc, TypeError):  # los TypeError los escribe Python, en inglés: no se muestran
        return Json({"error": "datos no válidos: revisa el formato de lo que enviaste"}, status_code=400)
    cuerpo = {"error": f"datos no válidos: {exc}"}
    if isinstance(exc, HogarNoValido):
        cuerpo["campos"] = exc.campos
    return Json(cuerpo, status_code=400)


@app.exception_handler(AlmacenNoDisponible)
async def almacen_no_disponible(_: Request, exc: Exception):
    return Json({"error": "En este momento no podemos guardar ni abrir los casos. No es por tus respuestas: "
                          "avisa a quien te atiende o inténtalo de nuevo en unos minutos."}, status_code=503)


async def cuerpo_json(request: Request, maximo: Optional[int] = None) -> dict:
    """Lee el cuerpo como JSON sin exigir Content-Type, igual que el servidor anterior. Deja de leer al
    pasar el tope: un cuerpo enorme no llega a ocupar memoria."""
    maximo = maximo or MAX_CUERPO
    declarado = request.headers.get("content-length", "")
    if declarado.isdigit() and int(declarado) > maximo:
        raise CuerpoMuyGrande()
    crudo = bytearray()
    async for trozo in request.stream():
        crudo += trozo
        if len(crudo) > maximo:
            raise CuerpoMuyGrande()
    try:
        datos = json.loads(bytes(crudo) or b"{}")
    except (ValueError, RecursionError):  # JSON mal formado, anidado sin fin o bytes que no son UTF-8
        raise ValueError("lo que enviaste no se pudo leer; debe ser un objeto JSON") from None
    if not isinstance(datos, dict):
        raise ValueError("se esperaba un objeto JSON")
    return datos


def solo_digitos(cut: Optional[str]) -> str:
    return re.sub(r"\D", "", cut) if cut is not None else "indice"


@api.get("/municipio")
def api_municipio(cut: Optional[str] = None):
    cut = solo_digitos(cut)
    archivo = DATOS / "municipio" / f"{cut}.json"
    if not archivo.exists():
        return Json({"error": "comuna sin datos"}, status_code=404)
    comuna_json = json.loads(archivo.read_text(encoding="utf-8"))
    if cut != "indice":
        comuna_json["proyectos"] = [p for p in TERRITORIO["proyectos"] if p["cut"] == cut]
    return comuna_json


@api.get("/catastro")
def api_catastro(cut: Optional[str] = None):
    cut = solo_digitos(cut)
    archivo = DATOS / "catastro" / f"{cut}.json"
    if not archivo.exists():
        return Json({"error": "comuna sin catastro"}, status_code=404)
    crudo = json.loads(archivo.read_text(encoding="utf-8"))
    return crudo if cut == "indice" else catastro.procesar(crudo, llamados.fecha(HOY_FIJO))


# ---------- valor de la UF en pesos (para el conversor del formulario) ----------
UF_URL = M.url_segura(os.environ.get("UF_URL", ""), "https://mindicador.cl/api/uf", "UF_URL")
UF_ARCHIVO = AQUI / "datos_locales" / "uf.json"
UF_REINTENTO = 600  # segundos: si el proveedor no respondió, se vuelve a intentar pasado este rato
_uf = {"dia": "", "dato": None, "fresco": False, "reintento": 0.0}
_uf_candado = threading.Lock()


def valor_uf():
    """Valor de la UF de hoy según mindicador.cl, una consulta por día. Si no hay red se usa el último valor
    guardado en datos_locales/uf.json; si tampoco existe, devuelve None y el portal no muestra el conversor.
    Cuando el proveedor falla no se da por perdido el día: se reintenta cada UF_REINTENTO segundos."""
    hoy = datetime.now().date().isoformat()
    with _uf_candado:
        if _uf["dia"] == hoy and (_uf["fresco"] or time.monotonic() < _uf["reintento"]):
            return _uf["dato"]
        dato, fresco = None, False
        try:
            with urllib.request.urlopen(urllib.request.Request(UF_URL, headers={"User-Agent": "habita-plus/0.2"}), timeout=4) as r:
                serie = json.load(r)["serie"][0]
            valor = float(serie["valor"])
            if 10000 < valor < 200000:  # un valor absurdo no se muestra
                dato = {"valor": valor, "fecha": str(serie["fecha"])[:10], "fuente": "mindicador.cl"}
                fresco = True
                UF_ARCHIVO.parent.mkdir(parents=True, exist_ok=True)
                UF_ARCHIVO.write_text(json.dumps(dato), encoding="utf-8")
        except Exception:  # sin red, respuesta rara o disco de solo lectura: se intenta con lo guardado
            pass
        if dato is None:
            try:
                dato = json.loads(UF_ARCHIVO.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                dato = None
        _uf.update(dia=hoy, dato=dato, fresco=fresco, reintento=time.monotonic() + UF_REINTENTO)
        return dato


@api.get("/uf")
async def api_uf():
    dato = await run_in_threadpool(valor_uf)
    if not dato:
        metricas.registrar("uf_sin_valor")
    return dato or {"valor": None}


@api.get("/comunas")
def api_comunas():
    lista = sorted(({"cut": c["cut"], "comuna": c["comuna"]} for c in TERRITORIO["comunas"].values()),
                   key=lambda c: c["comuna"])
    return {"comunas": lista, "modelo": bool(LLAVE), "fragmentos": len(CHUNKS),
            "documentos": M.DOCUMENTOS, "voz": M.VOZ, "habla": M.HABLA, "asistente": M.NOMBRE,
            "oficina_con_clave": oficina_con_clave()}  # la pantalla de ingreso muestra «Clave» solo si se exige


@api.get("/plazos")
def api_plazos():
    return plazos.catalogo()


@api.get("/comuna")
def api_comuna(cut: str = ""):
    return comuna(cut) or {}


# Cierre que la página agrega al resumen de la evaluación (recomendarVecino, en web/src/habita/adi.jsx). La
# firma cubre el texto completo: si la página arma otra frase, ese mensaje queda sin botón «Escuchar».
CIERRE_RECOMENDACION = ("Es una orientación preliminar: no asegura un subsidio. Envía tu caso para que la Oficina de "
                        "Vivienda revise contigo los requisitos y te diga qué hacer después.")


def lectura_firmada(texto):
    firma = M.firmar_habla(texto)
    return {"texto": texto, "firma": firma} if firma else None


def llamados_por_ruta(evaluacion, hoy=None):
    """{ruta_id: llamados abiertos hoy} para las rutas de una evaluación, con el filtro que ve la familia (su zona,
    sin los cortes solo para grupos). Reparar, ampliar y adaptar comparten los llamados de mejoramiento
    (`rutas.grupo`); una evaluación antigua solo recibe llamados para las rutas que tiene."""
    ids = [r["id"] for r in (evaluacion or {}).get("rutas") or []]
    abiertos = llamados.abiertos(hoy, {rutas.grupo(i) for i in ids},
                                 zona=((evaluacion or {}).get("situacion") or {}).get("zona"), grupos=False)
    return {i: abiertos[rutas.grupo(i)] for i in ids}


@api.post("/chequeo")
async def api_chequeo(request: Request):
    datos = await cuerpo_json(request)
    # `hoy` solo existe para que las pruebas sean reproducibles; la página no lo envía (ver HABITA_HOY)
    hoy = datos.get("hoy") or HOY_FIJO
    if hoy is not None and llamados.fecha(hoy) is None:
        raise ValueError("la fecha de hoy debe tener la forma AAAA-MM-DD")
    r = chequear(validar_hogar(datos))
    e = r["evaluacion"]  # se firma lo mismo que ve el vecino: el resumen en «tú» más el cierre de adi.jsx
    # Los llamados van en la raíz y no dentro de `evaluacion`: cambian con el calendario y no deben mover su id.
    salida = {**r, "llamados": llamados_por_ruta(e, hoy),
              "lectura": lectura_firmada(f"{(e.get('vecino') or {}).get('resumen') or e['resumen']} {CIERRE_RECOMENDACION}")}
    metricas.chequeo_hecho(salida)
    return salida


@api.post("/plazo")
async def api_plazo(request: Request):
    datos = await cuerpo_json(request)
    # `hoy` solo existe para que las pruebas sean reproducibles; la página no lo envía
    return plazos.calcular(str(datos.get("programa", "")), str(datos.get("fecha", "")), datos.get("hoy") or HOY_FIJO)


# Se pueden oír las respuestas con contenido, todas escritas por reglas o verificadas; no los avisos de «no encontré».
MODOS_CON_LECTURA = ("respuesta_verificada", "seguimiento", "elegibilidad", "llamados", "comuna", "limite")
# La memoria de cada conversación (lo que la persona contó de su hogar) vive en el proceso. Cada hilo queda
# atado a la conexión que lo abrió, para que nadie lea el de otro adivinando su nombre; sin hilo no hay
# memoria compartida; y solo se recuerdan los MAX_HILOS más recientes, para que la memoria no crezca sin fin.
HILO_RE = re.compile(r"[\w.-]{1,64}")
MAX_HILOS = int(os.environ.get("MAX_HILOS") or 2000)
_hilos = OrderedDict()
_hilos_candado = threading.Lock()


def hilo_de(quien, hilo):
    if not isinstance(hilo, str) or not HILO_RE.fullmatch(hilo):
        hilo = "sin-" + secrets.token_hex(8)  # sin hilo válido, una conversación nueva cada vez
    hilo = f"{quien}|{hilo}"
    with _hilos_candado:
        _hilos[hilo] = True
        _hilos.move_to_end(hilo)
        viejos = [_hilos.popitem(last=False)[0] for _ in range(max(0, len(_hilos) - MAX_HILOS))]
    for viejo in viejos:
        GRAFO.checkpointer.delete_thread(viejo)
    return hilo



@api.post("/chat")
async def api_chat(request: Request):
    quien = conexion(request)
    exigir("chat", quien)
    exigir("chat_dia", "todos")
    datos = await cuerpo_json(request)
    t0 = time.time()
    cut = datos.get("cut") if isinstance(datos.get("cut"), str) and datos["cut"] in TERRITORIO["comunas"] else None
    metricas.registrar("chat_preguntado")
    r = await run_in_threadpool(grafo.conversar, GRAFO, str(datos.get("q", "")), hilo_de(quien, datos.get("hilo")), cut)
    metricas.chat_respondido(r)
    # Solo las respuestas con contenido se pueden oír: se firman aquí y /api/habla no lee nada sin firma.
    firma = M.firmar_habla(r.get("texto")) if r.get("modo") in MODOS_CON_LECTURA else ""
    return {**r, "firma_habla": firma, "ms": round((time.time() - t0) * 1000)}


@api.post("/pregunta")
async def api_pregunta(request: Request):
    exigir("chat", conexion(request))
    exigir("chat_dia", "todos")
    datos = await cuerpo_json(request)
    return await run_in_threadpool(preguntar, str(datos.get("q", "")))


# ---------- casos enviados por vecinos ----------
# El vecino envía su diagnóstico y cómo contactarlo; la oficina lo ve en su bandeja. Nada sale de este
# computador: el archivo no se sube al repositorio y estos datos nunca van al modelo de lenguaje.
CASOS = Path(os.environ.get("HABITA_CASOS") or AQUI / "datos_locales" / "casos.json")
CANDADO_CASOS = threading.Lock()
TELEFONO_RE = re.compile(r"^\+?\d{8,12}$")
CORREO_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
SOLO_AHORRO = ("Ahorro mínimo", "Cuenta de ahorro")
LISTAS_CASO = {
    "listo": ("Cumple lo básico", "Llamar para orientar sobre el próximo llamado."),
    "falta_dato": ("Falta un dato", "Llamar para ayudar a conseguir el dato que falta."),
    "falta_poco": ("Le falta ahorro o antigüedad", "Orientar sobre la cuenta de ahorro para la vivienda."),
    "no_cumple": ("No cumple hoy", "Revisar el caso en la oficina."),
}
# Seguimiento interno de la oficina: lo registra el funcionario, no viene del SERVIU.
ESTADOS_CASO = ("recibido", "contactado", "derivado", "cerrado")
ESTADO_FAMILIA = {"recibido": "Recibido, la oficina aún no te contacta", "contactado": "La oficina ya te contactó",
                  "derivado": "Tu caso fue derivado", "cerrado": "Caso cerrado"}
# Versión de las reglas con que se evaluó cada caso: la fecha de ficha más reciente de ChileAtiende.
VERSION_REGLAS = "chileatiende-" + max(p["valid_as_of"] for p in rules.PROGRAMS.values())


def aviso_operacion(texto):
    """Lo que debe ver quien opera la demo, en la terminal del servidor. Nunca lleva datos de las familias."""
    print(f"AVISO  {texto}", file=sys.stderr, flush=True)


def leer_casos():
    """Lista de casos tal como está en el archivo. Un archivo dañado (no es JSON o no es una lista) no bota la
    bandeja: se aparta con otro nombre, sin borrarlo, y se sigue con una bandeja vacía."""
    try:
        texto = CASOS.read_text(encoding="utf-8") if CASOS.exists() else ""
    except (OSError, UnicodeDecodeError) as exc:
        if isinstance(exc, OSError):
            raise AlmacenNoDisponible(f"no se puede leer {CASOS}: {exc.strerror}") from None
        texto = "\0"  # bytes que no son texto: se trata como archivo dañado
    if not texto.strip():
        return []
    try:
        casos = json.loads(texto)
    except ValueError:
        casos = None
    if isinstance(casos, list):
        return casos
    apartado = CASOS.with_name(f"{CASOS.name}.ilegible-{datetime.now():%Y%m%d-%H%M%S}")
    try:
        os.replace(CASOS, apartado)
        aviso_operacion(f"{CASOS.name} estaba dañado: quedó guardado como {apartado.name} y la bandeja parte vacía.")
    except FileNotFoundError:  # otra petición lo apartó primero
        pass
    except OSError as exc:
        raise AlmacenNoDisponible(f"{CASOS} está dañado y no se pudo apartar: {exc.strerror}") from None
    return []


CAMPOS_CASO = ("codigo", "cut", "comuna", "recibido", "titulo", "detalle")


def caso_legible(x):
    """Un expediente con lo mínimo para mostrarse. Los que no lo tienen se saltan en las vistas, pero siguen
    en el archivo: guardar otro caso no los borra."""
    return (isinstance(x, dict) and all(isinstance(x.get(c), str) for c in CAMPOS_CASO)
            and isinstance(x.get("programas"), list) and isinstance(x.get("contacto"), dict)
            and isinstance(x["contacto"].get("telefono"), str))


def guardar_casos(casos):
    """Escritura atómica: primero a un temporal y luego se reemplaza, para no dejar el archivo a medias."""
    temporal = CASOS.parent / (CASOS.name + ".tmp")
    try:
        CASOS.parent.mkdir(parents=True, exist_ok=True)
        # Solo la cuenta que corre el servidor puede leer el archivo: trae nombres y teléfonos de las familias.
        with open(os.open(temporal, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as f:
            f.write(json.dumps(casos, ensure_ascii=False, indent=1))
        os.chmod(temporal, 0o600)
        os.replace(temporal, CASOS)
    except OSError as exc:
        aviso_operacion(f"no se pudo guardar en {CASOS}: {exc.strerror}. Revisa los permisos de la carpeta o usa HABITA_CASOS.")
        raise AlmacenNoDisponible(f"no se puede escribir {CASOS}: {exc.strerror}") from None


def ahora():
    return datetime.now().isoformat(timespec="microseconds")


def con_evaluacion(caso):
    """Compatibilidad con expedientes antiguos: no inventar respuestas ni rehacer decisiones."""
    evaluacion = caso.get("evaluacion") or rutas.evaluar(caso.get("situacion"), caso["programas"])
    return {**caso, "revision": caso.get("revision", 0), "evaluacion": evaluacion,
            "evaluacion_actualizable": evaluacion["version"] != rutas.VERSION,
            "trabajo": gestion.vista(caso, evaluacion)}


def vista_de_bandeja(caso):
    """El caso como lo ve la oficina; None si un expediente antiguo o dañado no se puede evaluar."""
    try:
        return con_evaluacion(caso)
    except (KeyError, TypeError, ValueError, AttributeError):
        return None


NINGUNO_MEJORAR = "No cumple los requisitos básicos de los programas de mejoramiento cargados."


def clasificar_caso(programas, situacion=None):
    """Misma lógica que las listas de la bandeja: primero lo que cumple, luego lo que falta saber,
    luego lo que solo falla por ahorro o antigüedad de la cuenta.
    Quien pidió mejorar su vivienda se clasifica por los programas de mejoramiento: que además cumpla un
    subsidio de arriendo no lo deja «listo», y cumplir el DS 27 o el DS 10 sí."""
    ninguno = "No cumple los requisitos básicos de ningún programa cargado."
    if (situacion or {}).get("necesidad") == "mejorar":
        de_mejora = [p for p in programas if p.get("ruta") == "mejorar"]
        if de_mejora:
            programas, ninguno = de_mejora, NINGUNO_MEJORAR
    si = [p["program"] for p in programas if p["status"] == "cumple_requisitos_basicos"]
    if si:
        return "listo", "Cumple lo básico en: " + "; ".join(si) + "."
    duda = sorted({m for p in programas for m in p["missing"]})
    if duda:
        return "falta_dato", "Falta saber: " + " ".join(duda)
    cerca = [p for p in programas if p["fails"] and all(f.startswith(SOLO_AHORRO) for f in p["fails"])]
    if cerca:
        return "falta_poco", f"{cerca[0]['program']}: " + "; ".join(cerca[0]["fails"]) + "."
    return "no_cumple", ninguno


# Lo que lee la familia al consultar su caso: el mismo resultado de la bandeja, dicho en «tú».
TITULO_FAMILIA = {"listo": "Cumples lo básico", "falta_dato": "Falta un dato",
                  "falta_poco": "Te falta ahorro o antigüedad en la cuenta", "no_cumple": "Hoy no cumples lo básico"}


def detalle_familia(detalle):
    return (str(detalle or "").replace("Cumple lo básico en:", "Cumples lo básico en:")
            .replace(NINGUNO_MEJORAR, "Hoy no cumples los requisitos básicos de los programas para mejorar la vivienda que revisamos.")
            .replace("No cumple los requisitos básicos de ningún programa cargado.",
                     "Hoy no cumples los requisitos básicos de los programas que revisamos."))


def orientacion_familia(o):
    """La orientación de la oficina, con el nombre de la ruta y lo pendiente en las palabras del vecino.
    Salen de la evaluación guardada con esa revisión; un expediente antiguo conserva el texto técnico.
    Si la gestión dejó solo los pendientes sin confirmar, se traduce cada uno y no se agregan los ya confirmados."""
    salida = {k: o.get(k) for k in ("decision", "ruta", "ruta_id", "motivo", "siguiente_paso", "fecha",
                                    "version_reglas", "version_rutas", "pendientes", "fuentes")}
    rutas_vistas = (o.get("evaluacion") or {}).get("rutas") or []
    ruta = next((r for r in rutas_vistas if r.get("id") == o.get("ruta_id")), None) or {}
    vecino = ruta.get("vecino") or {}
    salida["ruta"] = vecino.get("nombre") or salida["ruta"]
    tecnicos, claros = ruta.get("pendientes") or [], vecino.get("pendientes") or []
    if len(claros) == len(tecnicos) and claros:
        traduccion = dict(zip(tecnicos, claros))
        salida["pendientes"] = [traduccion.get(p, p) for p in salida["pendientes"] or []]
    return salida


def texto_limpio(valor, largo):
    return re.sub(r"\s+", " ", RUT_RE.sub("[RUT omitido]", str(valor or ""))).strip()[:largo]


def codigo_libre(cut, usados):
    """Código al azar que nadie tiene. Si la comuna ya ocupó casi todos, se elige entre los que quedan; si no
    queda ninguno devuelve None, en vez de buscar para siempre con la bandeja bloqueada."""
    for _ in range(40):
        codigo = f"HAB-{cut[-3:]}-{1000 + secrets.randbelow(9000)}"
        if codigo not in usados:
            return codigo
    libres = [x for x in (f"HAB-{cut[-3:]}-{n}" for n in range(1000, 10000)) if x not in usados]
    return secrets.choice(libres) if libres else None


@api.post("/casos")
async def api_caso_nuevo(request: Request):
    quien = conexion(request)
    exigir("casos", quien, gastar=False)  # se descuenta al guardar: un formulario con errores no gasta el cupo
    datos = await cuerpo_json(request)
    cut = solo_digitos(str(datos.get("cut", "")))
    c = TERRITORIO["comunas"].get(cut)
    if not c:
        raise ValueError("no tenemos datos de esa comuna; elige una comuna de la lista" if cut else "falta la comuna")
    contacto = datos.get("contacto") or {}
    if not isinstance(contacto, dict):
        raise ValueError("los datos de contacto deben ser un objeto")
    nombre = texto_limpio(contacto.get("nombre"), 60)
    telefono = re.sub(r"[\s\-().]", "", str(contacto.get("telefono") or ""))
    correo = str(contacto.get("correo") or "").strip()[:120]
    if not nombre:
        raise ValueError("falta un nombre para llamarte")
    if not TELEFONO_RE.match(telefono):
        raise ValueError("el teléfono debe tener entre 8 y 12 dígitos")
    if correo and not CORREO_RE.match(correo):
        raise ValueError("el correo no parece válido")
    if datos.get("autoriza") is not True:
        raise ValueError("falta tu autorización para que la oficina te contacte")
    hogar = datos.get("hogar") or {}
    if not isinstance(hogar, dict):
        raise ValueError("los datos del hogar deben ser un objeto")
    # Se valida antes de guardar: un caso con datos imposibles no debe llegar a la bandeja de la oficina.
    limpio = validar_hogar({**hogar, "cut": cut, "situacion": datos.get("situacion")})
    hogar = {k: limpio.get(k) for k in hogar if k in CAMPOS}
    # Conservar el mismo resultado que vio el vecino, incluidas las notas sobre los llamados.
    resultado = chequear(limpio)
    programas, evaluacion = resultado["programas"], resultado["evaluacion"]
    lista, detalle = clasificar_caso(programas, evaluacion["situacion"])
    with CANDADO_CASOS:
        casos = leer_casos()
        usados = {x.get("codigo") for x in casos if isinstance(x, dict)}
        codigo = codigo_libre(cut, usados)
        if not codigo:
            return Json({"error": "La bandeja de esta comuna está llena. Llama a la Oficina de Vivienda."}, status_code=503)
        caso = {"codigo": codigo, "recibido": ahora(), "cut": cut,
                "comuna": c["comuna"], "hogar": hogar, "programas": programas, "lista": lista,
                "titulo": LISTAS_CASO[lista][0], "detalle": detalle, "accion": LISTAS_CASO[lista][1],
                "contacto": {"nombre": nombre, "telefono": telefono, "correo": correo}, "estado": "recibido",
                "version_reglas": VERSION_REGLAS, "notas": [], "revision": 0, "revisiones": [],
                "situacion": evaluacion["situacion"], "evaluacion": evaluacion}
        casos.append(caso)
        guardar_casos(casos)
    cupo("casos", quien)
    metricas.caso_enviado(lista, evaluacion)
    return {"codigo": codigo, "recibido": caso["recibido"], "comuna": c["comuna"]}


# ---------- sesión del funcionario ----------
# La bandeja trae nombres y teléfonos: solo se entrega, y solo se modifica, con una sesión abierta en
# /api/oficina/sesion, y cada sesión ve únicamente los casos de su comuna. Hay una cuenta por comuna,
# «funcionario.<comuna>» sin tildes ni espacios (funcionario.maipu, funcionario.estacioncentral); además vale
# la cuenta de OFICINA_USUARIO (con OFICINA_CUT y OFICINA_NOMBRE) si está definida en el entorno o en el .env.
# La clave: si OFICINA_CLAVE está definida se EXIGE, la misma para todas las cuentas. Si no lo está, el
# servidor queda en modo demostración y entrega la sesión solo con el usuario: sirve para mostrar el flujo,
# no para datos reales. No hay ninguna clave escrita en el código.
# OFICINA_SIN_SESION=1 deja la bandeja abierta como antes (solo para una emergencia en la demo).
OFICINA = {"usuario": M.conf("OFICINA_USUARIO"), "clave": M.conf("OFICINA_CLAVE"),
           "cut": M.conf("OFICINA_CUT", "13127"), "nombre": M.conf("OFICINA_NOMBRE", "Funcionaria demo")}
OFICINA_SIN_SESION = M.conf("OFICINA_SIN_SESION") == "1"
SESION_MINUTOS = int(M.conf("OFICINA_SESION_MINUTOS", "480") or 480)
SESIONES_MAXIMO = 5000  # sesiones abiertas a la vez: sin clave cualquiera puede pedir una, la memoria queda acotada
AVISO_SIN_CLAVE = "Bandeja en modo demostración, sin clave: no usar con datos reales. Para exigir clave define OFICINA_CLAVE."
AVISO_SIN_SESION = "OFICINA_SIN_SESION=1: la bandeja de casos está abierta sin iniciar sesión. No usar con datos reales."


def oficina_con_clave():
    """True si el ingreso del funcionario exige clave (OFICINA_CLAVE definida); False en modo demostración."""
    return bool(OFICINA["clave"])


def _llano(texto):
    texto = unicodedata.normalize("NFD", str(texto).lower())
    return "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")


def usuario_de(comuna):
    """La cuenta de una comuna: «funcionario.» y su nombre sin tildes ni espacios. Igual que usuarioDe en datos.js."""
    return "funcionario." + re.sub(r"[^a-z0-9]", "", _llano(comuna))


def cuenta_para(usuario):
    """La cuenta que corresponde a lo escrito (acepta mayúsculas, tildes y espacios), o None si no existe.
    Igual que cuentaPara en datos.js, más la cuenta configurada en el entorno."""
    u = re.sub(r"[^a-z0-9.]", "", _llano(usuario))
    if not u:
        return None
    propia = re.sub(r"[^a-z0-9.]", "", _llano(OFICINA["usuario"]))
    if propia and iguales(u, propia) and OFICINA["cut"] in TERRITORIO["comunas"]:
        return {"usuario": OFICINA["usuario"], "cut": OFICINA["cut"]}
    for c in TERRITORIO["comunas"].values():
        if usuario_de(c["comuna"]) == u:
            return {"usuario": u, "cut": c["cut"]}
    return None


_sesiones = {}  # huella del token -> sesión; en memoria: al reiniciar el servidor hay que volver a entrar
_sesiones_candado = threading.Lock()


class SinPermiso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.codigo, self.mensaje = codigo, mensaje


@app.exception_handler(SinPermiso)
async def sin_permiso(_: Request, exc: SinPermiso):
    return Json({"error": exc.mensaje}, status_code=exc.codigo)


def huella(token):
    return hmac.new(b"sesion-oficina", token.encode("utf-8", "replace"), "sha256").hexdigest()


def iguales(a, b):
    """Comparación en tiempo constante, también cuando los largos difieren."""
    return hmac.compare_digest(huella(str(a)), huella(str(b)))


def sesion_oficina(request: Request, cut: str):
    """La sesión vigente del funcionario para esa comuna, o un 401/403. None si la bandeja está abierta."""
    if OFICINA_SIN_SESION:
        return None
    partes = request.headers.get("authorization", "").split()
    token = partes[1] if len(partes) == 2 and partes[0].lower() == "bearer" else ""
    with _sesiones_candado:
        s = _sesiones.get(huella(token)) if token else None
        if s and s["vence"] < time.time():
            del _sesiones[huella(token)]
            s = None
    if not s:
        raise SinPermiso(401, "Inicia sesión como funcionario para ver la bandeja.")
    if cut is not None and cut != s["cut"]:   # cut=None: basta una sesión válida (agregados sin comuna)
        raise SinPermiso(403, "Tu cuenta solo puede ver los casos de su comuna.")
    return s


@api.post("/oficina/sesion")
async def api_oficina_entrar(request: Request):
    quien = conexion(request)
    datos = await cuerpo_json(request)
    usuario, clave = str(datos.get("usuario") or "").strip()[:80], str(datos.get("clave") or "")[:200]
    exigir("ingreso_fallos", quien, gastar=False)
    exigir("ingreso_usuario", usuario.lower(), gastar=False)
    cuenta, con_clave = cuenta_para(usuario), oficina_con_clave()
    clave_bien = iguales(clave, OFICINA["clave"])  # tiempo constante; se compara siempre, exista o no la cuenta
    if not cuenta or (con_clave and not clave_bien):
        if con_clave:  # los intentos fallidos se cuentan, y no se dice si falló la cuenta o la clave
            cupo("ingreso_fallos", quien)
            cupo("ingreso_usuario", usuario.lower())
            raise SinPermiso(401, "Usuario o clave incorrectos.")
        # Sin clave no hay nada que adivinar: un nombre mal escrito no bloquea a nadie y se explica cómo se escribe.
        raise SinPermiso(401, f"No existe la cuenta «{usuario[:60]}». Escribe funcionario. y el nombre de una comuna de la "
                              "Región Metropolitana, sin tildes ni espacios (por ejemplo funcionario.maipu).")
    token, vence = secrets.token_urlsafe(32), time.time() + SESION_MINUTOS * 60
    s = {"usuario": cuenta["usuario"], "nombre": OFICINA["nombre"], "cut": cuenta["cut"],
         "comuna": TERRITORIO["comunas"][cuenta["cut"]]["comuna"],
         "cargo": "Oficina de Vivienda", "vence": vence,
         "iniciales": "".join(p[0] for p in OFICINA["nombre"].split()[:2]).upper()}
    with _sesiones_candado:
        for vieja in [h for h, x in _sesiones.items() if x["vence"] < time.time()]:
            del _sesiones[vieja]
        while len(_sesiones) >= SESIONES_MAXIMO:  # se olvida la más antigua: esa persona vuelve a ingresar
            del _sesiones[next(iter(_sesiones))]
        _sesiones[huella(token)] = s
    return {**{k: v for k, v in s.items() if k != "vence"}, "token": token, "minutos": SESION_MINUTOS}


@api.post("/oficina/salir")
async def api_oficina_salir(request: Request):
    partes = request.headers.get("authorization", "").split()
    with _sesiones_candado:
        _sesiones.pop(huella(partes[1]) if len(partes) == 2 else "", None)
    return {"ok": True}


def con_llamados(caso, hoy=None):
    """Llamados abiertos hoy para las rutas del caso, con el mismo filtro que ve la familia (su zona, sin los
    cortes solo para grupos). No se guardan en el expediente: cambian con el calendario."""
    return {**caso, "llamados": llamados_por_ruta(caso.get("evaluacion"), hoy or HOY_FIJO)}


@api.get("/casos")
def api_casos(request: Request, cut: Optional[str] = None, hoy: Optional[str] = None):
    """Casos de una comuna, del más nuevo al más antiguo. Trae el contacto de la familia: exige la sesión
    del funcionario de esa comuna. Cada caso lleva los llamados abiertos hoy para sus rutas, para que la
    oficina vea qué plazo corre. `hoy` solo existe para que las pruebas sean reproducibles."""
    cut = solo_digitos(cut)
    sesion_oficina(request, cut)
    if hoy is not None and llamados.fecha(hoy) is None:
        raise ValueError("la fecha de hoy debe tener la forma AAAA-MM-DD")
    return {"casos": [con_llamados(vista, hoy) for x in leer_casos() if caso_legible(x) and x["cut"] == cut
                      and (vista := vista_de_bandeja(x))][::-1]}


@api.post("/casos/{codigo}")
async def api_caso_seguimiento(codigo: str, request: Request):
    """La oficina registra su avance: cambia el estado (recibido, contactado, derivado, cerrado)
    y/o agrega una nota. Cada cambio queda en el historial con su fecha."""
    datos = await cuerpo_json(request)
    cut = solo_digitos(str(datos.get("cut", "")))
    sesion = sesion_oficina(request, cut)
    estado = str(datos.get("estado") or "").strip()
    nota = texto_limpio(datos.get("nota"), 400)
    # Quién hizo el cambio lo dice la sesión, no el formulario: el historial no se puede firmar por otro.
    responsable = (sesion["nombre"] if sesion else texto_limpio(datos.get("responsable"), 60)) or "Oficina de Vivienda"
    if estado and estado not in ESTADOS_CASO:
        raise ValueError("el estado debe ser uno de: " + ", ".join(ESTADOS_CASO))
    if not estado and not nota:
        raise ValueError("falta un estado nuevo o una nota")
    with CANDADO_CASOS:
        casos = leer_casos()
        caso = next((x for x in casos if caso_legible(x) and x["codigo"] == codigo and x["cut"] == cut), None)
        if not caso:
            raise ValueError("no hay un caso con ese código en esta comuna")
        notas = caso.setdefault("notas", [])
        if estado and estado != caso.get("estado"):
            caso["estado"] = estado
            notas.append({"fecha": ahora(), "estado": estado, "texto": nota, "responsable": responsable})
        elif nota:
            notas.append({"fecha": ahora(), "texto": nota, "responsable": responsable})
        caso["actualizado"] = ahora()
        guardar_casos(casos)
    return caso


@api.post("/casos/{codigo}/gestion")
async def api_caso_gestion(codigo: str, request: Request):
    """La oficina registra qué antecedentes revisó de una alternativa y el siguiente paso (motor/gestion.py).
    Modifica el expediente: exige la sesión del funcionario de esa comuna, igual que el resto de la bandeja."""
    datos = await cuerpo_json(request)
    cut = solo_digitos(str(datos.get("cut", "")))
    sesion = sesion_oficina(request, cut)
    if sesion:   # quién registra lo dice la sesión, no el formulario
        datos["responsable"] = sesion["nombre"]
    for campo, limite in (("responsable",60), ("asignado_a",100), ("siguiente_paso",300), ("motivo",600)):
        datos[campo] = texto_limpio(datos.get(campo), limite)
    if isinstance(datos.get("verificaciones"), list):
        for v in datos["verificaciones"]:
            if isinstance(v, dict):
                v["evidencia"] = texto_limpio(v.get("evidencia"), 400)
    with CANDADO_CASOS:
        casos = leer_casos()
        caso = next((x for x in casos if caso_legible(x) and x["codigo"] == codigo and x["cut"] == cut), None)
        if not caso:
            raise ValueError("no hay un caso con ese código en esta comuna")
        evaluacion = con_evaluacion(caso)["evaluacion"]
        if (datos.get("evaluacion_id") != evaluacion["id"] or type(datos.get("revision")) is not int
                or datos["revision"] != caso.get("revision",0)):
            return Json({"error": "El caso cambió. Actualiza la bandeja antes de guardar."}, status_code=409)
        nueva, ruta = gestion.preparar(caso, evaluacion, datos, ahora())
        gestion.registrar(caso, evaluacion, nueva, ruta)
        guardar_casos(casos)
    if nueva["accion"] in ("orientar", "derivar"):   # la gestión dejó una orientación: cuenta igual que /orientacion
        metricas.caso_orientado(caso["orientacion"]["decision"], ruta["id"], len(caso.get("revisiones") or []))
    return con_llamados(con_evaluacion(caso))


@api.post("/casos/{codigo}/evaluacion")
async def api_caso_evaluacion(codigo: str, request: Request):
    """Actualizar explícitamente el catálogo conservando evidencia y decisiones previas."""
    datos = await cuerpo_json(request)
    cut = solo_digitos(str(datos.get("cut", "")))
    sesion = sesion_oficina(request, cut)
    responsable = sesion["nombre"] if sesion else texto_limpio(datos.get("responsable"), 60)
    if not responsable:
        raise ValueError("falta quién actualiza el caso")
    with CANDADO_CASOS:
        casos = leer_casos()
        caso = next((x for x in casos if caso_legible(x) and x["codigo"] == codigo and x["cut"] == cut), None)
        if not caso:
            raise ValueError("no hay un caso con ese código en esta comuna")
        anterior = con_evaluacion(caso)["evaluacion"]
        revision = caso.get("revision", 0)
        if (datos.get("evaluacion_id") != anterior["id"] or type(datos.get("revision")) is not int
                or datos["revision"] != revision):
            return Json({"error": "El caso cambió. Actualiza la bandeja."}, status_code=409)
        resultado = chequear({**caso["hogar"], "cut": cut,
                              "situacion": caso.get("situacion") or anterior.get("situacion")})
        caso.setdefault("evaluaciones_anteriores", []).append({"evaluacion": anterior,
                            "fecha": ahora(), "responsable": responsable})
        if caso.get("gestion"):
            caso["gestion"]["desactualizada"] = True
        caso["evaluacion"] = resultado["evaluacion"]
        caso["situacion"] = resultado["evaluacion"]["situacion"]
        caso["programas"] = resultado["programas"]
        lista, detalle = clasificar_caso(caso["programas"], caso["situacion"])
        caso.update(lista=lista, detalle=detalle, titulo=LISTAS_CASO[lista][0],
                    accion=LISTAS_CASO[lista][1], version_reglas=VERSION_REGLAS)
        caso["revision"] = revision + 1
        caso["orientacion_desactualizada"] = bool(caso.get("orientacion"))
        caso["actualizado"] = ahora()
        caso.setdefault("notas", []).append({"fecha": ahora(), "responsable": responsable,
            "texto": "Alternativas actualizadas. Se conserva la evidencia anterior; cualquier orientación previa requiere nueva revisión."})
        guardar_casos(casos)
    return con_llamados(con_evaluacion(caso))


@api.post("/casos/{codigo}/orientacion")
async def api_caso_orientacion(codigo: str, request: Request):
    """La oficina revisa el diagnóstico preliminar y deja la orientación que verá la familia:
    la aprueba tal cual o la modifica (otra ruta o un siguiente paso distinto). El motivo es obligatorio.
    El resultado preliminar del motor no se borra; cada revisión queda en el historial con responsable,
    fecha y versión de las reglas. Es una orientación municipal, no la adjudicación de un subsidio."""
    datos = await cuerpo_json(request)
    cut = solo_digitos(str(datos.get("cut", "")))
    sesion = sesion_oficina(request, cut)
    decision = str(datos.get("decision") or "").strip()
    ruta_id = datos.get("ruta_id")
    motivo = texto_limpio(datos.get("motivo"), 600)
    paso = texto_limpio(datos.get("siguiente_paso"), 300)
    responsable = sesion["nombre"] if sesion else texto_limpio(datos.get("responsable"), 60)
    if decision not in ("aprobada", "modificada"):
        raise ValueError("la decisión debe ser «aprobada» o «modificada»")
    if not motivo:
        raise ValueError("falta el motivo de la orientación")
    if not paso:
        raise ValueError("falta el siguiente paso para la familia")
    if not responsable:
        raise ValueError("falta quién revisa el caso")
    with CANDADO_CASOS:
        casos = leer_casos()
        caso = next((x for x in casos if caso_legible(x) and x["codigo"] == codigo and x["cut"] == cut), None)
        if not caso:
            raise ValueError("no hay un caso con ese código en esta comuna")
        evaluacion = con_evaluacion(caso)["evaluacion"]
        if datos.get("evaluacion_id") != evaluacion["id"]:
            return Json({"error": "La evaluación cambió. Actualiza la bandeja antes de revisar."}, status_code=409)
        revision = caso.get("revision", 0)
        if type(datos.get("revision")) is not int or datos["revision"] != revision:
            return Json({"error": "Otra revisión ya fue guardada. Actualiza la bandeja."}, status_code=409)
        ruta = next((r for r in evaluacion["rutas"] if r["id"] == ruta_id), None)
        if not ruta or ruta["estado"] == "no_aplica":
            raise ValueError("elige una ruta evaluada que corresponda al caso")
        if decision == "aprobada" and ruta_id != evaluacion["sugerida"]:
            raise ValueError("para elegir otra ruta debes modificar la orientación y explicar el motivo")
        checks = gestion.vista(caso, evaluacion)["opciones"].get(ruta_id, [])
        if any(v["estado"] == "no_confirmado" for v in checks):
            raise ValueError("hay un antecedente desfavorable: revisa la alternativa antes de orientar")
        if caso.get("gestion"):
            caso["gestion"]["desactualizada"] = True
        anterior = caso.get("orientacion")
        caso["evaluacion"] = evaluacion
        caso["revision"] = revision + 1
        caso["orientacion_desactualizada"] = False
        caso["orientacion"] = {"decision": decision, "ruta": ruta["nombre"], "ruta_id": ruta_id,
                               "motivo": motivo, "siguiente_paso": paso,
                               "pendientes": ruta["pendientes"], "fuentes": ruta["fuentes"],
                               "evaluacion": evaluacion, "evaluacion_id": evaluacion["id"],
                               "version_rutas": evaluacion["version"],
                               "revision": caso["revision"],
                               "responsable": responsable, "fecha": ahora(),
                               "version_reglas": caso.get("version_reglas", VERSION_REGLAS)}
        historial = caso.setdefault("revisiones", [])
        if anterior and not historial:
            historial.append(anterior)
        historial.append(caso["orientacion"])
        texto = f"Orientación {decision} ({ruta['nombre']}): {motivo}"
        if anterior:
            texto += f" Reemplaza la orientación del {anterior['fecha'][:10]}."
        caso.setdefault("notas", []).append({"fecha": ahora(), "tipo": "orientacion", "texto": texto,
                                              "responsable": responsable})
        caso["actualizado"] = ahora()
        guardar_casos(casos)
    metricas.caso_orientado(decision, ruta_id, caso["revision"])
    return caso


@api.post("/casos/{codigo}/consulta")
async def api_caso_consulta(codigo: str, request: Request):
    """Vista de la familia. Pide el código y los 4 últimos dígitos del teléfono que dejó, y devuelve
    solo lo que le corresponde ver: su diagnóstico preliminar, la orientación de la oficina y el siguiente
    paso. No devuelve el contacto ni las notas internas. Va por POST para no dejar el teléfono en la URL."""
    quien = conexion(request)
    exigir("consulta", quien)
    datos = await cuerpo_json(request)
    digitos = solo_digitos(str(datos.get("telefono4", "")))
    codigo = codigo.strip().upper()[:20]
    if len(digitos) != 4:
        raise ValueError("escribe los 4 últimos dígitos del teléfono que dejaste")
    # Cuatro dígitos se adivinan en diez mil intentos: los fallos se cuentan por conexión y por código, y
    # pasado el tope se deja de responder un rato, acierte o no.
    exigir("consulta_fallos", quien, gastar=False)
    exigir("consulta_codigo", codigo, gastar=False)
    caso = next((x for x in leer_casos() if caso_legible(x) and x["codigo"] == codigo), None)
    telefono = str(((caso or {}).get("contacto") or {}).get("telefono") or "")
    if not iguales(telefono[-4:] if len(telefono) >= 4 else "", digitos):
        cupo("consulta_fallos", quien)
        cupo("consulta_codigo", codigo)
        raise ValueError("no encontramos un caso con ese código y ese teléfono")
    caso = vista_de_bandeja(caso)
    if caso is None:
        raise ValueError("no pudimos abrir tu caso; pide en la Oficina de Vivienda que lo revisen contigo")
    o = caso.get("orientacion")
    return {"codigo": caso["codigo"], "recibido": caso["recibido"], "comuna": caso["comuna"],
            "orientacion_desactualizada": caso.get("orientacion_desactualizada", False),
            "gestion": {**{k: caso["trabajo"].get(k) for k in ("estado", "etiqueta", "siguiente_paso", "asignado_a")},
                        "motivo": caso.get("gestion", {}).get("motivo", "")}
            if caso.get("gestion") and not caso["gestion"].get("desactualizada") else None,
            # Si la oficina ya dejó su orientación, «aún no te contacta» confundiría a la familia.
            "estado": (caso["trabajo"]["etiqueta"] if caso.get("gestion") and not caso["gestion"].get("desactualizada") else "Tu caso ya fue revisado" if caso.get("orientacion") and caso.get("estado", "recibido") == "recibido"
                       else ESTADO_FAMILIA.get(caso.get("estado", "recibido"))),
            "preliminar": {"titulo": TITULO_FAMILIA.get(caso.get("lista"), caso["titulo"]),
                           "detalle": detalle_familia(caso["detalle"]), "programas": caso["programas"],
                           "version_reglas": caso.get("version_reglas"), "evaluacion": caso["evaluacion"]},
            "orientacion": orientacion_familia(o) if o else None,
            # Llamados abiertos hoy, calculados al leer (no se guardan en el expediente): los mismos del diagnóstico.
            "llamados": con_llamados(caso)["llamados"],
            "aviso": "Esta es una orientación de la Oficina de Vivienda, no la adjudicación de un subsidio. "
                     "La postulación y la selección las hace el SERVIU en cada llamado."}


# ---------- lectura de documentos (Mistral Document AI) ----------
@api.post("/documento")
async def api_documento(request: Request):
    """El vecino sube su cartola (Registro Social de Hogares o cuenta de ahorro) y el sistema le propone
    el tramo, el ahorro y la antigüedad de la cuenta, cada uno con la frase del documento donde lo leyó.
    El vecino confirma antes de usarlos. Exige autorización explícita porque el archivo se envía a Mistral
    para transcribirlo; aquí no se guarda ni el archivo ni la transcripción."""
    exigir("documento", conexion(request))
    datos = await cuerpo_json(request, MAX_CUERPO_DOCUMENTO)
    if datos.get("autoriza") is not True:
        raise ValueError("falta tu autorización para leer el documento")
    if not M.DOCUMENTOS:
        return Json({"error": "la lectura de documentos no está activa en este servidor"}, status_code=503)
    exigir("documento_dia", "todos")
    try:
        return await run_in_threadpool(M.leer_documento, str(datos.get("archivo") or ""), datos.get("hoy") or None)
    except M.ModeloNoDisponible as exc:
        return Json({"error": f"no pudimos leer el documento: {exc}"}, status_code=502)


# ---------- dictado por voz (Mistral Voxtral) ----------
@api.post("/voz")
async def api_voz(request: Request):
    """Recibe una grabación corta del micrófono y devuelve su texto. No responde la pregunta: el portal
    pone el texto en el cuadro del chat para que la persona lo revise y lo envíe ella misma. Exige
    autorización explícita porque el audio se envía a Mistral para transcribirlo; aquí no se guarda."""
    exigir("voz", conexion(request))
    datos = await cuerpo_json(request, MAX_CUERPO_VOZ)
    if datos.get("autoriza") is not True:
        raise ValueError("falta tu autorización para usar el micrófono")
    if not M.VOZ:
        return Json({"error": "el dictado por voz no está activo en este servidor"}, status_code=503)
    exigir("voz_dia", "todos")
    try:
        return {"texto": await run_in_threadpool(M.transcribir, str(datos.get("audio") or ""))}
    except M.ModeloNoDisponible as exc:
        return Json({"error": f"no pudimos transcribir el audio: {exc}"}, status_code=502)


# ---------- lectura en voz alta (ElevenLabs) ----------
@api.post("/habla")
async def api_habla(request: Request):
    """Lee en voz alta un texto que este servidor entregó firmado (`firma_habla` de /api/chat, `lectura` de
    /api/chequeo) y devuelve un MP3. Sin firma válida no se llama al proveedor: no es un sintetizador abierto
    ni se le puede hacer decir otra cosa. La coletilla legal no se lee: queda escrita en pantalla."""
    quien = conexion(request)
    exigir("habla", quien)
    datos = await cuerpo_json(request)
    if not M.HABLA:
        return Json({"error": "la lectura en voz alta no está activa en este servidor"}, status_code=503)
    texto = datos.get("texto")
    if not isinstance(texto, str) or not M.firma_habla_valida(texto, datos.get("firma")):
        return Json({"error": "solo se leen en voz alta las respuestas de este servidor; vuelve a preguntar"}, status_code=403)
    exigir("habla_letras", quien, costo=min(len(texto), M.MAX_HABLA))
    try:
        audio = await run_in_threadpool(M.hablar, texto, (A.DISCLAIMER,))
    except M.ModeloNoDisponible as exc:
        return Json({"error": f"no pudimos leer el mensaje: {exc}"}, status_code=502)
    return Response(content=audio, media_type="audio/mpeg", headers={"Cache-Control": "no-store"})


# ---------- medición de uso: solo contadores y categorías de una lista cerrada (motor/metricas.py) ----------
@api.post("/evento")
async def api_evento(request: Request):
    """Pasos del recorrido que solo ve el navegador (inicio, pregunta respondida, guía abierta…). No guarda
    textos ni identifica a nadie: lo que no calza exacto con la lista se rechaza sin guardarse."""
    aceptado, estado = metricas.REGISTRO.del_navegador(await request.body())
    return Json({"ok": aceptado}, status_code=estado)


@api.get("/metricas")
def api_metricas(request: Request):
    """Agregados para el panel «Uso en vivo» de la oficina: solo números, sin datos de personas.
    Como el resto de la bandeja, exige la sesión del funcionario."""
    sesion_oficina(request, None)
    return metricas.REGISTRO.resumen()


# ---------- salud: qué está activo, en una pantalla ----------
def _carpeta_escribible(carpeta):
    try:
        carpeta.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=carpeta, prefix=".prueba-"):
            return True
    except OSError:
        return False


def salud(uf=True):
    """Estado del servidor para quien opera la demo. Solo conteos y sí/no: ni llaves ni datos de familias.
    `listo` es True cuando funciona el flujo de demo (vecino → resultado → guía → envío → bandeja); lo demás
    (modelo, voz, UF) es opcional y su falta va en `avisos`."""
    hoy = llamados.fecha(HOY_FIJO) or date.today()
    avisos, fallas = [], []
    # llamados
    cargados = llamados.leer()
    todos = sum(len(v) for v in llamados.abiertos(hoy, rutas.RUTAS).values())
    # Los que ve un vecino en su resultado: postulación individual, según su zona (igual que /api/chequeo).
    vistos = {}
    for zona in ("urbana", "rural"):
        for r, lista in llamados.abiertos(hoy, rutas.RUTAS, zona=zona, grupos=False).items():
            for x in lista:
                vistos.setdefault((r, x["cierra"], x["nombre"]), {"ruta": r, "nombre": x["nombre"], "cierra": x["cierra"],
                                                                   "dias": x["dias"], "zonas": []})["zonas"].append(zona)
    abiertos = sorted(vistos.values(), key=lambda x: (rutas.RUTAS.index(x["ruta"]), x["cierra"], x["nombre"]))
    individuales = [x for x in cargados if not x.get("solo_grupos")]
    cambios = sorted({(x["abre"], "abre", x["nombre"]) for x in individuales if x.get("abre") and x["abre"] > hoy.isoformat()}
                     | {(x["cierra"], "cierra", x["nombre"]) for x in individuales
                        if x["cierra"] >= hoy.isoformat() and (not x.get("abre") or x["abre"] <= hoy.isoformat())})
    if not llamados.ARCHIVO.exists():
        avisos.append(f"Falta {llamados.ARCHIVO.name}: el resultado no mostrará llamados abiertos.")
    elif not cargados:
        avisos.append(f"{llamados.ARCHIVO.name} está dañado o vacío: el resultado no mostrará llamados abiertos.")
    elif not abiertos:
        avisos.append(f"Ningún llamado individual está abierto el {hoy.isoformat()}: el resultado dirá que hoy no hay llamado. "
                      "Para ensayar con la fecha de la demo: HABITA_HOY=2026-12-06.")
    if HOY_FIJO:
        avisos.append(f"Fecha fijada con HABITA_HOY={HOY_FIJO}: llamados, plazos y catastro NO usan la fecha real ({date.today().isoformat()}).")
    # casos
    escribible = _carpeta_escribible(CASOS.parent)
    try:
        crudos = leer_casos()
        legibles = sum(1 for x in crudos if caso_legible(x))
        casos = {"archivo": CASOS.name, "existe": CASOS.exists(), "guardados": legibles, "ilegibles": len(crudos) - legibles}
    except AlmacenNoDisponible:
        casos = {"archivo": CASOS.name, "existe": CASOS.exists(), "guardados": None, "ilegibles": None}
        fallas.append(f"No se puede leer el archivo de casos ({CASOS.name}).")
    casos["se_puede_guardar"] = escribible
    casos["apartados"] = len(list(CASOS.parent.glob(CASOS.name + ".ilegible-*"))) if CASOS.parent.is_dir() else 0
    if not escribible:
        fallas.append(f"No se puede escribir en {CASOS.parent}: los vecinos no podrán enviar su caso. "
                      "Da permiso de escritura a la carpeta o apunta HABITA_CASOS a otro archivo.")
    if casos["ilegibles"]:
        avisos.append(f"{casos['ilegibles']} expediente(s) incompleto(s) en {CASOS.name}: no se muestran en la bandeja, pero no se borran.")
    if casos["apartados"]:
        avisos.append(f"Hay {casos['apartados']} archivo(s) {CASOS.name}.ilegible-*: una bandeja dañada que se apartó. Revísalos o bórralos.")
    # frontend
    paginas = {ruta: (WEB / archivo).exists() for ruta, archivo in PAGINAS.items() if not ruta.endswith(".html")}
    if not all(paginas.values()):
        fallas.append("Falta compilar el frontend: cd web && npm install && npm run build")
    if not CHUNKS:
        fallas.append("El corpus está vacío (datos_demo/chunks.jsonl).")
    # servicios opcionales
    if not LLAVE:
        avisos.append("Sin llave de modelo: el asistente muestra los fragmentos oficiales en vez de redactar. "
                      "Reglas, rutas, llamados, guía, envío y bandeja no usan modelo.")
    dato_uf = valor_uf() if uf else None
    if uf and not dato_uf:
        avisos.append("Sin valor de la UF (no hay red hacia el proveedor ni un valor guardado): el portal oculta el conversor de pesos a UF.")
    elif uf and dato_uf.get("fecha") != date.today().isoformat():
        avisos.append(f"La UF es la guardada del {dato_uf.get('fecha')}: no hay red hacia el proveedor.")
    # ingreso de la oficina
    if OFICINA_SIN_SESION:
        avisos.append(AVISO_SIN_SESION)
    elif not oficina_con_clave():
        avisos.append(AVISO_SIN_CLAVE)
    return {
        "listo": not fallas, "fallas": fallas, "avisos": avisos,
        "oficina": {"exige_sesion": not OFICINA_SIN_SESION, "con_clave": oficina_con_clave(),
                    "modo": "abierta" if OFICINA_SIN_SESION else "con clave" if oficina_con_clave() else "demostración, sin clave"},
        "hoy": hoy.isoformat(), "hoy_fijado": bool(HOY_FIJO),
        "modelo": {"activo": bool(LLAVE), "proveedor": M.PROVEEDOR or None, "nombre": LLM_MODEL if LLAVE else None},
        "voz": bool(M.VOZ), "lectura_documentos": bool(M.DOCUMENTOS), "lectura_en_voz_alta": bool(M.HABLA),
        "uf": dato_uf,
        "llamados": {"archivo": llamados.ARCHIVO.name, "cargados": len(cargados), "abiertos_hoy": todos,
                     "abiertos_para_vecinos": len(abiertos), "abiertos": abiertos, "proximos_cambios": [{"fecha": f, "que": q, "nombre": n} for f, q, n in cambios[:4]]},
        "corpus": {"fragmentos": len(CHUNKS), "documentos": len({c["doc_title"] for c in CHUNKS}),
                   "comunas": len(TERRITORIO["comunas"])},
        "reglas": {"version": VERSION_REGLAS, "rutas": rutas.VERSION, "programas": len(rules.PROGRAMS)},
        "casos": casos, "frontend": paginas,
    }


def pantalla_salud(s, puerto=None):
    """El mismo estado, en texto para la terminal: cabe en una pantalla."""
    def si(valor, activo="activo", inactivo="no activo"):
        return activo if valor else inactivo
    m, ll, c = s["modelo"], s["llamados"], s["casos"]
    lineas = [
        "HABITA+ · estado del servidor" + (f" (puerto {puerto})" if puerto else ""),
        f"  Hoy            {s['hoy']}" + ("  ← FIJADO con HABITA_HOY, no es la fecha real" if s["hoy_fijado"] else ""),
        f"  Modelo         {si(m['activo'], str(m['proveedor']) + ' · ' + str(m['nombre']), 'sin llave: el asistente muestra fragmentos oficiales')}",
        f"  Dictado (voz)  {si(s['voz'])}    Lectura de documentos  {si(s['lectura_documentos'], 'activa', 'no activa')}"
        f"    Lectura en voz alta  {si(s['lectura_en_voz_alta'], 'activa', 'no activa')}",
        "  UF             " + (f"$ {s['uf']['valor']:,.2f}".replace(",", " ").replace(".", ",") + f" · valor del {s['uf'].get('fecha')} · {s['uf'].get('fuente', '')}"
                               if s["uf"] else "sin valor: el conversor no se muestra"),
        f"  Llamados       {ll['cargados']} cargados, {ll['abiertos_hoy']} abiertos hoy; un vecino que postula solo ve {ll['abiertos_para_vecinos']}:"]
    lineas += [f"                   · {x['ruta']:14s} cierra {x['cierra']} (faltan {x['dias']:>2} días) "
               f"{'' if len(x['zonas']) == 2 else '[solo ' + x['zonas'][0] + '] '}{x['nombre'][:60]}" for x in ll["abiertos"]]
    lineas += [f"                   → el {x['fecha']} {x['que']}: {x['nombre'][:60]}" for x in ll["proximos_cambios"]]
    lineas += [
        f"  Corpus         {s['corpus']['fragmentos']} fragmentos de {s['corpus']['documentos']} documentos · {s['corpus']['comunas']} comunas"
        f" · {s['reglas']['programas']} programas · {s['reglas']['rutas']} · reglas {s['reglas']['version']}",
        f"  Casos          {si(c['guardados'] is not None, str(c['guardados']) + ' guardados', 'no se pueden leer')} en {c['archivo']}"
        f" · {si(c['se_puede_guardar'], 'se puede guardar', 'NO SE PUEDE GUARDAR')}",
        "  Oficina        " + {"abierta": "BANDEJA ABIERTA, sin iniciar sesión", "con clave": "ingreso con clave (OFICINA_CLAVE definida)",
                               "demostración, sin clave": "modo demostración, SIN CLAVE: una cuenta por comuna (funcionario.<comuna>)"}[s["oficina"]["modo"]],
        "  Páginas        " + "  ".join(f"{ruta} {si(ok, 'ok', 'FALTA')}" for ruta, ok in s["frontend"].items())]
    lineas += [f"  FALLA  {x}" for x in s["fallas"]] + [f"  aviso  {x}" for x in s["avisos"]]
    lineas.append("  LISTO: el flujo vecino → resultado → guía → envío → bandeja funciona." if s["listo"]
                  else "  NO ESTÁ LISTO para la demo: corrige las líneas FALLA.")
    return "\n".join(lineas)


@api.get("/salud")
async def api_salud():
    return await run_in_threadpool(salud)


@api.api_route("/{resto:path}", methods=["GET", "POST"], include_in_schema=False)
def api_no_existe(resto: str):
    return Json({"error": "no existe"}, status_code=404)


app.include_router(api)

# Frontend React ya compilado (web/dist). En desarrollo lo sirve Vite en :5173 y reenvía /api a este servidor.
WEB = AQUI / "web" / "dist"
# El portal (vecino y oficina) es la única página y vive en la raíz. Las direcciones antiguas llevan a ella.
PAGINAS = {"/": "habita.html"}
ANTIGUAS = ("/habita", "/habita.html", "/index.html", "/municipio", "/municipio.html")


def pagina(archivo):
    def servir():
        if not (WEB / archivo).exists():
            return Json({"error": "falta compilar el frontend: cd web && npm install && npm run build"}, status_code=503)
        return FileResponse(WEB / archivo, media_type="text/html; charset=utf-8")
    return servir


for _ruta, _archivo in PAGINAS.items():
    app.add_api_route(_ruta, pagina(_archivo), methods=["GET"], include_in_schema=False)
for _ruta in ANTIGUAS:
    app.add_api_route(_ruta, lambda: Response(status_code=308, headers={"Location": "/"}), methods=["GET"],
                      include_in_schema=False)
if (WEB / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=WEB / "assets"), name="assets")


import grafo  # noqa: E402

GRAFO = grafo.construir(sys.modules[__name__])
if HOY_FIJO:  # la fecha fijada vale también para lo que el asistente dice de llamados y plazos
    grafo.HOY = HOY_FIJO


def puerto_libre(puerto):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            s.bind(("127.0.0.1", puerto))
            return True
        except OSError:
            return False


if __name__ == "__main__":
    import uvicorn

    ap = argparse.ArgumentParser(description="Servidor de HABITA+ (API y páginas compiladas).")
    ap.add_argument("--puerto", type=int, default=int(os.environ.get("PUERTO") or 8000))
    ap.add_argument("--revisar", action="store_true",
                    help="imprime qué está activo (modelo, UF, llamados, casos…) y termina; código 0 si la demo puede correr")
    args = ap.parse_args()
    puerto, libre = args.puerto, puerto_libre(args.puerto)
    estado = salud()
    print(pantalla_salud(estado, puerto), flush=True)
    if args.revisar:
        print(f"  Puerto {puerto}     {'libre' if libre else 'OCUPADO: ya hay un programa escuchando ahí (¿otro servidor de la demo?)'}")
        sys.exit(0 if estado["listo"] else 1)
    if not libre:
        sys.exit(f"\nNo se puede arrancar: el puerto {puerto} ya está en uso. Quizás el servidor ya está corriendo "
                 f"(abre http://localhost:{puerto}/).\nPara ver quién lo usa: lsof -nP -iTCP:{puerto} -sTCP:LISTEN"
                 f"\nPara usar otro: python server.py --puerto {puerto + 1}")
    if OFICINA_SIN_SESION:
        print("AVISO: " + AVISO_SIN_SESION, file=sys.stderr)
    elif not oficina_con_clave():
        print("AVISO: " + AVISO_SIN_CLAVE, file=sys.stderr)
    print(f"\nAbre http://localhost:{puerto}/   (vecino y oficina en la misma página · API: /docs · estado: /api/salud)   Ctrl+C para detener",
          flush=True)
    uvicorn.run(app, host="127.0.0.1", port=puerto, log_level="warning")
