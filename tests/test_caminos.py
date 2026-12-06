"""Caminos nuevos: mejorar la vivienda (DS 27), vivienda rural (DS 10), construir en terreno propio o familiar
(DS 49 sitio propio), la cuarta ruta y los llamados abiertos. Nunca tocan la bandeja real ni llaman modelos."""
import os
os.environ['DEMO_NO_ENV'] = '1'
for key in ('LLM_API_KEY', 'INKLING_API_KEY', 'VELUM_API_KEY'):
    os.environ.pop(key, None)
import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
import server
from ayuda import entrar_oficina
from motor import llamados, rules, rutas

H = rules.Household
ANTIGUOS = ['ds49_compra_individual', 'ds1_tramo1', 'ds1_tramo2', 'ds1_tramo3', 'ds52_arriendo', 'ds52_arriendo_mayores']
NUEVOS = ['ds49_sitio_propio', 'ds10_sitio_residente', 'ds27_mejoramiento', 'ds27_banco_materiales', 'ds10_mejoramiento']
CUMPLE, FALTA, NO = 'cumple_requisitos_basicos', 'falta_dato', 'no_cumple'


def estado(key, **hogar):
    return rules.check(H(**hogar), key)['status']


def claves(**hogar):
    return sorted(r['key'] for r in rules.check_all(H(**hogar)))


