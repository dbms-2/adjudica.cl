"""Casos límite del motor, generados: se recorre el producto cartesiano de los valores de borde de cada dato
(justo bajo el límite, en el límite, «no lo sé») y se compara el motor con una tabla escrita aparte, `FICHA`,
copiada de las fuentes (docs/caminos-requisitos.md, fichas de ChileAtiende y decretos en chunks.jsonl). Invariantes:

  · nunca «cumple» si lo declarado viola un requisito de la ficha;
  · nunca «no cumple» por algo que un dato que falta todavía puede cambiar;
  · ninguna combinación lanza una excepción, y cada razón sale a la vez como texto y como dato;
  · con la necesidad declarada siempre hay una ruta sugerida, coherente con ella.

Uso suelto:  .venv/bin/python tests/test_limites.py --resumen     (cuenta casos y diferencias, sin unittest)
"""
import hashlib
import itertools
import json
import os
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

os.environ['DEMO_NO_ENV'] = '1'
os.environ.setdefault('HABITA_CASOS', os.devnull)
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
from motor import rules, rutas  # noqa: E402

CUMPLE, FALTA, NO = 'cumple_requisitos_basicos', 'falta_dato', 'no_cumple'
SOLO_49 = ('mayor', 'has_disability', 'is_widow', 'is_indigenous')
# Lo que dice cada ficha, sin mirar rules.PROGRAMS. `ahorro` es una cifra o {tramo máximo: UF}; `mayores` dice qué
# pasa con el ahorro desde los 60 años; `dueno` False = no puede tener vivienda, True = debe ser suya, None = no se mira.
FICHA = {
    'ds49_compra_individual': dict(rsh=40, ahorro=10, dueno=False, solo=SOLO_49, residencia=True),
    'ds1_tramo1': dict(rsh=60, rsh_mayores=90, ahorro=30, meses=12, dueno=False, residencia=True),
    'ds1_tramo2': dict(rsh=80, rsh_mayores=90, ahorro=40, meses=12, dueno=False, residencia=True),
    'ds1_tramo3': dict(ahorro=80, meses=12, dueno=False, residencia=True),
    'ds52_arriendo': dict(rsh=70, ahorro=4, dueno=False, solo=('mayor',), ingreso=(7, 25, 8)),
    'ds52_arriendo_mayores': dict(rsh=70, dueno=False, edad=60, edad_discapacidad=18, ingreso_minimo=5),
    'ds49_sitio_propio': dict(rsh=50, ahorro=10, dueno=False, solo=SOLO_49, residencia=True),
    'ds10_sitio_residente': dict(ahorro={40: 10, 60: 30, 100: 50}, mayores='exento', dueno=False, residencia=True),
    'ds27_mejoramiento': dict(rsh=60, ahorro=3, mayores=('rebaja', 2), dueno=True, residencia=True),
    'ds27_banco_materiales': dict(rsh=90, ahorro=1, dueno=True, residencia=True),
    'ds10_mejoramiento': dict(ahorro={40: 3, 60: 5, 100: 7}, mayores='exento', residencia=True),
}
BANDERAS = ('has_disability', 'is_widow', 'is_indigenous', 'foreigner_without_permanent_residence')


