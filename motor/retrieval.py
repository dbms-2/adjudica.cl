"""Recuperación local sin llaves: BM25, embeddings multilingües (fastembed) y fusión RRF."""
import json
import re
import time
import unicodedata

import numpy as np
from rank_bm25 import BM25Okapi

STOP = set("""a al algo ante con como cual cuando de del desde donde el la las lo los en entre es esta este esto
ha hay le les me mi mis muy ni no nos o para pero por que se si sin su sus te tengo tiene tu tus un una uno unos unas
y ya yo e u puedo puede debo hasta sobre ser son fue mas""".split())

# Vocabulario de la familia -> vocabulario del decreto. Es la corrección más barata que existe.
GLOSSARY = {
    "plata": "ahorro monto unidades fomento uf", "ahorrada": "ahorro minimo", "ahorrado": "ahorro minimo",
    "casa": "vivienda", "depto": "vivienda departamento", "departamento": "vivienda",
    "rsh": "registro social hogares calificacion socioeconomica tramo vulnerable",
    "ficha": "registro social hogares", "porcentaje": "tramo vulnerable",
    "vender": "enajenar prohibicion gravar", "venderla": "enajenar prohibicion gravar",
    "arreglar": "mejoramiento reparacion", "techo": "techumbre envolvente", "llueve": "techumbre envolvente",
    "campo": "rural habitabilidad localidades", "terreno": "sitio residente propio",
    "sola": "unipersonal nucleo familiar personas solas", "solo": "unipersonal nucleo familiar personas solas",
    "marido": "conyuge conviviente", "esposo": "conyuge conviviente", "pareja": "conyuge conviviente",
    "extranjero": "extranjeros permanencia definitiva cedula", "extranjera": "extranjeros permanencia definitiva cedula",
    "venezolana": "extranjeros permanencia definitiva cedula", "visa": "permanencia residencia definitiva",
    "vence": "vigencia certificado meses", "venza": "vigencia certificado meses", "ocuparlo": "vigencia aplicar",
    "gane": "beneficiario seleccionado", "banco": "entidad crediticia credito hipotecario preaprobacion",
    "aprobado": "preaprobacion precalificacion", "pension": "ingreso persona mayor", "anos": "edad",
    "pagan": "monto subsidio mensual tope", "mes": "mensual", "precio": "precio valor vivienda uf",
    "discapacidad": "discapacidad registro nacional",
    "cobrar": "cobro alguno prohibido honorarios", "cobran": "cobro alguno prohibido honorarios",
    "cobro": "cobro alguno prohibido", "tiempo": "plazo periodo vigencia meses", "usarlo": "vigencia aplicar periodo",
    "vencio": "vigencia nuevo plazo prorroga", "prorroga": "nuevo plazo vigencia", "renuncio": "renuncia renuncie renunciado",
    "sueldo": "ingreso familiar mensual", "sueldos": "ingreso familiar mensual", "gano": "ingreso familiar mensual",
    "ganamos": "ingreso familiar mensual", "tarjeta": "banco materiales modalidad", "sitio": "sitio propio densificacion predial",
    "cede": "densificacion predial cesion derechos", "ceder": "densificacion predial cesion derechos",
    "patio": "densificacion predial sitio", "allegada": "allegamiento nucleo familiar", "allegado": "allegamiento nucleo familiar",
    "autismo": "discapacidad registro nacional", "invalidez": "discapacidad registro nacional",
    "postrado": "discapacidad registro nacional", "postrada": "discapacidad registro nacional",
    "comite": "grupo organizado postulacion colectiva", "edad": "anos", "ahorro": "ahorro minimo", "viuda": "viudez", "viudo": "viudez",
}
# Frases que el glosario palabra por palabra entiende mal: «banco de materiales» no es un banco que da créditos.
PHRASES = {"banco de materiales": ("banco", "banco materiales modalidad adquisicion materiales")}
# Siglas: "DS49", "D.S. N° 49", "ds 49" -> un único token "ds49"
SIGLA_RE = re.compile(r"\b(?:d\.?\s?s\.?|decreto supremo)\s*(?:n[º°o]?\.?\s*)?(\d{1,3})\b", re.I)
PROGRAM_DOCS = {
    "ds49": {"ds49", "ca37960", "ca82745"}, "ds1": {"ds01", "ca19094", "ca5172", "ca5436", "ca147994"},
    "ds52": {"ds52", "ca29888", "ca53223"}, "ds27": {"ds27", "ca5180"}, "ds10": {"ds10"}, "ds19": {"ds19"},
}
# El primero que calza manda: las siglas dichas por la persona antes que las palabras sueltas, y el campo antes que
# «arreglar» (mejorar una casa rural es DS 10, no DS 27).
PROGRAM_HINTS = [
    (r"\bds\s?49\b|fondo solidario", "ds49"), (r"\bds\s?1\b|sectores medios|tramo [1234]\b", "ds1"),
    (r"\bds\s?19\b|integracion social", "ds19"), (r"\bds\s?27\b|banco de materiales", "ds27"),
    (r"\bds\s?10\b|\bcampo\b|rural", "ds10"), (r"arriendo|arrendar", "ds52"),
    (r"arreglar|mejorar|ampliar|techo|reparar|gotera", "ds27"),
    (r"sitio propio|densificacion|\b(mi|su|un|el) (sitio|terreno)\b", "ds49"),
]
DEFINE_RE = re.compile(r"^\W*(que es|que son|en que consiste|de que se trata|para que sirve|como funciona)\b")


