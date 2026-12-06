"""Pertinencia de tres rutas según lo declarado; no adjudica ni acredita factibilidad.

Política de orientación del MVP, versionada y separada de los requisitos de rules.py.
Las fuentes describen las alternativas, no validan esta política de priorización.

Cada texto existe dos veces: el técnico, para la oficina (`motivo`, `pendientes`, `resumen`…), y el
mismo contenido en «tú» y sin jerga para la familia (bloques `vecino`). Los dos entran al `id`:
el expediente guarda tanto lo que revisó la oficina como lo que se le dijo a la familia.
"rutas-1" no traía los bloques `vecino`; quien muestre un expediente antiguo cae al texto técnico.
"""
import hashlib
import json

VERSION = "rutas-2"
OPCIONES = {
    "necesidad": ("independencia", "mejorar", "arriendo"),
    "sitio_familiar": ("si", "no"),
    "prioridad": ("cuidados", "colegio", "trabajo", "flexible"),
}
FUENTE_SITIO = {
    "titulo": "MINVU · Construcción en sitio propio, densificación y pequeño condominio",
    "url": "https://www.minvu.gob.cl/postulacion/llamado-en-condiciones-especiales-del-ds49-para-construccion-en-sitio-propio-densificacion-predial-y-pequeno-condominio-incluyendo-el-procedimiento-de-autoconstruccion-asistida-2026/",
    "consultada": "2026-12-06",
}


def normalizar(situacion):
    if situacion is None:
        situacion = {}
    if not isinstance(situacion, dict):
        raise ValueError("la situación del hogar debe ser un objeto")
    salida = {}
    for campo, opciones in OPCIONES.items():
        valor = situacion.get(campo)
        if valor is not None and (not isinstance(valor, str) or valor not in opciones):
            raise ValueError("valor no válido para " + campo)
        salida[campo] = valor
    if salida["necesidad"] != "independencia":
        salida["sitio_familiar"] = None
    return salida


def _ruta(identificador, nombre, estado, motivo, pendientes, fuentes, paso, vecino, programas=None):
    return {"id": identificador, "nombre": nombre, "estado": estado, "motivo": motivo,
            "pendientes": pendientes, "fuentes": fuentes, "siguiente_paso": paso,
            "programas": programas or [], "vecino": vecino}


def _vecino(nombre, motivo, pendientes, paso):
    """El mismo contenido de la ruta, dicho a la familia: «tú», frases cortas, siglas explicadas."""
    return {"nombre": nombre, "motivo": motivo, "pendientes": pendientes, "siguiente_paso": paso}


LLAMADO = "llamado (el período en que se puede postular)"
AVISO = "Orientación preliminar basada en lo declarado. La oficina debe revisarla: no acredita elegibilidad, disponibilidad ni adjudica un subsidio."
AVISO_VECINO = ("Esta es una orientación preliminar, hecha solo con lo que nos contaste. La Oficina de Vivienda tiene que revisarla. "
                "No confirma que cumplas los requisitos ni que haya viviendas o cupos disponibles, y no entrega un subsidio.")


def _programas(programas, arriendo=False):
    return [p for p in programas if ("DS 52" in p["program"]) == arriendo]


def _fuentes(programas):
    return [{"titulo": p["program"], "url": p["source"], "consultada": p["valid_as_of"]}
            for p in programas]