def huella(e):
    e = {k: v for k, v in e.items() if k != 'id'}
    return hashlib.sha256(json.dumps(e, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).hexdigest()


class ProgramasNuevosTest(unittest.TestCase):
    """Cada programa en sus límites, con las cifras de su ficha."""

    def test_cada_resultado_dice_su_clave_y_su_ruta(self):
        for key, p in rules.PROGRAMS.items():
            r = rules.check(H(age=30), key)
            self.assertEqual((r['key'], r['ruta']), (key, p['ruta']))
            self.assertIn(r['ruta'], rutas.RUTAS)
        self.assertEqual(set(rules.PROGRAMS), set(ANTIGUOS) | set(NUEVOS))
        self.assertEqual({k: rules.PROGRAMS[k]['ruta'] for k in NUEVOS},
                         {'ds49_sitio_propio': 'sitio_familiar', 'ds10_sitio_residente': 'sitio_familiar',
                          'ds27_mejoramiento': 'mejorar', 'ds27_banco_materiales': 'mejorar', 'ds10_mejoramiento': 'mejorar'})

    def test_ds49_sitio_propio(self):
        base = dict(age=18, family_size=2, owns_home=False, has_land=True)
        self.assertEqual(estado('ds49_sitio_propio', **base, rsh_percent=40, savings_uf=10), CUMPLE)
        # hasta el 50 % y con las 10 UF de la postulación individual (las 15 UF son de la postulación en grupo)
        self.assertEqual(estado('ds49_sitio_propio', **base, rsh_percent=50, savings_uf=10), CUMPLE)
        r = rules.check(H(**base, rsh_percent=50, savings_uf=9), 'ds49_sitio_propio')
        self.assertEqual(r['fails'], ['Ahorro mínimo de 10 UF (le faltan 1 UF)'])
        self.assertIn('15 UF', r['note'])
        self.assertEqual(rules.check(H(**base, rsh_percent=40, savings_uf=9.5), 'ds49_sitio_propio')['fails'],
                         ['Ahorro mínimo de 10 UF (le faltan 0.5 UF)'])
        self.assertIn('El tramo del RSH no puede superar el 50 %',
                      rules.check(H(**base, rsh_percent=60, savings_uf=15), 'ds49_sitio_propio')['fails'])
        self.assertEqual(estado('ds49_sitio_propio', **{**base, 'age': 17}, rsh_percent=40, savings_uf=10), NO)
        # tener una vivienda es impedimento; persona sola solo con las excepciones del DS 49
        self.assertEqual(estado('ds49_sitio_propio', **{**base, 'owns_home': True}, rsh_percent=40, savings_uf=10), NO)
        self.assertEqual(estado('ds49_sitio_propio', **{**base, 'family_size': 1}, rsh_percent=40, savings_uf=10), NO)
        self.assertEqual(estado('ds49_sitio_propio', **{**base, 'family_size': 1, 'age': 60}, rsh_percent=40, savings_uf=10), CUMPLE)
        self.assertEqual(estado('ds49_sitio_propio', **base, rsh_percent=40, savings_uf=10,
                                foreigner_without_permanent_residence=True), NO)

    def test_ds49_sitio_propio_sin_tramo_pide_el_tramo_una_sola_vez(self):
        base = dict(age=30, family_size=3, owns_home=False, has_land=True)
        r = rules.check(H(**base, savings_uf=12), 'ds49_sitio_propio')
        self.assertEqual((r['status'], r['missing']), (FALTA, [rules.RSH_QUESTION]))
        # sin tramo solo se puede afirmar el mínimo más bajo (10 UF)
        self.assertEqual(rules.check(H(**base, savings_uf=9), 'ds49_sitio_propio')['fails'],
                         ['Ahorro mínimo de 10 UF (le faltan 1 UF)'])

    def test_ds27_mejoramiento(self):
        base = dict(age=18, owns_home=True)
        self.assertEqual(estado('ds27_mejoramiento', **base, rsh_percent=60, savings_uf=3), CUMPLE)
        self.assertIn('El tramo del RSH no puede superar el 60 %',
                      rules.check(H(**base, rsh_percent=70, savings_uf=3), 'ds27_mejoramiento')['fails'])
        self.assertEqual(rules.check(H(**base, rsh_percent=60, savings_uf=2), 'ds27_mejoramiento')['fails'],
                         ['Ahorro mínimo de 3 UF (le faltan 1 UF)'])
        self.assertEqual(rules.check(H(age=40, owns_home=False, rsh_percent=40, savings_uf=5), 'ds27_mejoramiento')['fails'],
                         ['Ser propietario o asignatario de la vivienda que se quiere mejorar'])
        self.assertEqual(estado('ds27_mejoramiento', age=40, rsh_percent=40, savings_uf=5), FALTA)   # no dijo si es dueño
        self.assertEqual(estado('ds27_mejoramiento', **{**base, 'age': 17}, rsh_percent=40, savings_uf=5), NO)
        self.assertEqual(estado('ds27_mejoramiento', **base, rsh_percent=40, savings_uf=5,
                                foreigner_without_permanent_residence=True), NO)
        nota = rules.PROGRAMS['ds27_mejoramiento']['note']
        for parte in ('5 UF', '7 UF', '950 UF', 'entidad patrocinante', 'más de 5.000 habitantes'):
            self.assertIn(parte, nota)

    def test_ds27_banco_de_materiales(self):
        base = dict(age=18, owns_home=True)
        self.assertEqual(estado('ds27_banco_materiales', **base, rsh_percent=40, savings_uf=1), CUMPLE)
        self.assertEqual(estado('ds27_banco_materiales', **base, rsh_percent=90, savings_uf=1), CUMPLE)
        self.assertEqual(rules.check(H(**base, rsh_percent=100, savings_uf=1), 'ds27_banco_materiales')['fails'],
                         ['El tramo del RSH no puede superar el 90 %'])
        self.assertEqual(rules.check(H(**base, rsh_percent=70, savings_uf=0.5), 'ds27_banco_materiales')['fails'],
                         ['Ahorro mínimo de 1 UF (le faltan 0.5 UF)'])
        self.assertEqual(estado('ds27_banco_materiales', age=40, owns_home=False, rsh_percent=70, savings_uf=2), NO)
        nota = rules.PROGRAMS['ds27_banco_materiales']['note']
        for parte in ('09-12-2026', '2 UF', '2.000 UF', '10 años', 'ser dueño de la vivienda'):
            self.assertIn(parte, nota)

    def test_ds10_sitio_del_residente(self):
        base = dict(age=30, owns_home=False, rural=True, has_land=True)
        for tramo, ahorro in ((40, 10), (50, 30), (60, 30), (70, 50), (100, 50)):
            with self.subTest(tramo=tramo):
                self.assertEqual(estado('ds10_sitio_residente', **base, rsh_percent=tramo, savings_uf=ahorro), CUMPLE)
                self.assertEqual(rules.check(H(**base, rsh_percent=tramo, savings_uf=ahorro - 1), 'ds10_sitio_residente')['fails'],
                                 [f'Ahorro mínimo de {ahorro} UF (le faltan 1 UF)'])
        # persona sola puede postular; tener una vivienda es impedimento para vivienda nueva
        self.assertEqual(estado('ds10_sitio_residente', **base, family_size=1, rsh_percent=40, savings_uf=10), CUMPLE)
        self.assertEqual(estado('ds10_sitio_residente', **{**base, 'owns_home': True}, rsh_percent=40, savings_uf=10), NO)
        # desde los 60 años no se exige ahorro; a los 59 sí
        self.assertEqual(estado('ds10_sitio_residente', **{**base, 'age': 60}, rsh_percent=40, savings_uf=0), CUMPLE)
        self.assertEqual(estado('ds10_sitio_residente', **{**base, 'age': 59}, rsh_percent=40, savings_uf=0), NO)
        # el tramo máximo lo fija el llamado: no se inventa un tope, pero el tramo se pide para saber el ahorro
        r = rules.check(H(**base, savings_uf=20), 'ds10_sitio_residente')
        self.assertEqual((r['status'], r['missing']), (FALTA, [rules.RSH_QUESTION]))
        self.assertIn('lo fija cada llamado', r['note'])
        self.assertIn('Entidad de Gestión Rural', r['note'])

    def test_ds10_mejoramiento(self):
        base = dict(age=30, rural=True, wants_improvement=True)
        for tramo, ahorro in ((40, 3), (50, 5), (60, 5), (70, 7), (100, 7)):
            with self.subTest(tramo=tramo):
                self.assertEqual(estado('ds10_mejoramiento', **base, rsh_percent=tramo, savings_uf=ahorro), CUMPLE)
                self.assertEqual(rules.check(H(**base, rsh_percent=tramo, savings_uf=ahorro - 1), 'ds10_mejoramiento')['fails'],
                                 [f'Ahorro mínimo de {ahorro} UF (le faltan 1 UF)'])
        self.assertEqual(estado('ds10_mejoramiento', **{**base, 'age': 60}, rsh_percent=70, savings_uf=0), CUMPLE)
        self.assertEqual(estado('ds10_mejoramiento', **{**base, 'age': 60}), CUMPLE)       # mayor: ni ahorro ni tramo que revisar aquí
        self.assertEqual(estado('ds10_mejoramiento', **{**base, 'age': 17}, rsh_percent=40, savings_uf=3), NO)
        # la vivienda puede acreditarse sin ser dueño: no se exige owns_home
        self.assertEqual(estado('ds10_mejoramiento', **base, owns_home=False, rsh_percent=40, savings_uf=3), CUMPLE)
        self.assertEqual(estado('ds10_mejoramiento', **base, rsh_percent=40, savings_uf=3,
                                foreigner_without_permanent_residence=True), NO)

    def test_cifras_y_fichas_de_los_programas_nuevos(self):
        P = rules.PROGRAMS
        self.assertEqual({k: P[k]['url'].rsplit('/', 1)[1] for k in NUEVOS},
                         {'ds49_sitio_propio': '82745', 'ds10_sitio_residente': '83930', 'ds27_mejoramiento': '5180',
                          'ds27_banco_materiales': '146973', 'ds10_mejoramiento': '111261'})
        self.assertEqual((P['ds49_sitio_propio']['max_rsh'], P['ds27_mejoramiento']['max_rsh'],
                          P['ds27_banco_materiales']['max_rsh']), (50, 60, 90))
        self.assertIsNone(P['ds10_sitio_residente']['max_rsh'])
        self.assertIsNone(P['ds10_mejoramiento']['max_rsh'])
        for k in NUEVOS:
            self.assertTrue(P[k]['note'] and P[k]['valid_as_of'].startswith('2026-'))


class SoloSiAplicaTest(unittest.TestCase):
    def test_sin_zona_ni_terreno_ni_vivienda_son_los_seis_de_siempre(self):
        for hogar in ({}, dict(age=34, family_size=3, rsh_percent=40, savings_uf=12, owns_home=False),
                      dict(owns_home=False, rural=False, has_land=False), dict(rural=True), dict(owns_home=None)):
            with self.subTest(hogar=hogar):
                self.assertEqual(claves(**hogar), sorted(ANTIGUOS))

    def test_mejoramiento_solo_para_duenos_o_quien_quiere_mejorar(self):
        self.assertEqual(claves(owns_home=True), sorted(ANTIGUOS + ['ds27_mejoramiento', 'ds27_banco_materiales']))
        self.assertEqual(claves(wants_improvement=True), sorted(ANTIGUOS + ['ds27_mejoramiento', 'ds27_banco_materiales']))
        self.assertEqual(claves(owns_home=True, rural=False), sorted(ANTIGUOS + ['ds27_mejoramiento', 'ds27_banco_materiales']))

    def test_ds10_solo_en_zona_rural_y_ahi_reemplaza_al_ds27(self):
        self.assertEqual(claves(owns_home=True, rural=True), sorted(ANTIGUOS + ['ds10_mejoramiento']))
        self.assertEqual(claves(wants_improvement=True, rural=True), sorted(ANTIGUOS + ['ds10_mejoramiento']))
        self.assertEqual(claves(rural=True, has_land=True), sorted(ANTIGUOS + ['ds49_sitio_propio', 'ds10_sitio_residente']))

    def test_construir_solo_con_terreno(self):
        self.assertEqual(claves(has_land=True), sorted(ANTIGUOS + ['ds49_sitio_propio']))
        self.assertEqual(claves(has_land=False, rural=True), sorted(ANTIGUOS))

    def test_el_servidor_deriva_el_contexto_de_la_situacion(self):
        def keys(situacion, **hogar):
            return sorted(p['key'] for p in server.chequear({**hogar, 'situacion': situacion})['programas'])
        self.assertEqual(keys(None), sorted(ANTIGUOS))
        self.assertEqual(keys({'necesidad': 'arriendo', 'zona': 'urbana'}), sorted(ANTIGUOS))
        self.assertEqual(keys({'necesidad': 'mejorar'}), sorted(ANTIGUOS + ['ds27_mejoramiento', 'ds27_banco_materiales']))
        self.assertEqual(keys({'necesidad': 'mejorar', 'zona': 'rural'}), sorted(ANTIGUOS + ['ds10_mejoramiento']))
        for sitio in ('propio', 'si'):
            self.assertEqual(keys({'necesidad': 'independencia', 'sitio_familiar': sitio}), sorted(ANTIGUOS + ['ds49_sitio_propio']))
            self.assertEqual(keys({'necesidad': 'independencia', 'sitio_familiar': sitio, 'zona': 'rural'}),
                             sorted(ANTIGUOS + ['ds49_sitio_propio', 'ds10_sitio_residente']))
        self.assertEqual(keys({'necesidad': 'independencia', 'sitio_familiar': 'no', 'zona': 'rural'}), sorted(ANTIGUOS))
        # el terreno solo importa cuando la necesidad es una vivienda independiente
        self.assertEqual(keys({'necesidad': 'arriendo', 'sitio_familiar': 'propio'}), sorted(ANTIGUOS))
        r = server.chequear({'owns_home': True, 'age': 50, 'rsh_percent': 40, 'savings_uf': 5})
        self.assertEqual((r['resumen']['total'], len(r['programas'])), (8, 8))
        self.assertEqual(r['resumen']['cumple'], sum(p['status'] == CUMPLE for p in r['programas']))

    def test_el_contexto_no_entra_por_el_formulario_del_hogar(self):
        for campo in rules.CONTEXT_FIELDS:
            self.assertNotIn(campo, server.CAMPOS)
        limpio = server.validar_hogar({'age': 30, 'rural': 'quizás', 'has_land': {'x': 1}, 'wants_improvement': 7})
        self.assertEqual(limpio, {'age': 30, 'cut': '', 'situacion': {'necesidad': None, 'tipo_mejora': None, 'sitio_familiar': None,
                                                                     'zona': None, 'prioridad': None}})
        r = server.chequear({'age': 30, 'rural': True, 'has_land': True, 'wants_improvement': True})
        self.assertEqual(sorted(p['key'] for p in r['programas']), sorted(ANTIGUOS))
        for malo in ({'zona': 'campo'}, {'zona': True}, {'sitio_familiar': 'quizas'}, {'zona': ['rural']}):
            with self.subTest(malo=malo), self.assertRaises(ValueError):
                server.validar_hogar({'age': 30, 'situacion': malo})


class CuatroRutasTest(unittest.TestCase):
    def evaluar(self, situacion, **hogar):
        return server.chequear({**hogar, 'situacion': situacion})['evaluacion']

    def ruta(self, e, identificador):
        return next(r for r in e['rutas'] if r['id'] == identificador)

    def test_forma_de_cada_ruta_y_programas_por_ruta(self):
        campos = {'id', 'nombre', 'estado', 'motivo', 'pendientes', 'fuentes', 'siguiente_paso', 'programas', 'vecino'}
        for s in ({}, {'necesidad': 'mejorar', 'zona': 'rural'}, {'necesidad': 'independencia', 'sitio_familiar': 'propio', 'zona': 'rural'}):
            r = server.chequear({'age': 40, 'owns_home': True, 'rsh_percent': 40, 'savings_uf': 5, 'situacion': s})
            e = r['evaluacion']
            self.assertEqual(e['version'], 'rutas-4')
            self.assertEqual([x['id'] for x in e['rutas']], list(rutas.RUTAS))
            self.assertEqual(set(e['situacion']), {'necesidad', 'tipo_mejora', 'sitio_familiar', 'zona', 'prioridad'})
            for x in e['rutas']:
                # lo común a toda ruta; el catálogo agrega, según la alternativa, modalidades, avisos y opción constructiva
                self.assertLessEqual(campos | {'programa'}, set(x))
                self.assertLessEqual(set(x) - campos, {'programa', 'modalidades', 'opcion_constructiva', 'aviso_llamado', 'aviso_requisitos'})
                self.assertLessEqual({'nombre', 'motivo', 'pendientes', 'siguiente_paso'}, set(x['vecino']))
                self.assertLessEqual(set(x['vecino']), {'nombre', 'motivo', 'pendientes', 'siguiente_paso', 'aviso_llamado'})
                self.assertIn(x['estado'], ('por_verificar', 'requiere_datos', 'no_aplica'))
                self.assertEqual(x['programas'], [p for p in r['programas'] if p['ruta'] == x['id']])
                self.assertTrue(x['fuentes'])
            self.assertEqual(sum(len(x['programas']) for x in e['rutas']), len(r['programas']))

    def test_sugerida_segun_la_necesidad(self):
        casos = [({}, None), ({'necesidad': 'mejorar'}, 'mejorar'), ({'necesidad': 'mejorar', 'zona': 'rural'}, 'mejorar'),
                 ({'necesidad': 'arriendo'}, 'arriendo'), ({'necesidad': 'independencia'}, 'otra_vivienda'),
                 ({'necesidad': 'independencia', 'sitio_familiar': 'no'}, 'otra_vivienda'),
                 ({'necesidad': 'independencia', 'sitio_familiar': 'si', 'prioridad': 'cuidados'}, 'sitio_familiar'),
                 ({'necesidad': 'independencia', 'sitio_familiar': 'si', 'prioridad': 'flexible'}, 'otra_vivienda'),
                 ({'necesidad': 'independencia', 'sitio_familiar': 'propio'}, 'sitio_familiar'),
                 ({'necesidad': 'independencia', 'sitio_familiar': 'propio', 'prioridad': 'flexible'}, 'sitio_familiar')]
        for s, sugerida in casos:
            with self.subTest(s=s):
                e = rutas.evaluar(s, [])
                self.assertEqual(e['sugerida'], sugerida)
                if sugerida:
                    self.assertEqual(self.ruta(e, sugerida)['estado'], 'por_verificar')

    def test_mejorar_ya_no_queda_sin_ruta(self):
        e = self.evaluar({'necesidad': 'mejorar'}, age=45, owns_home=True, rsh_percent=50, savings_uf=5)
        m = self.ruta(e, 'mejorar')
        self.assertEqual((e['sugerida'], m['estado']), ('mejorar', 'por_verificar'))
        self.assertEqual(sorted(p['key'] for p in m['programas']), ['ds27_banco_materiales', 'ds27_mejoramiento'])
        self.assertTrue(e['resumen'].startswith('Comenzar por revisar el mejoramiento'))
        self.assertTrue(e['vecino']['resumen'].startswith('Te sugerimos partir por mejorar o ampliar tu vivienda'))
        self.assertNotIn('no resuelve', e['vecino']['resumen'])
        self.assertIn('lo que nos dijiste que necesitas', m['vecino']['motivo'])
        self.assertEqual({f['url'] for f in m['fuentes']}, {rules.CA + '5180', rules.CA + '146973'})
        # sin zona declarada, la ruta pide confirmarla
        self.assertTrue(any('5.000 habitantes' in p for p in m['pendientes']))
        self.assertFalse(any('5.000 habitantes' in p for p in
                             self.ruta(self.evaluar({'necesidad': 'mejorar', 'zona': 'urbana'}), 'mejorar')['pendientes']))

    def test_mejorar_segun_la_necesidad_y_la_vivienda(self):
        self.assertEqual(self.ruta(rutas.evaluar({}, []), 'mejorar')['estado'], 'requiere_datos')
        self.assertEqual(self.ruta(self.evaluar({'necesidad': 'arriendo'}, owns_home=False), 'mejorar')['estado'], 'no_aplica')
        # quien tiene vivienda y pidió otra cosa conserva el mejoramiento como alternativa que la oficina puede elegir
        e = self.evaluar({'necesidad': 'arriendo'}, owns_home=True, age=50)
        m = self.ruta(e, 'mejorar')
        self.assertEqual((e['sugerida'], m['estado']), ('arriendo', 'por_verificar'))
        self.assertIn('alternativa', m['motivo'])
        self.assertIn('otra opción', m['vecino']['motivo'])

    def test_zona_rural_nombra_el_ds10_y_la_entidad_de_gestion_rural(self):
        e = self.evaluar({'necesidad': 'mejorar', 'zona': 'rural'}, age=45, owns_home=True, rsh_percent=40, savings_uf=3)
        m = self.ruta(e, 'mejorar')
        self.assertEqual(e['situacion']['zona'], 'rural')
        self.assertEqual([p['key'] for p in m['programas']], ['ds10_mejoramiento'])
        for texto in (e['resumen'], m['motivo'], ' '.join(m['pendientes'])):
            self.assertIn('DS 10', texto)
        self.assertIn('Entidad de Gestión Rural', e['resumen'] + m['motivo'])
        self.assertIn('Entidades de Gestión Rural', ' '.join(m['pendientes']))
        for texto in (e['vecino']['resumen'], m['vecino']['motivo']):
            self.assertIn('Habitabilidad Rural (se conoce como DS 10', texto)
        self.assertIn('entidades de gestión rural (', ' '.join(m['vecino']['pendientes']))
        self.assertEqual([f['url'] for f in m['fuentes']], [rules.CA + '111261'])
        self.assertNotIn('DS 27', ' '.join([m['motivo'], *m['pendientes']]))
        # construir en un terreno rural: mismas menciones en la ruta del terreno
        e = self.evaluar({'necesidad': 'independencia', 'sitio_familiar': 'propio', 'zona': 'rural'}, age=45, owns_home=False)
        s = self.ruta(e, 'sitio_familiar')
        self.assertEqual(sorted(p['key'] for p in s['programas']), ['ds10_sitio_residente', 'ds49_sitio_propio'])
        self.assertIn('DS 10', s['motivo'])
        self.assertIn('Entidad de Gestión Rural', s['pendientes'][-1])
        self.assertIn('Entidad de Gestión Rural (', s['vecino']['pendientes'][-1])
        self.assertIn('DS 10', e['resumen'])
        self.assertIn(rules.CA + '83930', [f['url'] for f in s['fuentes']])
        # zona urbana o sin declarar: ni una palabra del camino rural en la ruta del terreno
        for zona in ('urbana', None):
            s = self.ruta(self.evaluar({'necesidad': 'independencia', 'sitio_familiar': 'propio', 'zona': zona}), 'sitio_familiar')
            self.assertNotIn('DS 10', json.dumps(s, ensure_ascii=False))
        # la zona rural no cambia lo sugerido para arrendar ni lo ensucia con el DS 10
        e = self.evaluar({'necesidad': 'arriendo', 'zona': 'rural'})
        self.assertEqual(e['sugerida'], 'arriendo')
        self.assertNotIn('DS 10', e['resumen'] + e['vecino']['resumen'])

    def test_terreno_propio_no_es_lo_mismo_que_terreno_de_un_familiar(self):
        propio = self.ruta(rutas.evaluar({'necesidad': 'independencia', 'sitio_familiar': 'propio'}, []), 'sitio_familiar')
        familiar = self.ruta(rutas.evaluar({'necesidad': 'independencia', 'sitio_familiar': 'si'}, []), 'sitio_familiar')
        self.assertEqual((propio['estado'], familiar['estado']), ('por_verificar', 'por_verificar'))
        self.assertEqual(propio['nombre'], 'Evaluar construcción en sitio propio')
        self.assertEqual(familiar['nombre'], 'Evaluar una solución en sitio familiar')
        self.assertEqual(propio['vecino']['nombre'], 'Construir en tu terreno')
        self.assertEqual(familiar['vecino']['nombre'], 'Construir en el terreno de tu familia')
        self.assertIn('a su nombre', propio['motivo'])
        self.assertIn('a tu nombre', propio['vecino']['motivo'])
        self.assertIn('a tu nombre', propio['vecino']['pendientes'][0])
        self.assertIn('sitio familiar', familiar['motivo'])
        self.assertIn('tu familia tiene un terreno', familiar['vecino']['motivo'])
        self.assertIn('autorización', familiar['pendientes'][0])
        self.assertIn('autorización', familiar['vecino']['pendientes'][0])
        self.assertNotIn('autorización', propio['pendientes'][0] + propio['vecino']['pendientes'][0])
        e = rutas.evaluar({'necesidad': 'independencia', 'sitio_familiar': 'propio'}, [])
        self.assertEqual(e['situacion']['sitio_familiar'], 'propio')
        self.assertTrue(e['vecino']['resumen'].startswith('Te sugerimos partir por tu terreno'))
        sin = self.ruta(rutas.evaluar({'necesidad': 'independencia', 'sitio_familiar': 'no'}, []), 'sitio_familiar')
        self.assertEqual(sin['estado'], 'no_aplica')
        self.assertIn('ni tú ni tu familia', sin['vecino']['motivo'])

    def test_programas_sin_ruta_de_una_version_anterior_se_ubican_por_nombre(self):
        viejos = [{k: v for k, v in p.items() if k not in ('key', 'ruta')} for p in rules.check_all(H(age=30))]
        e = rutas.evaluar({'necesidad': 'arriendo'}, viejos)
        self.assertEqual([len(r['programas']) for r in e['rutas']], [0, 4, 2, 0, 0, 0, 0, 0, 0])

    def test_los_llamados_no_mueven_el_id_de_la_evaluacion(self):
        e = rutas.evaluar({'necesidad': 'mejorar', 'zona': 'rural'}, [])
        self.assertEqual(huella(e), e['id'])
        self.assertNotIn('llamados', e)


class BandejaTest(unittest.TestCase):
    """clasificar_caso con los programas nuevos."""

    def clasificar(self, situacion, **hogar):
        r = server.chequear({**hogar, 'situacion': situacion})
        return server.clasificar_caso(r['programas'], r['evaluacion']['situacion'])

    def test_duena_que_quiere_mejorar_y_cumple_el_ds27_queda_lista(self):
        lista, detalle = self.clasificar({'necesidad': 'mejorar'}, age=52, family_size=3, rsh_percent=50, savings_uf=6,
                                         savings_account_months=20, monthly_income_uf=40, owns_home=True)
        self.assertEqual(lista, 'listo')
        self.assertIn('DS 27, mejoramiento o ampliación', detalle)
        self.assertNotIn('DS 52', detalle)

    def test_quien_quiere_mejorar_no_queda_listo_por_cumplir_el_arriendo(self):
        hogar = dict(age=45, family_size=3, rsh_percent=70, savings_uf=0.5, savings_account_months=24, monthly_income_uf=15, owns_home=True)
        # tramo 100 % y 4 UF: ningún programa de mejoramiento, aunque el hogar tenga ahorro para el arriendo
        lista, detalle = self.clasificar({'necesidad': 'mejorar'}, **{**hogar, 'savings_uf': 4, 'rsh_percent': 100})
        self.assertEqual((lista, detalle), ('no_cumple', server.NINGUNO_MEJORAR))
        lista, detalle = self.clasificar({'necesidad': 'mejorar'}, **hogar)      # tramo 70 %: solo el Banco, y le falta ahorro
        self.assertEqual(lista, 'falta_poco')
        self.assertIn('Banco de Materiales', detalle)
        lista, _ = self.clasificar({'necesidad': 'mejorar'}, **{**hogar, 'rsh_percent': None, 'savings_uf': 4})
        self.assertEqual(lista, 'falta_dato')
        self.assertIn('mejorar la vivienda', server.detalle_familia(server.NINGUNO_MEJORAR))
        self.assertTrue(server.detalle_familia(server.NINGUNO_MEJORAR).startswith('Hoy no cumples'))

    def test_sin_necesidad_de_mejorar_la_bandeja_clasifica_como_siempre(self):
        r = server.chequear({'age': 34, 'family_size': 3, 'rsh_percent': 40, 'savings_uf': 12, 'savings_account_months': 14,
                             'monthly_income_uf': 14, 'owns_home': False})
        self.assertEqual(server.clasificar_caso(r['programas']), server.clasificar_caso(r['programas'], {'necesidad': 'arriendo'}))
        self.assertEqual(server.clasificar_caso(r['programas'])[0], 'listo')
        self.assertEqual(server.clasificar_caso([])[0], 'no_cumple')


class LlamadosTest(unittest.TestCase):
    HOY = '2026-12-06'
    DATOS = [
        {'id': 'tarde', 'programa_key': 'ds49_sitio_propio', 'ruta': 'sitio_familiar', 'nombre': 'Cierra después',
         'abre': '2026-05-05', 'cierra': '2026-12-15', 'alcance': 'Todo el país', 'url': 'https://example.org/b',
         'consultada': '2026-12-06', 'nota': 'Último cierre del año'},
        {'id': 'hoy', 'programa_key': None, 'ruta': 'sitio_familiar', 'nombre': 'Cierra hoy', 'abre': None,
         'cierra': '2026-12-06', 'alcance': 'Los Lagos', 'url': 'https://example.org/a', 'consultada': '2026-12-06', 'nota': ''},
        {'id': 'banco', 'programa_key': 'ds27_banco_materiales', 'ruta': 'mejorar', 'nombre': 'Banco de prueba',
         'abre': '2026-11-09', 'cierra': '2026-12-09', 'alcance': 'Todo el país', 'url': 'https://example.org/c',
         'consultada': '2026-12-06', 'nota': 'n'},
        {'id': 'cerrado', 'programa_key': 'ds52_arriendo', 'ruta': 'arriendo', 'nombre': 'Ya cerró', 'abre': '2026-06-01',
         'cierra': '2026-12-05', 'alcance': 'x', 'url': 'u', 'consultada': '2026-12-06', 'nota': ''},
        {'id': 'futuro', 'programa_key': 'ds1_tramo1', 'ruta': 'otra_vivienda', 'nombre': 'Aún no abre', 'abre': '2026-12-07',
         'cierra': '2027-01-15', 'alcance': 'x', 'url': 'u', 'consultada': '2026-12-06', 'nota': ''},
    ]

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.archivo = Path(self.tmp.name) / 'llamados.json'

    def tearDown(self):
        self.tmp.cleanup()

    def escribir(self, datos):
        self.archivo.write_text(datos if isinstance(datos, str) else json.dumps(datos, ensure_ascii=False), encoding='utf-8')
        return self.archivo

    def abiertos(self, hoy=HOY):
        return llamados.abiertos(hoy, rutas.RUTAS, self.archivo)

    def test_abierto_cerrado_y_aun_no_abre(self):
        self.escribir(self.DATOS)
        r = self.abiertos()
        self.assertEqual(list(r), list(rutas.RUTAS))
        self.assertEqual([x['nombre'] for x in r['sitio_familiar']], ['Cierra hoy', 'Cierra después'])   # orden por cierre
        self.assertEqual([x['nombre'] for x in r['mejorar']], ['Banco de prueba'])
        self.assertEqual((r['arriendo'], r['otra_vivienda']), ([], []))                                    # cerrado; aún no abre
        self.assertEqual([x['nombre'] for x in self.abiertos('2026-12-07')['otra_vivienda']], ['Aún no abre'])
        self.assertEqual([x['nombre'] for x in self.abiertos('2026-12-05')['arriendo']], ['Ya cerró'])
        self.assertEqual(self.abiertos('2027-01-16'), {r: [] for r in rutas.RUTAS})

    def test_dias_que_faltan_y_campos(self):
        self.escribir(self.DATOS)
        r = self.abiertos()
        self.assertEqual([x['dias'] for x in r['sitio_familiar']], [0, 9])
        self.assertEqual(r['mejorar'][0], {'nombre': 'Banco de prueba', 'cierra': '2026-12-09', 'dias': 3, 'alcance': 'Todo el país',
                                           'url': 'https://example.org/c', 'consultada': '2026-12-06', 'nota': 'n',
                                           'programa_key': 'ds27_banco_materiales'})
        self.assertIsNone(r['sitio_familiar'][0]['programa_key'])
        self.assertEqual(self.abiertos('2026-12-09')['mejorar'][0]['dias'], 0)
        self.assertEqual(self.abiertos('2026-12-10')['mejorar'], [])

    def test_archivo_ausente_o_danado_no_rompe(self):
        vacio = {r: [] for r in rutas.RUTAS}
        self.assertEqual(self.abiertos(), vacio)                       # no existe
        for basura in ('', '{no es json', '{"llamados": []}', 'null', '"texto"'):
            with self.subTest(basura=basura):
                self.escribir(basura)
                self.assertEqual(self.abiertos(), vacio)
        self.assertEqual(llamados.abiertos(self.HOY, archivo=Path(self.tmp.name) / 'no-existe.json'), {})

    def test_una_entrada_mal_escrita_no_bota_las_demas(self):
        malas = ['texto', None, {'nombre': 'Sin fechas', 'ruta': 'mejorar'},
                 {'nombre': 'Cierre raro', 'ruta': 'mejorar', 'cierra': '15-12-2026'},
                 {'nombre': 'Apertura rara', 'ruta': 'mejorar', 'abre': 'pronto', 'cierra': '2026-12-15'},
                 {'ruta': 'mejorar', 'cierra': '2026-12-15'}, {'nombre': 'Sin ruta', 'cierra': '2026-12-15'}]
        self.escribir(malas + self.DATOS)
        self.assertEqual([x['nombre'] for x in self.abiertos()['mejorar']], ['Banco de prueba'])
        self.assertEqual(len(llamados.leer(self.archivo)), len(self.DATOS))

    def test_el_chequeo_trae_los_llamados_en_la_raiz_y_no_en_la_evaluacion(self):
        self.escribir(self.DATOS)
        hogar = {'age': 52, 'owns_home': True, 'rsh_percent': 50, 'savings_uf': 6, 'situacion': {'necesidad': 'mejorar'}}
        with patch.object(server.llamados, 'ARCHIVO', self.archivo), TestClient(server.app) as c:
            a = c.post('/api/chequeo', json={**hogar, 'hoy': '2026-12-06'}).json()
            b = c.post('/api/chequeo', json={**hogar, 'hoy': '2027-02-01'}).json()
            malo = c.post('/api/chequeo', json={**hogar, 'hoy': 'mañana'})
            hoy_real = c.post('/api/chequeo', json=hogar).json()
        self.assertEqual(list(a['llamados']), list(rutas.RUTAS))
        self.assertEqual([x['nombre'] for x in a['llamados']['mejorar']], ['Banco de prueba'])
        self.assertEqual(a['llamados']['mejorar'][0]['dias'], 3)
        self.assertEqual(b['llamados'], {r: [] for r in rutas.RUTAS})
        self.assertEqual(a['evaluacion'], b['evaluacion'])                 # el calendario no mueve el id
        self.assertNotIn('llamados', a['evaluacion'])
        self.assertEqual(set(a), {'programas', 'evaluacion', 'resumen', 'comuna', 'lectura', 'llamados'})
        self.assertEqual(malo.status_code, 400)
        self.assertIn('AAAA-MM-DD', malo.json()['error'])
        self.assertEqual(set(hoy_real['llamados']), set(rutas.RUTAS))

    def test_sin_archivo_el_chequeo_responde_con_listas_vacias(self):
        with patch.object(server.llamados, 'ARCHIVO', self.archivo), TestClient(server.app) as c:
            r = c.post('/api/chequeo', json={'age': 30})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['llamados'], {x: [] for x in rutas.RUTAS})