def esperado(key, h):
    """Estado que corresponde según la ficha: una violación cierta manda; si no, lo que falta saber."""
    f = FICHA[key]
    viola, pendiente = [], []
    edad, tramo = h.get('age'), h.get('rsh_percent')
    mayor = None if edad is None else edad >= 60
    if edad is None:
        pendiente.append('edad')
    else:
        minima = f.get('edad', 18)
        if h.get('has_disability') and 'edad_discapacidad' in f:
            minima = f['edad_discapacidad']
        if edad < minima:
            viola.append('edad')
    if 'rsh' in f:
        if tramo is None:
            pendiente.append('tramo')
        elif tramo > f.get('rsh_mayores', f['rsh']):
            viola.append('tramo')
        elif tramo > f['rsh'] and mayor is False:
            viola.append('tramo')           # con edad desconocida no se afirma: puede tener 60 o más
    if 'ahorro' in f:
        tabla = f['ahorro'] if isinstance(f['ahorro'], dict) else {100: f['ahorro']}
        exento = f.get('mayores') == 'exento' and mayor is True
        if not exento:
            if tramo is None and len(tabla) > 1:
                pendiente.append('tramo')
                minimo = min(tabla.values())                      # lo único que se puede afirmar sin el tramo
            else:
                minimo = next(uf for tope, uf in sorted(tabla.items()) if (tramo or 0) <= tope)
            if f.get('mayores') and mayor is not False:           # 60 o más, o edad desconocida: lo más bajo
                minimo = 0 if f['mayores'] == 'exento' else max(0, minimo - f['mayores'][1])
            if minimo > 0:
                if h.get('savings_uf') is None:
                    pendiente.append('ahorro')
                elif h['savings_uf'] < minimo:
                    viola.append('ahorro')
    if f.get('dueno') is not None:
        if h.get('owns_home') is None:
            pendiente.append('dueno')
        elif h['owns_home'] != f['dueno']:
            viola.append('dueno')
    if 'solo' in f:
        personas = h.get('family_size')
        if personas is None:
            pendiente.append('personas')
        elif personas <= 1 and not any(h.get(c) for c in f['solo'] if c != 'mayor'):
            if 'mayor' not in f['solo'] or mayor is False:
                viola.append('solo')
    if 'ingreso' in f:
        desde, hasta, extra = f['ingreso']
        ingreso, personas = h.get('monthly_income_uf'), h.get('family_size')
        if ingreso is None:
            pendiente.append('ingreso')
        elif ingreso < desde:
            viola.append('ingreso')
        elif personas is not None and ingreso > hasta + extra * max(0, personas - 3):
            viola.append('ingreso')
    if 'ingreso_minimo' in f:
        if h.get('monthly_income_uf') is None:
            pendiente.append('ingreso')
        elif h['monthly_income_uf'] < f['ingreso_minimo']:
            viola.append('ingreso')
    if 'meses' in f:
        if h.get('savings_account_months') is None:
            pendiente.append('meses')
        elif h['savings_account_months'] < f['meses']:
            viola.append('meses')
    if f.get('residencia') and h.get('foreigner_without_permanent_residence'):
        viola.append('residencia')
    return NO if viola else FALTA if pendiente else CUMPLE


def bordes(key):
    """Valores de borde de cada dato para un programa: los límites de su ficha, un pelo menos, y «no lo sé»."""
    f = FICHA[key]
    ahorros = {None, 0}
    if 'ahorro' in f:
        cifras = set(f['ahorro'].values()) if isinstance(f['ahorro'], dict) else {f['ahorro']}
        if isinstance(f.get('mayores'), tuple):
            cifras |= {max(0, c - f['mayores'][1]) for c in cifras}
        for c in cifras:
            ahorros |= {round(c - 0.01, 2), c, c + 0.5}
    ingresos = (None, 4.99, 5, 6.99, 7, 25, 25.01, 33, 33.01, 41, 41.01) if 'ingreso' in f or 'ingreso_minimo' in f else (None, 10)
    banderas = [()] + [(b,) for b in BANDERAS if b in f.get('solo', ()) or (b == 'has_disability' and 'edad_discapacidad' in f)
                       or b == 'foreigner_without_permanent_residence']
    return dict(
        age=(None, 17, 18, 59, 60, 61),
        rsh_percent=(None, 40, 50, 60, 70, 80, 90, 100),
        savings_uf=tuple(sorted(ahorros, key=lambda x: (x is not None, x or 0))),
        owns_home=(None, False, True),
        family_size=(None, 1, 2, 3, 4, 5) if 'solo' in f or 'ingreso' in f else (None, 1),
        monthly_income_uf=ingresos,
        savings_account_months=(None, 0, 11, 12) if 'meses' in f else (None, 0),
        banderas=banderas)


def hogares(key):
    b = bordes(key)
    campos = [c for c in b if c != 'banderas']
    for valores in itertools.product(*(b[c] for c in campos)):
        for banderas in b['banderas']:
            yield {**dict(zip(campos, valores)), **{x: True for x in banderas}}


def diferencias(modulo=rules):
    """(casos recorridos, Counter de (programa, esperado, obtenido)) del producto cartesiano completo."""
    n, dif = 0, Counter()
    for key in FICHA:
        for h in hogares(key):
            n += 1
            obtenido = modulo.check(modulo.Household(**h), key)['status']
            if obtenido != esperado(key, h):
                dif[(key, esperado(key, h), obtenido)] += 1
    return n, dif


