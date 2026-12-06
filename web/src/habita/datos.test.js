import test from 'node:test'
import assert from 'node:assert/strict'
import { paraVecino, preguntasPara, separarRespuestas } from './datos.js'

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

test('la familia ve los textos escritos para ella y la evaluación guardada no se altera', () => {
  const e = { id: 'abc', resumen: 'Comenzar por el sitio familiar.', aviso: 'No acredita elegibilidad.', sugerida: 'sitio_familiar',
    vecino: { resumen: 'Te sugerimos partir por el terreno de tu familia.', aviso: 'No confirma que cumplas los requisitos.' },
    rutas: [{ id: 'sitio_familiar', estado: 'por_verificar', nombre: 'Evaluar una solución en sitio familiar', motivo: 'Declaró un sitio.', pendientes: ['Acreditar propiedad.'],
      vecino: { nombre: 'Construir en el terreno de tu familia', motivo: 'Nos contaste que hay un terreno.', pendientes: ['Mostrar con documentos de quién es.'] } }] }
  const copia = JSON.parse(JSON.stringify(e))
  const v = paraVecino(e)
  assert.equal(v.resumen, e.vecino.resumen)
  assert.equal(v.aviso, e.vecino.aviso)
  assert.deepEqual([v.rutas[0].nombre, v.rutas[0].motivo, v.rutas[0].pendientes], ['Construir en el terreno de tu familia', 'Nos contaste que hay un terreno.', ['Mostrar con documentos de quién es.']])
  assert.deepEqual([v.id, v.sugerida, v.rutas[0].id, v.rutas[0].estado], ['abc', 'sitio_familiar', 'sitio_familiar', 'por_verificar'])
  assert.deepEqual(e, copia)
})

test('un expediente antiguo sin textos para la familia se muestra con el texto técnico', () => {
  const antiguo = { resumen: 'Comenzar por el sitio familiar.', aviso: 'No acredita elegibilidad.',
    rutas: [{ id: 'arriendo', nombre: 'Evaluar apoyo de arriendo', motivo: 'Responde al apoyo declarado.', pendientes: ['Verificar requisitos.'] }] }
  const v = paraVecino(antiguo)
  assert.equal(v.resumen, antiguo.resumen)
  assert.deepEqual(v.rutas, antiguo.rutas)
  assert.equal(paraVecino(null), null)
  assert.equal(paraVecino(undefined), undefined)
})
