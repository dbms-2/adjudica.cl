import test from 'node:test'
import assert from 'node:assert/strict'
import { cuentaPara, preguntasPara, separarRespuestas, usuarioDe } from './datos.js'

const COMUNAS = [{ cut: '13127', comuna: 'Recoleta' }, { cut: '13106', comuna: 'Estación Central' }, { cut: '13120', comuna: 'Ñuñoa' }]

test('cada comuna tiene su cuenta funcionario.<comuna>, sin tildes ni espacios', () => {
  assert.equal(usuarioDe('Estación Central'), 'funcionario.estacioncentral')
  assert.equal(usuarioDe('Ñuñoa'), 'funcionario.nunoa')
  assert.equal(cuentaPara('funcionario.recoleta', COMUNAS).cut, '13127')
  assert.equal(cuentaPara(' Funcionario.Estación Central ', COMUNAS).cut, '13106')
  assert.equal(cuentaPara('funcionario.ñuñoa', COMUNAS).comuna, 'Ñuñoa')
})

test('una cuenta que no es de una comuna no entra', () => {
  for (const u of ['funcionario.', 'funcionario.maipu', 'recoleta', 'funcionaria.recoleta', 'xfuncionario.recoleta']) {
    assert.equal(cuentaPara(u, COMUNAS), null, u)
  }
})

test('el terreno solo se pregunta si se busca independencia', () => {
  for (const necesidad of ['mejorar', 'arriendo', null, undefined]) {
    assert.ok(!preguntasPara({ necesidad }).some(p => p.k === 'sitio_familiar'))
  }
  assert.ok(preguntasPara({ necesidad: 'independencia' }).some(p => p.k === 'sitio_familiar'))
})

test('cambiar la necesidad no arrastra terreno ni preferencias a las reglas de requisitos', () => {
  const r = separarRespuestas({ cut: '13127', age: 34, necesidad: 'arriendo', sitio_familiar: 'si', prioridad: 'colegio' })
  assert.deepEqual(r.hogar, { age: 34 })
  assert.deepEqual(r.situacion, { necesidad: 'arriendo', sitio_familiar: null, prioridad: 'colegio', tipo_mejora: null })
  assert.equal(r.cut, '13127')
})

test('las respuestas desconocidas se conservan como desconocidas', () => {
  assert.deepEqual(separarRespuestas({}).situacion, { necesidad: null, sitio_familiar: null, prioridad: null, tipo_mejora: null })
  assert.equal(separarRespuestas({ necesidad: 'independencia', sitio_familiar: 'no' }).situacion.sitio_familiar, 'no')
})

test('precisa la mejora solo si la familia quiere intervenir su vivienda', () => {
  assert.ok(preguntasPara({ necesidad:'mejorar' }).some(p => p.k==='tipo_mejora'))
  assert.ok(!preguntasPara({ necesidad:'independencia' }).some(p => p.k==='tipo_mejora'))
  const a = separarRespuestas({ necesidad:'mejorar',tipo_mejora:'ampliar',owns_home:true })
  assert.equal(a.situacion.tipo_mejora,'ampliar')
  assert.deepEqual(a.hogar,{owns_home:true})
  assert.equal(separarRespuestas({ necesidad:'arriendo',tipo_mejora:'ampliar' }).situacion.tipo_mejora,null)
})