def patrones_de_la_guia():
    """Las expresiones con que guia.js lee `fails`, tal como están escritas allá: [(regex, tipo)]."""
    fuente = (RAIZ / 'web/src/habita/guia.js').read_text(encoding='utf-8')
    bloque = fuente[fuente.index('const PATRONES = ['):fuente.index('export const leerFalta')]
    return [(re.compile(expr), tipo) for expr, tipo in re.findall(r"\[/(.+?)/, .*?tipo: '(\w+)'", bloque)]


class LimitesDelMotorTest(unittest.TestCase):
    def test_la_tabla_cubre_los_once_programas(self):
        self.assertEqual(set(FICHA), set(rules.PROGRAMS))

    def test_el_motor_coincide_con_la_ficha_en_todos_los_bordes(self):
        n, dif = diferencias()
        self.assertGreater(n, 100_000)
        graves = {k: v for k, v in dif.items() if k[2] == CUMPLE}      # dijo «cumple» y viola o falta un dato
        self.assertEqual(graves, {}, 'el motor dice «cumple» donde la ficha no')
        self.assertEqual(dict(dif), {}, 'el motor y la ficha no dicen lo mismo')

    def test_cada_razon_sale_como_texto_y_como_dato_y_la_guia_la_lee_igual(self):
        patrones = patrones_de_la_guia()
        self.assertGreaterEqual(len(patrones), 9)
        tipos, vistos = set(), set()
        for key in FICHA:
            for h in hogares(key):
                r = rules.check(rules.Household(**h), key)
                if (len(r['fails']) != len(r['faltas']) or len(r['missing']) != len(r['por_saber'])
                        or r['status'] != (NO if r['fails'] else FALTA if r['missing'] else CUMPLE)):
                    self.fail(f'razones y datos no calzan: {key} {h} {r}')
                for texto, falta in zip(r['fails'], r['faltas']):
                    if (texto, falta['texto']) in vistos:       # cada par se revisa una vez: son pocos y se repiten mucho
                        continue
                    vistos.add((texto, falta['texto']))
                    tipos.add(falta['tipo'])
                    leido = next((tipo for expr, tipo in patrones if expr.search(texto)), 'otro')
                    # la guía antigua no conocía «no_propietario»: lo leía como «otro» y no decía nada
                    self.assertEqual(leido, 'otro' if falta['tipo'] == 'no_propietario' else falta['tipo'], texto)
                    # lo que lee la familia va en «tú», con coma decimal y sin siglas sin explicar
                    self.assertNotRegex(falta['texto'], r'\b(le faltan|usted|su hogar|RSH)\b|\d\.\d')
                    if falta['tipo'] == 'ahorro':
                        self.assertAlmostEqual(falta['minimo'] - h['savings_uf'], falta['falta'], places=6)
                        self.assertGreater(falta['falta'], 0)
                for p in r['por_saber']:
                    if (p['campo'], p['texto']) not in vistos:
                        vistos.add((p['campo'], p['texto']))
                        self.assertIn(p['campo'], rules.Household.__dataclass_fields__)
                        self.assertNotRegex(p['texto'], r'\b(usted|su)\b')
                        json.dumps(r)
        self.assertEqual(tipos, {'edad', 'tramo', 'ahorro', 'propietario', 'no_propietario', 'grupo', 'ingreso',
                                 'antiguedad', 'residencia'})

    def test_valores_fuera_de_lo_esperado_no_botan_el_motor(self):
        raros = [dict(), dict(age=0), dict(age=120, rsh_percent=101, savings_uf=0), dict(rsh_percent=0, savings_uf=1e9),
                 dict(age=60, rsh_percent=45, savings_uf=0.001, family_size=0, monthly_income_uf=0, savings_account_months=0),
                 dict(age=30, family_size=20, monthly_income_uf=1000, owns_home=True, rural=True, has_land=True, wants_improvement=True)]
        for h in raros:
            for key in rules.PROGRAMS:
                with self.subTest(h=h, key=key):
                    self.assertIn(rules.check(rules.Household(**h), key)['status'], (CUMPLE, FALTA, NO))
            rules.check_all(rules.Household(**h))


