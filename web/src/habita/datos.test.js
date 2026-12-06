import test from 'node:test'
import assert from 'node:assert/strict'
import { guardarAvance, limpiarRespuestas, preguntasPara, restaurarAvance, separarRespuestas } from './datos.js'

test('el terreno solo se pregunta si se busca independencia', () => {
  for (const necesidad of ['mejorar', 'arriendo', null, undefined]) {
    assert.ok(!preguntasPara({ necesidad }).some(p => p.k === 'sitio_familiar'))
  }
  assert.ok(preguntasPara({ necesidad: 'independencia' }).some(p => p.k === 'sitio_familiar'))
})

test('cambiar la necesidad no arrastra terreno ni preferencias a las reglas de requisitos', () => {
  const r = separarRespuestas({ cut: '13127', age: 34, necesidad: 'arriendo', sitio_familiar: 'si', prioridad: 'colegio' })
  assert.deepEqual(r.hogar, { age: 34 })
  assert.deepEqual(r.situacion, { necesidad: 'arriendo', sitio_familiar: null, prioridad: 'colegio' })
  assert.equal(r.cut, '13127')
})

test('las respuestas desconocidas se conservan como desconocidas', () => {
  assert.deepEqual(separarRespuestas({}).situacion, { necesidad: null, sitio_familiar: null, prioridad: null })
  assert.equal(separarRespuestas({ necesidad: 'independencia', sitio_familiar: 'no' }).situacion.sitio_familiar, 'no')
})

const COMPLETO = { cut: '13127', necesidad: 'arriendo', prioridad: null, age: 67, family_size: 2, rsh_percent: 40,
  savings_uf: 4.5, savings_account_months: 0, monthly_income_uf: 12, owns_home: false }

test('el avance guardado se recupera igual, con el paso y el resultado', () => {
  const a = { hogar: COMPLETO, pasoN: 3, enResultado: true, enviado: { codigo: 'HAB-127-1234', comuna: 'Recoleta', recibido: 'x' } }
  assert.deepEqual(restaurarAvance(guardarAvance(a)),
    { hogar: COMPLETO, pasoN: 3, enResultado: true, enviado: { codigo: 'HAB-127-1234', comuna: 'Recoleta' } })
  const medio = { hogar: { cut: '13127', necesidad: 'independencia', sitio_familiar: 'si' }, pasoN: 1, enResultado: false }
  assert.deepEqual(restaurarAvance(guardarAvance(medio)), { ...medio, enviado: null })
})

test('el avance guardado nunca lleva datos de contacto ni campos desconocidos', () => {
  const texto = guardarAvance({ hogar: { ...COMPLETO, telefono: '912345678', nombre: 'Ana' }, pasoN: 0,
    enviado: { codigo: 'HAB-127-1234', comuna: 'Recoleta', contacto: { telefono: '912345678' } } })
  assert.ok(!/912345678|Ana|telefono|contacto/.test(texto))
})

test('un avance dañado o vacío no se recupera', () => {
  for (const t of [null, '', 'no es json', '[]', '{}', '{"v":2,"hogar":{"age":30}}', guardarAvance({ hogar: {}, pasoN: 0 })]) {
    assert.equal(restaurarAvance(t), null)
  }
})

test('al recuperar se descartan valores imposibles y el paso no pasa de la primera pregunta pendiente', () => {
  assert.deepEqual(limpiarRespuestas({ cut: 13127, necesidad: 'otra', age: -1, family_size: '2', rsh_percent: null, owns_home: true, sitio_familiar: 'si' }),
    { rsh_percent: null, owns_home: true })
  const r = restaurarAvance(JSON.stringify({ v: 1, hogar: { cut: '13127', necesidad: 'mejorar' }, pasoN: 9, enResultado: true,
    enviado: { codigo: 'HAB-127-1234', comuna: 'Recoleta' } }))
  assert.deepEqual(r, { hogar: { cut: '13127', necesidad: 'mejorar' }, pasoN: 2, enResultado: false, enviado: null })
})