class ExpedientesAnterioresTest(unittest.TestCase):
    """Lo guardado con «rutas-1» y «rutas-2» (tres rutas, sin zona) y con «rutas-3» (cuatro rutas, con zona) se
    consulta y se orienta tal cual quedó, también con el catálogo ampliado de «rutas-4»."""
    HOGAR = {'age': 34, 'family_size': 3, 'rsh_percent': 40, 'savings_uf': 12, 'savings_account_months': 14,
             'monthly_income_uf': 14, 'owns_home': False}
    SITUACION = {'necesidad': 'independencia', 'sitio_familiar': 'si', 'prioridad': 'cuidados'}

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

    def guardar_como(self, version, situacion=None):
        """Crea un caso y lo deja como lo guardaba esa versión. «rutas-1» y «rutas-2»: tres rutas, sin zona,
        programas sin clave ni ruta. «rutas-3»: cuatro rutas con zona, sin lo que agregó el catálogo de «rutas-4»."""
        r = self.client.post('/api/casos', json={'cut': '13127', 'hogar': self.HOGAR, 'situacion': situacion or self.SITUACION,
                                                 'contacto': {'nombre': 'Familia ficticia', 'telefono': '900000000'}, 'autoriza': True})
        self.assertEqual(r.status_code, 200, r.text)
        raw = server.leer_casos()
        caso = raw[0]

        def sin_nuevo(programas):
            return [{k: v for k, v in p.items() if k not in ('key', 'ruta')} for p in programas if p['key'] in ANTIGUOS]
        e = caso['evaluacion']
        e.pop('id')
        e['version'] = version
        e.pop('destacadas')                       # nada de esto existía antes de «rutas-4»
        e['situacion'].pop('tipo_mejora'); caso['situacion'].pop('tipo_mejora', None)
        tres = version in ('rutas-1', 'rutas-2')
        e['rutas'] = [x for x in e['rutas'] if x['id'] in ('sitio_familiar', 'otra_vivienda', 'arriendo') + (() if tres else ('mejorar',))]
        for x in e['rutas']:
            for nuevo in ('programa', 'modalidades', 'opcion_constructiva', 'aviso_llamado', 'aviso_requisitos'):
                x.pop(nuevo, None)
        if tres:
            caso['programas'] = sin_nuevo(caso['programas'])
            e['situacion'].pop('zona')
            caso['situacion'].pop('zona', None)
            for x in e['rutas']:
                x['programas'] = sin_nuevo(x['programas'])
                if version == 'rutas-1':
                    x.pop('vecino')
            if version == 'rutas-1':
                e.pop('vecino')
            if e['situacion']['necesidad'] == 'mejorar':      # antes no había ruta sugerida para mejorar
                e['sugerida'] = None
        e['id'] = huella(e)
        server.guardar_casos(raw)
        return r.json()['codigo'], copy.deepcopy(e)

    def decision(self, c, **cambios):
        return dict({'cut': '13127', 'decision': 'aprobada', 'ruta_id': 'sitio_familiar', 'evaluacion_id': c['evaluacion']['id'],
                     'revision': c.get('revision', 0), 'motivo': 'Mantener su red de cuidados.',
                     'siguiente_paso': 'Revisar antecedentes del terreno.', 'responsable': 'Funcionaria demo'}, **cambios)

    def test_se_consultan_y_orientan_con_su_id_original(self):
        for version in ('rutas-1', 'rutas-2', 'rutas-3'):
            with self.subTest(version=version):
                server.guardar_casos([])
                codigo, antigua = self.guardar_como(version)
                with patch.object(server.rutas, 'evaluar', side_effect=AssertionError('No recalcular')):
                    c = self.client.get('/api/casos?cut=13127').json()['casos'][0]
                    self.assertEqual(c['evaluacion'], antigua)
                    self.assertEqual((c['evaluacion']['version'], len(c['evaluacion']['rutas'])), (version, 4 if version == 'rutas-3' else 3))
                    self.assertEqual('zona' in c['evaluacion']['situacion'], version == 'rutas-3')
                    self.assertTrue(c['evaluacion_actualizable'])          # se ofrece actualizar, no se hace sola
                    self.assertEqual(c['trabajo']['estado'], 'por_revisar')  # la mesa de trabajo lee el expediente antiguo
                    consulta = self.client.post(f'/api/casos/{codigo}/consulta', json={'telefono4': '0000'}).json()
                    self.assertEqual(consulta['preliminar']['evaluacion'], antigua)
                    r = self.client.post(f'/api/casos/{codigo}/orientacion', json=self.decision(c))
                    self.assertEqual(r.status_code, 200, r.text)
                guardado = server.leer_casos()[0]
                self.assertEqual(guardado['orientacion']['evaluacion_id'], antigua['id'])
                self.assertEqual(guardado['evaluacion'], antigua)
                consulta = self.client.post(f'/api/casos/{codigo}/consulta', json={'telefono4': '0000'}).json()
                self.assertEqual(consulta['orientacion']['ruta_id'], 'sitio_familiar')
                esperado = 'Evaluar una solución en sitio familiar' if version == 'rutas-1' else 'Construir en el terreno de tu familia'
                self.assertEqual(consulta['orientacion']['ruta'], esperado)

    def test_un_expediente_anterior_no_gana_la_ruta_mejorar(self):
        codigo, antigua = self.guardar_como('rutas-2', {'necesidad': 'mejorar'})
        c = self.client.get('/api/casos?cut=13127').json()['casos'][0]
        self.assertEqual(c['evaluacion'], antigua)
        self.assertIsNone(c['evaluacion']['sugerida'])
        for ruta in ('mejorar', 'sitio_familiar', 'otra_vivienda', 'arriendo'):
            r = self.client.post(f'/api/casos/{codigo}/orientacion', json=self.decision(c, ruta_id=ruta, decision='modificada'))
            self.assertEqual(r.status_code, 400, ruta)

    def test_un_caso_nuevo_para_mejorar_si_se_puede_aprobar(self):
        hogar = {**self.HOGAR, 'owns_home': True, 'savings_uf': 5}
        r = self.client.post('/api/casos', json={'cut': '13127', 'hogar': hogar, 'situacion': {'necesidad': 'mejorar', 'zona': 'urbana'},
                                                 'contacto': {'nombre': 'Familia ficticia', 'telefono': '900000000'}, 'autoriza': True})
        self.assertEqual(r.status_code, 200, r.text)
        c = self.client.get('/api/casos?cut=13127').json()['casos'][0]
        self.assertEqual((c['lista'], c['situacion']['zona'], c['evaluacion']['version']), ('listo', 'urbana', 'rutas-4'))
        self.assertIn('DS 27', c['detalle'])
        r = self.client.post(f"/api/casos/{c['codigo']}/orientacion", json=self.decision(c, ruta_id='mejorar'))
        self.assertEqual(r.status_code, 200, r.text)
        consulta = self.client.post(f"/api/casos/{c['codigo']}/consulta", json={'telefono4': '0000'}).json()
        self.assertEqual(consulta['orientacion']['ruta'], 'Mejorar o ampliar tu vivienda')
        self.assertEqual(consulta['preliminar']['titulo'], 'Cumples lo básico')


