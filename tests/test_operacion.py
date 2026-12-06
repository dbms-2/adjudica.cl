"""Operación de la demo: salud, modos degradados de la bandeja, fecha fijada y reintento de la UF.
Aisladas: no tocan la bandeja real, no usan red y no llaman modelos."""
import os
os.environ['DEMO_NO_ENV'] = '1'
for key in ('LLM_API_KEY', 'INKLING_API_KEY', 'VELUM_API_KEY'):
    os.environ.pop(key, None)
import json
import stat
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import server
from ayuda import entrar_oficina

HOGAR = {'age': 34, 'family_size': 3, 'rsh_percent': 40, 'savings_uf': 12,
         'savings_account_months': 14, 'monthly_income_uf': 14, 'owns_home': False}
ENVIO = {'cut': '13127', 'hogar': HOGAR, 'situacion': {'necesidad': 'independencia', 'sitio_familiar': 'no', 'zona': 'urbana'},
         'contacto': {'nombre': 'Familia ficticia', 'telefono': '900000000'}, 'autoriza': True}
MEJORAR = {'age': 52, 'family_size': 3, 'rsh_percent': 50, 'savings_uf': 6, 'owns_home': True, 'cut': '13127',
           'situacion': {'necesidad': 'mejorar', 'zona': 'urbana'}}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.parches = [patch.object(server, 'CASOS', self.dir / 'casos.json'),
                        patch.object(server, 'UF_URL', 'http://127.0.0.1:9/uf'),
                        patch.object(server, 'UF_ARCHIVO', self.dir / 'uf.json'),
                        patch.dict(server._uf, {'dia': '', 'dato': None, 'fresco': False, 'reintento': 0.0}),
                        # los cupos por conexión se dejan como estaban: 30 envíos aquí no deben gastar el de otras pruebas
                        patch.dict(server._cuentas)]
        for p in self.parches:
            p.start()
        # los errores no previstos deben llegar como respuesta, igual que en el servidor real
        self.client = TestClient(server.app, raise_server_exceptions=False)
        entrar_oficina(self.client)  # la bandeja exige la sesión del funcionario

    def tearDown(self):
        self.client.close()
        for p in reversed(self.parches):
            p.stop()
        os.chmod(self.dir, stat.S_IRWXU)
        self.tmp.cleanup()

    def enviar(self):
        return self.client.post('/api/casos', json=ENVIO)


class BandejaDegradadaTest(Base):
    def test_archivo_danado_se_aparta_y_la_bandeja_sigue(self):
        server.CASOS.write_text('{dañado', encoding='utf-8')
        r = self.enviar()
        self.assertEqual(r.status_code, 200, r.text)
        apartados = list(self.dir.glob('casos.json.ilegible-*'))
        self.assertEqual(len(apartados), 1)
        self.assertEqual(apartados[0].read_text(encoding='utf-8'), '{dañado')  # no se pierde lo que había
        self.assertEqual(len(self.client.get('/api/casos?cut=13127').json()['casos']), 1)

    def test_archivo_que_no_es_lista_no_responde_en_ingles(self):
        server.CASOS.write_text('{"codigo": "X"}', encoding='utf-8')
        r = self.client.get('/api/casos?cut=13127')
        self.assertEqual((r.status_code, r.json()), (200, {'casos': []}))

    def test_expediente_incompleto_se_salta_pero_no_se_borra(self):
        server.CASOS.write_text(json.dumps([{'codigo': 'HAB-127-0001'}, 'basura',
                                            {'codigo': 'HAB-127-0002', 'cut': '13127', 'contacto': {}}]), encoding='utf-8')
        self.assertEqual(self.client.get('/api/casos?cut=13127').json(), {'casos': []})
        codigo = self.enviar().json()['codigo']
        self.assertEqual([c['codigo'] for c in self.client.get('/api/casos?cut=13127').json()['casos']], [codigo])
        self.assertEqual(len(json.loads(server.CASOS.read_text(encoding='utf-8'))), 4)
        r = self.client.post('/api/casos/HAB-127-0002/consulta', json={'telefono4': '0000'})
        self.assertEqual(r.status_code, 400)
        self.assertIn('no encontramos un caso', r.json()['error'])

    @unittest.skipIf(os.geteuid() == 0, 'root escribe aunque la carpeta sea de solo lectura')
    def test_carpeta_sin_permiso_responde_503_en_espanol(self):
        os.chmod(self.dir, stat.S_IRUSR | stat.S_IXUSR)
        with patch.object(server, 'aviso_operacion'):
            r = self.enviar()
        self.assertEqual(r.status_code, 503)
        self.assertIn('No es por tus respuestas', r.json()['error'])
        s = server.salud(uf=False)
        self.assertFalse(s['listo'])
        self.assertFalse(s['casos']['se_puede_guardar'])

    def test_error_no_previsto_responde_json_en_espanol(self):
        with patch.object(server, 'chequear', side_effect=RuntimeError('boom')):
            r = self.client.post('/api/chequeo', json=HOGAR)
        self.assertEqual(r.status_code, 500)
        self.assertIn('Tuvimos un problema', r.json()['error'])  # lo responde el middleware cabeceras_y_errores
        self.assertNotIn('boom', r.text)

    def test_treinta_envios_simultaneos_no_pierden_casos(self):
        with ThreadPoolExecutor(30) as ex:
            codigos = [r.json()['codigo'] for r in ex.map(lambda _: self.enviar(), range(30))]
        guardados = {c['codigo'] for c in self.client.get('/api/casos?cut=13127').json()['casos']}
        self.assertEqual(len(set(codigos)), 30)
        self.assertEqual(guardados, set(codigos))


