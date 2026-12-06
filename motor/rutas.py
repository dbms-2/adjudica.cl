"""Orientación declarativa, separada de elegibilidad y adjudicación; no adjudica ni acredita factibilidad.

Política de orientación del MVP, versionada y separada de los requisitos de rules.py.
Las fuentes describen las alternativas, no validan esta política de priorización.

El catálogo de alternativas vive en `rutas_catalogo.json` (nombre, programa, pendientes, fuentes, modalidades).
Aquí se decide cuáles corresponden a lo declarado y se suman las variantes que dependen del caso: la zona
(rural o urbana), el terreno propio («propio») frente al de un familiar («si») y los programas ya evaluados.

Cada texto existe dos veces: el técnico, para la oficina (`motivo`, `pendientes`, `resumen`…), y el
mismo contenido en «tú» y sin jerga para la familia (bloques `vecino`). Los dos entran al `id`:
el expediente guarda tanto lo que revisó la oficina como lo que se le dijo a la familia.

Versiones. "rutas-1": tres rutas, sin bloques `vecino` (quien muestre ese expediente cae al texto técnico).
"rutas-2": tres rutas con `vecino`, sin zona (en otra rama se llamó "rutas-2" a un catálogo de ocho alternativas
sin `vecino`: por eso esta versión salta a la 4). "rutas-3": cuarta ruta `mejorar`, zona y terreno propio.
"rutas-4": catálogo unificado: las cuatro anteriores más proyecto en terreno nuevo, reparación, ampliación,
adecuación y diagnóstico de daños graves, con `tipo_mejora`, `programa`, `destacadas` y `vecino` en todas.
Los expedientes guardados con una versión anterior no se recalculan: se muestran y se orientan con su contenido
y su `id` originales, hasta que la oficina pida explícitamente actualizar sus alternativas.
"""
import hashlib
import json
from copy import deepcopy
from pathlib import Path

VERSION = "rutas-4"
CATALOGO = json.loads(Path(__file__).with_name('rutas_catalogo.json').read_text(encoding='utf-8'))
RUTAS = tuple(r['id'] for r in CATALOGO['rutas'])
OPCIONES = {
    'necesidad': ('independencia', 'mejorar', 'arriendo'),
    'tipo_mejora': ('reparar', 'ampliar', 'adaptar', 'reconstruir'),
    'sitio_familiar': ('propio', 'si', 'no'),   # «propio»: terreno de quien postula; «si»: de un familiar
    'zona': ('rural', 'urbana'),
    'prioridad': ('cuidados', 'colegio', 'trabajo', 'flexible'),
}
MEJORAS = {'reparar': 'mejoramiento', 'ampliar': 'ampliacion', 'adaptar': 'adecuacion',
           'reconstruir': 'diagnostico_reconstruccion'}
ESPECIFICAS = ('mejoramiento', 'ampliacion', 'adecuacion')   # alternativas del DS 27 según el tipo de mejora
# Grupo de requisitos y de llamados de cada ruta: el campo `ruta` de rules.PROGRAMS y de llamados.json.
GRUPOS = {r['id']: r.get('grupo_requisitos') or r['id'] for r in CATALOGO['rutas']}

CA = "https://www.chileatiende.gob.cl/fichas/"
# Fuentes fijas de las variantes por zona: se citan aunque no haya llegado ningún programa evaluado.
FUENTE_DS27 = {"titulo": "ChileAtiende · DS 27, mejoramiento y ampliación de la vivienda", "url": CA + "5180",
               "consultada": "2026-11-03"}
FUENTE_DS10_MEJORAR = {"titulo": "ChileAtiende · DS 10, habitabilidad rural: mejoramiento y ampliación de vivienda existente",
                       "url": CA + "111261", "consultada": "2026-11-11"}
FUENTE_DS10_SITIO = {"titulo": "ChileAtiende · DS 10, habitabilidad rural: construcción en sitio del residente",
                     "url": CA + "83930", "consultada": "2026-11-09"}

LLAMADO = "llamado (el período en que se puede postular)"
AVISO = "Orientación preliminar basada en lo declarado. La oficina debe revisarla: no acredita elegibilidad, disponibilidad ni adjudica un subsidio."
AVISO_VECINO = ("Esta es una orientación preliminar, hecha solo con lo que nos contaste. La Oficina de Vivienda tiene que revisarla. "
                "No confirma que cumplas los requisitos ni que haya viviendas o cupos disponibles, y no entrega un subsidio.")
