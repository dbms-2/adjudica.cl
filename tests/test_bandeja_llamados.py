"""La bandeja y la consulta del caso llevan los llamados abiertos, calculados al leer y nunca guardados."""
import os
os.environ['DEMO_NO_ENV'] = '1'
for key in ('LLM_API_KEY', 'INKLING_API_KEY', 'VELUM_API_KEY'):
    os.environ.pop(key, None)
import json
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
import server
from ayuda import entrar_oficina

llamados = server.llamados  # el mismo módulo que usa el servidor

HOGAR = {'age': 34, 'family_size': 3, 'rsh_percent': 40, 'savings_uf': 12,
         'savings_account_months': 14, 'monthly_income_uf': 14, 'owns_home': False}
LLAMADOS = [
    {'id': 'a', 'programa_key': 'ds49_sitio_propio', 'ruta': 'sitio_familiar', 'nombre': 'Sitio propio', 'abre': None,
     'cierra': '2026-12-09', 'alcance': 'x', 'url': 'u', 'consultada': '2026-12-06', 'nota': ''},
    {'id': 'b', 'programa_key': None, 'ruta': 'mejorar', 'nombre': 'Solo rural', 'abre': None, 'zona': 'rural',
     'cierra': '2026-12-20', 'alcance': 'x', 'url': 'u', 'consultada': '2026-12-06', 'nota': ''},
    {'id': 'c', 'programa_key': None, 'ruta': 'otra_vivienda', 'nombre': 'Solo comités', 'abre': None, 'solo_grupos': True,
     'cierra': '2026-12-20', 'alcance': 'x', 'url': 'u', 'consultada': '2026-12-06', 'nota': ''},
]


class BandejaLlamadosTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.casos, self.archivo = server.CASOS, llamados.ARCHIVO
        server.CASOS = Path(self.tmp.name) / 'casos.json'
        llamados.ARCHIVO = Path(self.tmp.name) / 'llamados.json'
        llamados.ARCHIVO.write_text(json.dumps(LLAMADOS), encoding='utf-8')
        self.client = TestClient(server.app)
        entrar_oficina(self.client)

    def tearDown(self):
        self.client.close()
        server.CASOS, llamados.ARCHIVO = self.casos, self.archivo
        self.tmp.cleanup()

    def crear(self, zona):
        r = self.client.post('/api/casos', json={'cut': '13127', 'hogar': HOGAR, 'autoriza': True,
            'situacion': {'necesidad': 'independencia', 'sitio_familiar': 'propio', 'zona': zona},
            'contacto': {'nombre': 'Familia ficticia', 'telefono': '900000000'}})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()['codigo']

    def bandeja(self, hoy='2026-12-06'):
        return self.client.get(f'/api/casos?cut=13127&hoy={hoy}').json()['casos']

    def test_la_bandeja_trae_llamados_por_ruta_con_el_filtro_de_la_familia(self):
        self.crear('urbana')
        c = self.bandeja()[0]
        self.assertEqual(set(c['llamados']), {r['id'] for r in c['evaluacion']['rutas']})
        self.assertEqual([(x['nombre'], x['dias']) for x in c['llamados']['sitio_familiar']], [('Sitio propio', 3)])
        self.assertEqual(c['llamados']['mejorar'], [])         # el llamado rural no va a una familia urbana
        self.assertEqual(c['llamados']['otra_vivienda'], [])   # ni los cortes solo para grupos
        self.crear('rural')
        self.assertEqual([x['nombre'] for x in self.bandeja()[0]['llamados']['mejorar']], ['Solo rural'])

    def test_los_llamados_siguen_el_calendario_y_no_se_guardan(self):
        self.crear('urbana')
        self.assertEqual(self.bandeja('2026-12-10')[0]['llamados']['sitio_familiar'], [])
        self.assertNotIn('llamados', server.leer_casos()[0])
        self.assertEqual(self.client.get('/api/casos?cut=13127&hoy=ayer').status_code, 400)

    def test_un_expediente_antiguo_sin_zona_tambien_recibe_llamados(self):
        self.crear('urbana')
        casos = server.leer_casos()
        e = casos[0]['evaluacion']
        e['version'] = 'rutas-2'; e['situacion'].pop('zona'); casos[0]['situacion'].pop('zona')
        e['rutas'] = [r for r in e['rutas'] if r['id'] in ('sitio_familiar', 'otra_vivienda', 'arriendo')]
        server.guardar_casos(casos)
        c = self.bandeja()[0]
        self.assertEqual(sorted(c['llamados']), ['arriendo', 'otra_vivienda', 'sitio_familiar'])
        self.assertEqual(c['evaluacion']['version'], 'rutas-2')

    def test_la_consulta_de_la_familia_trae_los_mismos_llamados(self):
        codigo = self.crear('urbana')
        r = self.client.post(f'/api/casos/{codigo}/consulta', json={'telefono4': '0000'}).json()
        self.assertEqual([x['nombre'] for x in r['llamados']['sitio_familiar']], ['Sitio propio'])
        self.assertNotIn('contacto', r)


if __name__ == '__main__':
    unittest.main()
