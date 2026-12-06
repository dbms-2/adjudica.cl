"""Pertinencia de cuatro rutas según lo declarado; no adjudica ni acredita factibilidad.

Política de orientación del MVP, versionada y separada de los requisitos de rules.py.
Las fuentes describen las alternativas, no validan esta política de priorización.

Cada texto existe dos veces: el técnico, para la oficina (`motivo`, `pendientes`, `resumen`…), y el
mismo contenido en «tú» y sin jerga para la familia (bloques `vecino`). Los dos entran al `id`:
el expediente guarda tanto lo que revisó la oficina como lo que se le dijo a la familia.
"rutas-1" no traía los bloques `vecino`; quien muestre un expediente antiguo cae al texto técnico.
"rutas-2" tenía tres rutas y no conocía la zona. "rutas-3" agrega la ruta `mejorar`, la zona (rural o urbana)
y distingue el terreno propio («propio») del terreno de un familiar («si»). Los expedientes guardados con una
versión anterior no se recalculan: se muestran y se orientan con su contenido y su `id` originales.
"""
import hashlib
import json

VERSION = "rutas-3"
RUTAS = ("sitio_familiar", "otra_vivienda", "arriendo", "mejorar")
OPCIONES = {
    "necesidad": ("independencia", "mejorar", "arriendo"),
    "sitio_familiar": ("propio", "si", "no"),   # «propio»: terreno de quien postula; «si»: de un familiar
    "zona": ("rural", "urbana"),
    "prioridad": ("cuidados", "colegio", "trabajo", "flexible"),
}
FUENTE_SITIO = {
    "titulo": "MINVU · Construcción en sitio propio, densificación y pequeño condominio",
    "url": "https://www.minvu.gob.cl/postulacion/llamado-en-condiciones-especiales-del-ds49-para-construccion-en-sitio-propio-densificacion-predial-y-pequeno-condominio-incluyendo-el-procedimiento-de-autoconstruccion-asistida-2026/",
    "consultada": "2026-12-06",
}
CA = "https://www.chileatiende.gob.cl/fichas/"
# Fuentes fijas de las rutas nuevas: se citan aunque no haya llegado ningún programa evaluado.
FUENTE_DS27 = {"titulo": "ChileAtiende · DS 27, mejoramiento y ampliación de la vivienda", "url": CA + "5180",
               "consultada": "2026-11-03"}
FUENTE_DS10_MEJORAR = {"titulo": "ChileAtiende · DS 10, habitabilidad rural: mejoramiento y ampliación de vivienda existente",
                       "url": CA + "111261", "consultada": "2026-11-11"}
FUENTE_DS10_SITIO = {"titulo": "ChileAtiende · DS 10, habitabilidad rural: construcción en sitio del residente",
                     "url": CA + "83930", "consultada": "2026-11-09"}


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


def _programas(programas, ruta):
    """Programas de una ruta. Los resultados anteriores a «rutas-3» no traen `ruta`: se deduce del nombre."""
    def de(p):
        return p.get("ruta") or ("arriendo" if "DS 52" in p["program"] else "otra_vivienda")
    return [p for p in programas if de(p) == ruta]


def _fuentes(programas, *fijas):
    fuentes = list(fijas) + [{"titulo": p["program"], "url": p["source"], "consultada": p["valid_as_of"]}
                             for p in programas]
    vistas = set()
    return [f for f in fuentes if not (f["url"] in vistas or vistas.add(f["url"]))]


# Lo mismo, dicho a la familia: cada sigla o nombre de programa va con su explicación entre paréntesis.
DS10_VECINO = "el programa de Habitabilidad Rural (se conoce como DS 10 y es para el campo y las localidades pequeñas)"
EGR_VECINO = ("Entidad de Gestión Rural (una organización que arma y presenta tu proyecto; "
              "le paga el Ministerio de Vivienda, no tú)")


