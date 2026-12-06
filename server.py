"""Demo: orientador de subsidios de vivienda. Servidor local sin framework.

Tres piezas, separadas a propósito:
  /api/chequeo   reglas en código (motor/rules.py): qué requisitos cumple el hogar y qué le falta.
  /api/pregunta  búsqueda en decretos y fichas oficiales; si hay modelo, redacta y un verificador
                 comprueba que cada cita exista literal en la fuente. Sin modelo, muestra los fragmentos.
  /api/comuna    cifras y proyectos de la comuna desde tablas (datos_demo/territorio.json).
  /api/catastro  catastro SINTÉTICO de hogares de una comuna, clasificado con las mismas reglas y plazos
                 (motor/catastro.py): listas de trabajo para la oficina de vivienda.
  /api/plazo     subsidio ya ganado: vencimiento, días restantes y qué se puede pedir, con reglas
                 guardadas como datos (motor/plazos.json) y la cita literal de cada plazo.

Uso: python server.py [--puerto 8000]
Modelo (opcional): INKLING_API_KEY en el entorno o en un .env junto a server.py. Nunca se imprime.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request
from dataclasses import fields
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / "motor"))
import answer as A  # noqa: E402
import catastro  # noqa: E402
import plazos  # noqa: E402
import retrieval as R  # noqa: E402
import rules  # noqa: E402

DATOS = AQUI / "datos_demo"
CHUNKS = R.load_chunks(str(DATOS / "chunks.jsonl"))
BY_ID = {c["id"]: c for c in CHUNKS}
BM25 = R.Bm25(CHUNKS)
TERRITORIO = json.load(open(DATOS / "territorio.json", encoding="utf-8"))
LLM_URL = os.environ.get("LLM_BASE_URL", "https://inkling.velum.sh/v1")
LLM_MODEL = os.environ.get("LLM_MODEL", "inkling-2-mini")
RUT_RE = re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}\s*-\s*[\dkK]\b")


def leer_llave():
    for nombre in ("LLM_API_KEY", "INKLING_API_KEY", "VELUM_API_KEY"):
        if os.environ.get(nombre):
            return os.environ[nombre].strip()
    env = AQUI / ".env"
    if env.exists() and not os.environ.get("DEMO_NO_ENV"):
        for linea in env.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*(?:export\s+)?(?:INKLING_API_KEY|VELUM_API_KEY)\s*=\s*(.*)", linea)
            if m and m.group(1).strip():
                return m.group(1).split(" #")[0].strip().strip("'\"")
    return ""


LLAVE = leer_llave()
GRAFO = None  # se construye al final, cuando ya existen las funciones que usa


def recuperar(pregunta, k=6):
    consulta = R.expand(pregunta)
    puntajes = BM25.scores(consulta)
    mascara = R.program_mask(CHUNKS, pregunta)
    orden = R.rank(puntajes, mascara)[:k]
    if mascara is not None:  # red de seguridad si el filtro por programa enrutó mal
        orden += [i for i in R.rank(puntajes)[:2] if i not in orden]
    return [CHUNKS[i] for i in orden]


def mejor_pasaje(texto, pregunta, largo=320):
    """Frases del fragmento que más comparten palabras con la pregunta (ya ampliada con el glosario)."""
    claves = set(R.tokenize(R.expand(pregunta)))
    frases = [f.strip() for f in re.split(r"(?<=[.;:])\s+|\n+", texto) if len(f.strip()) > 25]
    if not frases:
        return texto[:largo]
    mejor = max(range(len(frases)), key=lambda i: len(claves & set(R.tokenize(frases[i]))))
    pasaje = frases[mejor]
    if len(pasaje) < 140 and mejor + 1 < len(frases):
        pasaje += " " + frases[mejor + 1]
    return pasaje[:largo] + ("…" if len(pasaje) > largo else "")


def fuente(c, cita):
    return {"doc": c["doc_title"], "article": c["article"], "url": c["url"], "version": c["version_date"],
            "quote": cita}


def llamar_modelo(contexto, pregunta):
    cuerpo = json.dumps({
        "model": LLM_MODEL, "temperature": 0, "max_tokens": 900,
        "messages": [{"role": "system", "content": A.SYSTEM + "\n\nFRAGMENTOS:\n" + contexto},
                     {"role": "user", "content": pregunta}],
    }).encode()
    req = urllib.request.Request(LLM_URL + "/chat/completions", data=cuerpo, headers={
        "Authorization": "Bearer " + LLAVE, "Content-Type": "application/json", "User-Agent": "demo-vivienda/0.1"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        crudo = json.load(resp)["choices"][0]["message"]["content"]
    return json.loads(crudo[crudo.find("{"): crudo.rfind("}") + 1])


def preguntar(pregunta):
    t0 = time.time()
    pregunta = RUT_RE.sub("[RUT omitido]", pregunta.strip())[:500]  # el RUT no sale de este computador
    if not pregunta:
        return {"modo": "vacio", "texto": "Escribe una pregunta.", "fuentes": []}
    seleccion = recuperar(pregunta.replace("[RUT omitido]", ""))
    fragmentos = [fuente(c, mejor_pasaje(c["text"], pregunta)) for c in seleccion[:3]]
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


CAMPOS = {f.name: f.type for f in fields(rules.Household)}


def chequear(datos):
    hogar = {}
    for nombre in CAMPOS:
        v = datos.get(nombre)
        if v in (None, ""):
            continue
        hogar[nombre] = bool(v) if isinstance(v, bool) else float(v) if "savings_uf" in nombre or "income" in nombre else int(v)
    h = rules.Household(**hogar)
    resultados = rules.check_all(h)
    cumple = [r for r in resultados if r["status"] == "cumple_requisitos_basicos"]
    return {"programas": resultados, "resumen": {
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


class Manejador(BaseHTTPRequestHandler):
    def _json(self, obj, estado=200):
        cuerpo = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(estado)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        ruta = self.path.split("?")[0]
        if ruta in ("/", "/index.html"):
            cuerpo = (AQUI / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)
        elif ruta in ("/habita", "/habita.html"):
            cuerpo = (AQUI / "habita.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)
        elif ruta in ("/municipio", "/municipio.html"):
            cuerpo = (AQUI / "municipio.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.end_headers()
            self.wfile.write(cuerpo)
        elif ruta == "/api/municipio":
            cut = re.sub(r"\D", "", self.path.split("cut=")[-1]) if "cut=" in self.path else "indice"
            archivo = DATOS / "municipio" / f"{cut}.json"
            if not archivo.exists():
                return self._json({"error": "comuna sin datos"}, 404)
            comuna_json = json.load(open(archivo, encoding="utf-8"))
            if cut != "indice":
                comuna_json["proyectos"] = [p for p in TERRITORIO["proyectos"] if p["cut"] == cut]
            self._json(comuna_json)
        elif ruta == "/api/catastro":
            cut = re.sub(r"\D", "", self.path.split("cut=")[-1]) if "cut=" in self.path else "indice"
            archivo = DATOS / "catastro" / f"{cut}.json"
            if not archivo.exists():
                return self._json({"error": "comuna sin catastro"}, 404)
            crudo = json.load(open(archivo, encoding="utf-8"))
            self._json(crudo if cut == "indice" else catastro.procesar(crudo))
        elif ruta == "/api/comunas":
            lista = sorted(({"cut": c["cut"], "comuna": c["comuna"]} for c in TERRITORIO["comunas"].values()),
                           key=lambda c: c["comuna"])
            self._json({"comunas": lista, "modelo": bool(LLAVE), "fragmentos": len(CHUNKS)})
        elif ruta == "/api/plazos":
            self._json(plazos.catalogo())
        elif ruta == "/api/comuna":
            self._json(comuna(self.path.split("cut=")[-1]) or {})
        else:
            self._json({"error": "no existe"}, 404)

    def do_POST(self):
        try:
            datos = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            if self.path == "/api/chequeo":
                self._json(chequear(datos))
            elif self.path == "/api/plazo":
                # `hoy` solo existe para que las pruebas sean reproducibles; la página no lo envía
                self._json(plazos.calcular(str(datos.get("programa", "")), str(datos.get("fecha", "")), datos.get("hoy") or None))
            elif self.path == "/api/chat":
                t0 = time.time()
                r = grafo.conversar(GRAFO, str(datos.get("q", "")), str(datos.get("hilo", "demo")), datos.get("cut"))
                self._json({**r, "ms": round((time.time() - t0) * 1000)})
            elif self.path == "/api/pregunta":
                self._json(preguntar(str(datos.get("q", ""))))
            else:
                self._json({"error": "no existe"}, 404)
        except (ValueError, TypeError) as exc:
            self._json({"error": f"datos no válidos: {exc}"}, 400)

    def log_message(self, formato, *args):
        sys.stderr.write("  " + formato % args + "\n")


import grafo  # noqa: E402

GRAFO = grafo.construir(sys.modules[__name__])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--puerto", type=int, default=8000)
    puerto = ap.parse_args().puerto
    print(f"Orientador de subsidios en http://localhost:{puerto}  ·  {len(CHUNKS)} fragmentos oficiales  ·  "
          f"modelo: {'activo (' + LLM_MODEL + ')' if LLAVE else 'sin llave, se muestran fragmentos'}")
    ThreadingHTTPServer(("127.0.0.1", puerto), Manejador).serve_forever()
