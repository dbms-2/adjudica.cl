import test from 'node:test'
import assert from 'node:assert/strict'
import { documentos, leerFalta, programaObjetivo, recomendaciones } from './guia.js'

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
  assert.match(todo, /comparten los gastos de comida/)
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
  assert.ok(docs.some(d => /vivienda está a tu nombre/.test(d)))
  assert.ok(docs.some(d => /cada persona que postula contigo/.test(d)))
  assert.ok(!documentos({ evaluacion: { sugerida: 'arriendo' }, programas: [P('ds52', 'arriendo', 'cumple_requisitos_basicos')] }, { family_size: 1 }).some(d => /cada persona/.test(d)))
})

test('las faltas de subsidios de otro camino no se vuelven tareas', () => {
  const r = { evaluacion: { sugerida: 'mejorar' }, programas: [
    P('ds27', 'mejorar', 'no_cumple', ['Ahorro mínimo de 1 UF (le faltan 0.5 UF)']),
    P('ds49', 'otra_vivienda', 'no_cumple', ['El tramo del RSH no puede superar el 40 %', 'No ser propietario de una vivienda (postulante, cónyuge o conviviente)'])] }
  assert.deepEqual(recomendaciones(r, { rsh_percent: 70, savings_uf: 0.5 }).map(x => x.tipo), ['ahorro'])
})
