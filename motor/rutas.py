"""Orientación declarativa, separada de elegibilidad y adjudicación."""
import hashlib
import json
from copy import deepcopy
from pathlib import Path

VERSION = 'rutas-2'
CATALOGO = json.loads(Path(__file__).with_name('rutas_catalogo.json').read_text(encoding='utf-8'))
OPCIONES = {
    'necesidad': ('independencia', 'mejorar', 'arriendo'),
    'tipo_mejora': ('reparar', 'ampliar', 'adaptar', 'reconstruir'),
    'sitio_familiar': ('si', 'no'),
    'prioridad': ('cuidados', 'colegio', 'trabajo', 'flexible'),
}
MEJORAS = {'reparar': 'mejoramiento', 'ampliar': 'ampliacion', 'adaptar': 'adecuacion',
           'reconstruir': 'diagnostico_reconstruccion'}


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


def _catalogo(programas):
    rutas = deepcopy(CATALOGO['rutas'])
    for ruta in rutas:
        ruta.update(estado='no_aplica', motivo='Esta alternativa responde a otra necesidad habitacional.')
        ruta['fuentes'] = [{**CATALOGO['fuentes'][f], 'consultada': CATALOGO['consultada']}
                           for f in ruta.pop('referencias')]
        grupo = ruta.pop('grupo_requisitos', None)
        ruta['programas'] = [p for p in programas if grupo and (('DS 52' in p['program']) == (grupo == 'arriendo'))]
        ruta['fuentes'].extend({'titulo': p['program'], 'url': p['source'], 'consultada': p['valid_as_of']}
                               for p in ruta['programas'])
        if ruta['programa'].startswith('DS 27'):
            ruta['pendientes'] += CATALOGO['pendientes_ds27']
            ruta['aviso_llamado'] = 'El llamado nacional 2026 consultado figura cerrado y con resultados. La oficina debe verificar futuros llamados o vías aplicables.'
        if not grupo:
            ruta['aviso_requisitos'] = 'Los requisitos de esta alternativa requieren revisión municipal y técnica; no se han validado automáticamente.'
    return rutas


def _activar(rutas, identificador, motivo, estado='por_verificar'):
    ruta = next(r for r in rutas if r['id'] == identificador)
    ruta.update(estado=estado, motivo=motivo)


def evaluar(situacion, programas):
    s = normalizar(situacion)
    rutas = _catalogo(programas)
    necesidad = s['necesidad']
    sugerida = None
    resumen = 'Falta conocer la necesidad de la familia antes de sugerir una alternativa.'
    if necesidad is None:
        for ruta in rutas:
            ruta.update(estado='requiere_datos', motivo='Primero debemos conocer la necesidad de la familia.')
    elif necesidad == 'mejorar':
        sugerida = MEJORAS.get(s['tipo_mejora'])
        if sugerida:
            diagnostico = sugerida == 'diagnostico_reconstruccion'
            _activar(rutas, sugerida,
                     'La familia declara daños graves: primero se necesita un diagnóstico técnico para determinar la solución.'
                     if diagnostico else 'Responde a la mejora que la familia declaró necesitar en su vivienda actual.',
                     'requiere_datos' if diagnostico else 'por_verificar')
            resumen = 'Comenzar por un diagnóstico técnico; todavía no se determina un programa.' if diagnostico else 'Comenzar por revisar la mejora solicitada en la vivienda actual.'
        else:
            for identificador in ('mejoramiento', 'ampliacion', 'adecuacion'):
                _activar(rutas, identificador, 'Falta precisar qué cambio necesita la vivienda con la familia.', 'requiere_datos')
            resumen = 'Hay alternativas de mejoramiento, ampliación y adecuación. La oficina debe precisar la necesidad antes de recomendar una.'
    elif necesidad == 'arriendo':
        sugerida = 'arriendo'
        _activar(rutas, sugerida, 'Responde al apoyo para arrendar declarado por la familia.')
        resumen = 'Comenzar por revisar apoyo de arriendo.'
    else:
        if s['sitio_familiar'] != 'no':
            _activar(rutas, 'sitio_familiar', 'Declaró un posible sitio familiar; permite explorar mantener sus redes.'
                     if s['sitio_familiar'] == 'si' else 'Falta confirmar si existe un sitio familiar.',
                     'por_verificar' if s['sitio_familiar'] == 'si' else 'requiere_datos')
        _activar(rutas, 'otra_vivienda', 'Permite explorar una vivienda existente independiente; faltan oferta y ubicación aceptable.')
        _activar(rutas, 'proyecto_nuevo', 'Permite explorar un proyecto colectivo; todavía no se ha identificado uno disponible.')
        _activar(rutas, 'arriendo', 'Podría ser un apoyo temporal si la familia acepta arrendar; no entrega una vivienda propia.')
        sugerida = 'sitio_familiar' if s['sitio_familiar'] == 'si' and s['prioridad'] in ('cuidados', 'colegio', 'trabajo') else 'otra_vivienda'
        resumen = 'Comenzar por el sitio familiar para explorar mantener sus redes.' if sugerida == 'sitio_familiar' else 'Comenzar por revisar alternativas de vivienda independiente.'
    activas = [r['id'] for r in rutas if r['estado'] != 'no_aplica'] if necesidad else []
    destacadas = ([sugerida] + [r for r in activas if r != sugerida])[:3] if sugerida else activas[:3]
    evaluacion = {'version': VERSION, 'situacion': s, 'rutas': rutas, 'sugerida': sugerida,
                  'destacadas': destacadas, 'resumen': resumen,
                  'aviso': 'Orientación preliminar basada en lo declarado. La oficina debe revisarla: no acredita elegibilidad, disponibilidad ni adjudica un subsidio.'}
    contenido = json.dumps(evaluacion, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    evaluacion['id'] = hashlib.sha256(contenido.encode('utf-8')).hexdigest()
    return evaluacion
