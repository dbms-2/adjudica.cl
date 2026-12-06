"""Validación del hogar en /api/chequeo y /api/casos: lo imposible se rechaza en español; lo posible se responde."""
import os
os.environ['DEMO_NO_ENV'] = '1'
for key in ('LLM_API_KEY', 'INKLING_API_KEY', 'VELUM_API_KEY'):
    os.environ.pop(key, None)
import re
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
import server
from ayuda import entrar_oficina

HOGAR = {'age': 34, 'family_size': 3, 'rsh_percent': 40, 'savings_uf': 12,
         'savings_account_months': 14, 'monthly_income_uf': 14, 'owns_home': False}
CONTACTO = {'nombre': 'Prueba', 'telefono': '900000000'}
# Palabras que solo aparecen si se filtra el texto de una excepción de Python.
INGLES = re.compile(r'invalid|literal|base 10|could not|convert|expecting|argument|NoneType|object|must be|float\(|int\(', re.I)

# (campo, valor imposible, trozo del mensaje esperado)
IMPOSIBLES = [
    ('age', -5, 'la edad debe ser un número entero entre 1 y 120'),
    ('age', 0, 'la edad'),
    ('age', 130, 'la edad'),
    ('age', 34.5, 'la edad'),
    ('age', 'abc', 'la edad'),
    ('age', True, 'la edad'),
    ('age', [34], 'la edad'),
    ('age', 10 ** 400, 'la edad'),
    ('savings_uf', -1, 'el ahorro debe ser un número entre 0 y 10.000 UF'),
    ('savings_uf', 1_000_000_000, 'el ahorro'),
    ('savings_uf', 'nan', 'el ahorro'),
    ('savings_uf', 'inf', 'el ahorro'),
    ('savings_account_months', -3, 'la antigüedad de la cuenta'),
    ('savings_account_months', 6.5, 'la antigüedad de la cuenta'),
    ('savings_account_months', 721, 'la antigüedad de la cuenta'),
    ('family_size', 0, 'las personas del hogar'),
    ('family_size', 21, 'las personas del hogar'),
    ('rsh_percent', 45, 'debe ser 40, 50, 60, 70, 80, 90 o 100'),
    ('rsh_percent', 30, 'el tramo'),
    ('rsh_percent', 'alto', 'el tramo'),
    ('monthly_income_uf', -2, 'el ingreso mensual'),
    ('monthly_income_uf', 500000, 'en UF, no en pesos'),
    ('owns_home', 'quizás', 'responde sí o no'),
    ('owns_home', 1, 'responde sí o no'),
    ('cut', '99999', 'no tenemos datos de esa comuna'),
]


