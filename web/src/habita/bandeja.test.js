import test from 'node:test'
import assert from 'node:assert/strict'
import {
  agregarTexto, cierraPronto, coincide, DIAS_PRONTO, diasDesde, espera, filtrar, LARGO_MOTIVO, llamadoProximo, nivel, nombreRuta,
  ordenar, ORDENES, plantillasMotivo, queFalta, resumenBandeja, rutaEnJuego, rutasPresentes, textoEspera, textoLlamado, zonaDe,
} from './bandeja.js'

const HOY = new Date(2026, 11, 6, 10, 0)
const RUTAS = [
  { id: 'sitio_familiar', nombre: 'Evaluar construcción en sitio propio', estado: 'por_verificar', pendientes: ['Acreditar el dominio del terreno.', 'Revisar factibilidad.'] },
  { id: 'arriendo', nombre: 'Evaluar apoyo de arriendo', estado: 'por_verificar', pendientes: [] },
  { id: 'mejorar', nombre: 'Evaluar mejoramiento', estado: 'no_aplica', pendientes: [] },
]
const llamado = (dias, programa_key = null) => ({ nombre: `Llamado a ${dias} días`, cierra: '2026-12-15', dias, programa_key })
// Un caso como lo entrega /api/casos, con lo mínimo que usa la bandeja.
const caso = (codigo, cambios = {}) => ({
  codigo, recibido: '2026-12-01T09:00:00.000000', estado: 'recibido', lista: 'listo', detalle: 'Cumple lo básico en: DS 49.',
  contacto: { nombre: 'Ana Rojas', telefono: '+56912345678', correo: '' },
  programas: [{ key: 'ds49_sitio_propio', status: 'cumple_requisitos_basicos' }, { key: 'ds52_arriendo', status: 'no_cumple' }],
  evaluacion: { sugerida: 'sitio_familiar', situacion: { zona: 'rural' }, rutas: RUTAS },
  llamados: { sitio_familiar: [], arriendo: [], mejorar: [] }, ...cambios,
})
const codigos = lista => lista.map(c => c.codigo)

test('la ruta en juego es la de la orientación y, si no hay, la sugerida', () => {
  assert.equal(rutaEnJuego(caso('A')), 'sitio_familiar')
  assert.equal(rutaEnJuego(caso('A', { orientacion: { ruta_id: 'arriendo' } })), 'arriendo')
  assert.equal(rutaEnJuego({}), null)
  assert.equal(nombreRuta(caso('A')), 'Evaluar construcción en sitio propio')
  // sin nombre en la evaluación se usa el de respaldo para la oficina
  assert.equal(nombreRuta({ evaluacion: { sugerida: 'arriendo', rutas: [{ id: 'arriendo' }] } }), 'Evaluar apoyo de arriendo')
  assert.equal(nombreRuta({}), '')
})

test('la zona de un expediente antiguo queda vacía: no se inventa', () => {
  assert.equal(zonaDe(caso('A')), 'Zona rural')
  assert.equal(zonaDe({ evaluacion: { situacion: { zona: 'urbana' } } }), 'Zona urbana')
  assert.equal(zonaDe({ evaluacion: { situacion: { necesidad: 'arriendo' } } }), '')
  assert.equal(zonaDe({ evaluacion: { situacion: { zona: null } } }), '')
  assert.equal(zonaDe({}), '')
})

test('el tiempo sin respuesta se cuenta desde que llegó o desde la última anotación', () => {
  assert.equal(diasDesde('2026-12-01T23:59:00', HOY), 5)
  assert.equal(diasDesde('2026-12-09T00:00:00', HOY), 0)   // una fecha futura no da días negativos
  assert.equal(diasDesde('', HOY), null)
  assert.deepEqual(espera(caso('A'), HOY), { dias: 5, sinContactar: true })
  assert.deepEqual(espera(caso('A', { estado: 'contactado', actualizado: '2026-12-04T10:00:00' }), HOY), { dias: 2, sinContactar: false })
  assert.equal(textoEspera(caso('A'), HOY), 'Espera hace 5 días')
  assert.equal(textoEspera(caso('A', { recibido: '2026-12-06T08:00:00' }), HOY), 'Llegó hoy')
  assert.equal(textoEspera(caso('A', { recibido: '2026-12-05T08:00:00' }), HOY), 'Espera desde ayer')
  assert.equal(textoEspera(caso('A', { estado: 'contactado', actualizado: '2026-12-04T10:00:00' }), HOY), 'Sin novedades hace 2 días')
  assert.equal(textoEspera(caso('A', { recibido: undefined }), HOY), '')
})

