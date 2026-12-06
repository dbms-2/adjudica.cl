"""Contratos de las rutas: pertinencia declarada, nunca elegibilidad automática."""
import unittest
from motor import rutas


class RutasTest(unittest.TestCase):
    def evaluar(self, **situacion):
        return rutas.evaluar(situacion, [])

    def test_catalogo_ampliado_estable_y_sitio_preliminar(self):
        e = self.evaluar(necesidad='independencia', sitio_familiar='si', prioridad='cuidados')
        self.assertEqual([r['id'] for r in e['rutas'][:4]], ['sitio_familiar', 'otra_vivienda', 'arriendo', 'mejorar'])
        self.assertEqual(tuple(r['id'] for r in e['rutas']), rutas.RUTAS)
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
        self.assertEqual(e['sugerida'], 'mejorar')
        self.assertIn('mejoramiento', e['resumen'].lower())
        # Sin precisar la obra: parte por la ruta general y quedan a la vista las tres alternativas específicas.
        estados = {r['id']: r['estado'] for r in e['rutas'] if r['estado'] != 'no_aplica'}
        self.assertEqual(estados, {'mejorar': 'por_verificar', 'mejoramiento': 'requiere_datos',
                                   'ampliacion': 'requiere_datos', 'adecuacion': 'requiere_datos'})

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
                # La obra ya está precisada: la ruta general deja de ser una opción aparte.
                self.assertEqual(next(r for r in e['rutas'] if r['id'] == 'mejorar')['estado'], 'no_aplica')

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

    # --- Textos para la familia: mismo contenido, en «tú» y sin jerga ---

    SITUACIONES = [{}, {'necesidad':'mejorar'}, {'necesidad':'arriendo'},
                   {'necesidad':'independencia'}, {'necesidad':'independencia', 'sitio_familiar':'no'},
                   {'necesidad':'independencia', 'sitio_familiar':'si', 'prioridad':'cuidados'},
                   {'necesidad':'independencia', 'sitio_familiar':'si', 'prioridad':'flexible'},
                   {'necesidad':'independencia', 'sitio_familiar':'propio'},
                   {'necesidad':'independencia', 'sitio_familiar':'propio', 'zona':'rural'},
                   {'necesidad':'independencia', 'sitio_familiar':'si', 'prioridad':'cuidados', 'zona':'rural'},
                   {'necesidad':'independencia', 'zona':'rural'}, {'zona':'rural'}, {'zona':'urbana'},
                   {'necesidad':'mejorar', 'zona':'rural'}, {'necesidad':'mejorar', 'zona':'urbana'},
                   {'necesidad':'arriendo', 'zona':'rural'},
                   {'necesidad':'mejorar', 'tipo_mejora':'reparar'}, {'necesidad':'mejorar', 'tipo_mejora':'ampliar', 'zona':'rural'},
                   {'necesidad':'mejorar', 'tipo_mejora':'adaptar', 'zona':'urbana'}, {'necesidad':'mejorar', 'tipo_mejora':'reconstruir'}]

    def textos_vecino(self, e):
        textos = [e['vecino']['resumen'], e['vecino']['aviso']]
        for r in e['rutas']:
            v = r['vecino']
            textos += [v['nombre'], v['motivo'], v['siguiente_paso'], *v['pendientes']]
        return textos

    def test_cada_texto_tecnico_tiene_su_version_para_la_familia(self):
        for s in self.SITUACIONES:
            with self.subTest(s=s):
                e = self.evaluar(**s)
                self.assertTrue(all(isinstance(t, str) and t.strip() for t in self.textos_vecino(e)))
                for r in e['rutas']:
                    self.assertEqual(len(r['vecino']['pendientes']), len(r['pendientes']))
                    self.assertNotEqual(r['vecino']['motivo'], r['motivo'])
                self.assertNotEqual(e['vecino']['resumen'], e['resumen'])

    def test_a_la_familia_no_se_le_habla_en_tercera_persona_ni_con_jerga_sin_explicar(self):
        prohibido = ('declaró', 'la familia', 'sus redes', 'factibilidad', 'llamado aplicable',
                     'titulares', 'acredit', 'elegibilidad', 'adjudica', 'modalidad', 'antecedentes')
        for s in self.SITUACIONES:
            for t in self.textos_vecino(self.evaluar(**s)):
                with self.subTest(t=t):
                    self.assertFalse([p for p in prohibido if p in t.lower()])
                    if 'SERVIU' in t:
                        self.assertIn('Servicio de Vivienda y Urbanización', t)
                    if 'DOM' in t:
                        self.assertIn('Dirección de Obras Municipales', t)
                    for termino in ('densificación predial', 'pequeño condominio', 'entidad patrocinante', 'llamado'):
                        if termino in t:
                            self.assertRegex(t, termino + r'»? \(')

    def test_la_version_para_la_familia_no_promete_nada(self):
        for s in self.SITUACIONES:
            aviso = self.evaluar(**s)['vecino']['aviso'].lower()
            for parte in ('orientación preliminar', 'lo que nos contaste', 'tiene que revisarla',
                          'no confirma que cumplas', 'no entrega un subsidio'):
                self.assertIn(parte, aviso)

    def test_los_textos_tecnicos_de_la_oficina_no_cambian(self):
        e = self.evaluar(necesidad='independencia', sitio_familiar='si', prioridad='cuidados')
        self.assertEqual(e['resumen'], 'Comenzar por el sitio familiar para explorar mantener sus redes.')
        self.assertEqual(e['rutas'][0]['nombre'], 'Evaluar una solución en sitio familiar')
        self.assertIn('entidad patrocinante, DOM y SERVIU', e['rutas'][0]['pendientes'][2])
        self.assertIn('no acredita elegibilidad', e['aviso'])

    def test_lo_dicho_a_la_familia_tambien_queda_identificado_por_el_id(self):
        import copy, hashlib, json
        e = self.evaluar(necesidad='arriendo')
        self.assertEqual(e['version'], 'rutas-4')
        def huella(x):
            x = {k: v for k, v in x.items() if k != 'id'}
            return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')).hexdigest()
        self.assertEqual(huella(e), e['id'])
        otra = copy.deepcopy(e)
        otra['vecino']['resumen'] += ' Seguro lo obtienes.'
        self.assertNotEqual(huella(otra), e['id'])
