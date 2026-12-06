"""Flujo municipal sobre expedientes ficticios y almacenamiento aislado."""
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
import server
import test_casos_rutas as base
HOGAR = base.HOGAR


class GestionTest(unittest.TestCase):
    setUp = base.CasosRutasTest.setUp
    tearDown = base.CasosRutasTest.tearDown
    crear = base.CasosRutasTest.crear
    caso = base.CasosRutasTest.caso
    decision = base.CasosRutasTest.decision
    orientar = base.CasosRutasTest.orientar
    # Reutiliza el aislamiento, no las pruebas de la clase base.
    def preparar(self):
        codigo = self.crear({'necesidad':'mejorar','tipo_mejora':'ampliar'}, {**HOGAR,'owns_home':True})
        return codigo, self.caso()

    def datos(self, caso, **cambios):
        checks = caso['trabajo']['opciones']['ampliacion']
        return {'cut':'13127','revision':caso['revision'],'evaluacion_id':caso['evaluacion']['id'],
                'ruta_id':'ampliacion', 'verificaciones':checks, 'accion':'pedir_antecedentes',
                'responsable':'Funcionaria demo','asignado_a':'Oficina de Vivienda',
                'siguiente_paso':'Presentar antecedentes de la propiedad en la oficina.',
                'motivo':'Falta revisar la titularidad para evaluar ampliación.', **cambios}

    def guardar(self, codigo, datos):
        return self.client.post(f'/api/casos/{codigo}/gestion',json=datos)

    def test_solicitud_cambia_bandeja_y_consulta_sin_filtrar_notas_internas(self):
        codigo,c = self.preparar()
        self.assertEqual(c['trabajo']['estado'],'por_revisar')
        datos=self.datos(c)
        datos['verificaciones'][0].update(estado='confirmado', evidencia='Nota técnica interna de prueba')
        r=self.guardar(codigo,datos)
        self.assertEqual(r.status_code,200,r.text)
        c=self.caso()
        self.assertEqual(c['trabajo']['estado'],'esperando_antecedentes')
        self.assertEqual(c['gestion']['responsable'],'Funcionaria demo')
        consulta=self.client.post(f'/api/casos/{codigo}/consulta',json={'telefono4':'0000'})
        self.assertEqual(consulta.json()['gestion']['siguiente_paso'],datos['siguiente_paso'])
        self.assertNotIn('Nota técnica interna',consulta.text)
        self.assertIsNone(consulta.json()['orientacion'])
        self.assertEqual(self.guardar(codigo,datos).status_code,409)

    def test_verificar_no_adjudica_y_habilita_revision_de_orientacion(self):
        codigo,c=self.preparar(); datos=self.datos(c,accion='guardar')
        for v in datos['verificaciones']:
            v.update(estado='confirmado',evidencia='Antecedente ficticio revisado por oficina')
        self.assertEqual(self.guardar(codigo,datos).status_code,200)
        c=self.caso()
        self.assertEqual(c['trabajo']['estado'],'por_orientar')
        self.assertNotIn('orientacion',c)
        r=self.guardar(codigo,self.datos(c,accion='orientar'))
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()['orientacion']['ruta_id'],'ampliacion')
        self.assertEqual(r.json()['trabajo']['estado'],'orientado')
        self.assertEqual(len(r.json()['historial_gestion']),2)

    def test_antecedente_desfavorable_no_permite_confirmar_la_misma_ruta(self):
        codigo,c=self.preparar(); datos=self.datos(c,accion='guardar')
        datos['verificaciones'][0].update(estado='no_confirmado',evidencia='Revisión ficticia: no se acredita el antecedente')
        self.assertEqual(self.guardar(codigo,datos).status_code,200)
        c=self.caso()
        self.assertEqual(c['trabajo']['estado'],'revisar_alternativa')
        self.assertEqual(self.guardar(codigo,self.datos(c,accion='orientar')).status_code,400)
        # Tampoco se puede evadir la restricción por la API anterior.
        self.assertEqual(self.orientar(codigo,self.decision(c,ruta_id='ampliacion')).status_code,400)

    def test_validacion_evidencia_ruta_comuna_y_catalogo(self):
        codigo,c=self.preparar(); datos=self.datos(c)
        antes=self.caso()
        for cambio in [{'ruta_id':'inventada'}, {'accion':'adjudicar'}, {'accion':{}},
                       {'siguiente_paso':''}, {'asignado_a':''},
                       {'verificaciones':[{'id':'inventado','estado':'confirmado','evidencia':'x'}]}]:
            with self.subTest(cambio=cambio):
                self.assertEqual(self.guardar(codigo,{**datos,**cambio}).status_code,400)
        # Otra comuna: lo rechaza la sesión del funcionario (403), sin tocar el expediente.
        self.assertEqual(self.guardar(codigo,{**datos,'cut':'13101'}).status_code,403)
        with patch.object(server, 'OFICINA_SIN_SESION', True):   # bandeja abierta de emergencia: se exige el nombre
            self.assertEqual(self.guardar(codigo,{**datos,'responsable':''}).status_code,400)
        datos['verificaciones'][0].update(estado='confirmado',evidencia='')
        self.assertEqual(self.guardar(codigo,datos).status_code,400)
        self.assertEqual(self.caso(),antes)

    def test_actualizar_catalogo_invalida_verificaciones_sin_borrar_historial(self):
        codigo,c=self.preparar()
        self.guardar(codigo,self.datos(c)); c=self.caso()
        r=self.client.post(f'/api/casos/{codigo}/evaluacion',json={'cut':'13127',
            'evaluacion_id':c['evaluacion']['id'],'revision':c['revision'],'responsable':'Oficina'})
        self.assertEqual(r.status_code,200)
        c=self.caso()
        self.assertEqual(c['trabajo']['estado'],'por_revisar')
        self.assertTrue(c['historial_gestion'])
        self.assertTrue(all(v['estado']=='pendiente' for v in c['trabajo']['opciones']['ampliacion']))

    def test_evaluacion_tecnica_y_derivacion_tienen_destino_y_paso(self):
        codigo,c=self.preparar()
        self.assertEqual(self.guardar(codigo,self.datos(c,accion='solicitar_evaluacion')).status_code,200)
        self.assertEqual(self.caso()['trabajo']['estado'],'esperando_evaluacion')
        c=self.caso()
        r=self.guardar(codigo,self.datos(c,accion='derivar',asignado_a='Equipo técnico municipal'))
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()['trabajo']['estado'],'derivado')
        self.assertIn('no envía',r.json()['trabajo']['aviso'])

    def test_actualizar_un_antecedente_conserva_la_solicitud_pendiente(self):
        codigo,c=self.preparar()
        self.guardar(codigo,self.datos(c,accion='solicitar_evaluacion'))
        c=self.caso(); datos=self.datos(c,accion='guardar',siguiente_paso='',motivo='')
        datos['verificaciones'][0].update(estado='confirmado',evidencia='Revisión interna ficticia')
        self.assertEqual(self.guardar(codigo,datos).status_code,200)
        self.assertEqual(self.caso()['trabajo']['estado'],'esperando_evaluacion')
        self.assertEqual(self.caso()['trabajo']['siguiente_paso'],'Presentar antecedentes de la propiedad en la oficina.')

    def test_guardar_verificaciones_no_publica_un_borrador_de_derivacion(self):
        codigo,c=self.preparar()
        r=self.guardar(codigo,self.datos(c,accion='guardar',siguiente_paso='Borrador no confirmado',
                       motivo='Motivo aún no guardado',asignado_a='Destino provisional'))
        self.assertEqual(r.status_code,200)
        consulta=self.client.post(f'/api/casos/{codigo}/consulta',json={'telefono4':'0000'})
        self.assertNotIn('Borrador no confirmado',consulta.text)
        self.assertNotIn('Destino provisional',consulta.text)

    def test_la_gestion_exige_la_sesion_del_funcionario_y_firma_con_ella(self):
        codigo,c=self.preparar(); datos=self.datos(c,responsable='Otra persona')
        antes=server.CASOS.read_text()
        sin_sesion=TestClient(server.app)
        self.assertEqual(sin_sesion.post(f'/api/casos/{codigo}/gestion',json=datos).status_code,401)
        self.assertEqual(sin_sesion.post(f'/api/casos/{codigo}/evaluacion',json=datos).status_code,401)
        sin_sesion.close()
        self.assertEqual(server.CASOS.read_text(),antes)
        r=self.guardar(codigo,datos)
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(r.json()['gestion']['responsable'],server.OFICINA['nombre'])  # no el nombre del formulario

    def test_la_familia_lee_la_orientacion_de_la_gestion_en_sus_palabras(self):
        codigo,c=self.preparar(); datos=self.datos(c,accion='guardar')
        datos['verificaciones'][0].update(estado='confirmado',evidencia='Antecedente ficticio revisado')
        self.assertEqual(self.guardar(codigo,datos).status_code,200)
        c=self.caso()
        self.assertEqual(self.guardar(codigo,self.datos(c,accion='orientar')).status_code,200)
        ruta=next(r for r in c['evaluacion']['rutas'] if r['id']=='ampliacion')
        o=self.client.post(f'/api/casos/{codigo}/consulta',json={'telefono4':'0000'}).json()['orientacion']
        self.assertEqual(o['ruta'],'Ampliar tu vivienda')
        # solo lo que sigue pendiente, y dicho a la familia: el antecedente confirmado no reaparece
        self.assertEqual(o['pendientes'],ruta['vecino']['pendientes'][1:])
        self.assertEqual(o['version_rutas'],server.rutas.VERSION)
