"""Ingreso de la oficina: una cuenta por comuna (funcionario.<comuna>) con sesión en el servidor.
Sin OFICINA_CLAVE (modo demostración) se entra solo con el usuario; con ella, la clave se exige."""
import os
os.environ['DEMO_NO_ENV'] = '1'
for key in ('LLM_API_KEY', 'INKLING_API_KEY', 'VELUM_API_KEY'):
    os.environ.pop(key, None)
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
import server
from ayuda import entrar_oficina

HOGAR = {'age': 34, 'family_size': 3, 'rsh_percent': 40, 'savings_uf': 12,
         'savings_account_months': 14, 'monthly_income_uf': 14, 'owns_home': False}
CLAVE = 'clave-solo-de-esta-prueba'


class CuentasTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.casos = server.CASOS
        server.CASOS = Path(self.tmp.name) / 'casos.json'
        server._cuentas.clear()
        self.client = TestClient(server.app)
        # Cada prueba fija su modo: no depende de que el entorno traiga OFICINA_CLAVE u OFICINA_USUARIO.
        self.modo = patch.dict(server.OFICINA, {'clave': '', 'usuario': ''})
        self.modo.start()

    def tearDown(self):
        self.modo.stop()
        self.client.close()
        server.CASOS = self.casos
        server._cuentas.clear()   # los intentos fallidos de aquí no bloquean el ingreso de las otras pruebas
        self.tmp.cleanup()

    def entrar(self, **datos):
        return self.client.post('/api/oficina/sesion', json=datos)

    def crear(self, cut='13127'):
        r = self.client.post('/api/casos', json={'cut': cut, 'hogar': HOGAR, 'autoriza': True,
            'contacto': {'nombre': 'Familia ficticia', 'telefono': '900000000'}})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()['codigo']

    # ---------- cuentas por comuna ----------
    def test_cada_comuna_tiene_una_cuenta_distinta_y_entra(self):
        comunas = server.TERRITORIO['comunas']
        cuentas = {server.usuario_de(c['comuna']): cut for cut, c in comunas.items()}
        self.assertEqual(len(cuentas), len(comunas))          # ninguna cuenta sirve para dos comunas
        self.assertEqual(len(comunas), 52)
        for usuario, cut in cuentas.items():
            self.assertRegex(usuario, r'^funcionario\.[a-z0-9]+$')
            self.assertEqual(server.cuenta_para(usuario), {'usuario': usuario, 'cut': cut})

    def test_la_cuenta_se_normaliza_igual_que_en_la_pagina(self):
        self.assertEqual(server.usuario_de('Estación Central'), 'funcionario.estacioncentral')
        self.assertEqual(server.usuario_de('Ñuñoa'), 'funcionario.nunoa')
        for escrito in (' Funcionario.Estación Central ', 'FUNCIONARIO.ESTACIONCENTRAL', 'funcionario.estacion central'):
            r = self.entrar(usuario=escrito)
            self.assertEqual(r.status_code, 200, escrito)
            self.assertEqual((r.json()['usuario'], r.json()['comuna']), ('funcionario.estacioncentral', 'Estación Central'))

    def test_sin_clave_entra_y_la_sesion_queda_atada_a_su_comuna(self):
        self.assertIs(self.client.get('/api/comunas').json()['oficina_con_clave'], False)
        s = entrar_oficina(self.client, 'funcionario.maipu')
        self.assertEqual((s['cut'], s['comuna'], s['usuario']), ('13119', 'Maipú', 'funcionario.maipu'))
        self.assertTrue(s['token'])
        self.assertEqual(s['nombre'], server.OFICINA['nombre'])

    def test_funcionario_de_maipu_no_lee_ni_toca_casos_de_recoleta(self):
        codigo = self.crear('13127')
        en_maipu = self.crear('13119')
        entrar_oficina(self.client, 'funcionario.maipu')
        r = self.client.get('/api/casos?cut=13127')
        self.assertEqual(r.status_code, 403)
        self.assertIn('solo puede ver los casos de su comuna', r.json()['error'])
        self.assertEqual(self.client.post('/api/casos/' + codigo, json={'cut': '13127', 'nota': 'x'}).status_code, 403)
        propios = self.client.get('/api/casos?cut=13119').json()['casos']
        self.assertEqual([c['codigo'] for c in propios], [en_maipu])
        entrar_oficina(self.client)   # por defecto, Recoleta
        self.assertEqual([c['codigo'] for c in self.client.get('/api/casos?cut=13127').json()['casos']], [codigo])
        self.assertEqual(self.client.get('/api/casos?cut=13119').status_code, 403)

    def test_cuenta_desconocida_401_con_mensaje_claro_y_sin_bloquear(self):
        for usuario in ('funcionario.', 'funcionario.atlantida', 'recoleta', 'funcionaria.recoleta', 'xfuncionario.recoleta', ''):
            r = self.entrar(usuario=usuario)
            self.assertEqual(r.status_code, 401, usuario)
            self.assertIn('No existe la cuenta', r.json()['error'])
            self.assertIn('funcionario.maipu', r.json()['error'])
            self.assertNotIn('token', r.json())
        # sin clave no hay nada que adivinar: escribir mal el nombre varias veces no bloquea la cuenta buena
        self.assertEqual(self.entrar(usuario='funcionario.recoleta').status_code, 200)

    # ---------- modo con clave ----------
    def test_con_clave_se_exige_y_la_pagina_lo_sabe(self):
        with patch.dict(server.OFICINA, {'clave': CLAVE}):
            self.assertIs(self.client.get('/api/comunas').json()['oficina_con_clave'], True)
            for datos in ({'usuario': 'funcionario.recoleta'}, {'usuario': 'funcionario.recoleta', 'clave': ''},
                          {'usuario': 'funcionario.recoleta', 'clave': 'otra'}, {'usuario': 'funcionario.atlantida', 'clave': CLAVE}):
                r = self.entrar(**datos)
                self.assertEqual(r.status_code, 401, datos)
                self.assertEqual(r.json()['error'], 'Usuario o clave incorrectos.')   # no dice cuál de los dos falló
            server._cuentas.clear()
            r = self.entrar(usuario='funcionario.maipu', clave=CLAVE)   # la misma clave vale para todas las cuentas
            self.assertEqual((r.status_code, r.json()['cut']), (200, '13119'))
            self.assertEqual(entrar_oficina(self.client)['cut'], '13127')   # la ayuda también entra en este modo

    def test_con_clave_se_respeta_el_limite_de_intentos(self):
        maximo = server.LIMITES['ingreso_fallos'][0]
        with patch.dict(server.OFICINA, {'clave': CLAVE}):
            codigos = [self.entrar(usuario='funcionario.recoleta', clave=f'intento{i}').status_code for i in range(maximo + 1)]
            self.assertEqual(codigos, [401] * maximo + [429])
            r = self.entrar(usuario='funcionario.recoleta', clave=CLAVE)   # ya bloqueada: ni la correcta entra
            self.assertEqual(r.status_code, 429)
            self.assertIn('Espera', r.json()['error'])

    # ---------- cuenta configurada por entorno ----------
    def test_la_cuenta_del_entorno_sigue_valiendo(self):
        with patch.dict(server.OFICINA, {'usuario': 'vivienda.maipu', 'cut': '13119', 'clave': CLAVE}):
            r = self.entrar(usuario='vivienda.maipu', clave=CLAVE)
            self.assertEqual((r.status_code, r.json()['cut'], r.json()['usuario']), (200, '13119', 'vivienda.maipu'))
            self.assertEqual(self.entrar(usuario='vivienda.maipu', clave='mala').status_code, 401)
            self.assertEqual(self.entrar(usuario='funcionario.recoleta', clave=CLAVE).json()['cut'], '13127')
        self.assertEqual(self.entrar(usuario='vivienda.maipu').status_code, 401)   # sin configurarla, no existe

    # ---------- lo que ve quien opera ----------
    def test_salud_dice_en_que_modo_esta_la_bandeja(self):
        s = server.salud(uf=False)
        self.assertEqual(s['oficina'], {'exige_sesion': True, 'con_clave': False, 'modo': 'demostración, sin clave'})
        self.assertTrue(any('modo demostración, sin clave: no usar con datos reales' in a for a in s['avisos']))
        self.assertIn('SIN CLAVE', server.pantalla_salud(s))
        with patch.dict(server.OFICINA, {'clave': CLAVE}):
            s = server.salud(uf=False)
            self.assertEqual(s['oficina']['modo'], 'con clave')
            self.assertFalse(any('sin clave' in a for a in s['avisos']))
            self.assertNotIn(CLAVE, str(s) + server.pantalla_salud(s))

    def test_no_queda_una_clave_escrita_en_el_codigo(self):
        raiz = Path(server.__file__).parent
        archivos = [raiz / 'server.py', raiz / 'probar.sh', raiz / 'README.md', raiz / 'SECURITY.md',
                    *raiz.glob('web/src/**/*.js*'), *raiz.glob('demo/*'), *raiz.glob('docs/*.md'), *raiz.glob('pruebas/*.py')]
        con = [str(a.relative_to(raiz)) for a in archivos if a.is_file() and 'demo' + '2026' in a.read_text(encoding='utf-8', errors='replace')]
        self.assertEqual(con, [])


if __name__ == '__main__':
    unittest.main()
