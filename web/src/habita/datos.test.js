import test from 'node:test'
import assert from 'node:assert/strict'
import { contador, leerNumero, PREGUNTAS, preguntasPara, separarRespuestas } from './datos.js'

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

const P = k => PREGUNTAS.find(p => p.k === k)

test('los límites declarados son los mismos del servidor (LIMITES_HOGAR en server.py)', () => {
  const limites = Object.fromEntries(PREGUNTAS.filter(p => p.tipo === 'num').map(p => [p.k, [p.min, p.max, Boolean(p.entero)]]))
  assert.deepEqual(limites, {
    age: [1, 120, true], savings_uf: [0, 10000, false],
    savings_account_months: [0, 720, true], monthly_income_uf: [0, 1000, false],
  })
})

test('los valores en el límite se aceptan, incluidos un menor de 18 y el ahorro 0', () => {
  assert.deepEqual(leerNumero(P('age'), '17'), { valor: 17 })
  assert.deepEqual(leerNumero(P('age'), '1'), { valor: 1 })
  assert.deepEqual(leerNumero(P('age'), ' 120 '), { valor: 120 })
  assert.deepEqual(leerNumero(P('savings_uf'), '0'), { valor: 0 })
  assert.deepEqual(leerNumero(P('savings_uf'), '10000'), { valor: 10000 })
  assert.deepEqual(leerNumero(P('savings_account_months'), '720'), { valor: 720 })
  assert.deepEqual(leerNumero(P('monthly_income_uf'), '1000'), { valor: 1000 })
})

test('la coma y el punto decimal valen lo mismo donde se permiten decimales', () => {
  assert.deepEqual(leerNumero(P('savings_uf'), '7,5'), { valor: 7.5 })
  assert.deepEqual(leerNumero(P('savings_uf'), '7.5'), { valor: 7.5 })
  assert.deepEqual(leerNumero(P('monthly_income_uf'), '14,25'), { valor: 14.25 })
})

test('fuera de rango se rechaza diciendo el rango', () => {
  for (const [k, texto] of [['age', '0'], ['age', '130'], ['savings_uf', '1000000000'], ['savings_account_months', '721'], ['monthly_income_uf', '1001']]) {
    const r = leerNumero(P(k), texto)
    assert.equal(r.valor, undefined, `${k}=${texto}`)
    assert.match(r.error, new RegExp(`entre ${P(k).min} y `), `${k}=${texto}`)
  }
  assert.match(leerNumero(P('age'), '130').error, /entre 1 y 120 años/)
  assert.match(leerNumero(P('monthly_income_uf'), '500000').error, /en UF, no en pesos/)
})

test('negativos, letras, vacío y decimales en campos enteros explican cómo corregir', () => {
  assert.match(leerNumero(P('age'), '-5').error, /no puede ser negativo/)
  assert.match(leerNumero(P('savings_uf'), '-1').error, /no puede ser negativo/)
  assert.match(leerNumero(P('age'), 'abc').error, /solo números/)
  assert.match(leerNumero(P('age'), '3e2').error, /solo números/)
  assert.match(leerNumero(P('age'), '').error, /Escribe un número entre 1 y 120/)
  assert.match(leerNumero(P('savings_uf'), '').error, /Si no tienes, escribe 0/)
  assert.match(leerNumero(P('age'), '34,5').error, /sin decimales/)
  assert.match(leerNumero(P('savings_account_months'), '6.5').error, /sin decimales/)
})

test('el punto de miles no se adivina: se pide escribirlo sin puntos', () => {
  assert.match(leerNumero(P('savings_uf'), '1.500').error, /sin puntos de miles/)
  assert.match(leerNumero(P('monthly_income_uf'), '500.000').error, /sin puntos de miles/)
  assert.match(leerNumero(P('savings_uf'), '1.500,5').error, /sin puntos de miles/)
})

test('el contador no cambia el total cuando aparece la pregunta condicional', () => {
  const sin = preguntasPara({}), con = preguntasPara({ necesidad: 'independencia' })
  assert.equal(con.length, sin.length + 1)
  assert.equal(contador(sin, 1).texto, `Pregunta 2 de ${sin.length}`)
  assert.equal(contador(con, 1).texto, `Pregunta 2 de ${sin.length}`)
  const extra = contador(con, 2)
  assert.deepEqual([extra.n, extra.total, extra.extra], [2, sin.length, true])
  assert.match(extra.texto, /^Pregunta 2 de \d+ · una más/)
  assert.equal(contador(con, 3).texto, `Pregunta 3 de ${sin.length}`)
  assert.equal(contador(sin, 2).texto, `Pregunta 3 de ${sin.length}`)
  assert.equal(contador(con, con.length - 1).texto, `Pregunta ${sin.length} de ${sin.length}`)
  assert.equal(contador(sin, sin.length - 1).texto, `Pregunta ${sin.length} de ${sin.length}`)
})
