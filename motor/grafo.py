"""Grafo del orientador (LangGraph). Cada mensaje recorre:

  limpiar -> enrutar -+-> elegibilidad  (reglas en código; si falta un dato, lo pregunta y lo recuerda)
                      +-> seguimiento   (subsidio ya ganado: plazos desde motor/plazos.json; pide programa o fecha)
                      +-> comuna        (cifras y proyectos desde tablas)
                      +-> buscar -> redactar -> verificar -+-> listo
                                      ^                    +-> reformular (una vez) -+
                                      +----------------------------------------------+
                                                           +-> abstenerse ("no lo sé")

El modelo de lenguaje solo participa en `redactar`, y lo que escribe pasa por `verificar`:
cada cita debe existir literal en el fragmento oficial. Sin llave de modelo, `redactar` entrega los fragmentos.
La memoria de la conversación (datos del hogar ya dichos) vive en el checkpointer, por `thread_id`.
"""
import re
import unicodedata
from typing import Optional, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

import answer as A
import plazos
import retrieval as R

RUT_RE = re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}\s*-\s*[\dkK]\b")
NUM = {"un": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6}
# Pregunta de las reglas -> campo del hogar que responde
# Señales de que la persona ya tiene el subsidio y pregunta por su plazo
GANO_RE = re.compile(r"\b(me )?gan(e|o|amos)\b|\bme (sali|adjudi|dieron|otorgaron|entregaron)|seleccionad[oa]s?\b|\bobtuv[eo]\b"
                     r"|\bmi (subsidio|certificado)|\bse (me|le|nos) venc")
VENCE_RE = re.compile(r"venc|vigencia|vigente|caduc|prorroga|nuevo plazo|cuanto tiempo (tengo|me queda|le queda)|hasta cuando")
CAMPO_POR_PREGUNTA = [("Qué edad", "age"), ("tramo", "rsh_percent"), ("cuenta de ahorro para", "savings_uf"),
                      ("dueño", "owns_home"), ("componen", "family_size"), ("ingreso", "monthly_income_uf"),
                      ("antigüedad", "savings_account_months")]


class Estado(TypedDict, total=False):
    pregunta: str
    cut: Optional[str]
    hogar: dict        # persiste entre turnos
    seguimiento: dict  # persiste entre turnos: programa ganado y fecha del certificado
    esperando: str     # campo que se le preguntó al usuario en el turno anterior
    ruta: str
    traza: list
    fragmentos: list
    borrador: dict
    intento: int
    salida: dict


