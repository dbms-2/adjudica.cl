#!/usr/bin/env python3
"""Tráfico sintético para que el panel «Uso en vivo» se mueva durante la demo, y prueba de carga ligera.

Simula visitas de vecinos contra un servidor LOCAL: cada visita recorre las preguntas (algunas abandonan,
algunas responden «No lo sé»), pide su orientación a /api/chequeo y, a veces, abre la guía o el formulario
de envío. Los hogares son inventados y no llevan nombre, RUT ni teléfono. Solo usa la biblioteca estándar.

  python demo/trafico.py                          40 visitas contra http://127.0.0.1:8000
  python demo/trafico.py --visitas 0              visitas sin parar, hasta Ctrl+C (para dejarlo durante la demo)
  python demo/trafico.py --url http://127.0.0.1:8985 --visitas 200 --hilos 8 --pausa 0
  python demo/trafico.py --carga 200              prueba de carga: 200 chequeos seguidos, informa p50 y p95
  python demo/trafico.py --enviar-casos           ADEMÁS envía casos de prueba a la bandeja (ver abajo)

Por defecto NO envía casos: la bandeja de la oficina no se ensucia. Con --enviar-casos los casos llegan a la
bandeja del servidor con el nombre «Prueba sintética» y el teléfono 900000000; úsalo solo con un servidor
levantado con HABITA_CASOS apuntando a un archivo de prueba. Con --chat hace además preguntas fijas al
asistente (si el servidor tiene una llave de modelo, esas preguntas salen al proveedor).
"""
import argparse
import http.client
import json
import random
import sys
import threading
import time
from urllib.parse import urlsplit

# Mismo orden que PREGUNTAS en web/src/habita/datos.js. (clave, opciones, ¿admite «No lo sé»?, término del glosario)
PREGUNTAS = [
    ("cut", None, False, None),
    ("necesidad", ["independencia"] * 5 + ["mejorar"] * 3 + ["arriendo"] * 2, True, None),
    ("sitio_familiar", ["propio", "si", "no", "no", "no"], True, "sitio"),
    ("zona", ["urbana"] * 4 + ["rural"], True, "rural"),
    ("prioridad", ["cuidados", "colegio", "trabajo", "flexible"], True, None),
    ("age", None, False, None),
    ("family_size", [1, 2, 3, 3, 4, 5], False, None),
    ("rsh_percent", [40, 40, 40, 50, 60, 70, 80, 90, 100], True, "rsh"),
    ("savings_uf", None, False, "uf"),
    ("savings_account_months", None, False, "cuenta"),
    ("monthly_income_uf", None, False, "uf"),
    ("owns_home", None, False, None),
]
# Probabilidad de «No lo sé» y de abandonar justo antes de responder: el tramo y el ahorro son donde más cuesta.
NO_SE = {"necesidad": 0.03, "sitio_familiar": 0.08, "zona": 0.10, "prioridad": 0.06, "rsh_percent": 0.32}
ABANDONO = {"rsh_percent": 0.09, "savings_uf": 0.08, "monthly_income_uf": 0.07}
ABANDONO_BASE = 0.025
SITUACION = ("necesidad", "sitio_familiar", "zona", "prioridad")
DUDAS = ["¿Qué es el DS 49?", "¿Cuánto ahorro pide el subsidio de arriendo?", "¿Qué es una entidad patrocinante?",
         "¿Un subsidio ganado se vence?", "¿Quién puede postular al DS 1?"]


class Cliente:
    """Una conexión que se reutiliza por hilo; guarda el tiempo de cada petición por ruta."""

    def __init__(self, url, tiempos, candado):
        u = urlsplit(url)
        self.host, self.puerto = u.hostname, u.port or 80
        self.tiempos, self.candado, self.con = tiempos, candado, None

    def pedir(self, metodo, ruta, datos=None, etiqueta=None):
        cuerpo = None if datos is None else json.dumps(datos).encode()
        t0 = time.perf_counter()
        for intento in (0, 1):  # una conexión que el servidor cerró se abre de nuevo
            try:
                if self.con is None:
                    self.con = http.client.HTTPConnection(self.host, self.puerto, timeout=30)
                self.con.request(metodo, ruta, body=cuerpo, headers={"Content-Type": "application/json"} if cuerpo else {})
                r = self.con.getresponse()
                texto, estado = r.read(), r.status
                break
            except (OSError, http.client.HTTPException):
                self.con = None
                if intento:
                    texto, estado = b"", 0
        ms = (time.perf_counter() - t0) * 1000
        with self.candado:
            self.tiempos.setdefault(etiqueta or f"{metodo} {ruta}", []).append((ms, estado))
        try:
            return estado, json.loads(texto or b"{}")
        except ValueError:
            return estado, {}