def _ruta_sitio(estado, sitio, rural, programas):
    propio, hay = sitio == "propio", sitio in ("propio", "si")
    motivo = ("Declaró un terreno a su nombre; permite explorar la construcción en sitio propio." if propio
              else "Declaró un posible sitio familiar; permite explorar mantener sus redes." if hay
              else "Falta confirmar si existe un terreno propio o de un familiar." if estado == "requiere_datos"
              else "No corresponde a la necesidad o al terreno declarado.")
    motivo_vecino = (
        "Nos contaste que tienes un terreno a tu nombre. Con este camino puedes ver si se puede construir tu vivienda ahí."
        if propio else
        "Nos contaste que tu familia tiene un terreno donde quizás se pueda construir. Con este camino puedes ver cómo seguir cerca de tu gente y de tu barrio."
        if hay else "Nos falta saber si tú o tu familia tienen un terreno donde se pueda construir."
        if estado == "requiere_datos" else "Nos dijiste que ni tú ni tu familia tienen un terreno, así que este camino no va con tu caso."
        if sitio == "no" else "Nos dijiste que buscas ayuda para pagar un arriendo, así que este camino no va con tu caso.")
    pendientes = [
        "Acreditar el dominio del terreno a nombre de quien postula." if propio
        else "Acreditar propiedad o derechos sobre el terreno y autorización de sus titulares.",
        "Confirmar ubicación del sitio y cercanía a la red que la familia quiere conservar.",
        "Revisar factibilidad técnica, servicios y normativa con la entidad patrocinante, DOM y SERVIU.",
        "Definir modalidad: sitio propio, densificación predial o pequeño condominio; verificar sus requisitos y llamado."]
    pendientes_vecino = [
        "Mostrar con documentos que el terreno está a tu nombre." if propio
        else "Mostrar con documentos quién es dueño del terreno o tiene derechos sobre él, y tener su autorización.",
        "Confirmar dónde queda el terreno y si está cerca de lo que quieres mantener.",
        "Revisar si se puede construir ahí: las condiciones del terreno, los servicios básicos y las normas. "
        "Eso lo ven la entidad patrocinante (la organización que arma y presenta el proyecto), "
        "la Dirección de Obras Municipales (DOM) y el Servicio de Vivienda y Urbanización (SERVIU).",
        "Elegir con la oficina la forma de construir. Hay tres: «sitio propio», «densificación predial» "
        "(sumar otra vivienda en un terreno que ya tiene una) y «pequeño condominio» (varias viviendas en un mismo terreno). "
        "Cada una tiene sus requisitos y su " + LLAMADO + "."]
    fijas = [FUENTE_SITIO]
    if rural:
        fijas.append(FUENTE_DS10_SITIO)
        if hay:
            motivo += " En zona rural puede corresponder el DS 10 (construcción en sitio del residente), con una Entidad de Gestión Rural."
            motivo_vecino += " Como vives en zona rural, también puedes preguntar por " + DS10_VECINO + "."
        pendientes.append("Zona rural: revisar también el DS 10 (construcción en sitio del residente), que se postula con una "
                          "Entidad de Gestión Rural; el SERVIU indica cuál de las 13 formas de acreditar el terreno corresponde.")
        pendientes_vecino.append(
            "Como vives en zona rural, preguntar también por " + DS10_VECINO + ". Se postula con una " + EGR_VECINO + ". "
            "El Servicio de Vivienda y Urbanización (SERVIU) te dice con qué documento mostrar que puedes usar el terreno.")
    return _ruta("sitio_familiar", "Evaluar construcción en sitio propio" if propio else "Evaluar una solución en sitio familiar",
                 estado, motivo, pendientes, _fuentes(programas, *fijas),
                 "Solicitar revisión de los antecedentes del sitio a la Oficina de Vivienda.",
                 _vecino("Construir en tu terreno" if propio else "Construir en el terreno de tu familia" if hay
                         else "Construir en tu terreno o en el de tu familia",
                         motivo_vecino, pendientes_vecino,
                         "Pide a la Oficina de Vivienda que revise los documentos del terreno."), programas)