def plano(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")


def extraer_hogar(texto):
    """Datos del hogar dichos con palabras. Solo expresiones inequívocas; lo dudoso se pregunta."""
    t, h = plano(texto), {}
    if m := re.search(r"\b(\d{2})\s*anos\b(?!\s*(?:de|con)\s*(?:la\s*)?(?:libreta|cuenta))", t):
        h["age"] = int(m.group(1))
    if m := re.search(r"(?:tramo|rsh|registro social)[^\d]{0,25}(\d{2,3})|(\d{2,3})\s*%", t):
        h["rsh_percent"] = int(m.group(1) or m.group(2))
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*uf\b", t):
        antes = t[max(0, m.start() - 30):m.start()]
        campo = "monthly_income_uf" if re.search(r"gan|ingres|sueld|pension|mensual", antes) else "savings_uf"
        h.setdefault(campo, float(m.group(1).replace(",", ".")))
    if re.search(r"sin ahorro|no tengo ahorro", t):
        h["savings_uf"] = 0.0
    if m := re.search(r"(\d+)\s*meses", t):
        h["savings_account_months"] = int(m.group(1))
    if m := re.search(r"(\d+|un|una|dos|tres|cuatro|cinco|seis)\s*hij", t):
        n = NUM.get(m.group(1)) or int(m.group(1))
        h["family_size"] = n + 1 + bool(re.search(r"pareja|marido|espos|conviviente|senora", t))
    elif m := re.search(r"somos\s*(\d+)", t):
        h["family_size"] = int(m.group(1))
    elif re.search(r"\b(vivo|soy|estoy)\s+sol[oa]\b|persona sola", t):
        h["family_size"] = 1
    if re.search(r"no tengo (casa|vivienda|propiedad)|sin (casa|vivienda)|arriendo|allegad", t):
        h["owns_home"] = False
    elif re.search(r"soy duen|tengo (casa|vivienda) propia|ya tengo (casa|vivienda)", t):
        h["owns_home"] = True
    if re.search(r"discapacidad", t):
        h["has_disability"] = True
    if re.search(r"(extranjer|migrante|venezolan|haitian|peruan|colombian)", t) and re.search(r"sin (residencia|permanencia)|visa temporal|temporaria", t):
        h["foreigner_without_permanent_residence"] = True
    return h


def responder_dato(campo, texto):
    """Interpreta una respuesta corta ('40', 'no', 'unas 12') al dato que se pidió."""
    t = plano(texto).strip()
    if campo == "owns_home":
        return False if re.match(r"no\b", t) else True if re.match(r"si\b", t) else None
    m = re.search(r"\d+(?:[.,]\d+)?", t)
    if not m:
        return None
    v = float(m.group(0).replace(",", "."))
    return v if campo in ("savings_uf", "monthly_income_uf") else int(v)


def construir(dep):
    """`dep` aporta lo que ya existe en server.py: recuperar, mejor_pasaje, fuente, llamar_modelo,
    chequear, comuna, TERRITORIO, BY_ID y LLAVE."""
    comunas = sorted(((plano(c["comuna"]), c["cut"]) for c in dep.TERRITORIO["comunas"].values()),
                     key=lambda x: -len(x[0]))

    def buscar_comuna(texto):
        t = plano(texto)
        return next((cut for nombre, cut in comunas if re.search(rf"\b{re.escape(nombre)}\b", t)), None)

    def paso(estado, nombre):
        return (estado.get("traza") or []) + [nombre]

    def limpiar(e: Estado):
        # traza, intento y salida se reinician en cada turno; hogar y esperando se conservan
        return {"pregunta": RUT_RE.sub("[RUT omitido]", e["pregunta"].strip())[:500], "traza": ["limpiar"],
                "intento": 0, "salida": {}, "fragmentos": [], "borrador": {}}

    def enrutar(e: Estado):
        p, t = e["pregunta"], plano(e["pregunta"])
        # Subsidio ya ganado: programa y fecha se recuerdan igual que los datos del hogar
        seg, esperaba = dict(e.get("seguimiento") or {}), e.get("esperando") or ""
        prog, (fecha, precision) = plazos.detectar_programa(p), plazos.extraer_fecha(p)
        corta = len(p.split()) <= 5 and "?" not in p  # solo una respuesta corta contesta el dato pedido
        # contesta lo que se le pidió, o corrige la fecha de un subsidio del que ya se habló
        contesta = (esperaba.startswith("seg_") and (fecha or corta)) or (fecha and corta and seg.get("programa"))
        if contesta or (GANO_RE.search(t) and (VENCE_RE.search(t) or fecha)):
            if prog and prog != seg.get("programa") and not fecha:
                seg = {}  # cambió de subsidio: la fecha anterior ya no sirve
            if prog:
                seg["programa"] = prog
            if fecha:
                seg.update(fecha=fecha.isoformat(), precision=precision)
            return {"seguimiento": seg, "ruta": "seguimiento", "esperando": "", "traza": paso(e, "enrutar:seguimiento")}
        hogar = dict(e.get("hogar") or {})
        nuevos = extraer_hogar(p)
        if e.get("esperando") and not esperaba.startswith("seg_") and corta and e["esperando"] not in nuevos:
            v = responder_dato(e["esperando"], p)
            if v is not None:
                nuevos[e["esperando"]] = v
        hogar.update(nuevos)
        cut = buscar_comuna(p) or e.get("cut")
        if (e.get("esperando") and corta and nuevos) or len(nuevos) >= 2 or \
                re.search(r"califico|a que (subsidio|programa)|que me falta|cumplo|me sirve alguno", t):
            ruta = "elegibilidad"
        elif buscar_comuna(p) and re.search(r"cuant|proyecto|oficina|como le va|serviu|donde|deficit|cifra", t):
            ruta = "comuna"
        else:
            ruta = "norma"
        return {"hogar": hogar, "cut": cut, "ruta": ruta, "esperando": "", "traza": paso(e, f"enrutar:{ruta}")}

    def elegibilidad(e: Estado):
        r = dep.chequear({**e["hogar"], "cut": e.get("cut")})
        faltan = [q for p in r["programas"] for q in p["missing"]]
        # La pregunta que más programas necesitan; el tramo del Registro va primero, porque es el dato que más decide.
        siguiente = max(set(faltan), key=lambda q: ("tramo del Registro" in q, faltan.count(q))) if faltan else ""
        campo = next((c for clave, c in CAMPO_POR_PREGUNTA if clave in siguiente), "")
        salida = {"modo": "elegibilidad", "programas": r["programas"], "resumen": r["resumen"], "comuna": r["comuna"],
                  "hogar": e["hogar"], "texto": siguiente and f"Para afinar me falta un dato: {siguiente}", "fuentes": []}
        return {"salida": salida, "esperando": campo, "traza": paso(e, "elegibilidad")}

    def seguimiento(e: Estado):
        seg = e["seguimiento"]
        prog, salida, esperando = seg.get("programa"), {"modo": "seguimiento", "fuentes": [], "seguimiento": seg}, ""
        if not prog:
            salida["texto"] = "¿Qué subsidio ganó? Puedo calcular el plazo del DS 1, del DS 49, del DS 52 (arriendo) y del DS 10."
            esperando = "seg_programa"
        elif prog not in plazos.PROGRAMAS:
            salida["texto"] = plazos.REGLAS["sin_regla"][prog] + " No calculo un vencimiento que no puedo respaldar."
            salida["aviso"] = A.DISCLAIMER
        elif not seg.get("fecha"):
            g, t = plazos.regla_general(prog), plano(e["pregunta"])
            texto, fuentes = g["texto"], g["fuentes"]
            if re.search(r"venci|prorroga|nuevo plazo|caduc", t):  # pregunta qué hacer si ya venció
                texto += f" Si ya venció, según la fecha puede corresponder: {'; '.join(g['opciones'])}."
                fuentes = fuentes + [f for f in g["fuentes_opciones"] if f not in fuentes]
            pide = f"¿en qué mes y año fue la {g['fecha_base'][0].lower() + g['fecha_base'][1:]}?"
            if plazos.detectar_programa(t) or GANO_RE.search(t):
                texto += " Para calcular la fecha exacta me falta un dato: " + pide
            else:  # contestó otra cosa a la pregunta por la fecha
                texto = ("No reconocí una fecha. Basta el mes y el año, por ejemplo «marzo de 2025»; "
                         "aparece en el certificado o en la resolución del llamado. " + "¿E" + pide[2:])
            salida.update(texto=texto, fuentes=fuentes)
            esperando = "seg_fecha"
        else:
            try:
                r = plazos.calcular(prog, seg["fecha"], precision=seg.get("precision"))
                pedir = [o["titulo"] for o in r["opciones"] if o["aplica_hoy"]] if r["estado"] == "vencido" else []
                salida.update(plazo=r, fuentes=r["fuentes"], aviso=r["aviso"],
                              texto=r["resumen"] + (f" Hoy puede corresponder: {'; '.join(x[0].lower() + x[1:] for x in pedir)}." if pedir else ""))
            except ValueError as exc:
                salida["texto"] = f"No pude calcularlo: {exc}. ¿En qué mes y año se emitió?"
                seg = {"programa": prog}  # la fecha mala no se recuerda
                esperando = "seg_fecha"
        return {"salida": salida, "seguimiento": seg, "esperando": esperando, "traza": paso(e, "seguimiento")}

    def comuna(e: Estado):
        c = dep.comuna(e["cut"])
        return {"salida": {"modo": "comuna", "comuna": c, "fuentes": [],
                           "texto": f"Cifras del MINVU para {c['datos']['comuna']}."}, "traza": paso(e, "comuna")}

    def buscar(e: Estado):
        consulta = e["pregunta"].replace("[RUT omitido]", "")
        return {"fragmentos": [c["id"] for c in dep.recuperar(consulta)], "traza": paso(e, "buscar")}

    def reformular(e: Estado):
        # Segundo intento: más fragmentos y sin el filtro por programa, por si el enrutamiento falló
        consulta = R.expand(e["pregunta"].replace("[RUT omitido]", ""))
        orden = R.rank(dep.BM25.scores(consulta))[:10]
        return {"fragmentos": [dep.CHUNKS[i]["id"] for i in orden], "intento": 1, "traza": paso(e, "reformular")}

    def redactar(e: Estado):
        seleccion = [dep.BY_ID[i] for i in e["fragmentos"]]
        if not dep.LLAVE:
            return {"borrador": {"sin_modelo": True}, "traza": paso(e, "redactar:sin_modelo")}
        try:
            return {"borrador": dep.llamar_modelo(A.build_context(seleccion), e["pregunta"]),
                    "traza": paso(e, "redactar:modelo")}
        except Exception as exc:  # la demo no se cae si el modelo falla
            return {"borrador": {"sin_modelo": True, "motivo": f"modelo no disponible ({type(exc).__name__})"},
                    "traza": paso(e, "redactar:falla_modelo")}

    def verificar(e: Estado):
        b = e["borrador"]
        if b.get("sin_modelo"):
            seleccion = [dep.BY_ID[i] for i in e["fragmentos"][:3]]
            salida = {"modo": "fragmentos", "aviso": A.DISCLAIMER, "motivo": b.get("motivo", ""),
                      "texto": "Estos son los textos oficiales más cercanos a tu pregunta. Léelos en su fuente antes de decidir.",
                      "fuentes": [dep.fuente(c, dep.mejor_pasaje(c["text"], e["pregunta"])) for c in seleccion]}
            return {"salida": salida, "traza": paso(e, "verificar:omitido")}
        v = A.verify(b, dep.BY_ID)
        if v["ok"]:
            return {"salida": {"modo": "respuesta_verificada", "texto": v["text"], "fuentes": v["sources"]},
                    "traza": paso(e, "verificar:ok")}
        return {"salida": {"modo": "rechazada", "motivo": v["reason"]}, "traza": paso(e, f"verificar:rechaza ({v['reason']})")}

    def abstenerse(e: Estado):
        return {"salida": {"modo": "sin_respaldo", "texto": A.FALLBACK, "fuentes": [], "aviso": A.DISCLAIMER,
                           "motivo": e["salida"].get("motivo", "")}, "traza": paso(e, "abstenerse")}

    def tras_verificar(e: Estado):
        if e["salida"]["modo"] != "rechazada":
            return "listo"
        return "reformular" if e.get("intento", 0) < 1 else "abstenerse"

    g = StateGraph(Estado)
    for nombre, nodo in [("limpiar", limpiar), ("enrutar", enrutar), ("elegibilidad", elegibilidad),
                         ("seguimiento", seguimiento), ("comuna", comuna),
                         ("buscar", buscar), ("reformular", reformular), ("redactar", redactar),
                         ("verificar", verificar), ("abstenerse", abstenerse)]:
        g.add_node(nombre, nodo)
    g.add_edge(START, "limpiar")
    g.add_edge("limpiar", "enrutar")
    g.add_conditional_edges("enrutar", lambda e: e["ruta"], {"elegibilidad": "elegibilidad", "seguimiento": "seguimiento", "comuna": "comuna", "norma": "buscar"})
    g.add_edge("buscar", "redactar")
    g.add_edge("reformular", "redactar")
    g.add_edge("redactar", "verificar")
    g.add_conditional_edges("verificar", tras_verificar, {"listo": END, "reformular": "reformular", "abstenerse": "abstenerse"})
    for fin in ("elegibilidad", "seguimiento", "comuna", "abstenerse"):
        g.add_edge(fin, END)
    return g.compile(checkpointer=MemorySaver())


def conversar(grafo, pregunta, hilo="demo", cut=None):
    entrada = {"pregunta": pregunta}
    if cut:
        entrada["cut"] = cut
    e = grafo.invoke(entrada, {"configurable": {"thread_id": hilo}})
    return {**e["salida"], "pregunta": e["pregunta"], "ruta": e["ruta"], "traza": e["traza"]}


if __name__ == "__main__":  # regenera el diagrama: python motor/grafo.py > grafo.mmd
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import server
    print(server.GRAFO.get_graph().draw_mermaid(), end="")