if __name__ == '__main__':
    unittest.main()


class LlamadosPorCaso(unittest.TestCase):
    """Al vecino solo se le muestran llamados que puede usar: de su zona y con postulación individual."""

    def test_filtra_por_zona_y_grupos(self):
        import json, tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            archivo = Path(tmp) / 'llamados.json'
            archivo.write_text(json.dumps([
                {'nombre': 'Rural', 'ruta': 'mejorar', 'abre': None, 'cierra': '2026-12-20', 'zona': 'rural'},
                {'nombre': 'Urbano', 'ruta': 'mejorar', 'abre': None, 'cierra': '2026-12-21', 'zona': 'urbana'},
                {'nombre': 'Comités', 'ruta': 'mejorar', 'abre': None, 'cierra': '2026-12-22', 'solo_grupos': True},
                {'nombre': 'Todos', 'ruta': 'mejorar', 'abre': None, 'cierra': '2026-12-23'}]), encoding='utf-8')
            nombres = lambda **k: [x['nombre'] for x in llamados.abiertos('2026-12-06', ('mejorar',), archivo, **k)['mejorar']]
            self.assertEqual(nombres(), ['Rural', 'Urbano', 'Comités', 'Todos'])
            self.assertEqual(nombres(zona='rural', grupos=False), ['Rural', 'Todos'])
            self.assertEqual(nombres(zona='urbana'), ['Urbano', 'Comités', 'Todos'])
            self.assertEqual(nombres(grupos=False), ['Rural', 'Urbano', 'Todos'])   # zona sin declarar: no se oculta nada por zona