class ValidacionTest(unittest.TestCase):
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

    def chequeo(self, **cambios):
        return self.client.post('/api/chequeo', json={**HOGAR, 'cut': '13127', **cambios})

    def test_chequeo_rechaza_lo_imposible_en_espanol(self):
        for campo, valor, mensaje in IMPOSIBLES:
            with self.subTest(campo=campo, valor=str(valor)[:20]):
                r = self.chequeo(**{campo: valor})
                self.assertEqual(r.status_code, 400)
                cuerpo = r.json()
                self.assertIn(mensaje, cuerpo['error'])
                self.assertTrue(cuerpo['error'].startswith('datos no válidos: '))
                self.assertEqual(list(cuerpo['campos']), [campo])
                self.assertIsNone(INGLES.search(cuerpo['error']), cuerpo['error'])

    def test_casos_rechaza_lo_imposible_y_no_guarda(self):
        for campo, valor, mensaje in IMPOSIBLES:
            with self.subTest(campo=campo, valor=str(valor)[:20]):
                hogar, cut = dict(HOGAR), '13127'
                if campo == 'cut':
                    cut = valor
                else:
                    hogar[campo] = valor
                r = self.client.post('/api/casos', json={'cut': cut, 'hogar': hogar, 'contacto': CONTACTO, 'autoriza': True})
                self.assertEqual(r.status_code, 400)
                self.assertIn(mensaje, r.json()['error'])
                self.assertIsNone(INGLES.search(r.json()['error']), r.json()['error'])
        self.assertEqual(self.client.get('/api/casos?cut=13127').json()['casos'], [])

    def test_varios_errores_se_informan_juntos(self):
        cuerpo = self.chequeo(age=-5, savings_uf=-1, rsh_percent=45).json()
        self.assertEqual(set(cuerpo['campos']), {'age', 'savings_uf', 'rsh_percent'})
        for mensaje in cuerpo['campos'].values():
            self.assertIn(mensaje, cuerpo['error'])

    def test_posible_pero_no_cumple_se_responde(self):
        r = self.chequeo(age=17, family_size=1, savings_uf=0, savings_account_months=0, monthly_income_uf=0)
        self.assertEqual(r.status_code, 200)
        programas = r.json()['programas']
        self.assertTrue(all(p['status'] == 'no_cumple' for p in programas))
        self.assertTrue(all(any('Edad mínima' in f for f in p['fails']) for p in programas))

    def test_limites_inclusivos(self):
        for cambios in ({'age': 1}, {'age': 120}, {'savings_uf': 0}, {'savings_uf': 10000}, {'family_size': 20},
                        {'savings_account_months': 720}, {'monthly_income_uf': 1000}, {'rsh_percent': 100}):
            with self.subTest(cambios=cambios):
                self.assertEqual(self.chequeo(**cambios).status_code, 200)

    def test_decimales_y_texto_numerico(self):
        r = self.chequeo(savings_uf=7.5)
        self.assertEqual(r.status_code, 200)
        self.assertIn('le faltan 2.5 UF', r.text)
        self.assertIn('le faltan 2.5 UF', self.chequeo(savings_uf='7,5').text)
        self.assertEqual(self.chequeo(age='34', savings_account_months=14.0).status_code, 200)

    def test_no_lo_se_y_sin_comuna_siguen_funcionando(self):
        r = self.chequeo(rsh_percent=None, cut='')
        self.assertEqual(r.status_code, 200)
        self.assertIsNone(r.json()['comuna'])
        self.assertTrue(any(p['status'] == 'falta_dato' for p in r.json()['programas']))
        self.assertEqual(self.client.post('/api/chequeo', json={}).status_code, 200)

    def test_caso_guarda_el_hogar_limpio(self):
        hogar = {**HOGAR, 'age': '34', 'rsh_percent': None, 'inventado': 1}
        r = self.client.post('/api/casos', json={'cut': '13127', 'hogar': hogar, 'contacto': CONTACTO, 'autoriza': True})
        self.assertEqual(r.status_code, 200, r.text)
        guardado = self.client.get('/api/casos?cut=13127').json()['casos'][0]['hogar']
        self.assertEqual(guardado, {**HOGAR, 'rsh_percent': None})

    def test_caso_distingue_comuna_vacia_de_desconocida(self):
        base = {'hogar': HOGAR, 'contacto': CONTACTO, 'autoriza': True}
        self.assertIn('falta la comuna', self.client.post('/api/casos', json={**base, 'cut': ''}).json()['error'])
        self.assertIn('no tenemos datos de esa comuna', self.client.post('/api/casos', json={**base, 'cut': '99999'}).json()['error'])
        r = self.client.post('/api/casos', json={**base, 'cut': '13127', 'hogar': [1, 2]})
        self.assertEqual(r.status_code, 400)
        self.assertIn('los datos del hogar', r.json()['error'])

    def test_cuerpo_ilegible_no_filtra_ingles(self):
        for cuerpo in (b'{edad: 3', b'\xff\xfe', b'[1, 2]'):
            with self.subTest(cuerpo=cuerpo):
                r = self.client.post('/api/chequeo', content=cuerpo)
                self.assertEqual(r.status_code, 400)
                self.assertIsNone(INGLES.search(r.json()['error']), r.json()['error'])


if __name__ == '__main__':
    unittest.main()
