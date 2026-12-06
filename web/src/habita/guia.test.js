import test from 'node:test'
import assert from 'node:assert/strict'
import { documentos, faltasDe, leerFalta, programaObjetivo, recomendaciones } from './guia.js'

const P = (key, ruta, status, fails = [], missing = []) => ({ key, ruta, status, fails, missing, program: key.toUpperCase(), source: 'https://ejemplo/' + key })
const caso = { evaluacion: { sugerida: 'otra_vivienda' }, programas: [
  P('ds52', 'arriendo', 'cumple_requisitos_basicos'),
  P('ds49', 'otra_vivienda', 'no_cumple', ['Ahorro mínimo de 10 UF (le faltan 2.5 UF)']),
  P('ds1t1', 'otra_vivienda', 'no_cumple', ['Ahorro mínimo de 30 UF (le faltan 22.5 UF)', 'Cuenta de ahorro con al menos 12 meses de antigüedad', 'El tramo del RSH no puede superar el 60 %']),
] }

test('las razones del motor se leen como datos', () => {
  assert.deepEqual(leerFalta('Ahorro mínimo de 10 UF (le faltan 2.5 UF)'), { tipo: 'ahorro', minimo: 10, falta: 2.5 })
  assert.deepEqual(leerFalta('Cuenta de ahorro con al menos 12 meses de antigüedad'), { tipo: 'antiguedad', meses: 12 })
  assert.deepEqual(leerFalta('El tramo del RSH no puede superar el 40 %'), { tipo: 'tramo', maximo: 40 })
  assert.deepEqual(leerFalta('Ingreso familiar entre 7 y 25 UF mensuales'), { tipo: 'ingreso', desde: 7, hasta: 25 })
  assert.equal(leerFalta('No ser propietario de una vivienda (postulante, cónyuge o conviviente)').tipo, 'propietario')
  assert.deepEqual(leerFalta('Una razón nueva del motor'), { tipo: 'otro', texto: 'Una razón nueva del motor' })
})

test('se parte por un programa que cumple en el camino sugerido; si no hay, por uno que cumple', () => {
  assert.equal(programaObjetivo(caso).key, 'ds52')
  const conCompra = { ...caso, programas: [...caso.programas, P('ds1t3', 'otra_vivienda', 'cumple_requisitos_basicos')] }
  assert.equal(programaObjetivo(conCompra).key, 'ds1t3')
  const ninguno = { ...caso, programas: caso.programas.slice(1) }
  assert.equal(programaObjetivo(ninguno).key, 'ds49') // al que le falta menos dentro del camino
  assert.equal(programaObjetivo({}), null)
})

test('cada tipo de recomendación sale una sola vez y con la cifra del programa más cercano', () => {
  const recs = recomendaciones({ ...caso, programas: caso.programas.slice(1) }, { savings_uf: 7.5, savings_account_months: 0, rsh_percent: 70 }, 40000)
  assert.deepEqual(recs.map(x => x.tipo), ['ahorro', 'antiguedad', 'tramo'])
  assert.match(recs[0].texto, /necesitas 10 UF ahorradas y te faltan 2,5 UF \(cerca de \$100\.000\)/)
  assert.equal(recs[0].titulo, 'Completa tu ahorro para la vivienda')
  assert.match(recs[1].pasos[0], /Ábrela ahora/)
})

test('la recomendación sobre el Registro nunca sugiere declarar algo que no es cierto', () => {
  const tramo = recomendaciones(caso, { rsh_percent: 70 }).find(x => x.tipo === 'tramo')
  const todo = [tramo.titulo, tramo.texto, ...tramo.pasos].join(' ')
  assert.match(todo, /situación real/)
  assert.match(todo, /Declara solo lo que es cierto/)
  assert.match(todo, /pregunta en la municipalidad si les corresponde/)
  assert.doesNotMatch(todo, /vivan o no en la misma casa/)
  assert.match(todo, /no cambies ni omitas datos/)
})

test('sin tramo, lo primero es averiguarlo; sin ahorro se dice «empieza»', () => {
  const r = { evaluacion: { sugerida: 'otra_vivienda' }, programas: [P('ds49', 'otra_vivienda', 'falta_dato', [], ['¿En qué tramo del Registro Social de Hogares está su hogar?']), P('ds1', 'otra_vivienda', 'no_cumple', ['Ahorro mínimo de 30 UF (le faltan 30 UF)'])] }
  const recs = recomendaciones(r, { rsh_percent: null, savings_uf: 0 })
  assert.equal(recs[0].tipo, 'saber_tramo')
  assert.equal(recs.find(x => x.tipo === 'ahorro').titulo, 'Empieza hoy tu ahorro para la vivienda')
  assert.doesNotMatch(recs.find(x => x.tipo === 'ahorro').texto, /cerca de/) // sin valor de la UF no se inventan pesos
})

