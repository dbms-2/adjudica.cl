"""Contratos de las rutas: pertinencia declarada, nunca elegibilidad automática."""
import unittest
from motor import rutas


class RutasTest(unittest.TestCase):
    def evaluar(self, **situacion):
        return rutas.evaluar(situacion, [])

    def test_tres_rutas_estables_y_sitio_preliminar(self):
        e = self.evaluar(necesidad='independencia', sitio_familiar='si', prioridad='cuidados')
        self.assertEqual({r['id'] for r in e['rutas']}, {'sitio_familiar', 'otra_vivienda', 'arriendo'})
        self.assertEqual(e['sugerida'], 'sitio_familiar')
        sitio = e['rutas'][0]
        self.assertEqual(sitio['estado'], 'por_verificar')
        self.assertTrue(any('propiedad' in p.lower() for p in sitio['pendientes']))
        self.assertTrue(any('factibilidad' in p.lower() for p in sitio['pendientes']))
        self.assertTrue(sitio['fuentes'])
        self.assertIn('declarado', e['aviso'].lower())

    def test_sin_sitio_no_sugiere_construir(self):
        e = self.evaluar(necesidad='independencia', sitio_familiar='no', prioridad='flexible')
        sitio = next(r for r in e['rutas'] if r['id'] == 'sitio_familiar')
        self.assertEqual(sitio['estado'], 'no_aplica')
        self.assertEqual(e['sugerida'], 'otra_vivienda')

    def test_desconocido_no_se_convierte_en_no(self):
        e = self.evaluar()
        self.assertIsNone(e['sugerida'])
        self.assertTrue(all(r['estado'] == 'requiere_datos' for r in e['rutas']))
        self.assertIsNone(e['situacion']['sitio_familiar'])

    def test_independencia_con_sitio_desconocido_no_supone_terreno(self):
        e = self.evaluar(necesidad='independencia', prioridad='cuidados')
        sitio = next(r for r in e['rutas'] if r['id'] == 'sitio_familiar')
        self.assertEqual(sitio['estado'], 'requiere_datos')
        self.assertIsNone(e['situacion']['sitio_familiar'])
        self.assertEqual(e['sugerida'], 'otra_vivienda')
        self.assertEqual(sitio['programas'], [])

    def test_preferencia_cambia_orden_pero_no_requisitos(self):
        a = self.evaluar(necesidad='independencia', sitio_familiar='si', prioridad='cuidados')
        b = self.evaluar(necesidad='independencia', sitio_familiar='si', prioridad='flexible')
        self.assertNotEqual(a['sugerida'], b['sugerida'])
        self.assertNotEqual(a['id'], b['id'])
        self.assertEqual({r['id']: r['estado'] for r in a['rutas']}, {r['id']: r['estado'] for r in b['rutas']})

    def test_arriendo_no_depende_de_un_terreno(self):
        e = self.evaluar(necesidad='arriendo', sitio_familiar='si', prioridad='trabajo')
        self.assertIsNone(e['situacion']['sitio_familiar'])
        self.assertEqual(e['sugerida'], 'arriendo')

    def test_mejora_no_se_disfraza_de_construccion_nueva(self):
        e = self.evaluar(necesidad='mejorar', prioridad='colegio')
        self.assertIsNone(e['sugerida'])
        self.assertIn('mejoramiento', e['resumen'].lower())
        self.assertTrue(all(r['estado'] == 'no_aplica' for r in e['rutas']))

    def test_valores_ajenos_al_catalogo_se_rechazan(self):
        for s in [{'necesidad':'invento'}, {'prioridad':False}, {'sitio_familiar':{'x':1}}]:
            with self.subTest(s=s), self.assertRaises(ValueError):
                self.evaluar(**s)
        with self.assertRaises(ValueError):
            rutas.evaluar('invalido', [])

    def test_evaluacion_es_determinista(self):
        self.assertEqual(self.evaluar(), self.evaluar())
