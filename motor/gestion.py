"""Trabajo municipal verificable. Registra revisión humana, nunca adjudica subsidios."""
from copy import deepcopy
from hashlib import sha256

ESTADOS = {
    'por_revisar': 'Por revisar', 'esperando_antecedentes': 'Esperando antecedentes',
    'esperando_evaluacion': 'Evaluación técnica pendiente', 'por_orientar': 'Listo para orientar',
    'revisar_alternativa': 'Revisar alternativa', 'orientado': 'Orientado',
    'derivado': 'Derivado', 'cerrado': 'Cerrado',
}
ACCIONES = {'guardar', 'pedir_antecedentes', 'solicitar_evaluacion', 'orientar', 'derivar'}


def verificaciones(ruta, guardadas=None):
    anteriores = {v['id']: v for v in guardadas or []}
    resultado = []
    for texto in ruta['pendientes']:
        identificador = sha256((ruta['id'] + ':' + texto).encode()).hexdigest()[:16]
        anterior = anteriores.get(identificador, {})
        resultado.append({'id': identificador, 'texto': texto,
                          'estado': anterior.get('estado', 'pendiente'),
                          'evidencia': anterior.get('evidencia', '')})
    return resultado


def vista(caso, evaluacion):
    g = caso.get('gestion') or {}
    vigente = g.get('evaluacion_id') == evaluacion['id'] and not g.get('desactualizada')
    opciones = {r['id']: verificaciones(r, g.get('verificaciones') if vigente and g.get('ruta_id') == r['id'] else [])
                for r in evaluacion['rutas'] if r['estado'] != 'no_aplica'}
    ruta_id = g.get('ruta_id') if vigente else (caso.get('orientacion') or {}).get('ruta_id') or evaluacion.get('sugerida')
    checks = opciones.get(ruta_id, [])
    desfavorables = [v for v in checks if v['estado'] == 'no_confirmado']
    pendientes = [v for v in checks if v['estado'] == 'pendiente']
    estado = 'por_revisar'
    if vigente:
        accion = g.get('accion_pendiente') if g['accion'] == 'guardar' else g['accion']
        if desfavorables:
            estado = 'revisar_alternativa'
        elif accion == 'derivar':
            estado = 'derivado'
        elif accion == 'orientar':
            estado = 'orientado'
        elif checks and not pendientes:
            estado = 'por_orientar'
        elif accion == 'pedir_antecedentes':
            estado = 'esperando_antecedentes'
        elif accion == 'solicitar_evaluacion':
            estado = 'esperando_evaluacion'
    elif caso.get('orientacion') and not caso.get('orientacion_desactualizada'):
        estado = 'orientado'
    if caso.get('estado') == 'cerrado':
        estado = 'cerrado'
    bloqueo = (desfavorables or pendientes or [{}])[0].get('texto')
    ruta = next((r for r in evaluacion['rutas'] if r['id'] == ruta_id), None)
    paso = g.get('siguiente_paso') if vigente and estado not in ('por_orientar','revisar_alternativa') else None
    if not paso:
        paso = ('Revisar antecedentes y registrar la orientación con la familia.' if estado == 'por_orientar'
                else 'Revisar el antecedente desfavorable y evaluar otra alternativa con la familia.' if desfavorables
                else ruta['siguiente_paso'] if ruta else 'Precisar la necesidad con la familia.')
    return {'estado': estado, 'etiqueta': ESTADOS[estado], 'ruta_id': ruta_id, 'opciones': opciones,
            'bloqueo': bloqueo, 'pendientes': len(pendientes), 'confirmados': sum(v['estado']=='confirmado' for v in checks),
            'total': len(checks), 'siguiente_paso': paso,
            'asignado_a': g.get('asignado_a') if vigente else None,
            'aviso': 'Registro de gestión municipal: no envía solicitudes a otros organismos ni confirma elegibilidad o adjudicación.'}


