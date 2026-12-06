"""Pruebas de API aisladas: nunca leen o modifican la bandeja real ni llaman modelos."""
import os
os.environ['DEMO_NO_ENV'] = '1'
for key in ('LLM_API_KEY', 'INKLING_API_KEY', 'VELUM_API_KEY', 'MISTRAL_API_KEY', 'ELEVENLABS_API_KEY'):
    os.environ.pop(key, None)
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from fastapi.testclient import TestClient
import server
from ayuda import entrar_oficina

HOGAR = {'age':34, 'family_size':3, 'rsh_percent':40, 'savings_uf':12,
         'savings_account_months':14, 'monthly_income_uf':14, 'owns_home':False}
SITUACION = {'necesidad':'independencia', 'sitio_familiar':'si', 'prioridad':'cuidados', 'tipo_mejora':None}


class CasosRutasTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original = server.CASOS
        server.CASOS = Path(self.tmp.name) / 'casos.json'
        self.client = TestClient(server.app)
        entrar_oficina(self.client)  # la bandeja exige la sesión del funcionario

    def tearDown(self):
        self.client.close()
        server.CASOS = self.original
        self.tmp.cleanup()

    def crear(self, situacion=SITUACION, hogar=HOGAR):
        r = self.client.post('/api/casos', json={'cut':'13127', 'hogar':hogar, 'situacion':situacion,
            'contacto':{'nombre':'Familia ficticia', 'telefono':'900000000'}, 'autoriza':True})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()['codigo']

    def caso(self):
        return self.client.get('/api/casos?cut=13127').json()['casos'][0]

    def decision(self, c, **cambios):
        return dict({'cut':'13127', 'decision':'aprobada', 'ruta_id':'sitio_familiar',
            'evaluacion_id':c['evaluacion']['id'], 'revision':c.get('revision',0),
            'motivo':'Prioridad declarada de mantener su red de cuidados.',
            'siguiente_paso':'Revisar antecedentes del terreno.', 'responsable':'Funcionaria demo'}, **cambios)

    def orientar(self, codigo, data):
        return self.client.post(f'/api/casos/{codigo}/orientacion', json=data)

    def test_chequeo_separa_requisitos_de_necesidad(self):
        a = self.client.post('/api/chequeo', json={**HOGAR,'situacion':SITUACION}).json()
        b = self.client.post('/api/chequeo', json={**HOGAR,'situacion':{'necesidad':'arriendo'}}).json()
        # el terreno declarado suma el programa para construir en él; los seis de compra y arriendo no cambian
        self.assertEqual([p for p in a['programas'] if p['ruta'] != 'sitio_familiar'], b['programas'])
        self.assertEqual([p['key'] for p in a['programas'] if p['ruta'] == 'sitio_familiar'], ['ds49_sitio_propio'])
        self.assertNotEqual(a['evaluacion']['sugerida'], b['evaluacion']['sugerida'])

    def test_expediente_persiste_y_consulta_no_expone_contacto(self):
        codigo = self.crear()
        c = self.caso()
        self.assertEqual(c['situacion'], {**SITUACION, 'zona': None})
        self.assertEqual(server.leer_casos()[0]['evaluacion'], c['evaluacion'])
        self.assertEqual(self.orientar(codigo, self.decision(c)).status_code, 200)
        r = self.client.post(f'/api/casos/{codigo}/consulta', json={'telefono4':'0000'}).json()
        self.assertEqual(r['orientacion']['ruta_id'], 'sitio_familiar')
        self.assertTrue(r['orientacion']['pendientes'])
        self.assertFalse(set(r) & {'contacto','notas','revisiones'})

    def test_evaluacion_vista_por_vecino_es_la_misma_que_recibe_la_oficina(self):
        previa = self.client.post('/api/chequeo', json={**HOGAR,'situacion':SITUACION}).json()
        self.crear()
        self.assertEqual(previa['evaluacion'], self.caso()['evaluacion'])

    def test_evidencia_persistida_no_se_recalcula_al_cambiar_el_motor(self):
        codigo = self.crear(); c = self.caso()
        with patch.object(server.rutas, 'evaluar', side_effect=AssertionError('No recalcular')):
            r = self.orientar(codigo,self.decision(c))
            self.assertEqual(r.status_code,200)
            self.assertEqual(r.json()['orientacion']['evaluacion'],c['evaluacion'])

    def test_revisar_caso_legacy_conserva_la_orientacion_anterior(self):
        codigo = self.crear(); casos = server.leer_casos()
        anterior = {'decision':'aprobada','ruta':'DS49','motivo':'Registro previo',
                    'siguiente_paso':'Llamar el lunes','responsable':'Oficina','fecha':'2026-12-01T10:00'}
        casos[0]['orientacion'] = anterior
        server.guardar_casos(casos)
        self.assertEqual(self.orientar(codigo,self.decision(self.caso())).status_code,200)
        self.assertEqual(server.leer_casos()[0]['revisiones'][0],anterior)

    def test_mejoramiento_no_fuerza_una_ruta_y_exige_datos_de_revision(self):
        codigo = self.crear({'necesidad':'mejorar'}); c = self.caso()
        self.assertEqual(c['evaluacion']['sugerida'], 'mejorar')
        for ruta in ['sitio_familiar','otra_vivienda','arriendo']:
            self.assertEqual(self.orientar(codigo,self.decision(c,ruta_id=ruta,decision='modificada')).status_code,400)
        for campo in ['responsable','siguiente_paso']:
            self.assertEqual(self.orientar(codigo,self.decision(c,**{campo:' '})).status_code,400)

    def test_rechaza_ruta_vacia_inexistente_y_evaluacion_ajena(self):
        codigo = self.crear(); c = self.caso()
        for cambios in [{'ruta_id':''}, {'ruta_id':'invento'}, {'evaluacion_id':'otra'}, {'motivo':' '}, {'revision':99}]:
            with self.subTest(cambios=cambios):
                self.assertIn(self.orientar(codigo, self.decision(c,**cambios)).status_code, (400,409))
        self.assertNotIn('orientacion', self.caso())

    def test_no_aprueba_sitio_declarado_inexistente(self):
        codigo = self.crear(dict(SITUACION,sitio_familiar='no')); c = self.caso()
        self.assertEqual(self.orientar(codigo,self.decision(c)).status_code,400)

    def test_aprobar_otra_ruta_exige_modificar(self):
        codigo = self.crear(); c = self.caso()
        self.assertEqual(self.orientar(codigo,self.decision(c,ruta_id='arriendo')).status_code,400)
        self.assertEqual(self.orientar(codigo,self.decision(c,ruta_id='arriendo',decision='modificada')).status_code,200)

    def test_historial_completo_y_revision_obsoleta(self):
        codigo = self.crear(); c = self.caso(); d = self.decision(c)
        first = self.orientar(codigo,d).json()['orientacion']
        self.assertEqual(self.orientar(codigo,d).status_code,409)
        c = self.caso()
        r = self.orientar(codigo,self.decision(c,decision='modificada',ruta_id='arriendo',siguiente_paso='Revisar requisitos de arriendo.'))
        self.assertEqual(r.status_code,200)
        revisiones = server.leer_casos()[0]['revisiones']
        self.assertEqual(revisiones[0],first)
        self.assertEqual(revisiones[0]['evaluacion'],c['evaluacion'])
        self.assertEqual(len(revisiones),2)

    def test_casos_antiguos_son_legibles_sin_inventar_situacion(self):
        codigo = self.crear(); raw=server.leer_casos()
        for key in ['situacion','evaluacion','revision']:
            raw[0].pop(key,None)
        server.guardar_casos(raw)
        c=self.caso()
        self.assertIsNone(c['evaluacion']['sugerida'])
        r=self.client.post(f'/api/casos/{codigo}/consulta',json={'telefono4':'0000'})
        self.assertEqual(r.status_code,200)
        self.assertIsNone(r.json()['preliminar']['evaluacion']['situacion']['necesidad'])

    def antiguo(self):
        """Deja el expediente como lo guardaba «rutas-1»: sin textos para la familia y con su id original."""
        import hashlib, json
        codigo = self.crear(); raw = server.leer_casos()
        e = raw[0]['evaluacion']
        e.pop('vecino'); e.pop('id'); e['version'] = 'rutas-1'
        for r in e['rutas']:
            r.pop('vecino')
        e['id'] = hashlib.sha256(json.dumps(e, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).hexdigest()
        server.guardar_casos(raw)
        return codigo, e

    def test_el_vecino_recibe_sus_textos_y_la_oficina_los_tecnicos(self):
        e = self.client.post('/api/chequeo', json={**HOGAR,'situacion':SITUACION}).json()['evaluacion']
        self.assertTrue(e['vecino']['resumen'].startswith('Te sugerimos partir por el terreno de tu familia'))
        self.assertEqual(e['resumen'], 'Comenzar por el sitio familiar para explorar mantener sus redes.')
        codigo = self.crear(); c = self.caso()
        self.assertEqual(self.orientar(codigo, self.decision(c)).status_code, 200)
        self.assertEqual(server.leer_casos()[0]['orientacion']['ruta'], 'Evaluar una solución en sitio familiar')
        r = self.client.post(f'/api/casos/{codigo}/consulta', json={'telefono4':'0000'}).json()
        self.assertEqual(r['orientacion']['ruta'], 'Construir en el terreno de tu familia')
        self.assertEqual(r['orientacion']['pendientes'], c['evaluacion']['rutas'][0]['vecino']['pendientes'])
        self.assertEqual(r['preliminar']['titulo'], 'Cumples lo básico')
        self.assertTrue(r['preliminar']['detalle'].startswith('Cumples lo básico en:'))

    def test_expediente_rutas_1_sin_textos_de_vecino_sigue_funcionando(self):
        codigo, antigua = self.antiguo()
        c = self.caso()
        self.assertEqual(c['evaluacion'], antigua)          # no se recalcula ni se le agregan textos
        self.assertEqual(c['evaluacion']['version'], 'rutas-1')
        self.assertEqual(self.orientar(codigo, self.decision(c)).status_code, 200)   # su id sigue valiendo
        guardado = server.leer_casos()[0]
        self.assertEqual(guardado['orientacion']['evaluacion_id'], antigua['id'])
        self.assertEqual(guardado['revisiones'][0]['evaluacion'], antigua)
        r = self.client.post(f'/api/casos/{codigo}/consulta', json={'telefono4':'0000'}).json()
        self.assertEqual(r['preliminar']['evaluacion'], antigua)
        self.assertEqual(r['orientacion']['ruta'], 'Evaluar una solución en sitio familiar')   # cae al texto técnico
        self.assertEqual(r['orientacion']['pendientes'], antigua['rutas'][0]['pendientes'])

    def test_situacion_invalida_no_se_guarda(self):
        r=self.client.post('/api/chequeo',json={**HOGAR,'situacion':{'necesidad':'invento'}})
        self.assertEqual(r.status_code,400)

    def test_ampliacion_de_propietario_tiene_ruta_y_orientacion_consultable(self):
        situacion = {'necesidad':'mejorar','tipo_mejora':'ampliar','prioridad':'cuidados'}
        previa = self.client.post('/api/chequeo', json={**HOGAR,'owns_home':True,'situacion':situacion}).json()
        self.assertEqual(previa['evaluacion']['sugerida'],'ampliacion')
        self.assertTrue(any(p['status']=='no_cumple' and 'DS 49' in p['program'] for p in previa['programas']))
        codigo = self.crear(situacion, hogar={**HOGAR, 'owns_home':True}); c = self.caso()
        self.assertEqual(self.orientar(codigo,self.decision(c,ruta_id='ampliacion')).status_code,200)
        r = self.client.post(f'/api/casos/{codigo}/consulta',json={'telefono4':'0000'}).json()
        self.assertEqual(r['orientacion']['ruta_id'],'ampliacion')

    def test_actualizar_alternativas_es_explicito_preserva_evidencia_y_exige_nueva_revision(self):
        codigo = self.crear(); c = self.caso()
        self.orientar(codigo,self.decision(c))
        casos = server.leer_casos()
        casos[0]['evaluacion']['version'] = 'rutas-1'
        anterior = casos[0]['evaluacion']
        orientacion_anterior = casos[0]['orientacion']
        server.guardar_casos(casos)
        c = self.caso()
        self.assertTrue(c['evaluacion_actualizable'])
        self.assertEqual(c['evaluacion'],anterior)  # Leer nunca migra ni inventa.
        data = {'cut':'13127','revision':c['revision'],'evaluacion_id':anterior['id'],'responsable':'Funcionaria demo'}
        r = self.client.post(f'/api/casos/{codigo}/evaluacion',json=data)
        self.assertEqual(r.status_code,200,r.text)
        actualizado = r.json()
        self.assertEqual(actualizado['evaluacion']['version'],server.rutas.VERSION)
        self.assertEqual(actualizado['evaluaciones_anteriores'][0]['evaluacion'],anterior)
        self.assertEqual(actualizado['orientacion'],orientacion_anterior)
        self.assertTrue(actualizado['orientacion_desactualizada'])
        self.assertEqual(self.client.post(f'/api/casos/{codigo}/evaluacion',json=data).status_code,409)
        consulta = self.client.post(f'/api/casos/{codigo}/consulta',json={'telefono4':'0000'}).json()
        self.assertTrue(consulta['orientacion_desactualizada'])
        self.assertEqual(self.orientar(codigo,self.decision(actualizado)).status_code,200)
        self.assertFalse(self.caso().get('orientacion_desactualizada'))

    def test_actualiza_caso_antiguo_de_mejoramiento_con_alternativas_ds27(self):
        codigo = self.crear({'necesidad':'mejorar'})
        casos = server.leer_casos(); casos[0]['evaluacion']['version']='rutas-1'
        server.guardar_casos(casos); c = self.caso()
        data = {'cut':'13127','revision':c['revision'],'evaluacion_id':c['evaluacion']['id'],'responsable':'Oficina'}
        r = self.client.post(f'/api/casos/{codigo}/evaluacion',json=data)
        self.assertEqual(r.status_code,200,r.text)
        posibles = {x['id'] for x in r.json()['evaluacion']['rutas'] if x['estado']!='no_aplica'}
        self.assertEqual(posibles,{'mejorar','mejoramiento','ampliacion','adecuacion'})  # la general y las tres específicas

    def test_actualizacion_rechaza_datos_incompletos_otra_comuna_y_evidencia_distinta(self):
        codigo = self.crear(); c = self.caso()
        data = {'cut':'13127','revision':0,'evaluacion_id':c['evaluacion']['id'],'responsable':'Oficina'}
        antes = server.CASOS.read_text()
        # Otra comuna: lo rechaza la sesión del funcionario (403), antes de mirar el expediente.
        for cambio, status in [({'cut':'13101'},403), ({'evaluacion_id':'otra'},409), ({'revision':True},409)]:
            with self.subTest(cambio=cambio):
                r = self.client.post(f'/api/casos/{codigo}/evaluacion', json={**data, **cambio})
                self.assertEqual(r.status_code,status)
                self.assertEqual(server.CASOS.read_text(),antes)
        # Sin sesión no se actualiza nada; con sesión, quien firma es la cuenta y no el formulario.
        sin_sesion = TestClient(server.app)
        self.assertEqual(sin_sesion.post(f'/api/casos/{codigo}/evaluacion', json=data).status_code,401)
        self.assertEqual(server.CASOS.read_text(),antes)
        with patch.object(server, 'OFICINA_SIN_SESION', True):   # bandeja abierta de emergencia: ahí sí se exige el nombre
            self.assertEqual(sin_sesion.post(f'/api/casos/{codigo}/evaluacion', json={**data,'responsable':''}).status_code,400)
        sin_sesion.close()
        r = self.client.post(f'/api/casos/{codigo}/evaluacion', json={**data,'responsable':'Otra persona'})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()['evaluaciones_anteriores'][0]['responsable'],server.OFICINA['nombre'])