def evaluar(situacion, programas):
    s = normalizar(situacion)
    necesidad, sitio = s["necesidad"], s["sitio_familiar"]
    estado = "requiere_datos" if necesidad is None else "no_aplica" if necesidad == "mejorar" else "por_verificar"
    compra, arriendo = _programas(programas), _programas(programas, arriendo=True)
    sitio_estado = estado
    if necesidad == "arriendo" or (necesidad == "independencia" and sitio == "no"):
        sitio_estado = "no_aplica"
    elif necesidad == "independencia" and sitio is None:
        sitio_estado = "requiere_datos"
    rutas = [
        _ruta("sitio_familiar", "Evaluar una solución en sitio familiar", sitio_estado,
              "Declaró un posible sitio familiar; permite explorar mantener sus redes."
              if sitio == "si" else "Falta confirmar si existe un sitio familiar."
              if sitio_estado == "requiere_datos" else "No corresponde a la necesidad o al terreno declarado.",
              ["Acreditar propiedad o derechos sobre el terreno y autorización de sus titulares.",
               "Confirmar ubicación del sitio y cercanía a la red que la familia quiere conservar.",
               "Revisar factibilidad técnica, servicios y normativa con la entidad patrocinante, DOM y SERVIU.",
               "Definir modalidad: sitio propio, densificación predial o pequeño condominio; verificar sus requisitos y llamado."],
              [FUENTE_SITIO], "Solicitar revisión de los antecedentes del sitio a la Oficina de Vivienda.",
              _vecino("Construir en el terreno de tu familia",
                      "Nos contaste que tu familia tiene un terreno donde quizás se pueda construir. Con este camino puedes ver cómo seguir cerca de tu gente y de tu barrio."
                      if sitio == "si" else "Nos falta saber si tu familia tiene un terreno donde se pueda construir."
                      if sitio_estado == "requiere_datos" else "Nos dijiste que tu familia no tiene un terreno, así que este camino no va con tu caso."
                      if sitio == "no" else "Nos dijiste que buscas ayuda para pagar un arriendo, así que este camino no va con tu caso.",
                      ["Mostrar con documentos quién es dueño del terreno o tiene derechos sobre él, y tener su autorización.",
                       "Confirmar dónde queda el terreno y si está cerca de lo que quieres mantener.",
                       "Revisar si se puede construir ahí: las condiciones del terreno, los servicios básicos y las normas. "
                       "Eso lo ven la entidad patrocinante (la organización que arma y presenta el proyecto), "
                       "la Dirección de Obras Municipales (DOM) y el Servicio de Vivienda y Urbanización (SERVIU).",
                       "Elegir con la oficina la forma de construir. Hay tres: «sitio propio», «densificación predial» "
                       "(sumar otra vivienda en un terreno que ya tiene una) y «pequeño condominio» (varias viviendas en un mismo terreno). "
                       "Cada una tiene sus requisitos y su " + LLAMADO + "."],
                      "Pide a la Oficina de Vivienda que revise los documentos del terreno.")),
        _ruta("otra_vivienda", "Evaluar acceso a otra vivienda", estado,
              "Puede responder a la necesidad de una vivienda independiente; ubicación y oferta están pendientes.",
              ["Verificar antecedentes, requisitos completos y llamado aplicable.",
               "Identificar vivienda o proyecto real, costo y ubicación aceptable para la familia."],
              _fuentes(compra), "Revisar con la oficina los requisitos y las alternativas de vivienda o proyecto.",
              _vecino("Buscar otra vivienda para tu familia",
                      "Puede servirte para tener una vivienda independiente. Todavía falta ver dónde quedaría y qué viviendas hay.",
                      ["Revisar tus documentos, todos los requisitos y qué " + LLAMADO + " te corresponde.",
                       "Encontrar una vivienda o un proyecto que exista, y ver cuánto cuesta y si queda en un lugar que le sirva a tu familia."],
                      "Revisa con la oficina los requisitos y qué viviendas o proyectos hay."), compra),
        _ruta("arriendo", "Evaluar apoyo de arriendo", estado,
              "Responde al apoyo para arrendar declarado." if necesidad == "arriendo"
              else "Podría ser un apoyo temporal, si la familia acepta arrendar; no entrega una vivienda propia.",
              ["Confirmar que la familia quiere arrendar y puede cubrir su aporte mensual.",
               "Verificar requisitos completos, llamado y una vivienda arrendable que cumpla sus condiciones."],
              _fuentes(arriendo), "Revisar requisitos de arriendo, aporte familiar y oferta disponible con la oficina.",
              _vecino("Pedir ayuda para pagar un arriendo",
                      "Es lo que nos dijiste que necesitas: ayuda para pagar un arriendo." if necesidad == "arriendo"
                      else "Puede ser una ayuda por un tiempo, si tu familia quiere arrendar. No te da una vivienda propia.",
                      ["Confirmar que tu familia quiere arrendar y puede pagar cada mes la parte que le toca.",
                       "Revisar todos los requisitos y el " + LLAMADO + ", y encontrar una vivienda en arriendo que cumpla las condiciones del subsidio."],
                      "Revisa con la oficina los requisitos del arriendo, cuánto tendrías que pagar tú y qué viviendas hay."), arriendo),
    ]
    if necesidad is None or necesidad == "mejorar":
        motivo = "Falta conocer la necesidad de la familia." if necesidad is None else "La familia declaró necesitar mejoramiento; esta ruta no responde por sí sola a esa necesidad."
        motivo_vecino = ("Nos falta saber qué necesita tu familia." if necesidad is None
                         else "Nos dijiste que necesitas mejorar o ampliar tu vivienda. Este camino, por sí solo, no resuelve eso.")
        for ruta in rutas:
            ruta["motivo"] = motivo
            ruta["vecino"]["motivo"] = motivo_vecino
    sugerida = None
    resumen = "Falta conocer la necesidad de la familia antes de sugerir una ruta."
    resumen_vecino = "Nos falta saber qué necesita tu familia para sugerirte por dónde partir."
    if necesidad == "mejorar":
        resumen = "La necesidad declarada es de mejoramiento. Solicitar revisión municipal: estas tres rutas no la resuelven por sí solas."
        resumen_vecino = ("Nos dijiste que necesitas mejorar o ampliar tu vivienda. Estos tres caminos no resuelven eso por sí solos: "
                          "pide a la Oficina de Vivienda de tu municipalidad que revise tu caso.")
    elif necesidad == "arriendo":
        sugerida, resumen = "arriendo", "Comenzar por revisar apoyo de arriendo, según la necesidad declarada."
        resumen_vecino = "Te sugerimos partir por la ayuda para pagar un arriendo, porque es lo que nos dijiste que necesitas."
    elif necesidad == "independencia":
        sugerida = "sitio_familiar" if sitio == "si" and s["prioridad"] in ("cuidados", "colegio", "trabajo") else "otra_vivienda"
        resumen = "Comenzar por el sitio familiar para explorar mantener sus redes." if sugerida == "sitio_familiar" else "Comenzar por revisar alternativas de vivienda independiente."
        resumen_vecino = ("Te sugerimos partir por el terreno de tu familia: así ves si puedes seguir cerca de tu gente y de tu barrio."
                          if sugerida == "sitio_familiar" else "Te sugerimos partir por buscar otra vivienda para tu familia.")
    evaluacion = {"version": VERSION, "situacion": s, "rutas": rutas, "sugerida": sugerida,
                  "resumen": resumen, "aviso": AVISO,
                  "vecino": {"resumen": resumen_vecino, "aviso": AVISO_VECINO}}
    # Identifica exactamente los datos, razones, requisitos y fuentes que vio quien revisó,
    # y también las palabras con que se le explicó a la familia.
    contenido = json.dumps(evaluacion, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    evaluacion["id"] = hashlib.sha256(contenido.encode("utf-8")).hexdigest()
    return evaluacion