def _ruta_mejorar(estado, zona, necesidad, programas):
    rural = zona == "rural"
    if necesidad == "mejorar":
        motivo = "Responde a la necesidad declarada de mejorar o ampliar la vivienda."
        motivo_vecino = "Es lo que nos dijiste que necesitas: mejorar o ampliar tu vivienda."
    elif estado == "por_verificar":
        motivo = "No es la necesidad declarada, pero declaró vivienda propia; mejorarla o ampliarla puede ser una alternativa."
        motivo_vecino = "No es lo que nos pediste, pero nos contaste que tienes una vivienda. Mejorarla o ampliarla puede ser otra opción."
    else:
        motivo = "No corresponde a la necesidad declarada."
        motivo_vecino = "Nos dijiste que buscas otra cosa, así que este camino no va con tu caso."
    if rural:
        if estado == "por_verificar":
            motivo += (" En zona rural corresponde el DS 10 (mejoramiento y ampliación de vivienda existente), "
                       "con una Entidad de Gestión Rural.")
            motivo_vecino += " Como vives en zona rural, te corresponde preguntar por " + DS10_VECINO + "."
        pendientes = [
            "Acreditar la disponibilidad de la vivienda y que es objeto del DS 10 (p. ej. vivienda social con avalúo fiscal "
            "de hasta 500 UF, o construida o comprada con subsidio).",
            "Definir la obra (mejoramiento o ampliación) y el ahorro mínimo según el tramo del RSH.",
            "Pedir al SERVIU o a la SEREMI el listado de Entidades de Gestión Rural y verificar el llamado vigente del DS 10."]
        pendientes_vecino = [
            "Mostrar con documentos que puedes disponer de la vivienda (por ejemplo, que es tuya) y que es de las que cubre el programa. "
            "La oficina te dice cuáles son.",
            "Decidir con la oficina si necesitas arreglar o ampliar la vivienda. El ahorro mínimo depende de tu tramo del "
            "Registro Social de Hogares.",
            "Pedir al Servicio de Vivienda y Urbanización (SERVIU) la lista de entidades de gestión rural (las organizaciones "
            "que arman y presentan tu proyecto; les paga el Ministerio de Vivienda, no tú) y revisar si hay un " + LLAMADO + " abierto."]
        fijas = [FUENTE_DS10_MEJORAR]
    else:
        pendientes = [
            "Acreditar que es propietario o asignatario de la vivienda y que esta es objeto del programa (avalúo fiscal, "
            "origen con subsidio o construcción del SERVIU).",
            "Definir la obra (mejoramiento, ampliación o adecuación) y el ahorro mínimo que exige.",
            "Contar con una entidad patrocinante, verificar el llamado vigente del DS 27 y el permiso de la DOM si la obra lo requiere."]
        pendientes_vecino = [
            "Mostrar con documentos que la vivienda es tuya o que te fue asignada, y que es de las que cubre el programa. "
            "La oficina te dice cuáles son.",
            "Decidir con la oficina qué obra necesitas: arreglar, ampliar o adaptar la vivienda. Cada una pide un ahorro mínimo distinto.",
            "Buscar una entidad patrocinante (la organización que arma y presenta el proyecto) y revisar si hay un " + LLAMADO +
            " abierto. Algunas obras necesitan un permiso de la Dirección de Obras Municipales (DOM)."]
        fijas = [FUENTE_DS27]
        if zona is None:
            pendientes.append("Confirmar la zona: en zonas rurales y localidades de hasta 5.000 habitantes corresponde el DS 10, no el DS 27.")
            pendientes_vecino.append("Contarnos si vives en el campo o en una localidad pequeña (de hasta 5.000 habitantes). "
                                     "Ahí corresponde otro programa: " + DS10_VECINO + ".")
    return _ruta("mejorar", "Evaluar mejoramiento o ampliación de la vivienda", estado, motivo, pendientes,
                 _fuentes(programas, *fijas),
                 "Solicitar a la Oficina de Vivienda la revisión de los antecedentes de la vivienda y del tipo de obra.",
                 _vecino("Mejorar o ampliar tu vivienda", motivo_vecino, pendientes_vecino,
                         "Pide a la Oficina de Vivienda que revise los documentos de tu vivienda y la obra que necesitas."),
                 programas)