class SaludTest(Base):
    def test_salud_dice_que_esta_activo_sin_secretos(self):
        self.enviar()
        with patch.object(server, 'LLAVE', 'sk-secreta-123'), patch.object(server.M, 'LLAVE', 'sk-secreta-123'):
            r = self.client.get('/api/salud')
        s = r.json()
        self.assertEqual(r.status_code, 200)
        for clave in ('listo', 'avisos', 'hoy', 'modelo', 'voz', 'lectura_documentos', 'lectura_en_voz_alta', 'uf',
                      'llamados', 'corpus', 'casos', 'frontend'):
            self.assertIn(clave, s)
        self.assertTrue(s['modelo']['activo'])
        self.assertNotIn('sk-secreta', r.text)
        self.assertNotIn('Familia ficticia', r.text)   # solo conteos: ningún dato de las familias
        self.assertNotIn('900000000', r.text)
        self.assertEqual(s['casos']['guardados'], 1)
        self.assertEqual(s['corpus']['fragmentos'], len(server.CHUNKS))
        self.assertGreater(s['llamados']['cargados'], 0)
        self.assertIsNone(s['uf'])
        self.assertIn('LISTO' if s['listo'] else 'NO ESTÁ LISTO', server.pantalla_salud(s))

    def test_salud_avisa_si_faltan_los_llamados(self):
        with patch.object(server.llamados, 'ARCHIVO', self.dir / 'no-existe.json'):
            s = server.salud(uf=False)
        self.assertEqual(s['llamados']['cargados'], 0)
        self.assertTrue(any('no mostrará llamados' in a for a in s['avisos']))

    def test_fecha_fijada_mueve_los_llamados_y_se_avisa(self):
        abiertos = lambda: self.client.post('/api/chequeo', json=MEJORAR).json()['llamados']['mejorar']  # noqa: E731
        with patch.object(server, 'HOY_FIJO', '2026-12-06'):
            self.assertIn('Banco de Materiales', ' '.join(x['nombre'] for x in abiertos()))
            s = server.salud(uf=False)
            self.assertEqual((s['hoy'], s['hoy_fijado']), ('2026-12-06', True))
            self.assertTrue(any('HABITA_HOY' in a for a in s['avisos']))
        with patch.object(server, 'HOY_FIJO', '2026-12-10'):   # el Banco de Materiales cerró el 9
            self.assertNotIn('Banco de Materiales', ' '.join(x['nombre'] for x in abiertos()))
            # el `hoy` del cuerpo (pruebas) sigue mandando sobre la variable
            r = self.client.post('/api/chequeo', json={**MEJORAR, 'hoy': '2026-12-06'}).json()
            self.assertIn('Banco de Materiales', ' '.join(x['nombre'] for x in r['llamados']['mejorar']))
        with patch.object(server, 'HOY_FIJO', '2027-03-01'):
            self.assertEqual(abiertos(), [])
            self.assertTrue(any('Ningún llamado' in a for a in server.salud(uf=False)['avisos']))


class UfTest(Base):
    def test_sin_red_no_se_da_por_perdido_el_dia(self):
        self.assertIsNone(server.valor_uf())                    # proveedor caído y sin valor guardado
        server.UF_ARCHIVO.write_text(json.dumps({'valor': 39000.5, 'fecha': '2026-12-05', 'fuente': 'mindicador.cl'}))
        self.assertIsNone(server.valor_uf())                    # dentro de la espera no se reintenta
        server._uf['reintento'] = 0.0                           # pasó la espera
        self.assertEqual(server.valor_uf()['valor'], 39000.5)   # vuelve a intentar y cae al valor guardado
        self.assertEqual(self.client.get('/api/uf').json()['fecha'], '2026-12-05')


if __name__ == '__main__':
    unittest.main()