# Lo mismo, dicho a la familia: cada sigla o nombre de programa va con su explicación entre paréntesis.
DS10_VECINO = "el programa de Habitabilidad Rural (se conoce como DS 10 y es para el campo y las localidades pequeñas)"
EGR_VECINO = ("Entidad de Gestión Rural (una organización que arma y presenta tu proyecto; "
              "le paga el Ministerio de Vivienda, no tú)")
OTRA_NECESIDAD = 'Esta alternativa responde a otra necesidad habitacional.'
OTRA_NECESIDAD_VECINO = 'Este camino es para otra necesidad, así que no va con tu caso.'

# Pendientes de mejorar o ampliar según la zona (técnico, para la familia).
MEJORAR_RURAL = (
    ["Acreditar la disponibilidad de la vivienda y que es objeto del DS 10 (p. ej. vivienda social con avalúo fiscal "
     "de hasta 500 UF, o construida o comprada con subsidio).",
     "Definir la obra (mejoramiento o ampliación) y el ahorro mínimo según el tramo del RSH.",
     "Pedir al SERVIU o a la SEREMI el listado de Entidades de Gestión Rural y verificar el llamado vigente del DS 10."],
    ["Mostrar con documentos que puedes disponer de la vivienda (por ejemplo, que es tuya) y que es de las que cubre el programa. "
     "La oficina te dice cuáles son.",
     "Decidir con la oficina si necesitas arreglar o ampliar la vivienda. El ahorro mínimo depende de tu tramo del "
     "Registro Social de Hogares.",
     "Pedir al Servicio de Vivienda y Urbanización (SERVIU) la lista de entidades de gestión rural (las organizaciones "
     "que arman y presentan tu proyecto; les paga el Ministerio de Vivienda, no tú) y revisar si hay un " + LLAMADO + " abierto."])
MEJORAR_URBANA = (
    ["Acreditar que es propietario o asignatario de la vivienda y que esta es objeto del programa (avalúo fiscal, "
     "origen con subsidio o construcción del SERVIU).",
     "Definir la obra (mejoramiento, ampliación o adecuación) y el ahorro mínimo que exige.",
     "Contar con una entidad patrocinante, verificar el llamado vigente del DS 27 y el permiso de la DOM si la obra lo requiere."],
    ["Mostrar con documentos que la vivienda es tuya o que te fue asignada, y que es de las que cubre el programa. "
     "La oficina te dice cuáles son.",
     "Decidir con la oficina qué obra necesitas: arreglar, ampliar o adaptar la vivienda. Cada una pide un ahorro mínimo distinto.",
     "Buscar una entidad patrocinante (la organización que arma y presenta el proyecto) y revisar si hay un " + LLAMADO +
     " abierto. Algunas obras necesitan un permiso de la Dirección de Obras Municipales (DOM)."])
CONFIRMAR_ZONA = ("Confirmar la zona: en zonas rurales y localidades de hasta 5.000 habitantes corresponde el DS 10, no el DS 27.",
                  "Contarnos si vives en el campo o en una localidad pequeña (de hasta 5.000 habitantes). "
                  "Ahí corresponde otro programa: " + DS10_VECINO + ".")
DS10_EN_VEZ_DE_DS27 = (
    "Zona rural: corresponde revisar el DS 10 (mejoramiento y ampliación de vivienda existente), que se postula con una "
    "Entidad de Gestión Rural, en vez del DS 27.",
    "Como vives en zona rural, preguntar por " + DS10_VECINO + ". Se postula con una " + EGR_VECINO + ".")


def normalizar(situacion):
    if situacion is None:
        situacion = {}
    if not isinstance(situacion, dict):
        raise ValueError('la situación del hogar debe ser un objeto')
    salida = {}
    for campo, opciones in OPCIONES.items():
        valor = situacion.get(campo)
        if valor is not None and (not isinstance(valor, str) or valor not in opciones):
            raise ValueError('valor no válido para ' + campo)
        salida[campo] = valor
    if salida['necesidad'] != 'independencia':
        salida['sitio_familiar'] = None
    if salida['necesidad'] != 'mejorar':
        salida['tipo_mejora'] = None
    return salida