def norm(text: str) -> str:
    text = SIGLA_RE.sub(lambda m: f" ds{int(m.group(1))} ", text.lower())
    text = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in text if unicodedata.category(ch) != "Mn")


def tokenize(text: str):
    return [t for t in re.findall(r"[a-z0-9]+(?:[.,]\d+)?", norm(text)) if t not in STOP and len(t) > 1]


def expand(query: str) -> str:
    q = norm(query)
    frases = [(mal, bien) for frase, (mal, bien) in PHRASES.items() if frase in q]
    omitir = {mal for mal, _ in frases}
    extra = [GLOSSARY[t] for t in tokenize(query) if t in GLOSSARY and t not in omitir] + [bien for _, bien in frases]
    return query + " " + " ".join(extra)


def prior(chunks, query, define=1.5):
    """Multiplicador por fragmento: ante «¿qué es…?», el artículo 1 o la descripción explican el programa.
    Medido con pruebas/chat_eval.py. Subir además las fichas de ChileAtiende (x1,3) se probó y se descartó:
    mejoraba las preguntas de ajuste y empeoraba las de reserva."""
    if not DEFINE_RE.search(norm(query)):
        return 1.0
    return np.array([define if c["article"] in ("Artículo 1", "Descripción") else 1.0 for c in chunks])


def detect_program(query: str):
    q = norm(query)
    for rx, prog in PROGRAM_HINTS:
        if re.search(rx, q):
            return prog
    return None


def load_chunks(path="chunks.jsonl", drop_repealed=True):
    chunks = [json.loads(line) for line in open(path, encoding="utf-8")]
    return [c for c in chunks if not (drop_repealed and c["repealed"])]


def index_text(c, with_header=True):
    """Texto que se indexa: el fragmento más su contexto (norma, programa, ruta de capítulos)."""
    return f"{c['doc_title']}. {c['path']}. {c['text']}" if with_header else c["text"]


class Bm25:
    def __init__(self, chunks, with_header=True):
        self.chunks = chunks
        self.bm25 = BM25Okapi([tokenize(index_text(c, with_header)) for c in chunks])

    def scores(self, query):
        return self.bm25.get_scores(tokenize(query))


class Dense:
    def __init__(self, chunks, model="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"):
        from fastembed import TextEmbedding

        self.chunks, self.model = chunks, TextEmbedding(model)
        t0 = time.time()
        self.mat = np.array(list(self.model.embed([index_text(c) for c in chunks], batch_size=32)))
        self.mat /= np.linalg.norm(self.mat, axis=1, keepdims=True)
        self.index_seconds = time.time() - t0

    def scores(self, query):
        q = np.array(list(self.model.embed([query])))[0]
        return self.mat @ (q / np.linalg.norm(q))


def rank(scores, mask=None):
    scores = np.asarray(scores, dtype=float)
    if mask is not None:
        scores = np.where(mask, scores, -1e9)
    return list(np.argsort(-scores))


def rrf(rankings, k=60):
    acc = {}
    for r in rankings:
        for pos, idx in enumerate(r[:100]):
            acc[idx] = acc.get(idx, 0.0) + 1.0 / (k + pos + 1)
    return sorted(acc, key=acc.get, reverse=True)


def program_mask(chunks, query):
    prog = detect_program(query)
    if not prog:
        return None
    docs = PROGRAM_DOCS[prog]
    return np.array([c["doc"] in docs for c in chunks])