def preparar(caso, evaluacion, datos, fecha):
    """Valida todo antes de persistir. Los textos libres llegan saneados por la API."""
    if not isinstance(datos.get('accion'), str) or datos['accion'] not in ACCIONES:
        raise ValueError('elige una acción de gestión válida')
    if not datos.get('responsable'):
        raise ValueError('falta quién registra la gestión')
    ruta = next((r for r in evaluacion['rutas'] if r['id'] == datos.get('ruta_id') and r['estado'] != 'no_aplica'), None)
    if not ruta:
        raise ValueError('elige una alternativa pertinente del expediente')
    entradas = datos.get('verificaciones')
    if not isinstance(entradas, list) or not all(isinstance(v, dict) for v in entradas):
        raise ValueError('las verificaciones deben ser una lista')
    esperadas = verificaciones(ruta)
    ids = [v.get('id') for v in entradas]
    if len(ids) != len(esperadas) or any(not isinstance(i, str) for i in ids) or set(ids) != {v['id'] for v in esperadas}:
        raise ValueError('las verificaciones no corresponden a la alternativa seleccionada')
    por_id = {v['id']: v for v in entradas}
    for v in esperadas:
        entrada = por_id[v['id']]
        estado, evidencia = entrada.get('estado'), entrada.get('evidencia', '')
        if estado not in ('pendiente', 'confirmado', 'no_confirmado') or not isinstance(evidencia, str):
            raise ValueError('estado de verificación no válido')
        if estado != 'pendiente' and not evidencia.strip():
            raise ValueError('indica el antecedente revisado para cada verificación resuelta')
        v.update(estado=estado, evidencia=evidencia)
    accion = datos['accion']
    if accion != 'guardar' and any(not datos.get(k) for k in ('siguiente_paso','motivo','asignado_a')):
        raise ValueError('indica motivo, responsable del siguiente paso e instrucciones para la familia')
    if accion in ('orientar','derivar') and any(v['estado']=='no_confirmado' for v in esperadas):
        raise ValueError('hay un antecedente desfavorable: revisa la alternativa antes de orientar o derivar')
    nuevo = {k: datos.get(k, '') for k in ('ruta_id','accion','responsable','asignado_a','siguiente_paso','motivo')}
    if accion == 'guardar':
        # Guardar verificaciones no publica una acción que quedó escrita pero no confirmada.
        nuevo.update(siguiente_paso='', motivo='', asignado_a='Oficina de Vivienda')
    anterior = caso.get('gestion') or {}
    if (accion == 'guardar' and anterior.get('ruta_id') == ruta['id']
            and anterior.get('evaluacion_id') == evaluacion['id'] and not anterior.get('desactualizada')):
        pendiente = anterior.get('accion_pendiente') if anterior['accion'] == 'guardar' else anterior['accion']
        if pendiente in ('pedir_antecedentes','solicitar_evaluacion'):
            nuevo['accion_pendiente'] = pendiente
            for campo in ('asignado_a','siguiente_paso','motivo'):
                nuevo[campo] = anterior.get(campo, '')
    nuevo.update(evaluacion_id=evaluacion['id'], verificaciones=esperadas, fecha=fecha,
                 revision=caso.get('revision',0)+1, evaluacion=deepcopy(evaluacion))
    return nuevo, ruta


def registrar(caso, evaluacion, gestion, ruta):
    caso['revision'] = gestion['revision']
    caso['evaluacion'] = evaluacion
    caso['gestion'] = gestion
    caso.setdefault('historial_gestion', []).append(deepcopy(gestion))
    caso['actualizado'] = gestion['fecha']
    if gestion['accion'] in ('orientar','derivar'):
        anterior = caso.get('orientacion')
        checks = gestion['verificaciones']
        o = {'decision': 'aprobada' if ruta['id']==evaluacion.get('sugerida') else 'modificada',
             'ruta': ruta['nombre'], 'ruta_id': ruta['id'], 'motivo': gestion['motivo'],
             'siguiente_paso': gestion['siguiente_paso'], 'responsable': gestion['responsable'],
             'fecha': gestion['fecha'], 'pendientes': [v['texto'] for v in checks if v['estado']!='confirmado'],
             'fuentes': ruta['fuentes'], 'evaluacion': deepcopy(evaluacion), 'evaluacion_id': evaluacion['id'],
             'version_rutas': evaluacion['version'], 'version_reglas': caso.get('version_reglas'),
             'revision': caso['revision'], 'verificaciones': deepcopy(checks)}
        historial = caso.setdefault('revisiones', [])
        if anterior and not historial:
            historial.append(anterior)
        historial.append(o)
        caso['orientacion'] = o
        caso['orientacion_desactualizada'] = False
    elif caso.get('orientacion'):
        caso['orientacion_desactualizada'] = True
    if gestion['accion'] == 'derivar':
        caso['estado'] = 'derivado'
    return caso