def grupo(ruta_id):
    """Grupo de requisitos y de llamados de una ruta. Una ruta desconocida (expediente antiguo) es su propio grupo."""
    return GRUPOS.get(ruta_id, ruta_id)


def _programas(programas, grupo_requisitos):
    """Programas de un grupo. Los resultados anteriores a «rutas-3» no traen `ruta`: se deduce del nombre."""
    def de(p):
        return p.get("ruta") or ("arriendo" if "DS 52" in p["program"] else "otra_vivienda")
    return [p for p in programas if de(p) == grupo_requisitos]


def _fuentes(fijas, programas):
    fuentes = list(fijas) + [{"titulo": p["program"], "url": p["source"], "consultada": p["valid_as_of"]}
                             for p in programas]
    vistas = set()
    return [f for f in fuentes if not (f["url"] in vistas or vistas.add(f["url"]))]


def _catalogo(programas, tipo_mejora):
    """Las alternativas del catálogo, todas «para otra necesidad» hasta que `evaluar` active las que corresponden.
    Los programas de mejoramiento ya evaluados van a la alternativa que la familia precisó (reparar, ampliar o
    adaptar); si no la precisó, a la ruta general `mejorar`. Cada programa queda en una sola ruta."""
    rutas = deepcopy(CATALOGO['rutas'])
    destino_mejora = MEJORAS.get(tipo_mejora) if MEJORAS.get(tipo_mejora) in ESPECIFICAS else 'mejorar'
    for ruta in rutas:
        ruta.update(estado='no_aplica', motivo=OTRA_NECESIDAD)
        ruta['vecino']['motivo'] = OTRA_NECESIDAD_VECINO
        fijas = [{**CATALOGO['fuentes'][f], 'consultada': CATALOGO['consultada']} for f in ruta.pop('referencias')]
        grupo_requisitos = ruta.pop('grupo_requisitos', None)
        propios = grupo_requisitos and (grupo_requisitos != 'mejorar' or ruta['id'] == destino_mejora)
        ruta['programas'] = _programas(programas, grupo_requisitos) if propios else []
        ruta['fuentes'] = _fuentes(fijas, ruta['programas'])
        if ruta['id'] in ESPECIFICAS:
            ruta['pendientes'] += CATALOGO['pendientes_ds27']
            ruta['vecino']['pendientes'] += CATALOGO['pendientes_ds27_vecino']
            ruta['aviso_llamado'] = CATALOGO['aviso_llamado_ds27']
            ruta['vecino']['aviso_llamado'] = CATALOGO['aviso_llamado_ds27_vecino']
        if not ruta['programas'] and grupo_requisitos not in ('otra_vivienda', 'arriendo'):
            ruta['aviso_requisitos'] = CATALOGO['aviso_requisitos']
    return rutas


def _activar(rutas, identificador, motivo, motivo_vecino, estado='por_verificar'):
    ruta = next(r for r in rutas if r['id'] == identificador)
    ruta.update(estado=estado, motivo=motivo)
    ruta['vecino']['motivo'] = motivo_vecino
    return ruta


