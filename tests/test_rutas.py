"""Contratos de las rutas: pertinencia declarada, nunca elegibilidad automática."""
import unittest
from motor import rutas


class RutasTest(unittest.TestCase):
    def evaluar(self, **situacion):
        return rutas.evaluar(situacion, [])

    def test_catalogo_ampliado_y_sitio_preliminar(self):
        e = self.evaluar(necesidad='independencia', sitio_familiar='si', prioridad='cuidados')
        self.assertTrue({'sitio_familiar', 'otra_vivienda', 'arriendo', 'proyecto_nuevo',
                         'mejoramiento', 'ampliacion', 'adecuacion', 'diagnostico_reconstruccion'} <= {r['id'] for r in e['rutas']})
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
        pertinentes = {r['id'] for r in e['rutas'] if r['estado'] != 'no_aplica'}
        self.assertEqual(pertinentes, {'mejoramiento', 'ampliacion', 'adecuacion'})

    def test_cada_necesidad_tiene_una_alternativa_especifica(self):
        for tipo, ruta_id in [('reparar','mejoramiento'), ('ampliar','ampliacion'), ('adaptar','adecuacion')]:
            with self.subTest(tipo=tipo):
                e = self.evaluar(necesidad='mejorar', tipo_mejora=tipo, prioridad='cuidados')
                self.assertEqual(e['sugerida'], ruta_id)
                ruta = next(r for r in e['rutas'] if r['id'] == ruta_id)
                self.assertEqual(ruta['estado'], 'por_verificar')
                self.assertIn('DS 27', ruta['programa'])
                self.assertTrue(ruta['fuentes'])
                self.assertTrue(ruta['pendientes'])
                self.assertEqual(ruta['programas'], [])  # No hereda las reglas de compra.

    def test_danos_graves_requieren_diagnostico_sin_asignar_ds49(self):
        e = self.evaluar(necesidad='mejorar', tipo_mejora='reconstruir')
        self.assertEqual(e['sugerida'], 'diagnostico_reconstruccion')
        r = next(r for r in e['rutas'] if r['id'] == e['sugerida'])
        self.assertEqual(r['estado'], 'requiere_datos')
        self.assertIn('por determinar', r['programa'])
        self.assertIn('diagnóstico', ' '.join(r['pendientes']).lower())

    def test_modalidades_del_sitio_e_industrializacion_no_son_subsidios_independientes(self):
        e = self.evaluar(necesidad='independencia', sitio_familiar='si')
        r = next(r for r in e['rutas'] if r['id'] == 'sitio_familiar')
        self.assertEqual({m['id'] for m in r['modalidades']}, {'sitio_propio','densificacion','condominio'})
        self.assertIn('industrializada', r['opcion_constructiva'].lower())
        self.assertNotIn('industrializada', {r['id'] for r in e['rutas']})

    def test_tipo_de_mejora_irrelevante_no_afecta_otras_necesidades(self):
        e = self.evaluar(necesidad='arriendo', tipo_mejora='reparar')
        self.assertIsNone(e['situacion']['tipo_mejora'])
        self.assertEqual(e['sugerida'], 'arriendo')

    def test_valores_ajenos_al_catalogo_se_rechazan(self):
        for s in [{'necesidad':'invento'}, {'prioridad':False}, {'sitio_familiar':{'x':1}}]:
            with self.subTest(s=s), self.assertRaises(ValueError):
                self.evaluar(**s)
        with self.assertRaises(ValueError):
            rutas.evaluar('invalido', [])

    def test_evaluacion_es_determinista(self):
        self.assertEqual(self.evaluar(), self.evaluar())