test('el llamado que corre es el de la ruta en juego y el que cierra antes', () => {
  const c = caso('A', { llamados: { sitio_familiar: [llamado(9), llamado(3)], arriendo: [llamado(1)] } })
  assert.equal(llamadoProximo(c, HOY).dias, 3)
  assert.equal(cierraPronto(c, HOY), true)
  assert.equal(textoLlamado(c, HOY), 'Llamado abierto: quedan 3 días')
  // la oficina orientó hacia arriendo: ahora corre el plazo de esa ruta
  assert.equal(llamadoProximo({ ...c, orientacion: { ruta_id: 'arriendo' } }, HOY).dias, 1)
  assert.equal(cierraPronto(caso('A', { llamados: { sitio_familiar: [llamado(DIAS_PRONTO + 1)] } }), HOY), false)
  assert.equal(cierraPronto(caso('A', { llamados: { sitio_familiar: [llamado(DIAS_PRONTO)] } }), HOY), true)
})

test('un llamado de un programa que la familia no cumple no marca urgencia', () => {
  const c = caso('A', { evaluacion: { sugerida: 'arriendo', rutas: RUTAS }, llamados: { arriendo: [llamado(2, 'ds52_arriendo')] } })
  assert.equal(llamadoProximo(c, HOY), null)
  assert.equal(textoLlamado(c, HOY), '')
  // el mismo llamado sí cuenta si el programa no está entre los evaluados (no hay cómo descartarlo)
  assert.equal(llamadoProximo({ ...c, programas: [] }, HOY).dias, 2)
})

test('casos antiguos sin llamados, sin zona o sin evaluación no rompen nada', () => {
  const viejo = { codigo: 'V', recibido: '2026-11-20T10:00:00', contacto: { nombre: 'Luis', telefono: '912345678' }, lista: 'listo', detalle: 'Cumple lo básico.' }
  assert.equal(llamadoProximo(viejo, HOY), null)
  assert.equal(nivel(viejo, HOY), 1)
  assert.equal(queFalta(viejo), 'Cumple lo básico.')
  assert.deepEqual(plantillasMotivo(viejo, undefined, HOY), [])
  assert.deepEqual(codigos(ordenar([viejo, caso('A')], 'urgencia', HOY)), ['V', 'A'])
  assert.deepEqual(ordenar(null), [])
  assert.deepEqual(filtrar(undefined), [])
  assert.equal(resumenBandeja(undefined, HOY).total, 0)
})

test('por urgencia: primero el llamado que cierra antes, luego quien más espera, y al final derivados y cerrados', () => {
  const casos = [
    caso('nuevo', { recibido: '2026-12-06T09:00:00' }),
    caso('cerrado', { estado: 'cerrado', recibido: '2026-11-01T09:00:00' }),
    caso('llamado9', { llamados: { sitio_familiar: [llamado(9)] }, recibido: '2026-12-05T09:00:00' }),
    caso('llamado3', { llamados: { sitio_familiar: [llamado(3)] }, recibido: '2026-12-05T09:00:00' }),
    caso('llamado3viejo', { llamados: { sitio_familiar: [llamado(3)] }, recibido: '2026-11-25T09:00:00' }),
    caso('derivado', { estado: 'derivado', llamados: { sitio_familiar: [llamado(1)] } }),
    caso('contactado', { estado: 'contactado', actualizado: '2026-11-20T09:00:00' }),
    caso('antiguo', { recibido: '2026-11-10T09:00:00' }),
  ]
  const copia = JSON.stringify(casos)
  assert.deepEqual(codigos(ordenar(casos, 'urgencia', HOY)),
    ['llamado3viejo', 'llamado3', 'antiguo', 'llamado9', 'nuevo', 'contactado', 'derivado', 'cerrado'])
  assert.equal(JSON.stringify(casos), copia, 'ordenar no cambia la lista original')
  assert.deepEqual(codigos(ordenar(casos, 'no-existe', HOY)), codigos(ordenar(casos, 'urgencia', HOY)))
})

test('los otros órdenes: más tiempo esperando, llamado que cierra antes y recién llegados', () => {
  const casos = [
    caso('b', { recibido: '2026-12-04T09:00:00', llamados: { sitio_familiar: [llamado(9)] } }),
    caso('a', { recibido: '2026-11-30T09:00:00' }),
    caso('c', { recibido: '2026-12-06T09:00:00', llamados: { sitio_familiar: [llamado(2)] } }),
    caso('z', { recibido: '2026-11-01T09:00:00', estado: 'cerrado' }),
  ]
  assert.deepEqual(codigos(ordenar(casos, 'espera', HOY)), ['a', 'b', 'c', 'z'])
  assert.deepEqual(codigos(ordenar(casos, 'cierre', HOY)), ['c', 'b', 'z', 'a'])
  assert.deepEqual(codigos(ordenar(casos, 'recientes', HOY)), ['c', 'b', 'a', 'z'])
  assert.deepEqual(ORDENES.map(([id]) => id), ['urgencia', 'espera', 'cierre', 'recientes'])
})

test('buscar ignora tildes y mayúsculas y encuentra por nombre, código o teléfono', () => {
  const c = caso('HAB-127-1154', { contacto: { nombre: 'María Muñoz Pérez', telefono: '+56912345678', correo: 'maria@correo.cl' } })
  for (const q of ['maria', 'MUÑOZ', 'perez maria', 'hab-127', '1154', '9 1234 5678', '+56 9 1234', '345678', 'correo.cl', '  ', '']) {
    assert.equal(coincide(c, q), true, q)
  }
  for (const q of ['juan', '999', 'maria soto', '00']) assert.equal(coincide(c, q), false, q)
  assert.equal(coincide({}, 'algo'), false)
})