def hogar_inventado(azar, comunas):
    edad = azar.choice([19, 24, 28, 31, 34, 38, 42, 47, 53, 58, 63, 68, 72, 79])
    return {"cut": azar.choice(comunas), "age": edad, "savings_uf": azar.choice([0, 0, 2, 4, 6, 10, 12, 18, 30, 45, 80]),
            "savings_account_months": azar.choice([0, 3, 8, 12, 14, 24, 40]),
            "monthly_income_uf": azar.choice([6, 8, 11, 14, 18, 22, 30]), "owns_home": azar.random() < 0.18}


def visita(c, azar, comunas, args, cuenta):
    evento = lambda nombre, **etiquetas: c.pedir("POST", "/api/evento", {"e": nombre, **etiquetas}, "POST /api/evento")  # noqa: E731
    pausa = lambda: time.sleep(azar.uniform(0, 2 * args.pausa)) if args.pausa else None  # noqa: E731
    base, hogar = hogar_inventado(azar, comunas), {}
    evento("inicio")
    for clave, opciones, admite_ns, termino in PREGUNTAS:
        if clave == "sitio_familiar" and hogar.get("necesidad") != "independencia":
            continue
        pausa()
        if azar.random() < ABANDONO.get(clave, ABANDONO_BASE):
            cuenta["abandonos"] += 1
            return
        if termino and azar.random() < 0.12:
            evento("glosario_abierto", termino=termino)
        if clave in ("savings_uf", "monthly_income_uf") and azar.random() < 0.3:
            c.pedir("GET", "/api/uf")
            evento("uf_conversor_usado", campo=clave)
        no_se = admite_ns and azar.random() < NO_SE.get(clave, 0)
        hogar[clave] = None if no_se else azar.choice(opciones) if opciones else base[clave]
        if clave == "necesidad" and hogar[clave] == "mejorar":
            base["owns_home"] = azar.random() < 0.8
        evento("pregunta_respondida", pregunta=clave, ns="si" if no_se else "no")
    cuerpo = {k: v for k, v in hogar.items() if k not in SITUACION and v is not None}
    cuerpo["situacion"] = {k: hogar.get(k) for k in SITUACION}
    if azar.random() < 0.04:  # un dato imposible, para que el panel muestre errores de validación por campo
        c.pedir("POST", "/api/chequeo", {**cuerpo, azar.choice(["age", "savings_uf"]): 99999}, "POST /api/chequeo")
    pausa()
    estado, _ = c.pedir("POST", "/api/chequeo", cuerpo)
    if estado != 200:
        return
    cuenta["resultados"] += 1
    evento("resultado_visto")
    pausa()
    if azar.random() < 0.45:
        evento("guia_abierta")
        if azar.random() < 0.35:
            evento("guia_impresa")
    if args.chat and azar.random() < 0.15:
        c.pedir("POST", "/api/chat", {"q": azar.choice(DUDAS), "hilo": f"trafico-{azar.randrange(10 ** 6)}"})
    if azar.random() < 0.32:
        pausa()
        evento("envio_abierto")
        if args.enviar_casos and azar.random() < 0.8:
            estado, _ = c.pedir("POST", "/api/casos", {
                "cut": hogar["cut"], "hogar": {k: v for k, v in cuerpo.items() if k not in ("cut", "situacion")},
                "situacion": cuerpo["situacion"], "contacto": {"nombre": "Prueba sintética", "telefono": "900000000"},
                "autoriza": True})
            cuenta["casos"] += estado == 200


