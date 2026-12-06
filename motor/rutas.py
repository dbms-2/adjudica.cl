"""Pertinencia de tres rutas según lo declarado; no adjudica ni acredita factibilidad.

Política de orientación del MVP, versionada y separada de los requisitos de rules.py.
Las fuentes describen las alternativas, no validan esta política de priorización.
"""
import hashlib
import json

VERSION = "rutas-1"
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


def _ruta(identificador, nombre, estado, motivo, pendientes, fuentes, paso, programas=None):
    return {"id": identificador, "nombre": nombre, "estado": estado, "motivo": motivo,
            "pendientes": pendientes, "fuentes": fuentes, "siguiente_paso": paso,
            "programas": programas or []}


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
              [FUENTE_SITIO], "Solicitar revisión de los antecedentes del sitio a la Oficina de Vivienda."),
        _ruta("otra_vivienda", "Evaluar acceso a otra vivienda", estado,
              "Puede responder a la necesidad de una vivienda independiente; ubicación y oferta están pendientes.",
              ["Verificar antecedentes, requisitos completos y llamado aplicable.",
               "Identificar vivienda o proyecto real, costo y ubicación aceptable para la familia."],
              _fuentes(compra), "Revisar con la oficina los requisitos y las alternativas de vivienda o proyecto.", compra),
        _ruta("arriendo", "Evaluar apoyo de arriendo", estado,
              "Responde al apoyo para arrendar declarado." if necesidad == "arriendo"
              else "Podría ser un apoyo temporal, si la familia acepta arrendar; no entrega una vivienda propia.",
              ["Confirmar que la familia quiere arrendar y puede cubrir su aporte mensual.",
               "Verificar requisitos completos, llamado y una vivienda arrendable que cumpla sus condiciones."],
              _fuentes(arriendo), "Revisar requisitos de arriendo, aporte familiar y oferta disponible con la oficina.", arriendo),
    ]
    if necesidad is None or necesidad == "mejorar":
        motivo = "Falta conocer la necesidad de la familia." if necesidad is None else "La familia declaró necesitar mejoramiento; esta ruta no responde por sí sola a esa necesidad."
        for ruta in rutas:
            ruta["motivo"] = motivo
    sugerida = None
    resumen = "Falta conocer la necesidad de la familia antes de sugerir una ruta."
    if necesidad == "mejorar":
        resumen = "La necesidad declarada es de mejoramiento. Solicitar revisión municipal: estas tres rutas no la resuelven por sí solas."
    elif necesidad == "arriendo":
        sugerida, resumen = "arriendo", "Comenzar por revisar apoyo de arriendo, según la necesidad declarada."
    elif necesidad == "independencia":
        sugerida = "sitio_familiar" if sitio == "si" and s["prioridad"] in ("cuidados", "colegio", "trabajo") else "otra_vivienda"
        resumen = "Comenzar por el sitio familiar para explorar mantener sus redes." if sugerida == "sitio_familiar" else "Comenzar por revisar alternativas de vivienda independiente."
    evaluacion = {"version": VERSION, "situacion": s, "rutas": rutas, "sugerida": sugerida,
                  "resumen": resumen,
                  "aviso": "Orientación preliminar basada en lo declarado. La oficina debe revisarla: no acredita elegibilidad, disponibilidad ni adjudica un subsidio."}
    # Identifica exactamente los datos, razones, requisitos y fuentes que vio quien revisó.
    contenido = json.dumps(evaluacion, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    evaluacion["id"] = hashlib.sha256(contenido.encode("utf-8")).hexdigest()
    return evaluacion