class RutasEnLosBordesTest(unittest.TestCase):
    """Todas las situaciones declarables × hogares típicos y raros: dueño que pide arriendo, rural sin terreno,
    60 años o más en cada necesidad, datos sin responder."""

    HOGARES = [dict(zip(('age', 'rsh_percent', 'savings_uf', 'owns_home', 'family_size'), v)) for v in itertools.product(
        (30, 60), (None, 40), (0,), (None, False, True), (1,))] + [dict(age=None, rsh_percent=100, savings_uf=100, owns_home=True, family_size=3)]

    def situaciones(self):
        opciones = [(None,) + rutas.OPCIONES[c] for c in ('necesidad', 'sitio_familiar', 'zona', 'prioridad')]
        for necesidad, sitio, zona, prioridad in itertools.product(*opciones):
            yield dict(necesidad=necesidad, sitio_familiar=sitio, zona=zona, prioridad=prioridad)

    def test_siempre_hay_ruta_sugerida_coherente_con_la_necesidad(self):
        import server
        n = 0
        for situacion in self.situaciones():
            for hogar in self.HOGARES:
                n += 1
                r = server.chequear({**{k: v for k, v in hogar.items() if v is not None}, 'situacion': situacion})
                e, s = r['evaluacion'], r['evaluacion']['situacion']
                necesidad, sitio = s['necesidad'], s['sitio_familiar']
                caso = (situacion, hogar)
                por_id = {x['id']: x for x in e['rutas']}
                self.assertEqual(tuple(por_id), rutas.RUTAS, caso)
                if necesidad is None:
                    self.assertIsNone(e['sugerida'], caso)
                    self.assertTrue(all(x['estado'] == 'requiere_datos' for x in e['rutas']), caso)
                else:
                    aceptables = {'mejorar': {'mejorar'}, 'arriendo': {'arriendo'},
                                  'independencia': {'otra_vivienda'} | ({'sitio_familiar'} if sitio in ('propio', 'si') else set())}
                    self.assertIn(e['sugerida'], aceptables[necesidad], caso)
                    if sitio == 'propio':
                        self.assertEqual(e['sugerida'], 'sitio_familiar', caso)
                    self.assertEqual(por_id[e['sugerida']]['estado'], 'por_verificar', caso)
                    self.assertTrue(e['vecino']['resumen'].startswith('Te sugerimos partir por'), caso)
                # cada programa evaluado aparece en su ruta, y solo si aplica al caso declarado
                claves = {p['key'] for p in r['programas']}
                self.assertEqual({p['key'] for x in e['rutas'] for p in x['programas']}, claves, caso)
                self.assertTrue(all(p['ruta'] == x['id'] for x in e['rutas'] for p in x['programas']), caso)
                rural, terreno = s['zona'] == 'rural', sitio in ('propio', 'si')
                self.assertEqual('ds10_sitio_residente' in claves, rural and terreno, caso)
                self.assertEqual('ds49_sitio_propio' in claves, terreno, caso)
                mejora = necesidad == 'mejorar' or hogar['owns_home'] is True
                self.assertEqual('ds10_mejoramiento' in claves, rural and mejora, caso)
                self.assertEqual('ds27_mejoramiento' in claves, (not rural) and mejora, caso)
                # ninguna ruta que no aplica trae un programa que «cumple» como si fuera el camino
                self.assertEqual(e['version'], rutas.VERSION)
                sin_id = {k: v for k, v in e.items() if k != 'id'}
                huella = hashlib.sha256(json.dumps(sin_id, sort_keys=True, ensure_ascii=False,
                                                   separators=(',', ':')).encode('utf-8')).hexdigest()
                self.assertEqual(e['id'], huella, caso)
                lista, detalle = server.clasificar_caso(r['programas'], s)
                self.assertIn(lista, server.LISTAS_CASO, caso)
                self.assertTrue(detalle, caso)
        self.assertEqual(n, 240 * len(self.HOGARES))

    def test_combinaciones_raras_con_nombre(self):
        import server

        def ver(hogar, **situacion):
            r = server.chequear({**hogar, 'situacion': situacion})
            return r['evaluacion']['sugerida'], {p['key']: p['status'] for p in r['programas']}

        base = dict(age=45, rsh_percent=50, savings_uf=50, family_size=3, monthly_income_uf=15, savings_account_months=24)
        # dueño que pide arriendo: el camino es el que pidió, pero el DS 52 no es para dueños de una vivienda
        sugerida, estados = ver({**base, 'owns_home': True}, necesidad='arriendo', zona='urbana')
        self.assertEqual((sugerida, estados['ds52_arriendo'], estados['ds27_mejoramiento']), ('arriendo', NO, CUMPLE))
        # rural sin terreno que busca vivienda: no se le ofrece construir, y el DS 10 no aparece
        sugerida, estados = ver({**base, 'owns_home': False}, necesidad='independencia', sitio_familiar='no', zona='rural')
        self.assertEqual(sugerida, 'otra_vivienda')
        self.assertFalse(any(k.startswith('ds10') for k in estados))
        # rural que quiere mejorar una casa que no está a su nombre: el DS 10 no exige ser el dueño inscrito
        sugerida, estados = ver({**base, 'owns_home': False}, necesidad='mejorar', zona='rural')
        self.assertEqual((sugerida, estados['ds10_mejoramiento']), ('mejorar', CUMPLE))
        self.assertNotIn('ds27_mejoramiento', estados)
        # 60 años, sola, sin ahorro: arriendo regular sin grupo familiar (falla solo por ahorro), arriendo de mayores sí
        mayor = dict(age=60, rsh_percent=70, savings_uf=0, family_size=1, monthly_income_uf=7, savings_account_months=0, owns_home=False)
        sugerida, estados = ver(mayor, necesidad='arriendo')
        self.assertEqual((sugerida, estados['ds52_arriendo_mayores']), ('arriendo', CUMPLE))
        r = rules.check(rules.Household(**mayor), 'ds52_arriendo')
        self.assertEqual([f['tipo'] for f in r['faltas']], ['ahorro'])
        # 60 años en cada programa de mejoramiento: rebaja de 2 UF en el DS 27, sin ahorro en el DS 10, nada en el Banco
        duena = dict(age=60, rsh_percent=60, savings_uf=1, owns_home=True)
        self.assertEqual(ver(duena, necesidad='mejorar', zona='urbana')[1],
                         {**ver(duena, necesidad='mejorar', zona='urbana')[1], 'ds27_mejoramiento': CUMPLE, 'ds27_banco_materiales': CUMPLE})
        self.assertEqual(rules.check(rules.Household(**{**duena, 'age': 59}), 'ds27_mejoramiento')['fails'],
                         ['Ahorro mínimo de 3 UF (le faltan 2 UF)'])
        self.assertEqual(rules.check(rules.Household(**{**duena, 'savings_uf': 0.5}), 'ds27_banco_materiales')['status'], NO)
        self.assertEqual(ver({**duena, 'savings_uf': 0}, necesidad='mejorar', zona='rural')[1]['ds10_mejoramiento'], CUMPLE)
        # sin la edad no se afirma «no cumple» por algo que los 60 años cambian
        sin_edad = dict(rsh_percent=90, savings_uf=45, owns_home=False, savings_account_months=12)
        self.assertEqual(rules.check(rules.Household(**sin_edad), 'ds1_tramo1')['status'], FALTA)
        self.assertEqual(rules.check(rules.Household(**{**sin_edad, 'rsh_percent': 100}), 'ds1_tramo1')['status'], NO)


def _resumen(modulo=rules):
    n, dif = diferencias(modulo)
    graves = sum(v for k, v in dif.items() if k[2] == CUMPLE)
    falsos_no = sum(v for k, v in dif.items() if k[2] == NO)
    print(f"{n} casos de borde; {sum(dif.values())} diferencias con la ficha "
          f"({graves} dicen «cumple» sin corresponder, {falsos_no} dicen «no cumple» sin un requisito cierto violado)")
    por_programa = Counter()
    for (key, espera, sale), v in dif.items():
        por_programa[f"{key}: la ficha da «{espera}» y el motor «{sale}»"] += v
    for linea, v in sorted(por_programa.items()):
        print(f"  {v:6d}  {linea}")
    return n, dif


if __name__ == '__main__':
    if '--resumen' in sys.argv:
        if len(sys.argv) > 2:                      # --resumen ruta/a/otro/rules.py: mide otra versión del motor
            import importlib.util
            spec = importlib.util.spec_from_file_location('rules_otra', sys.argv[2])
            otra = importlib.util.module_from_spec(spec)
            sys.modules['rules_otra'] = otra
            spec.loader.exec_module(otra)
            _resumen(otra)
        else:
            _resumen()
    else:
        unittest.main()