def percentil(valores, p):
    orden = sorted(valores)
    return orden[min(len(orden) - 1, max(0, -(-len(orden) * p // 100) - 1))]


def informe(tiempos, segundos):
    total = sum(len(v) for v in tiempos.values())
    print(f"\n{'ruta':<26}{'n':>7}{'errores':>9}{'p50 ms':>9}{'p95 ms':>9}{'máx ms':>9}")
    for ruta, muestras in sorted(tiempos.items(), key=lambda x: -len(x[1])):
        ms = [m for m, _ in muestras]
        # 0 = sin respuesta; 429 = evento descartado por el tope de ritmo (esperado bajo carga); 5xx = falla
        errores = sum(1 for _, e in muestras if e == 0 or e >= 500)
        print(f"{ruta:<26}{len(ms):>7}{errores:>9}{percentil(ms, 50):>9.2f}{percentil(ms, 95):>9.2f}{max(ms):>9.2f}")
    descartados = sum(1 for v in tiempos.values() for _, e in v if e == 429)
    print(f"\n{total} peticiones en {segundos:.1f} s ({total / segundos:.0f} por segundo)."
          + (f"\nOJO: el servidor descartó {descartados} eventos por su tope de ritmo (429): el embudo del panel queda "
             "incompleto. Para la demo baja --hilos o sube --pausa." if descartados else ""))


def carga(args, tiempos, candado):
    """N chequeos iguales, uno tras otro por hilo, después de 20 de calentamiento que no se cuentan."""
    perfil = {"age": 34, "family_size": 3, "rsh_percent": 40, "savings_uf": 12, "savings_account_months": 14,
              "monthly_income_uf": 14, "owns_home": False, "cut": "13119",
              "situacion": {"necesidad": "independencia", "sitio_familiar": "no", "zona": "urbana"}}
    calentar = Cliente(args.url, {}, candado)
    for _ in range(20):
        calentar.pedir("POST", "/api/chequeo", perfil)

    def tanda(n):
        c = Cliente(args.url, tiempos, candado)
        for _ in range(n):
            c.pedir("POST", "/api/chequeo", perfil)

    reparto = [args.carga // args.hilos + (i < args.carga % args.hilos) for i in range(args.hilos)]
    hilos = [threading.Thread(target=tanda, args=(n,)) for n in reparto if n]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()


def main():
    ap = argparse.ArgumentParser(description="Tráfico sintético para la demo y prueba de carga ligera.")
    ap.add_argument("--url", default="http://127.0.0.1:8000")
    ap.add_argument("--visitas", type=int, default=40, help="visitas a simular; 0 = sin parar hasta Ctrl+C")
    ap.add_argument("--hilos", type=int, default=4, help="visitas simultáneas")
    ap.add_argument("--pausa", type=float, default=0.3, help="segundos (promedio) entre un paso y el siguiente")
    ap.add_argument("--semilla", type=int, default=None, help="para repetir exactamente la misma corrida")
    ap.add_argument("--carga", type=int, default=0, help="prueba de carga: N peticiones a /api/chequeo, sin pausas")
    ap.add_argument("--enviar-casos", action="store_true", help="envía casos de prueba a la bandeja (por defecto no)")
    ap.add_argument("--chat", action="store_true", help="hace además preguntas fijas al asistente")
    ap.add_argument("--remoto", action="store_true", help="permite un servidor que no sea local")
    args = ap.parse_args()
    args.hilos = max(1, args.hilos)
    if urlsplit(args.url).hostname not in ("127.0.0.1", "localhost", "::1") and not args.remoto:
        sys.exit("Este tráfico es de mentira: solo se envía a un servidor local. Usa --remoto si de verdad lo necesitas.")

    tiempos, candado = {}, threading.Lock()
    estado, r = Cliente(args.url, {}, candado).pedir("GET", "/api/comunas")
    if estado != 200:
        sys.exit(f"No hay servidor en {args.url}. Levántalo con: python server.py --puerto <puerto>")
    comunas = [x["cut"] for x in r["comunas"]]
    t0 = time.perf_counter()
    if args.carga:
        carga(args, tiempos, candado)
        informe(tiempos, time.perf_counter() - t0)
        return
    if args.enviar_casos:
        print("AVISO: se envían casos de prueba («Prueba sintética») a la bandeja de este servidor.")
    cuenta = {"visitas": 0, "abandonos": 0, "resultados": 0, "casos": 0}
    semilla = args.semilla if args.semilla is not None else random.randrange(10 ** 9)

    def trabajar(numero):
        c, azar = Cliente(args.url, tiempos, candado), random.Random(semilla * 1000 + numero)
        while True:
            with candado:
                if args.visitas and cuenta["visitas"] >= args.visitas:
                    return
                cuenta["visitas"] += 1
            visita(c, azar, comunas, args, cuenta)

    hilos = [threading.Thread(target=trabajar, args=(i,), daemon=True) for i in range(args.hilos)]
    for h in hilos:
        h.start()
    try:
        while any(h.is_alive() for h in hilos):
            time.sleep(0.2)
    except KeyboardInterrupt:
        print("\nInterrumpido.")
    print(f"semilla {semilla} · {cuenta['visitas']} visitas · {cuenta['abandonos']} abandonaron antes del resultado · "
          f"{cuenta['resultados']} vieron su resultado · {cuenta['casos']} casos de prueba enviados")
    informe(tiempos, time.perf_counter() - t0)


if __name__ == "__main__":
    main()
