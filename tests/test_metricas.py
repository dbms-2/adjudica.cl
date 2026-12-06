"""Medición de uso: lista cerrada de eventos, rechazo de basura y nada de datos personales en lo guardado."""
import os
os.environ['DEMO_NO_ENV'] = '1'
for key in ('LLM_API_KEY', 'INKLING_API_KEY', 'VELUM_API_KEY'):
    os.environ.pop(key, None)
import json
import re
import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
import server
from ayuda import entrar_oficina
import metricas

RAIZ = Path(__file__).resolve().parent.parent
HOGAR = {'age': 34, 'family_size': 3, 'rsh_percent': 40, 'savings_uf': 12,
         'savings_account_months': 14, 'monthly_income_uf': 14, 'owns_home': False}
SITUACION = {'necesidad': 'independencia', 'sitio_familiar': 'si', 'zona': 'urbana', 'prioridad': 'cuidados'}

# Datos personales que se meten por todas las entradas; ninguno puede aparecer en lo que se guarda.
RUT, TELEFONO, NOMBRE, CORREO = '12.345.678-5', '+56987654321', 'Rosalinda Quintanilla', 'rosalinda@correo.example'
RUT_RE = re.compile(r'\b\d{1,2}\.?\d{3}\.?\d{3}\s*-\s*[\dkK]\b')
TELEFONO_RE = re.compile(r'(?<![\d.:T-])\+?\d[\d\s]{7,}\d')   # 9 cifras o más seguidas (con o sin espacios)
CORREO_RE = re.compile(r'[^@\s"]+@[^@\s"]+\.[^@\s"]+')
CODIGO_RE = re.compile(r'HAB-\d{3}-\d{4}')
IP_RE = re.compile(r'\b\d{1,3}(\.\d{1,3}){3}\b')


class Reloj:
    def __init__(self, t=1_800_000_000.0):
        self.t = t

    def __call__(self):
        return self.t