def _sitio(ruta, estado, sitio, necesidad, rural):
    """Variantes del terreno: a nombre de quien postula («propio») o de un familiar («si»), y la zona rural."""
    propio, hay = sitio == "propio", sitio in ("propio", "si")
    ruta['estado'] = estado
    ruta['motivo'] = ("Declaró un terreno a su nombre; permite explorar la construcción en sitio propio." if propio
                      else "Declaró un posible sitio familiar; permite explorar mantener sus redes." if hay
                      else "Falta confirmar si existe un terreno propio o de un familiar." if estado == "requiere_datos"
                      else "No corresponde a la necesidad o al terreno declarado.")
    v = ruta['vecino']
    v['motivo'] = (
        "Nos contaste que tienes un terreno a tu nombre. Con este camino puedes ver si se puede construir tu vivienda ahí."
        if propio else
        "Nos contaste que tu familia tiene un terreno donde quizás se pueda construir. Con este camino puedes ver cómo seguir cerca de tu gente y de tu barrio."
        if hay else "Nos falta saber si tú o tu familia tienen un terreno donde se pueda construir."
        if estado == "requiere_datos" else "Nos dijiste que ni tú ni tu familia tienen un terreno, así que este camino no va con tu caso."
        if sitio == "no" else "Nos dijiste que buscas ayuda para pagar un arriendo, así que este camino no va con tu caso."
        if necesidad == "arriendo" else OTRA_NECESIDAD_VECINO)
    v['nombre'] = ("Construir en tu terreno" if propio else "Construir en el terreno de tu familia" if hay else v['nombre'])
    if propio:
        ruta['nombre'] = "Evaluar construcción en sitio propio"
        ruta['pendientes'][0] = "Acreditar el dominio del terreno a nombre de quien postula."
        v['pendientes'][0] = "Mostrar con documentos que el terreno está a tu nombre."
    if rural:
        ruta['fuentes'] = _fuentes(ruta['fuentes'] + [FUENTE_DS10_SITIO], [])
        if hay:
            ruta['motivo'] += " En zona rural puede corresponder el DS 10 (construcción en sitio del residente), con una Entidad de Gestión Rural."
            v['motivo'] += " Como vives en zona rural, también puedes preguntar por " + DS10_VECINO + "."
        ruta['pendientes'].append("Zona rural: revisar también el DS 10 (construcción en sitio del residente), que se postula con una "
                                  "Entidad de Gestión Rural; el SERVIU indica cuál de las 13 formas de acreditar el terreno corresponde.")
        v['pendientes'].append(
            "Como vives en zona rural, preguntar también por " + DS10_VECINO + ". Se postula con una " + EGR_VECINO + ". "
            "El Servicio de Vivienda y Urbanización (SERVIU) te dice con qué documento mostrar que puedes usar el terreno.")


def _mejorar(ruta, estado, zona, necesidad, precisada):
    """La ruta general de mejorar o ampliar: DS 27 en zona urbana, DS 10 en zona rural."""
    rural = zona == "rural"
    if precisada:
        motivo = "La familia ya precisó la mejora: se revisa en la alternativa específica."
        motivo_vecino = "Ya nos dijiste qué cambio necesita tu vivienda. Revisa el camino que te sugerimos para eso."
    elif necesidad == "mejorar":
        motivo = "Responde a la necesidad declarada de mejorar o ampliar la vivienda."
        motivo_vecino = "Es lo que nos dijiste que necesitas: mejorar o ampliar tu vivienda."
    elif estado == "por_verificar":
        motivo = "No es la necesidad declarada, pero declaró vivienda propia; mejorarla o ampliarla puede ser una alternativa."
        motivo_vecino = "No es lo que nos pediste, pero nos contaste que tienes una vivienda. Mejorarla o ampliarla puede ser otra opción."
    elif necesidad is None:
        motivo, motivo_vecino = "Falta conocer la necesidad de la familia.", "Nos falta saber qué necesita tu familia."
    else:
        motivo = "No corresponde a la necesidad declarada."
        motivo_vecino = "Nos dijiste que buscas otra cosa, así que este camino no va con tu caso."
    if rural and estado == "por_verificar":
        motivo += (" En zona rural corresponde el DS 10 (mejoramiento y ampliación de vivienda existente), "
                   "con una Entidad de Gestión Rural.")
        motivo_vecino += " Como vives en zona rural, te corresponde preguntar por " + DS10_VECINO + "."
    pendientes, pendientes_vecino = (list(x) for x in (MEJORAR_RURAL if rural else MEJORAR_URBANA))
    if zona is None:
        pendientes.append(CONFIRMAR_ZONA[0])
        pendientes_vecino.append(CONFIRMAR_ZONA[1])
    ruta.update(estado=estado, motivo=motivo, pendientes=pendientes,
                programa="DS 10 · Habitabilidad rural" if rural else "DS 27 · Proyectos para la vivienda" if zona else ruta['programa'],
                fuentes=_fuentes([FUENTE_DS10_MEJORAR if rural else FUENTE_DS27], ruta['programas']))
    ruta['vecino'].update(motivo=motivo_vecino, pendientes=pendientes_vecino)
    ruta.pop('aviso_requisitos', None)
    if not ruta['programas']:
        ruta['aviso_requisitos'] = CATALOGO['aviso_requisitos']


