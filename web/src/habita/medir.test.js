// node --test web/src/habita/medir.test.js
import assert from 'node:assert/strict'
import { test } from 'node:test'

const enviado = []
const instalar = navegador => Object.defineProperty(globalThis, 'navigator', { value: navegador, configurable: true })
instalar({ sendBeacon: (ruta, cuerpo) => { enviado.push([ruta, cuerpo]); return true } })
const { medir } = await import('./medir.js')

test('envía el nombre y sus categorías a /api/evento, sin nada más', () => {
  medir('pregunta_respondida', { pregunta: 'rsh_percent', ns: 'si' })
  assert.deepEqual(enviado.at(-1), ['/api/evento', '{"e":"pregunta_respondida","pregunta":"rsh_percent","ns":"si"}'])
})

test('cada paso se cuenta una sola vez por carga de la página', () => {
  const antes = enviado.length
  medir('guia_abierta'); medir('guia_abierta'); medir('guia_abierta')
  medir('glosario_abierto', { termino: 'uf' }); medir('glosario_abierto', { termino: 'uf' })
  medir('glosario_abierto', { termino: 'rsh' })
  assert.equal(enviado.length - antes, 3)
})

test('respeta «No rastrear»', () => {
  const antes = enviado.length
  instalar({ doNotTrack: '1', sendBeacon: (ruta, cuerpo) => { enviado.push([ruta, cuerpo]); return true } })
  medir('envio_abierto')
  assert.equal(enviado.length, antes)
})

test('si el navegador falla, la interfaz no se entera', async () => {
  instalar({ sendBeacon: () => { throw new Error('bloqueado') } })
  assert.doesNotThrow(() => medir('resultado_visto'))
  // sin sendBeacon cae a fetch, y un fetch que falla tampoco se propaga
  instalar({})
  const pedidos = []
  globalThis.fetch = (ruta, opciones) => { pedidos.push([ruta, opciones.method, opciones.body]); return Promise.reject(new Error('sin red')) }
  assert.doesNotThrow(() => medir('guia_impresa'))
  await new Promise(r => setTimeout(r, 0))
  assert.deepEqual(pedidos, [['/api/evento', 'POST', '{"e":"guia_impresa"}']])
})
