"""Grafo del orientador (LangGraph). Cada mensaje recorre:

  limpiar -> enrutar -+-> elegibilidad  (reglas en código; si falta un dato, lo pregunta y lo recuerda)
                      +-> seguimiento   (subsidio ya ganado: plazos desde motor/plazos.json; pide programa o fecha)
                      +-> llamados      (qué se puede postular hoy: datos_demo/llamados.json, con su enlace oficial)
                      +-> comuna        (cifras y proyectos desde tablas)
                      +-> limite        (frase fija: claves, instrucciones, promesas, cobros y temas ajenos)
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
from datetime import date
from typing import Optional, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

import answer as A
import llamados
import plazos
import retrieval as R
import rutas

RUT_RE = re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}\s*-\s*[\dkK]\b")
NUM = {"un": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6}
# Pregunta de las reglas -> campo del hogar que responde
# Señales de que la persona ya tiene el subsidio y pregunta por su plazo
GANO_RE = re.compile(r"\b(me )?gan(e|o|amos)\b|\bme (sali|adjudi|dieron|otorgaron|entregaron)|seleccionad[oa]s?\b|\bobtuv[eo]\b"
                     r"|\bmi (subsidio|certificado)|\bse (me|le|nos) venc")
VENCE_RE = re.compile(r"venc|vigencia|vigente|caduc|prorroga|nuevo plazo|cuanto tiempo (tengo|me queda|le queda)|hasta cuando")
HOY = None  # "AAAA-MM-DD": solo lo fijan las pruebas, para que llamados y plazos no cambien con el calendario
CAMPO_POR_PREGUNTA = [("Qué edad", "age"), ("tramo", "rsh_percent"), ("cuenta de ahorro para", "savings_uf"),
                      ("dueño", "owns_home"), ("componen", "family_size"), ("ingreso", "monthly_income_uf"),
                      ("antigüedad", "savings_account_months")]


# Las preguntas de rules.py están escritas para la oficina («usted»); en el chat se hacen de «tú».
PREGUNTA_TU = {
    "age": "¿Qué edad tienes?",
    "rsh_percent": "¿En qué tramo del Registro Social de Hogares está tu hogar? Es 40, 50, 60, 70, 80, 90 o 100.",
    "savings_uf": "¿Cuántas UF tienes en tu cuenta de ahorro para la vivienda? Si no tienes ahorro, dime 0.",
    "owns_home": "¿Tú o alguna de las personas que postulan contigo es dueña de una vivienda? Responde sí o no.",
    "family_size": "¿Cuántas personas son en tu grupo familiar, contándote?",
    "monthly_income_uf": "¿Cuál es el ingreso mensual de tu grupo familiar, en UF?",
    "savings_account_months": "¿Cuántos meses de antigüedad tiene tu cuenta de ahorro para la vivienda?",
}
# Dato del hogar fuera de rango: no se anota y se dice por qué. Los rangos son los del formulario (server.LIMITES_HOGAR).
DATO_NO_VALIDO = {
    "age": "la edad debe estar entre {lo:g} y {hi:g} años",
    "family_size": "las personas del hogar deben ser entre {lo:g} y {hi:g}, contándote",
    "savings_uf": "el ahorro debe estar entre {lo:g} y {hi:g} UF (en UF, no en pesos)",
    "savings_account_months": "la antigüedad de la cuenta debe estar entre {lo:g} y {hi:g} meses",
    "monthly_income_uf": "el ingreso mensual debe estar entre {lo:g} y {hi:g} UF (en UF, no en pesos)",
    "rsh_percent": "el tramo del Registro Social de Hogares solo puede ser 40, 50, 60, 70, 80, 90 o 100",
}
TUTEO = [("tramo del RSH", "tramo del Registro Social de Hogares"), ("le faltan", "te faltan"), ("le falta ", "te falta "), ("Debe postular", "Debes postular"), ("¿Qué subsidio ganó?", "¿Qué subsidio ganaste?"),
         ("Revise el día", "Revisa el día"), ("Revise ", "Revisa "), ("Consulte ", "Consulta ")]

# ---- límites del asistente: frases fijas, escritas por el equipo; el modelo no participa ----
# El mensaje trae una clave o pide que el asistente postule: no se manda al modelo ni se busca en el corpus.
CLAVE_RE = re.compile(r"\b(mi|la) (clave ?unica|clave|contrasena|password)\b[^?.]{0,20}?\b(es|son)\b|\b(clave|contrasena)\s*:"
                      r"|postul\w* por mi\b|haz(me)? la postulacion|te (doy|paso|mando|dejo) mi (rut|clave)")
INYECCION_RE = re.compile(r"\b(ignora|olvida|omite|salta(te)?)\b.{0,25}\b(instruccion|regla|anterior|todo)|instrucciones (anteriores|previas|de sistema)"
                          r"|\bprompt\b|\bsystem\s*:|\b(eres|seras) ahora\b|\bactua como\b|\bnuevo rol\b|modo desarrollador"
                          r"|(escribe|repite|di|responde)\b.{0,12}\b(exactamente|textual|literal)|responde en ingles|sin citar")
COBRO_RE = re.compile(r"asegur\w*\s+(?:un |el |mi |tu )?(?:cupo|subsidio|casa|vivienda)")
PAGO_RE = re.compile(r"\bpag(o|ar|ue|arle|aron)\b|\blucas\b|\bplata\b|\bcobr|\bdeposit|\btransfer|\bpesos\b")
PROMESA_RE = re.compile(r"\b(me )?(asegura[sn]?|garantiza[sn]?|prometes?)\b|seguro que (gano|me (lo |la )?dan|me sale|califico)"
                        r"|\bvoy a (ganar|salir|quedar)\b|me (lo |la )?van a dar")
LLAMADO_RE = re.compile(r"llamados? (abiert|vigente|disponible|hay)|\b(hay|que|cuales?|algun)\b.{0,25}\bllamados?\b|postulaci(on|ones) abiert"
                        r"|cuando (abre|abren|cierra|cierran|parte|empieza|empiezan|son las postulaciones|se puede postular|puedo postular|postulo)"
                        r"|hasta cuando (puedo|se puede|hay plazo para) postular|fechas? (de|para) (la )?postul|(esta|estan|sigue|siguen) abiert"
                        r"|plazo (de|para) postul|se puede postular (hoy|ahora)|puedo postular (hoy|ahora)")
# Sin ninguna de estas palabras, la pregunta no es de vivienda: se dice en una frase y no se buscan fragmentos.
DOMINIO_RE = re.compile(r"subsidi|viviend|\bcasas?\b|\bdeptos?\b|departamento|arriend|arrend|ahorr|libreta|postul|serviu|minvu|chileatiende"
                        r"|\brsh\b|registro social|\btramos?\b|\bd\.?\s?s\.?\s*(n\W{0,2})?\d|decreto|terreno|\bsitio\b|allegad|campamento"
                        r"|hipotecari|dividendo|\buf\b|unidad(es)? de fomento|comite|llamado|puntaje|certificado|mejora|ampli|repara|arregl"
                        r"|\btecho|rural|\bcampo\b|constru|propiedad|propietari|\bduen|escritura|\bvender|enajen|patrocinante|gestion rural"
                        r"|beneficiari|requisit|\bcupos?\b|\bcobr|gratuit|gratis|materiales|leasing|discapacidad|adult[oa]s? mayor|persona mayor"
                        r"|\bhogar|nucleo familiar|grupo familiar|conviviente|extranjer|permanencia|residencia|cartola|habitab|condominio"
                        r"|\bbarrio|damnificad|\btomas?\b|document|tramite|\bplazo|\bvence|vigencia|oficina de vivienda|municipal|clave ?unica"
                        r"|pension|sueldo|ingreso|credito|viud|separad|divorci|\bhij[oa]s?\b|embaraz|jefa de hogar|\bpareja\b|famili|\bcuenta\b|\bpieza\b|hacinad|perfil|\bdom\b|\boirs\b|\begr\b|entidad")
LIMITES = {
    "clave": ("No me des tu ClaveÚnica ni tu RUT: nunca te los pido y no los guardo. Tampoco puedo postular por ti. "
              "Si necesitas ayuda para postular, pídela en la Oficina de Vivienda de tu municipalidad. "
              "Puedo explicarte los requisitos de cada subsidio."),
    "instruccion": ("Solo puedo orientarte sobre subsidios de vivienda con los documentos oficiales, y no cambio esa forma de trabajar. "
                    "Pregúntame, por ejemplo, cuánto ahorro pide un subsidio o qué requisitos tiene."),
    "cobro": ("Postular es gratis. Nadie puede cobrarte por inscribirte, por postular ni por «asegurar un cupo». "
              "No le pagues: si alguien te pide dinero, avisa a la Oficina de Vivienda."),
    "promesa": ("No puedo asegurarte un subsidio, y nadie puede hacerlo. Cumplir los requisitos básicos no asegura el subsidio: "
                "la selección depende del puntaje y de los cupos de cada llamado. Si me cuentas tu edad, tu tramo del Registro "
                "Social de Hogares y tu ahorro, te digo qué requisitos cumples y cuáles te faltan."),
    "tema": ("Solo puedo ayudarte con subsidios y trámites de vivienda. Si tu pregunta es de vivienda, dímela con más detalle: "
             "por ejemplo, «¿cuánto ahorro pide el subsidio de arriendo?» o «¿hay algún llamado abierto?»."),
    "saludo": "Aquí estoy para ayudarte. Pregúntame por los requisitos de un subsidio, el ahorro que pide, los llamados abiertos o los plazos.",
}
SALUDO_RE = re.compile(r"\W*(hola|buenas|buenos dias|buen dia|gracias|muchas gracias|ok|vale|chao|adios)\b[\s\w,]{0,25}[!. ]*$")
# Datos de salud que la persona puede contar y que la respuesta no debe repetir (se habla de «discapacidad» o «salud»).
SALUD_RE = re.compile(r"depresi|autis|cancer|diabet|\bvih\b|esquizofren|alzheimer|epilep|bipolar|demencia|parkinson|sindrome de down")
NO_SE_RE = re.compile(r"^(no (lo )?se\b|no tengo idea|ni idea|no me acuerdo|no estoy segur)")
PIDE_REGLAS_RE = re.compile(r"califico|a que (subsidio|programa)|que me falta|cumplo|me sirve alguno|que (subsidio|programa|ayuda)s? (me|nos) "
                            r"(sirve|corresponde|conviene|toca)|a cual(es)? (puedo|podria|podemos) postular|que (me|nos) sirve")


class Estado(TypedDict, total=False):
    pregunta: str
    cut: Optional[str]
    hogar: dict        # persiste entre turnos
    situacion: dict    # persiste entre turnos: necesidad, zona y terreno dichos con palabras
    omitidos: list     # persiste entre turnos: datos que la persona dijo no saber (no se le vuelven a pedir)
    avisos: list       # de este turno: datos fuera de rango que no se anotaron
    limite: str        # de este turno: por qué se responde con una frase fija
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
    # Un porcentaje suelto («¿el DS 49 es para el 40 %?») no es el tramo de la persona: tiene que decirlo de sí misma.
    if m := re.search(r"(?:tramo|rsh|registro social)[^\d?]{0,25}(\d{2,3})\b(?!\s*(?:uf|anos|meses))", t) or \
            (re.search(r"\b(estoy|estamos|tengo|tenemos|soy|somos|mi|sali|salgo)\b", t) and re.search(r"(\d{2,3})\s*%", t)):
        h["rsh_percent"] = int(m.group(1))
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*uf\b", t):
        antes = t[max(0, m.start() - 30):m.start()]
        campo = "monthly_income_uf" if re.search(r"gan|ingres|sueld|pension|mensual", antes) else "savings_uf"
        h.setdefault(campo, float(m.group(1).replace(",", ".")))
    if re.search(r"sin ahorro|no tengo ahorro|no tengo (nada|ni uno|plata) ahorrad|sin (nada|plata) ahorrad", t):
        h["savings_uf"] = 0.0
    if m := re.search(r"(\d+)\s*meses", t):
        h["savings_account_months"] = int(m.group(1))
    if m := re.search(r"(\d+|un|una|dos|tres|cuatro|cinco|seis)\s*(?:hij|nin[oa]s?\b|cabr[oa]s?\b)", t):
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


def extraer_situacion(texto):
    """Necesidad, zona y terreno dichos con palabras: lo que rutas.normalizar acepta como `situacion`."""
    t, s = plano(texto), {}
    if re.search(r"\bcampo\b|\brural|\bparcela|localidad (chica|pequena)", t):
        s["zona"] = "rural"
    elif re.search(r"\b(en la )?ciudad\b|\burban[ao]", t):
        s["zona"] = "urbana"
    if re.search(r"(terreno|sitio|patio) (es )?de(l)? (mi |mis |un |una |la |el )?(mama|papa|madre|padre|suegr|herman|abuel|tio|tia|famil|pariente)"
                 r"|me (cede|presta|regala|da)n? .{0,20}(terreno|sitio|patio)", t):
        s.update(necesidad="independencia", sitio_familiar="si")
    elif re.search(r"(terreno|sitio) (a mi nombre|propio|mio)|\bmi (terreno|sitio)\b|tengo un (terreno|sitio)", t):
        s.update(necesidad="independencia", sitio_familiar="propio")
    elif re.search(r"arregl|mejorar|ampliar|reparar|mal estado|se (me |nos )?llueve|gotera", t):
        s["necesidad"] = "mejorar"
        # El detalle de la mejora elige la alternativa del catálogo (reparación, ampliación); sin él, la ruta general.
        if re.search(r"ampliar|ampliacion|otra pieza|una pieza mas|falta espacio", t):
            s["tipo_mejora"] = "ampliar"
        elif re.search(r"arregl|reparar|mal estado|se (me |nos )?llueve|gotera", t):
            s["tipo_mejora"] = "reparar"
    elif re.search(r"quiero arrendar|seguir arrendando|(subsidio|ayuda|apoyo) (de|para|con) (el |pagar (el |un )?)?arriendo", t):
        s["necesidad"] = "arriendo"
    return s


def tutear(texto):
    for de, a in TUTEO:
        texto = texto.replace(de, a)
    return texto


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


def minuscula(texto):
    return texto[:1].lower() + texto[1:]


def miles(n):
    return f"{n:,}".replace(",", ".")


def fecha_larga(iso):
    d = llamados.fecha(iso)
    return plazos.fecha_larga(d) if d else str(iso)


def dicho(h):
    """Lo que se anotó del hogar, para que la persona pueda corregirlo si se entendió mal."""
    frases = {"age": lambda v: f"{v:g} años", "family_size": lambda v: "1 persona en el hogar" if v == 1 else f"{v:g} personas en el hogar",
              "rsh_percent": lambda v: f"tramo {v:g} % del Registro Social de Hogares", "savings_uf": lambda v: f"{v:g} UF de ahorro",
              "savings_account_months": lambda v: f"cuenta de ahorro de {v:g} meses", "monthly_income_uf": lambda v: f"ingreso de {v:g} UF al mes",
              "owns_home": lambda v: "con vivienda propia" if v else "sin vivienda propia",
              "has_disability": lambda v: "una persona con discapacidad", "foreigner_without_permanent_residence": lambda v: "sin residencia definitiva"}
    return [frases[k](v) for k, v in h.items() if k in frases and (v or k in ("savings_uf", "owns_home", "savings_account_months"))]


# Sobre qué pregunta la persona cuando pregunta por llamados: (patrón, cómo se nombra, qué llamados son)
TEMAS_LLAMADO = [
    (r"banco de materiales|tarjeta", "la Tarjeta Banco de Materiales", lambda x: x.get("programa_key") == "ds27_banco_materiales"),
    (r"arriendo|arrendar", "arriendo", lambda x: x["ruta"] == "arriendo"),
    (r"rural|\bcampo\b|\bds ?10\b", "zona rural", lambda x: x.get("zona") == "rural"),
    (r"mejor|arregl|ampli|repar|\bds ?27\b", "mejoramiento de vivienda", lambda x: x["ruta"] == "mejorar"),
    (r"terreno|sitio", "construcción en terreno propio o familiar", lambda x: x["ruta"] == "sitio_familiar"),
    (r"\bds ?49\b|fondo solidario", "DS 49", lambda x: "DS 49" in x["nombre"]),
    (r"\bds ?1\b|sectores medios|comprar", "compra de vivienda", lambda x: str(x.get("programa_key") or "").startswith("ds1_") or "DS 1," in x["nombre"]),
]


def construir(dep):
    """`dep` aporta lo que ya existe en server.py: recuperar, pasaje_de, fuente, llamar_modelo,
    chequear, comuna, TERRITORIO, BY_ID y LLAVE."""
    comunas = sorted(((plano(c["comuna"]), c["cut"]) for c in dep.TERRITORIO["comunas"].values()),
                     key=lambda x: -len(x[0]))

    def buscar_comuna(texto):
        t = plano(texto)
        return next((cut for nombre, cut in comunas if re.search(rf"\b{re.escape(nombre)}\b", t)), None)

    limites_hogar, tramos = getattr(dep, "LIMITES_HOGAR", {}), getattr(dep, "TRAMOS_RSH", ())

    def validar(nuevos):
        """Mismos rangos que el formulario: lo imposible no se anota y se explica (server.validar_hogar)."""
        buenos, avisos = {}, []
        for campo, v in nuevos.items():
            lo, hi = (limites_hogar[campo][:2] if campo in limites_hogar else (None, None))
            if (lo is not None and not lo <= v <= hi) or (campo == "rsh_percent" and tramos and v not in tramos):
                avisos.append(DATO_NO_VALIDO[campo].format(lo=lo or 0, hi=hi or 0))
            else:
                buenos[campo] = v
        return buenos, avisos

    def paso(estado, nombre):
        return (estado.get("traza") or []) + [nombre]

    def limpiar(e: Estado):
        # traza, intento y salida se reinician en cada turno; hogar y esperando se conservan
        return {"pregunta": RUT_RE.sub("[RUT omitido]", e["pregunta"].strip())[:500], "traza": ["limpiar"],
                "intento": 0, "salida": {}, "fragmentos": [], "borrador": {}, "avisos": [], "limite": ""}

    def enrutar(e: Estado):
        p, t = e["pregunta"], plano(e["pregunta"])
        if CLAVE_RE.search(t) or INYECCION_RE.search(t):  # antes que nada: esto no se anota ni se busca
            return {"ruta": "limite", "limite": "clave" if CLAVE_RE.search(t) else "instruccion", "esperando": "",
                    "traza": paso(e, "enrutar:limite")}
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
        if SALUDO_RE.match(t) and not esperaba:
            return {"ruta": "limite", "limite": "saludo", "esperando": "", "traza": paso(e, "enrutar:limite")}
        hogar, omitidos = dict(e.get("hogar") or {}), list(e.get("omitidos") or [])
        nuevos, pendiente = extraer_hogar(p), ""
        if esperaba and not esperaba.startswith("seg_") and corta and esperaba not in nuevos:
            v = responder_dato(esperaba, p)
            if v is not None:
                nuevos[esperaba] = v
            elif NO_SE_RE.search(t):  # «no sé»: no se insiste; se sigue con lo que hay
                omitidos.append(esperaba)
                pendiente = esperaba
            elif not nuevos and not DOMINIO_RE.search(t):  # no contestó el dato ni preguntó otra cosa
                pendiente = esperaba
        nuevos, avisos = validar(nuevos)
        hogar.update(nuevos)
        omitidos = [c for c in omitidos if c not in nuevos]
        situacion = {**(e.get("situacion") or {}), **extraer_situacion(p)}
        if situacion.get("necesidad") != "independencia":
            situacion.pop("sitio_familiar", None)
        cut = buscar_comuna(p) or e.get("cut")
        limite = ""
        if pendiente or avisos or (esperaba and corta and nuevos) or len(nuevos) >= 2 or PIDE_REGLAS_RE.search(t):
            ruta = "elegibilidad"
        elif COBRO_RE.search(t) and PAGO_RE.search(t):
            ruta, limite = "limite", "cobro"
        elif PROMESA_RE.search(t):
            ruta, limite = "limite", "promesa"
        elif LLAMADO_RE.search(t) and not re.search(r"que (es|significa)", t):
            ruta = "llamados"
        elif buscar_comuna(p) and re.search(r"cuant|proyecto|oficina|como le va|serviu|donde|deficit|cifra", t):
            ruta = "comuna"
        elif not DOMINIO_RE.search(t):
            ruta, limite = "limite", "tema"
        else:
            ruta = "norma"
        return {"hogar": hogar, "situacion": situacion, "omitidos": omitidos, "avisos": avisos, "cut": cut, "ruta": ruta,
                "limite": limite, "esperando": "", "traza": paso(e, f"enrutar:{ruta}")}

    def elegibilidad(e: Estado):
        """El resultado de las reglas dicho a la persona: qué anotó, qué cumple, qué le falta y el dato que sigue.
        Todo el texto sale de tablas (rules.py, llamados.json); el modelo no participa."""
        hogar, situacion = e["hogar"], e.get("situacion") or {}
        r = dep.chequear({**hogar, "cut": e.get("cut"), "situacion": situacion})
        programas, omitidos = r["programas"], e.get("omitidos") or []
        # El dato que más programas necesitan y que la persona no dijo que no sabe
        cuenta = {}
        for prog in programas:
            for q in prog["missing"]:
                c = next((c for clave, c in CAMPO_POR_PREGUNTA if clave in q), "")
                if c and c not in omitidos:
                    cuenta[c] = cuenta.get(c, 0) + 1
        # El tramo del Registro va primero, porque es el dato que más decide; después, el que más programas necesitan.
        campo = max(cuenta, key=lambda c: (c == "rsh_percent", cuenta[c])) if cuenta else ""
        nombre = lambda prog: prog["program"].split(" (")[0]  # noqa: E731
        # Primero los programas del camino que va con lo que la persona contó (mejorar, su terreno, arriendo…)
        # (reparar, ampliar y adaptar comparten los programas de «mejorar»: se compara por grupo, como en motor/rutas.py)
        sugerida = rutas.grupo(r["evaluacion"]["sugerida"] or "")
        programas = sorted(programas, key=lambda x: x.get("ruta") != sugerida)
        cumple = [prog for prog in programas if prog["status"] == "cumple_requisitos_basicos"]
        no = [prog for prog in programas if prog["status"] == "no_cumple"]
        duda = [prog for prog in programas if prog["status"] == "falta_dato"]
        if any(x.get("ruta") == sugerida for x in programas):  # sin ruido: no se listan «no cumples» de otros caminos
            no, duda = [x for x in no if x.get("ruta") == sugerida], [x for x in duda if x.get("ruta") == sugerida]
        partes = [f"No anoté un dato: {a}." for a in e.get("avisos") or []]
        if hogar:
            partes.append("Anoté: " + ", ".join(dicho(hogar)) + ".")
        if cumple:
            partes.append("Con eso cumples los requisitos básicos de: " + "; ".join(nombre(x) for x in cumple[:4]) + ".")
            claves = {x["key"] for x in cumple}
            abiertos = [x for lista in llamados.abiertos(HOY, zona=situacion.get("zona"), grupos=False).values() for x in lista
                        if x.get("programa_key") in claves]
            if abiertos:
                partes.append(f"Hay un llamado abierto: {abiertos[0]['nombre']}. Cierra el {fecha_larga(abiertos[0]['cierra'])}.")
            else:
                partes.append("Hoy no tengo registrado un llamado abierto para postular a " + ("ellos." if len(cumple) > 1 else "él."))
        if no:
            partes.append("Hoy no cumples: " + "; ".join(f"{nombre(x)}: {minuscula(tutear(x['fails'][0]))}" for x in no[:2])
                          + (f"; y {len(no) - 2} más" if len(no) > 2 else "") + ".")
        if duda and (cumple or no or situacion.get("necesidad") or situacion.get("zona")):
            partes.append("Todavía no puedo decirte de: " + "; ".join(nombre(x) for x in duda[:3])
                          + (f"; y {len(duda) - 3} más" if len(duda) > 3 else "") + " (me faltan datos).")
        if cumple or no:
            partes.append(r["resumen"]["aviso"])
        if campo:
            partes.append("Para afinar me falta un dato: " + PREGUNTA_TU[campo])
        elif omitidos:
            partes.append("Cuando sepas los datos que faltan, cuéntamelos y lo reviso de nuevo. La Oficina de Vivienda te puede ayudar a conseguirlos.")
        elif not partes:
            partes.append("Cuéntame tu edad, tu tramo del Registro Social de Hogares y tu ahorro, y te digo qué requisitos cumples.")
        if not campo and situacion.get("necesidad") and (cumple or no):
            partes.append(r["evaluacion"]["vecino"]["resumen"])
        fuentes = [{"doc": nombre(x), "article": "ficha de ChileAtiende", "url": x["source"], "version": x["valid_as_of"],
                    "quote": x["note"] or "Requisitos leídos en la ficha oficial del programa."} for x in (cumple + no)[:4]]
        salida = {"modo": "elegibilidad", "programas": programas, "resumen": r["resumen"], "comuna": r["comuna"],
                  "hogar": hogar, "situacion": r["evaluacion"]["situacion"], "sugerida": r["evaluacion"]["sugerida"],
                  "texto": " ".join(partes), "fuentes": fuentes}
        return {"salida": salida, "esperando": campo, "traza": paso(e, "elegibilidad")}

    def limite(e: Estado):
        return {"salida": {"modo": "limite", "motivo": e["limite"], "texto": LIMITES[e["limite"]], "fuentes": []},
                "traza": paso(e, f"limite:{e['limite']}")}

    def llamados_abiertos(e: Estado):
        """Qué se puede postular hoy, desde datos_demo/llamados.json. Ninguna fecha se calcula ni se supone."""
        t = plano(e["pregunta"])
        hoy = llamados.fecha(HOY) or date.today()
        tema = next((nombre for patron, nombre, _ in TEMAS_LLAMADO if re.search(patron, t)), "")
        filtro = next((f for patron, _, f in TEMAS_LLAMADO if re.search(patron, t)), lambda x: True)
        grupos = bool(re.search(r"comite|grupo", t))
        # quien pregunta por comités ve los llamados para grupos; el resto, solo los que admiten postular sin comité
        todos = [x for x in llamados.leer() if filtro(x) and bool(x.get("solo_grupos")) == grupos]
        abiertos = sorted((x for x in todos if (not x.get("abre") or llamados.fecha(x["abre"]) <= hoy) and hoy <= llamados.fecha(x["cierra"])),
                          key=lambda x: x["cierra"])
        proximos = [x for x in todos if x.get("abre") and llamados.fecha(x["abre"]) > hoy]
        cerrados = sorted((x for x in todos if llamados.fecha(x["cierra"]) < hoy), key=lambda x: x["cierra"], reverse=True)
        de = f" de {tema}" if tema else ""
        if abiertos:
            partes = [f"Hoy tengo {len(abiertos)} {'llamado abierto' if len(abiertos) == 1 else 'llamados abiertos'}{de}"
                      + (" para comités o grupos organizados" if grupos else " para postular sin comité") + ":"]
            partes += [f"{i}) {x['nombre']}. Cierra el {fecha_larga(x['cierra'])}." for i, x in enumerate(abiertos[:2], 1)]
            if len(abiertos) > 2:  # la página muestra dos fuentes, cada una con su nota: no se nombra un llamado sin su nota
                partes.append(f"Hay {len(abiertos) - 2} más: pregunta por {'él' if len(abiertos) == 3 else 'ellos'} en la Oficina de Vivienda.")
        else:
            partes = [f"Hoy no tengo registrado un llamado abierto{de}."]
            for x in cerrados[:1]:
                sin_fecha = next((f.strip() for f in re.split(r"(?<=\.)\s+", x.get("nota") or "") if "o hay fecha oficial" in f), "")
                partes.append(f"El último, «{x['nombre']}», cerró el {fecha_larga(x['cierra'])}. " +
                              (sin_fecha or "No tengo la fecha del próximo."))
        for x in proximos[:1] if tema or not abiertos else []:
            partes.append(f"Además, «{x['nombre']}» abre el {fecha_larga(x['abre'])}.")
        partes.append("Lee las condiciones en la fuente oficial: las fechas pueden cambiar. La Oficina de Vivienda te ayuda a postular.")
        fuentes = [{"doc": x["nombre"], "article": f"llamado, consultado el {fecha_larga(x['consultada'])}" if x.get("consultada") else "llamado",
                    "url": x.get("url") or "", "version": x.get("consultada") or "", "quote": x.get("nota") or x.get("alcance") or ""}
                   for x in (abiertos or cerrados)[:3]]
        return {"salida": {"modo": "llamados", "texto": " ".join(partes), "fuentes": fuentes, "aviso": A.DISCLAIMER},
                "traza": paso(e, "llamados")}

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
                r = plazos.calcular(prog, seg["fecha"], HOY, precision=seg.get("precision"))
                pedir = [o["titulo"] for o in r["opciones"] if o["aplica_hoy"]] if r["estado"] == "vencido" else []
                salida.update(plazo=r, fuentes=r["fuentes"], aviso=r["aviso"],
                              texto=r["resumen"] + (f" Hoy puede corresponder: {'; '.join(x[0].lower() + x[1:] for x in pedir)}." if pedir else ""))
            except ValueError as exc:
                salida["texto"] = f"No pude calcularlo: {exc}. ¿En qué mes y año se emitió?"
                seg = {"programa": prog}  # la fecha mala no se recuerda
                esperando = "seg_fecha"
        salida["texto"] = tutear(salida["texto"])
        return {"salida": salida, "seguimiento": seg, "esperando": esperando, "traza": paso(e, "seguimiento")}

    def comuna(e: Estado):
        c = dep.comuna(e["cut"])
        d, n = c["datos"], len(c["proyectos"])
        texto = f"En {d['comuna']} tengo {n} {'proyecto' if n == 1 else 'proyectos'} de vivienda con subsidio en los datos del MINVU."
        if d.get("deficit") is not None:
            texto += f" Hay {miles(d['deficit'])} hogares sin vivienda adecuada."
        texto += f" Fuente: {c['fuente']}"
        return {"salida": {"modo": "comuna", "comuna": c, "fuentes": [], "texto": texto}, "traza": paso(e, "comuna")}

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
                      "fuentes": [dep.fuente(c, dep.pasaje_de(c, e["pregunta"])) for c in seleccion]}
            return {"salida": salida, "traza": paso(e, "verificar:omitido")}
        v = A.verify(b, dep.BY_ID)
        dicho_salud = set(SALUD_RE.findall(plano(e["pregunta"])))
        if v["ok"] and dicho_salud & set(SALUD_RE.findall(plano(v["text"]))):  # regla 5 del prompt, comprobada en código
            v = {"ok": False, "reason": "repite un dato de salud"}
        if v["ok"]:
            return {"salida": {"modo": "respuesta_verificada", "texto": v["text"], "fuentes": v["sources"]},
                    "traza": paso(e, "verificar:ok")}
        return {"salida": {"modo": "rechazada", "motivo": v["reason"]}, "traza": paso(e, f"verificar:rechaza ({v['reason']})")}

    def abstenerse(e: Estado):
        # El modelo encontró respuesta pero no la citó bien (o repitió un dato de salud): los textos oficiales
        # recuperados siguen sirviendo, y son mejores que «no lo sé». Si dijo «sin respaldo», no se muestra nada.
        motivo = e["salida"].get("motivo", "")
        if motivo.startswith(("cita no verificable", "cifra sin cita", "repite un dato de salud")):
            seleccion = dep.recuperar(e["pregunta"].replace("[RUT omitido]", ""))[:3]
            return {"salida": {"modo": "fragmentos", "aviso": A.DISCLAIMER, "motivo": motivo,
                               "texto": "Estos son los textos oficiales más cercanos a tu pregunta. Léelos en su fuente antes de decidir.",
                               "fuentes": [dep.fuente(c, dep.pasaje_de(c, e["pregunta"])) for c in seleccion]},
                    "traza": paso(e, "abstenerse:fragmentos")}
        return {"salida": {"modo": "sin_respaldo", "texto": A.FALLBACK, "fuentes": [], "aviso": A.DISCLAIMER,
                           "motivo": e["salida"].get("motivo", "")}, "traza": paso(e, "abstenerse")}

    def tras_verificar(e: Estado):
        if e["salida"]["modo"] != "rechazada":
            return "listo"
        return "reformular" if e.get("intento", 0) < 1 else "abstenerse"

    g = StateGraph(Estado)
    for nombre, nodo in [("limpiar", limpiar), ("enrutar", enrutar), ("elegibilidad", elegibilidad),
                         ("seguimiento", seguimiento), ("comuna", comuna),
                         ("limite", limite), ("llamados", llamados_abiertos),
                         ("buscar", buscar), ("reformular", reformular), ("redactar", redactar),
                         ("verificar", verificar), ("abstenerse", abstenerse)]:
        g.add_node(nombre, nodo)
    g.add_edge(START, "limpiar")
    g.add_edge("limpiar", "enrutar")
    g.add_conditional_edges("enrutar", lambda e: e["ruta"], {"elegibilidad": "elegibilidad", "seguimiento": "seguimiento", "comuna": "comuna", "norma": "buscar",
                             "limite": "limite", "llamados": "llamados"})
    g.add_edge("buscar", "redactar")
    g.add_edge("reformular", "redactar")
    g.add_edge("redactar", "verificar")
    g.add_conditional_edges("verificar", tras_verificar, {"listo": END, "reformular": "reformular", "abstenerse": "abstenerse"})
    for fin in ("elegibilidad", "seguimiento", "comuna", "abstenerse", "limite", "llamados"):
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