def _zona_en_especificas(rutas, zona):
    """Reparar, ampliar y adaptar son del DS 27; en zona rural corresponde el DS 10 y, sin zona, hay que confirmarla."""
    if zona == "urbana":
        return
    for ruta in rutas:
        if ruta['id'] not in ESPECIFICAS:
            continue
        tecnico, vecino = DS10_EN_VEZ_DE_DS27 if zona == "rural" else CONFIRMAR_ZONA
        ruta['pendientes'].append(tecnico)
        ruta['vecino']['pendientes'].append(vecino)
        if zona == "rural":
            ruta['programa'] = "DS 10 · Habitabilidad rural (en zona rural, en vez del DS 27)"
            ruta['fuentes'] = _fuentes(ruta['fuentes'] + [FUENTE_DS10_MEJORAR], [])
            ruta.pop('aviso_llamado', None)          # el aviso habla del llamado nacional del DS 27
            ruta['vecino'].pop('aviso_llamado', None)


# Lo que la familia precisó, dicho a la oficina y a la familia.
MEJORA_VECINO = {'mejoramiento': 'reparar tu vivienda', 'ampliacion': 'ampliar tu vivienda',
                 'adecuacion': 'adaptar tu vivienda para moverse con más facilidad'}


def evaluar(situacion, programas):
    s = normalizar(situacion)
    necesidad, sitio, rural = s['necesidad'], s['sitio_familiar'], s['zona'] == 'rural'
    rutas = _catalogo(programas, s['tipo_mejora'])
    por_id = {r['id']: r for r in rutas}
    mejora = por_id['mejorar']['programas'] or any(por_id[k]['programas'] for k in ESPECIFICAS)
    sugerida = None
    resumen = 'Falta conocer la necesidad de la familia antes de sugerir una alternativa.'
    resumen_vecino = 'Nos falta saber qué necesita tu familia para sugerirte por dónde partir.'
    # Terreno: aplica solo a quien busca una vivienda independiente y no dijo que no hay terreno.
    sitio_estado = ('requiere_datos' if necesidad is None or (necesidad == 'independencia' and sitio is None)
                    else 'por_verificar' if necesidad == 'independencia' and sitio != 'no' else 'no_aplica')
    _sitio(por_id['sitio_familiar'], sitio_estado, sitio, necesidad, rural)
    especifica = MEJORAS.get(s['tipo_mejora'])
    # Mejorar aplica si es la necesidad declarada y aún no se precisó la obra; también queda abierta como
    # alternativa para quien declaró vivienda propia (solo entonces llegan programas de mejoramiento evaluados).
    mejorar_estado = ('requiere_datos' if necesidad is None else 'no_aplica' if especifica
                      else 'por_verificar' if necesidad == 'mejorar' or mejora else 'no_aplica')
    _mejorar(por_id['mejorar'], mejorar_estado, s['zona'], necesidad, bool(especifica))
    _zona_en_especificas(rutas, s['zona'])
    if necesidad is None:
        for ruta in rutas:
            ruta['estado'] = 'requiere_datos'
            if ruta['id'] != 'sitio_familiar':
                ruta['motivo'] = 'Primero debemos conocer la necesidad de la familia.'
                ruta['vecino']['motivo'] = 'Nos falta saber qué necesita tu familia.'
    elif necesidad == 'mejorar':
        sugerida = especifica or 'mejorar'
        if especifica == 'diagnostico_reconstruccion':
            _activar(rutas, sugerida,
                     'La familia declara daños graves: primero se necesita un diagnóstico técnico para determinar la solución.',
                     'Nos contaste que tu vivienda tiene daños graves. Primero un técnico tiene que revisarla para saber qué solución corresponde.',
                     'requiere_datos')
            resumen = 'Comenzar por un diagnóstico técnico; todavía no se determina un programa.'
            resumen_vecino = 'Te sugerimos partir por una revisión técnica de tu vivienda. Todavía no sabemos qué programa te corresponde.'
        elif especifica:
            _activar(rutas, sugerida, 'Responde a la mejora que la familia declaró necesitar en su vivienda actual.',
                     'Es lo que nos dijiste que necesitas: ' + MEJORA_VECINO[sugerida] + '.')
            resumen = 'Comenzar por revisar la mejora solicitada en la vivienda actual.'
            resumen_vecino = 'Te sugerimos partir por ' + MEJORA_VECINO[sugerida] + ', porque es lo que nos dijiste que necesitas.'
        else:
            for identificador in ESPECIFICAS:
                _activar(rutas, identificador, 'Falta precisar qué cambio necesita la vivienda con la familia.',
                         'Nos falta saber qué cambio necesita tu vivienda. La oficina te ayuda a verlo.', 'requiere_datos')
            resumen = ('Comenzar por revisar el mejoramiento o la ampliación de la vivienda, según la necesidad declarada. '
                       'Hay alternativas de mejoramiento, ampliación y adecuación: la oficina debe precisar la obra antes de recomendar una.')
            resumen_vecino = ('Te sugerimos partir por mejorar o ampliar tu vivienda, porque es lo que nos dijiste que necesitas. '
                              'La oficina te ayuda a ver si necesitas reparar, ampliar o adaptar.')
    elif necesidad == 'arriendo':
        sugerida = 'arriendo'
        _activar(rutas, sugerida, 'Responde al apoyo para arrendar declarado por la familia.',
                 'Es lo que nos dijiste que necesitas: ayuda para pagar un arriendo.')
        resumen = 'Comenzar por revisar apoyo de arriendo, según la necesidad declarada.'
        resumen_vecino = 'Te sugerimos partir por la ayuda para pagar un arriendo, porque es lo que nos dijiste que necesitas.'
    else:
        _activar(rutas, 'otra_vivienda', 'Permite explorar una vivienda existente independiente; faltan oferta y ubicación aceptable.',
                 'Puede servirte para tener una vivienda independiente. Todavía falta ver dónde quedaría y qué viviendas hay.')
        _activar(rutas, 'proyecto_nuevo', 'Permite explorar un proyecto colectivo; todavía no se ha identificado uno disponible.',
                 'Con este camino puedes ver si hay un proyecto de viviendas nuevas al que sumarte con otras familias. '
                 'Todavía no sabemos si hay uno disponible.')
        _activar(rutas, 'arriendo', 'Podría ser un apoyo temporal si la familia acepta arrendar; no entrega una vivienda propia.',
                 'Puede ser una ayuda por un tiempo, si tu familia quiere arrendar. No te da una vivienda propia.')
        # Con terreno a su nombre, construir ahí es el punto de partida. Con terreno de un familiar,
        # solo si la familia priorizó mantener su red (cuidados, colegio, trabajo).
        en_terreno = sitio == 'propio' or (sitio == 'si' and s['prioridad'] in ('cuidados', 'colegio', 'trabajo'))
        sugerida = 'sitio_familiar' if en_terreno else 'otra_vivienda'
        if sugerida == 'otra_vivienda':
            resumen = 'Comenzar por revisar alternativas de vivienda independiente.'
            resumen_vecino = 'Te sugerimos partir por buscar otra vivienda para tu familia.'
        elif sitio == 'propio':
            resumen = 'Comenzar por el terreno propio para explorar la construcción en sitio propio.'
            resumen_vecino = 'Te sugerimos partir por tu terreno: así ves si puedes construir tu vivienda ahí.'
        else:
            resumen = 'Comenzar por el sitio familiar para explorar mantener sus redes.'
            resumen_vecino = 'Te sugerimos partir por el terreno de tu familia: así ves si puedes seguir cerca de tu gente y de tu barrio.'
    if rural and sugerida in ('sitio_familiar', 'mejorar') + ESPECIFICAS:
        resumen += ' Zona rural: revisar el DS 10 (habitabilidad rural) con una Entidad de Gestión Rural.'
        resumen_vecino += ' Como vives en zona rural, pregunta por ' + DS10_VECINO + '.'
    activas = [r['id'] for r in rutas if r['estado'] != 'no_aplica'] if necesidad else []
    destacadas = ([sugerida] + [r for r in activas if r != sugerida])[:3] if sugerida else activas[:3]
    evaluacion = {'version': VERSION, 'situacion': s, 'rutas': rutas, 'sugerida': sugerida,
                  'destacadas': destacadas, 'resumen': resumen, 'aviso': AVISO,
                  'vecino': {'resumen': resumen_vecino, 'aviso': AVISO_VECINO}}
    # Identifica exactamente los datos, razones, requisitos y fuentes que vio quien revisó,
    # y también las palabras con que se le explicó a la familia.
    contenido = json.dumps(evaluacion, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    evaluacion['id'] = hashlib.sha256(contenido.encode('utf-8')).hexdigest()
    return evaluacion