test('quien cumple todo no recibe tareas, y los documentos se ajustan al camino', () => {
  const r = { evaluacion: { sugerida: 'mejorar' }, programas: [P('ds27', 'mejorar', 'cumple_requisitos_basicos')] }
  assert.deepEqual(recomendaciones(r, { rsh_percent: 40, savings_uf: 5 }), [])
  const docs = documentos(r, { family_size: 3, savings_uf: 5 })
  assert.ok(docs.some(d => /papeles de la vivienda que quieres mejorar/.test(d)))
  assert.ok(docs.some(d => /cada persona que postula contigo/.test(d)))
  assert.ok(!documentos({ evaluacion: { sugerida: 'arriendo' }, programas: [P('ds52', 'arriendo', 'cumple_requisitos_basicos')] }, { family_size: 1 }).some(d => /cada persona/.test(d)))
})

test('las faltas de subsidios de otro camino no se vuelven tareas', () => {
  const r = { evaluacion: { sugerida: 'mejorar' }, programas: [
    P('ds27', 'mejorar', 'no_cumple', ['Ahorro mínimo de 1 UF (le faltan 0.5 UF)']),
    P('ds49', 'otra_vivienda', 'no_cumple', ['El tramo del RSH no puede superar el 40 %', 'No ser propietario de una vivienda (postulante, cónyuge o conviviente)'])] }
  assert.deepEqual(recomendaciones(r, { rsh_percent: 70, savings_uf: 0.5 }).map(x => x.tipo), ['ahorro'])
})

test('se prefieren las faltas que manda el motor como datos; el texto queda de respaldo', () => {
  const conDatos = { ...P('ds49', 'otra_vivienda', 'no_cumple', ['Un texto que nadie sabría leer']), faltas: [{ tipo: 'ahorro', minimo: 10, falta: 2.5, texto: 'Pide un ahorro de al menos 10 UF: te faltan 2,5 UF.' }] }
  assert.deepEqual(faltasDe(conDatos).map(f => f.tipo), ['ahorro'])
  const recs = recomendaciones({ evaluacion: { sugerida: 'otra_vivienda' }, programas: [conDatos] }, { rsh_percent: 40, savings_uf: 7.5 }, 40000)
  assert.match(recs[0].texto, /necesitas 10 UF ahorradas y te faltan 2,5 UF \(cerca de \$100\.000\)/)
  // un expediente antiguo no trae `faltas`, y unas `faltas` incompletas no se usan: se lee el texto
  assert.deepEqual(faltasDe(P('x', 'otra_vivienda', 'no_cumple', ['El tramo del RSH no puede superar el 40 %'])), [{ tipo: 'tramo', maximo: 40 }])
  assert.deepEqual(faltasDe({ fails: ['Edad mínima 18 años', 'Ingreso mínimo de 5 UF'], faltas: [{ tipo: 'edad' }] }).map(f => f.tipo), ['edad', 'ingreso'])
  assert.deepEqual(faltasDe(null), [])
})

test('sin tramo se avisa también cuando el dato pendiente llega como `por_saber`', () => {
  const p = { ...P('ds49', 'otra_vivienda', 'falta_dato'), por_saber: [{ campo: 'rsh_percent', texto: '¿En qué tramo del Registro Social de Hogares está tu hogar?' }] }
  assert.equal(recomendaciones({ evaluacion: { sugerida: 'otra_vivienda' }, programas: [p] }, { rsh_percent: 40 })[0].tipo, 'saber_tramo')
})

test('ser dueño cierra también el arriendo, y no serlo tiene su propia recomendación en mejoramiento', () => {
  const r = { evaluacion: { sugerida: 'arriendo' }, programas: [{ ...P('ds52', 'arriendo', 'no_cumple', ['No ser propietario de una vivienda (postulante, cónyuge o conviviente)']), faltas: [{ tipo: 'propietario', texto: '' }] }] }
  const rec = recomendaciones(r, { rsh_percent: 50 })[0]
  assert.match(rec.texto, /también el de arriendo/)
  assert.doesNotMatch([rec.texto, ...rec.pasos].join(' '), /no exige/)
  const m = { evaluacion: { sugerida: 'mejorar' }, programas: [{ ...P('ds27', 'mejorar', 'no_cumple', ['Ser propietario o asignatario de la vivienda que se quiere mejorar']), faltas: [{ tipo: 'no_propietario', texto: '' }] }] }
  assert.deepEqual(recomendaciones(m, { rsh_percent: 50 }).map(x => x.tipo), ['no_propietario'])
})

test('reparar, ampliar y adaptar usan los programas de mejoramiento del camino sugerido', () => {
  for (const sugerida of ['mejoramiento', 'ampliacion', 'adecuacion']) {
    const r = { evaluacion: { sugerida }, programas: [P('ds52', 'arriendo', 'cumple_requisitos_basicos'), P('ds27', 'mejorar', 'cumple_requisitos_basicos')] }
    assert.equal(programaObjetivo(r).key, 'ds27', sugerida)
    assert.ok(documentos(r, {}).some(d => /papeles de la vivienda que quieres mejorar/.test(d)), sugerida)
  }
  const danos = { evaluacion: { sugerida: 'diagnostico_reconstruccion' }, programas: [] }
  assert.ok(documentos(danos, {}).some(d => /papeles de la vivienda/.test(d)))
})