test('los filtros se combinan: estado, resultado, ruta y texto', () => {
  const casos = [
    caso('A'), caso('B', { estado: 'contactado' }), caso('C', { lista: 'falta_dato' }),
    caso('D', { orientacion: { ruta_id: 'arriendo' } }), caso('E', { contacto: { nombre: 'Pedro Díaz', telefono: '987654321' } }),
  ]
  assert.deepEqual(codigos(filtrar(casos)), ['A', 'B', 'C', 'D', 'E'])
  assert.deepEqual(codigos(filtrar(casos, { estado: 'recibido' })), ['A', 'C', 'D', 'E'])
  assert.deepEqual(codigos(filtrar(casos, { clase: 'falta_dato' })), ['C'])
  assert.deepEqual(codigos(filtrar(casos, { ruta: 'arriendo' })), ['D'])
  assert.deepEqual(codigos(filtrar(casos, { texto: 'pedro' })), ['E'])
  assert.deepEqual(codigos(filtrar(casos, { estado: 'recibido', ruta: 'sitio_familiar', texto: 'ana' })), ['A', 'C'])
  assert.deepEqual(filtrar(casos, { estado: 'cerrado' }), [])
  assert.deepEqual(rutasPresentes(casos), [['sitio_familiar', 'Evaluar construcción en sitio propio'], ['arriendo', 'Evaluar apoyo de arriendo']])
})

test('el resumen cuenta lo que corre contra un plazo y la espera más larga', () => {
  const r = resumenBandeja([
    caso('A', { llamados: { sitio_familiar: [llamado(3)] }, recibido: '2026-11-26T09:00:00' }),
    caso('B'), caso('C', { estado: 'contactado', orientacion: { ruta_id: 'sitio_familiar' } }),
    caso('D', { estado: 'derivado', llamados: { sitio_familiar: [llamado(1)] } }), caso('E', { estado: 'cerrado', recibido: '2026-10-01T09:00:00' }),
  ], HOY)
  assert.deepEqual(r, { total: 5, sinContactar: 2, pronto: 1, sinOrientar: 2, mayorEspera: 10 })
})

test('qué falta: el detalle si no cumple lo básico; si cumple, lo primero por verificar de la ruta', () => {
  assert.equal(queFalta(caso('A')), 'Por verificar: Acreditar el dominio del terreno. (y 1 más)')
  assert.equal(queFalta(caso('A', { lista: 'falta_dato', detalle: 'Falta saber: tramo.' })), 'Falta saber: tramo.')
  assert.equal(queFalta(caso('A', { orientacion: { ruta_id: 'arriendo' } })), 'Cumple lo básico en: DS 49.')
})

test('los textos de partida hablan en «tú», no prometen y siguen la ruta elegida', () => {
  const c = caso('A', { lista: 'falta_dato', llamados: { sitio_familiar: [llamado(9)] } })
  const p = plantillasMotivo(c, 'sitio_familiar', HOY)
  assert.deepEqual(p.map(x => x.id), ['camino', 'dato', 'llamado'])
  assert.match(p[0].texto, /terreno que nos contaste/)
  assert.match(p[2].texto, /cierra el 15 de diciembre de 2026/)
  const otra = plantillasMotivo(c, 'arriendo', HOY)
  assert.deepEqual(otra.map(x => x.etiqueta), ['Otro camino', 'Falta un dato'])
  for (const ruta of ['sitio_familiar', 'otra_vivienda', 'arriendo', 'mejorar', 'proyecto_nuevo', 'mejoramiento', 'ampliacion', 'adecuacion', 'diagnostico_reconstruccion']) {
    assert.doesNotMatch(plantillasMotivo(c, ruta, HOY)[0].texto, /este camino/, ruta)   // cada alternativa del catálogo tiene su frase
    for (const x of plantillasMotivo(c, ruta, HOY)) {
      assert.ok(x.texto.length <= 300, x.texto)
      assert.doesNotMatch(x.texto, /te (dar|entreg|asegur|garantiz)|obtendrás|ganarás|\bruta\b|\busted\b/i, x.texto)
    }
  }
  assert.match(p.map(x => x.texto).join(' '), /no es una postulación|no asegura/)
})

test('agregar un texto de partida no lo repite ni se pasa del largo', () => {
  assert.equal(agregarTexto('', 'Hola.'), 'Hola.')
  assert.equal(agregarTexto('Uno.', 'Dos.'), 'Uno. Dos.')
  assert.equal(agregarTexto('Uno. Dos.', 'Dos.'), 'Uno. Dos.')
  const largo = 'x'.repeat(LARGO_MOTIVO - 3)
  assert.equal(agregarTexto(largo, 'Dos.'), largo)
  assert.equal(agregarTexto(undefined, ''), '')
})