class RegistroTest(unittest.TestCase):
    def setUp(self):
        self.reloj = Reloj()
        self.r = metricas.Registro(reloj=self.reloj)

    def test_solo_entran_eventos_de_la_lista(self):
        self.assertTrue(self.r.registrar('inicio'))
        self.assertTrue(self.r.registrar('pregunta_respondida', pregunta='rsh_percent', ns='si'))
        for nombre, etiquetas in [
            ('inventado', {}),
            ('', {}),
            (None, {}),
            (['inicio'], {}),
            ('inicio', {'extra': 'x'}),                                        # etiqueta que no existe
            ('pregunta_respondida', {'pregunta': 'rsh_percent'}),              # falta una etiqueta
            ('pregunta_respondida', {'pregunta': 'rut', 'ns': 'si'}),          # valor fuera de la lista
            ('pregunta_respondida', {'pregunta': 'age', 'ns': True}),          # valor que no es texto
            ('pregunta_respondida', {'pregunta': ['age'], 'ns': 'si'}),        # valor que no se puede comparar
            ('glosario_abierto', {'termino': RUT}),
            ('glosario_abierto', {'termino': 'uf', 'texto': 'me llamo ' + NOMBRE}),
        ]:
            with self.subTest(nombre=nombre, etiquetas=etiquetas):
                self.assertFalse(self.r.registrar(nombre, **etiquetas))
        self.assertEqual(sum(self.r.eventos.values()), 2)

    def test_contadores_y_tasas(self):
        for _ in range(10):
            self.r.registrar('inicio')
        for ns in ['si', 'si', 'no', 'no', 'no', 'no', 'no', 'no']:
            self.r.registrar('pregunta_respondida', pregunta='rsh_percent', ns=ns)
        for _ in range(4):
            self.r.registrar('resultado_visto')
        self.r.registrar('guia_abierta')
        for cumple, ruta in [('0', 'arriendo'), ('2', 'mejorar'), ('3+', 'mejorar'), ('1', 'ninguna')]:
            self.r.registrar('chequeo_hecho', necesidad='mejorar', zona='ns', ruta=ruta, cumple=cumple, llamado='no')
        self.r.registrar('caso_enviado', lista='listo', ruta='mejorar')
        self.r.registrar('caso_orientado', decision='aprobada', ruta='mejorar', primera='si')
        self.r.registrar('caso_orientado', decision='modificada', ruta='arriendo', primera='no')
        s = self.r.resumen()
        self.assertEqual([(p['paso'], p['n']) for p in s['embudo']],
                         [('inicio', 10), ('resultado', 4), ('guia', 1), ('envio_abierto', 0), ('caso_enviado', 1), ('orientado', 1)])
        self.assertEqual(s['embudo'][1]['de_inicio'], 0.4)
        tramo = next(p for p in s['preguntas'] if p['pregunta'] == 'rsh_percent')
        self.assertEqual((tramo['respondidas'], tramo['ns'], tramo['tasa_ns'], tramo['de_inicio']), (8, 2, 0.25, 0.8))
        self.assertIsNone(next(p for p in s['preguntas'] if p['pregunta'] == 'age')['tasa_ns'])  # sin datos no hay tasa
        self.assertEqual(s['chequeos']['total'], 4)
        self.assertEqual(s['chequeos']['tasa_con_programa'], 0.75)
        self.assertEqual(s['chequeos']['rutas'], {'sitio_familiar': 0, 'otra_vivienda': 0, 'arriendo': 1, 'mejorar': 2, 'proyecto_nuevo': 0, 'mejoramiento': 0,
                                                 'ampliacion': 0, 'adecuacion': 0, 'diagnostico_reconstruccion': 0, 'ninguna': 1})
        self.assertEqual((s['casos']['orientados'], s['casos']['revisiones']), (1, 2))

    def test_percentiles(self):
        self.assertIsNone(metricas.percentil([], 95))
        self.assertEqual(metricas.percentil([7], 95), 7)
        cien = list(range(1, 101))
        self.assertEqual((metricas.percentil(cien, 50), metricas.percentil(cien, 95), metricas.percentil(cien, 100)), (50, 95, 100))

    def test_latencia_y_errores_por_ruta(self):
        for ms in range(1, 101):
            self.r.peticion('POST /api/chequeo', 200, float(ms))
        self.r.peticion('POST /api/chequeo', 400, 1.0)
        self.r.peticion('GET /api/uf', 500, 3.0)
        h = self.r.resumen()['http']
        chequeo = next(x for x in h['rutas'] if x['ruta'] == 'POST /api/chequeo')
        self.assertEqual((chequeo['n'], chequeo['errores_4xx'], chequeo['errores_5xx']), (101, 1, 0))
        self.assertEqual((chequeo['p50_ms'], chequeo['p95_ms']), (50.0, 95.0))
        self.assertEqual((h['total'], h['errores_4xx'], h['errores_5xx']), (102, 1, 1))

    def test_las_muestras_de_latencia_tienen_tope(self):
        for _ in range(metricas.MUESTRAS + 500):
            self.r.peticion('GET /api/comunas', 200, 1.0)
        self.assertEqual(len(self.r.rutas['GET /api/comunas']['ms']), metricas.MUESTRAS)
        self.assertEqual(self.r.rutas['GET /api/comunas']['n'], metricas.MUESTRAS + 500)

    def test_trafico_por_tramos(self):
        self.r.peticion('GET /api/comunas', 200, 1.0)
        self.reloj.t += metricas.TRAMO
        self.r.peticion('GET /api/comunas', 200, 1.0)
        self.r.peticion('GET /api/comunas', 200, 1.0)
        tramos = self.r.resumen()['http']['trafico']['tramos']
        self.assertEqual(len(tramos), metricas.TRAMOS)
        self.assertEqual(tramos[-2:], [1, 2])
        self.reloj.t += metricas.TRAMO * metricas.TRAMOS * 3   # pasa mucho rato: lo viejo se olvida
        self.r.peticion('GET /api/comunas', 200, 1.0)
        self.assertEqual(sum(self.r.resumen()['http']['trafico']['tramos']), 1)

    def test_navegador_solo_su_lista_y_sin_basura(self):
        acepta = lambda cuerpo: self.r.del_navegador(cuerpo if isinstance(cuerpo, bytes) else json.dumps(cuerpo).encode())  # noqa: E731
        self.assertEqual(acepta({'e': 'inicio'}), (True, 200))
        self.assertEqual(acepta({'e': 'pregunta_respondida', 'pregunta': 'zona', 'ns': 'no'}), (True, 200))
        basura = [
            b'', b'no es json', b'\xff\xfe', b'[]', b'"inicio"', b'null', b'{"e":',
            {'e': 'caso_enviado', 'lista': 'listo', 'ruta': 'mejorar'},        # solo lo cuenta el servidor
            {'e': 'caso_orientado', 'decision': 'aprobada', 'ruta': 'mejorar', 'primera': 'si'},
            {'e': 'chequeo_hecho', 'necesidad': 'ns', 'zona': 'ns', 'ruta': 'ninguna', 'cumple': '3+', 'llamado': 'si'},
            {'e': 'validacion_error', 'campo': 'otro'},
            {'e': 'inicio', 'nombre': NOMBRE},                                 # choca con el parámetro «nombre»
            {'e': 'inicio', 'self': 'x'},
            {'e': 'inicio', 'rut': RUT},
            {'e': 'glosario_abierto', 'termino': TELEFONO},
            {'e': 'glosario_abierto', 'termino': {'uf': 1}},
            {'e': 'pregunta_respondida', 'pregunta': 'age', 'ns': 'no', 'valor': 34},
            {'e': ['inicio']}, {'e': {'inicio': 1}}, {'e': 7}, {},
            {'e': 'inicio', 'relleno': 'x' * 500},                             # demasiado largo
            b'[' * 5000,                                                       # JSON anidado sin fin
        ]
        for cuerpo in basura:
            with self.subTest(cuerpo=cuerpo):
                self.assertEqual(acepta(cuerpo), (False, 400))
        self.assertEqual(sum(self.r.eventos.values()), 2)
        self.assertEqual(sum(self.r.rechazados.values()), len(basura))
        self.assertEqual(set(self.r.rechazados), {'formato', 'nombre', 'etiquetas', 'muy_largo'})

    def test_no_se_puede_inflar_sin_limite(self):
        inicio = json.dumps({'e': 'inicio'}).encode()
        aceptados = sum(self.r.del_navegador(inicio)[0] for _ in range(5000))   # 5.000 de golpe, sin que pase el tiempo
        self.assertEqual(aceptados, metricas.BALDE)
        self.assertEqual(self.r.del_navegador(inicio), (False, 429))
        self.assertEqual(self.r.rechazados['ritmo'], 5000 - metricas.BALDE + 1)
        self.reloj.t += 1                                                       # un segundo después se repone RITMO
        self.assertEqual(sum(self.r.del_navegador(inicio)[0] for _ in range(1000)), int(metricas.RITMO))
        self.reloj.t += 3600                                                    # nunca se acumula más que el balde
        self.assertEqual(sum(self.r.del_navegador(inicio)[0] for _ in range(1000)), metricas.BALDE)
        # la basura no gasta el cupo de los eventos buenos
        self.reloj.t += 3600
        for _ in range(1000):
            self.r.del_navegador(b'basura')
        self.assertEqual(self.r.del_navegador(inicio), (True, 200))

    def test_volcado_jsonl(self):
        with tempfile.TemporaryDirectory() as tmp:
            archivo = Path(tmp) / 'sub' / 'metricas.jsonl'
            r = metricas.Registro(archivo, reloj=self.reloj)
            r.registrar('inicio')
            r.registrar('glosario_abierto', termino='uf')
            r.registrar('glosario_abierto', termino=RUT)   # rechazado: no se escribe
            lineas = [json.loads(x) for x in archivo.read_text(encoding='utf-8').splitlines()]
            self.assertEqual([{k: v for k, v in x.items() if k != 't'} for x in lineas],
                             [{'e': 'inicio'}, {'e': 'glosario_abierto', 'termino': 'uf'}])
            for x in lineas:   # la hora va truncada al minuto: no sirve para cruzar con la hora exacta de un caso
                self.assertRegex(x['t'], r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$')

    def test_volcado_que_falla_no_bota_nada(self):
        with tempfile.TemporaryDirectory() as tmp:
            ocupado = Path(tmp) / 'archivo'
            ocupado.write_text('x')
            r = metricas.Registro(ocupado / 'no' / 'se' / 'puede.jsonl')   # la carpeta es un archivo: no se puede crear
            self.assertTrue(r.registrar('inicio'))
            self.assertTrue(r.registrar('inicio'))
            self.assertEqual(r.total('inicio'), 2)

    def test_sin_volcado_por_defecto(self):
        self.assertIsNone(metricas.Registro().archivo)

    def test_las_listas_calzan_con_el_portal(self):
        datos = (RAIZ / 'web' / 'src' / 'habita' / 'datos.js').read_text(encoding='utf-8')
        preguntas = datos.split('export const PREGUNTAS = [')[1].split('\n]\n')[0]
        self.assertEqual(tuple(re.findall(r"^  \{ k: '(\w+)'", preguntas, re.M)), metricas.PREGUNTAS)
        glosario = datos.split('export const GLOSARIO = {')[1].split('\n}\n')[0]
        self.assertEqual(tuple(re.findall(r"^  (\w+): \[", glosario, re.M)), metricas.GLOSARIO)
        self.assertEqual(set(metricas.RUTAS) - {'ninguna'}, set(server.rutas.RUTAS))
        self.assertLessEqual(set(server.CAMPOS) | {'cut', 'otro'}, set(metricas.EVENTOS['validacion_error']['campo']))
        self.assertLessEqual(metricas.DEL_NAVEGADOR, set(metricas.EVENTOS))
        largo = max(len(json.dumps({'e': e, **{k: max(v, key=len) for k, v in metricas.EVENTOS[e].items()}}))
                    for e in metricas.DEL_NAVEGADOR)
        self.assertLess(largo, metricas.MAX_CUERPO)   # todo evento legítimo cabe en el tope


class EndpointTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.casos, self.registro = server.CASOS, metricas.REGISTRO
        server.CASOS = Path(self.tmp.name) / 'casos.json'
        self.volcado = Path(self.tmp.name) / 'metricas.jsonl'
        self.client = TestClient(server.app)
        entrar_oficina(self.client)   # antes de cambiar el registro: el ingreso no debe contarse en estas pruebas
        metricas.REGISTRO = metricas.Registro(self.volcado)

    def tearDown(self):
        self.client.close()
        server.CASOS, metricas.REGISTRO = self.casos, self.registro
        self.tmp.cleanup()

    def metricas(self):
        return self.client.get('/api/metricas').json()

    def evento(self, cuerpo):
        return self.client.post('/api/evento', content=cuerpo if isinstance(cuerpo, (bytes, str)) else json.dumps(cuerpo))

    def test_evento_acepta_la_lista_y_rechaza_el_resto(self):
        r = self.evento({'e': 'guia_abierta'})
        self.assertEqual((r.status_code, r.json()), (200, {'ok': True}))
        for cuerpo in [{'e': 'caso_enviado', 'lista': 'listo', 'ruta': 'mejorar'}, {'e': 'guia_abierta', 'nota': 'hola'},
                       {'e': 'otro'}, 'texto libre con ' + RUT, b'\xff', '[1,2]', json.dumps({'e': 'inicio', 'x': 'y' * 400})]:
            with self.subTest(cuerpo=cuerpo):
                r = self.evento(cuerpo)
                self.assertEqual((r.status_code, r.json()), (400, {'ok': False}))   # no repite lo que se envió
        m = self.metricas()
        self.assertEqual(m['eventos']['guia_abierta'], 1)
        self.assertEqual(m['eventos']['caso_enviado'], 0)
        self.assertEqual(sum(m['navegador_rechazados'].values()), 7)

    def test_evento_tiene_tope_de_ritmo(self):
        estados = [self.evento({'e': 'inicio'}).status_code for _ in range(metricas.BALDE + 40)]
        self.assertIn(429, estados)
        self.assertLess(self.metricas()['eventos']['inicio'], metricas.BALDE + 40)

    def test_chequeo_cuenta_categorias(self):
        self.client.post('/api/chequeo', json={**HOGAR, 'cut': '13127', 'situacion': SITUACION, 'hoy': '2026-12-06'})
        self.client.post('/api/chequeo', json={'age': 72, 'family_size': 1, 'rsh_percent': 40, 'savings_uf': 0, 'owns_home': True,
                                               'situacion': {'necesidad': 'mejorar', 'zona': 'rural'}})
        self.client.post('/api/chequeo', json={'age': 34})
        c = self.metricas()['chequeos']
        self.assertEqual(c['total'], 3)
        self.assertEqual(c['necesidad'], {'independencia': 1, 'mejorar': 1, 'arriendo': 0, 'ns': 1})
        self.assertEqual(c['zona'], {'urbana': 1, 'rural': 1, 'ns': 1})
        self.assertEqual(c['rutas']['mejorar'], 1)
        self.assertEqual(c['rutas']['sitio_familiar'], 1)
        self.assertEqual(sum(c['cumple'].values()), 3)
        self.assertGreaterEqual(c['con_programa'], 2)

    def test_errores_de_validacion_por_campo(self):
        self.client.post('/api/chequeo', json={'age': 130, 'savings_uf': -1, 'cut': '99999'})
        self.client.post('/api/chequeo', json={'age': 'abc'})
        self.client.post('/api/chequeo', content=b'esto no es json')
        m = self.metricas()
        self.assertEqual(m['validacion'], {'age': 2, 'savings_uf': 1, 'cut': 1, 'otro': 1})
        self.assertEqual(m['eventos']['chequeo_hecho'], 0)
        ruta = next(x for x in m['http']['rutas'] if x['ruta'] == 'POST /api/chequeo')
        self.assertEqual((ruta['n'], ruta['errores_4xx'], ruta['errores_5xx']), (3, 3, 0))

    def test_caso_enviado_y_orientado(self):
        r = self.client.post('/api/casos', json={'cut': '13127', 'hogar': HOGAR, 'situacion': SITUACION,
                                                 'contacto': {'nombre': 'Familia ficticia', 'telefono': '900000000'}, 'autoriza': True})
        codigo = r.json()['codigo']
        c = self.client.get('/api/casos?cut=13127').json()['casos'][0]
        orientacion = {'cut': '13127', 'decision': 'aprobada', 'ruta_id': c['evaluacion']['sugerida'],
                       'evaluacion_id': c['evaluacion']['id'], 'revision': 0, 'motivo': 'Mantener su red de cuidados.',
                       'siguiente_paso': 'Revisar antecedentes del terreno.', 'responsable': 'Funcionaria demo'}
        self.assertEqual(self.client.post(f'/api/casos/{codigo}/orientacion', json=orientacion).status_code, 200)
        self.assertEqual(self.client.post(f'/api/casos/{codigo}/orientacion', json=orientacion).status_code, 409)   # revisión vieja: no cuenta
        self.assertEqual(self.client.post(f'/api/casos/{codigo}/orientacion', json={**orientacion, 'revision': 1}).status_code, 200)
        m = self.metricas()
        self.assertEqual(m['casos']['enviados'], 1)
        self.assertEqual((m['casos']['orientados'], m['casos']['revisiones']), (1, 2))
        self.assertEqual([p['n'] for p in m['embudo'][-2:]], [1, 1])

    def test_chat_voz_lectura_y_uf(self):
        self.client.post('/api/chat', json={'q': '¿Qué es el DS 49?', 'hilo': 'prueba-metricas'})
        self.client.post('/api/voz', json={'autoriza': True, 'audio': ''})
        self.client.post('/api/voz', json={})
        self.client.post('/api/habla', json={'texto': 'hola', 'firma': 'x'})
        original, server.valor_uf = server.valor_uf, lambda: None
        try:
            self.assertEqual(self.client.get('/api/uf').json(), {'valor': None})
        finally:
            server.valor_uf = original
        m = self.metricas()
        self.assertEqual((m['chat']['preguntado'], m['chat']['respondido']), (1, 1))
        self.assertEqual(m['chat']['modos']['fragmentos'], 1)   # sin llave de modelo se muestran fragmentos
        self.assertEqual(sum(m['voz'].values()), 2)
        self.assertEqual(m['voz']['rechazada'], 1)
        self.assertEqual(sum(m['lectura'].values()), 1)
        self.assertEqual(m['uf']['sin_valor'], 1)

    def test_el_panel_no_se_cuenta_a_si_mismo(self):
        for _ in range(5):
            self.metricas()
        self.client.get('/api/comunas')
        self.client.get('/api/esto-no-existe')
        h = self.metricas()['http']
        self.assertEqual(h['total'], 2)
        self.assertEqual({x['ruta'] for x in h['rutas']}, {'GET /api/comunas', 'GET /api/(no existe)'})

    def test_nada_personal_en_lo_guardado(self):
        """Se meten RUT, teléfono, nombre, correo y un código de caso por todas las entradas; después se buscan
        en el volcado y en /api/metricas. Solo deben quedar nombres de eventos, categorías y números."""
        sucio = f'Soy {NOMBRE}, RUT {RUT}, fono {TELEFONO}, {CORREO}'
        r = self.client.post('/api/casos', json={'cut': '13127', 'hogar': HOGAR, 'situacion': SITUACION, 'autoriza': True,
                                                 'contacto': {'nombre': NOMBRE, 'telefono': TELEFONO, 'correo': CORREO}})
        codigo = r.json()['codigo']
        c = self.client.get('/api/casos?cut=13127').json()['casos'][0]
        self.client.post(f'/api/casos/{codigo}', json={'cut': '13127', 'nota': sucio, 'responsable': NOMBRE})
        self.client.post(f'/api/casos/{codigo}/orientacion', json={
            'cut': '13127', 'decision': 'aprobada', 'ruta_id': c['evaluacion']['sugerida'], 'evaluacion_id': c['evaluacion']['id'],
            'revision': 0, 'motivo': sucio, 'siguiente_paso': sucio, 'responsable': NOMBRE})
        self.client.post(f'/api/casos/{codigo}/consulta', json={'telefono4': TELEFONO[-4:]})
        self.client.post(f'/api/casos/{codigo}/consulta', json={'telefono4': '0000'})
        self.client.get(f'/api/{codigo}/{RUT}')                                   # dirección que no existe
        self.client.get(f'/api/comuna?cut={TELEFONO}&rut={RUT}')
        self.client.post('/api/chat', json={'q': sucio, 'hilo': NOMBRE})
        self.client.post('/api/pregunta', json={'q': sucio})
        self.client.post('/api/chequeo', json={**HOGAR, 'age': RUT, 'savings_uf': TELEFONO, 'cut': CORREO, NOMBRE: RUT})
        self.client.post('/api/chequeo', json={**HOGAR, 'situacion': {'necesidad': sucio}})
        self.client.post('/api/chequeo', json={**HOGAR, 'cut': '13127', 'situacion': SITUACION}, headers={'User-Agent': sucio.encode('ascii', 'ignore').decode()})
        self.client.post('/api/casos', json={'cut': '13127', 'hogar': HOGAR, 'contacto': {'nombre': NOMBRE, 'telefono': 'x'}})
        for cuerpo in [sucio, {'e': sucio}, {'e': 'inicio', 'rut': RUT}, {'e': 'glosario_abierto', 'termino': TELEFONO},
                       {'e': 'pregunta_respondida', 'pregunta': NOMBRE, 'ns': CORREO}, {'e': 'inicio', RUT: TELEFONO},
                       {'e': 'uf_conversor_usado', 'campo': codigo}]:
            self.assertEqual(self.evento(cuerpo).status_code, 400)
        self.evento({'e': 'inicio'})

        guardado = self.volcado.read_text(encoding='utf-8')
        resumen = json.dumps(self.metricas(), ensure_ascii=False)
        self.assertGreater(len(guardado.splitlines()), 5)    # la prueba no pasa «en vacío»: sí se guardaron eventos
        for texto in (guardado, resumen):
            for nombre, patron in [('RUT', RUT_RE), ('teléfono', TELEFONO_RE), ('correo', CORREO_RE), ('código de caso', CODIGO_RE), ('IP', IP_RE)]:
                self.assertIsNone(patron.search(texto), f'hay un {nombre} en lo guardado: {patron.search(texto)}')
            for trozo in ('Rosalinda', 'Quintanilla', 'testclient', '13127', 'Soy'):
                self.assertNotIn(trozo, texto)
        # Todo valor guardado es una categoría de la lista cerrada, y la hora va al minuto.
        for linea in guardado.splitlines():
            x = json.loads(linea)
            self.assertRegex(x.pop('t'), r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$')
            permitido = metricas.EVENTOS[x.pop('e')]
            self.assertEqual(x.keys(), permitido.keys())
            for k, v in x.items():
                self.assertIn(v, permitido[k])
        # Las rutas se nombran por su plantilla: el código del caso nunca aparece.
        rutas = {x['ruta'] for x in json.loads(resumen)['http']['rutas']}
        self.assertIn('POST /api/casos/{codigo}/consulta', rutas)
        self.assertIn('POST /api/casos/{codigo}/orientacion', rutas)

    def test_medir_no_bota_la_peticion(self):
        """Si el registro falla por dentro, el vecino recibe igual su respuesta."""
        class Roto(metricas.Registro):
            def registrar(self, *a, **k):
                raise RuntimeError('falla al contar')

            def peticion(self, *a, **k):
                raise RuntimeError('falla al contar')
        metricas.REGISTRO = Roto()
        r = self.client.post('/api/chequeo', json={**HOGAR, 'situacion': SITUACION})
        self.assertEqual(r.status_code, 200)
        self.assertIn('evaluacion', r.json())
        self.assertEqual(self.client.post('/api/chequeo', json={'age': -1}).status_code, 400)


if __name__ == '__main__':
    unittest.main()