def evaluar(situacion, programas):
    s = normalizar(situacion)
    necesidad, sitio, rural = s["necesidad"], s["sitio_familiar"], s["zona"] == "rural"
    estado = "requiere_datos" if necesidad is None else "no_aplica" if necesidad == "mejorar" else "por_verificar"
    compra, arriendo = _programas(programas, "otra_vivienda"), _programas(programas, "arriendo")
    en_sitio, mejora = _programas(programas, "sitio_familiar"), _programas(programas, "mejorar")
    sitio_estado = estado
    if necesidad == "arriendo" or (necesidad == "independencia" and sitio == "no"):
        sitio_estado = "no_aplica"
    elif necesidad == "independencia" and sitio is None:
        sitio_estado = "requiere_datos"
    # Mejorar aplica si es la necesidad declarada; también queda abierta como alternativa para quien declaró
    # vivienda propia (solo entonces llegan programas de mejoramiento evaluados).
    mejorar_estado = ("requiere_datos" if necesidad is None
                      else "por_verificar" if necesidad == "mejorar" or mejora else "no_aplica")
    rutas = [
        _ruta_sitio(sitio_estado, sitio, rural, en_sitio),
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
        _ruta_mejorar(mejorar_estado, s["zona"], necesidad, mejora),
    ]
    if necesidad is None or necesidad == "mejorar":
        motivo = "Falta conocer la necesidad de la familia." if necesidad is None else "La familia declaró necesitar mejoramiento; esta ruta no responde por sí sola a esa necesidad."
        motivo_vecino = ("Nos falta saber qué necesita tu familia." if necesidad is None
                         else "Nos dijiste que necesitas mejorar o ampliar tu vivienda. Este camino, por sí solo, no resuelve eso.")
        for ruta in rutas:
            if necesidad is None or ruta["id"] != "mejorar":
                ruta["motivo"] = motivo
                ruta["vecino"]["motivo"] = motivo_vecino
    sugerida = None
    resumen = "Falta conocer la necesidad de la familia antes de sugerir una ruta."
    resumen_vecino = "Nos falta saber qué necesita tu familia para sugerirte por dónde partir."
    if necesidad == "mejorar":
        sugerida = "mejorar"
        resumen = "Comenzar por revisar el mejoramiento o la ampliación de la vivienda, según la necesidad declarada."
        resumen_vecino = "Te sugerimos partir por mejorar o ampliar tu vivienda, porque es lo que nos dijiste que necesitas."
    elif necesidad == "arriendo":
        sugerida, resumen = "arriendo", "Comenzar por revisar apoyo de arriendo, según la necesidad declarada."
        resumen_vecino = "Te sugerimos partir por la ayuda para pagar un arriendo, porque es lo que nos dijiste que necesitas."
    elif necesidad == "independencia":
        # Con terreno a su nombre, construir ahí es el punto de partida. Con terreno de un familiar,
        # solo si la familia priorizó mantener su red (cuidados, colegio, trabajo).
        en_terreno = sitio == "propio" or (sitio == "si" and s["prioridad"] in ("cuidados", "colegio", "trabajo"))
        sugerida = "sitio_familiar" if en_terreno else "otra_vivienda"
        if sugerida == "otra_vivienda":
            resumen = "Comenzar por revisar alternativas de vivienda independiente."
            resumen_vecino = "Te sugerimos partir por buscar otra vivienda para tu familia."
        elif sitio == "propio":
            resumen = "Comenzar por el terreno propio para explorar la construcción en sitio propio."
            resumen_vecino = "Te sugerimos partir por tu terreno: así ves si puedes construir tu vivienda ahí."
        else:
            resumen = "Comenzar por el sitio familiar para explorar mantener sus redes."
            resumen_vecino = "Te sugerimos partir por el terreno de tu familia: así ves si puedes seguir cerca de tu gente y de tu barrio."
    if rural and sugerida in ("sitio_familiar", "mejorar"):
        resumen += " Zona rural: revisar el DS 10 (habitabilidad rural) con una Entidad de Gestión Rural."
        resumen_vecino += " Como vives en zona rural, pregunta por " + DS10_VECINO + "."
    evaluacion = {"version": VERSION, "situacion": s, "rutas": rutas, "sugerida": sugerida,
                  "resumen": resumen, "aviso": AVISO,
                  "vecino": {"resumen": resumen_vecino, "aviso": AVISO_VECINO}}
    # Identifica exactamente los datos, razones, requisitos y fuentes que vio quien revisó,
    # y también las palabras con que se le explicó a la familia.
    contenido = json.dumps(evaluacion, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    evaluacion["id"] = hashlib.sha256(contenido.encode("utf-8")).hexdigest()
    return evaluacion
