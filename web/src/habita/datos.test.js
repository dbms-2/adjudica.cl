import test from 'node:test'
import assert from 'node:assert/strict'
import { contador, cuantoQueda, cuentaPara, diasHasta, fechaLarga, GLOSARIO, guardarAvance, leerNumero, limpiarRespuestas, llamadosDe, NOMBRE_RUTA, paraVecino, PREGUNTAS, preguntasPara, restaurarAvance, separarRespuestas, TERM, textoCierre, usuarioDe, valTxt } from './datos.js'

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
  assert.deepEqual(r.situacion, { necesidad: 'arriendo', tipo_mejora: null, sitio_familiar: null, zona: null, prioridad: 'colegio' })
  assert.equal(r.cut, '13127')
})

test('las respuestas desconocidas se conservan como desconocidas', () => {
  assert.deepEqual(separarRespuestas({}).situacion, { necesidad: null, tipo_mejora: null, sitio_familiar: null, zona: null, prioridad: null })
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

const COMPLETO = { cut: '13127', necesidad: 'arriendo', zona: 'urbana', prioridad: null, age: 67, family_size: 2, rsh_percent: 40,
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

/* ---------- caminos: zona, terreno propio, mejorar y llamados abiertos ---------- */

test('la zona se pregunta a todos, después de la necesidad y con «No lo sé todavía»', () => {
  for (const necesidad of ['independencia', 'mejorar', 'arriendo', undefined]) {
    const ks = preguntasPara({ necesidad }).map(p => p.k)
    assert.ok(ks.includes('zona'), String(necesidad))
    assert.ok(ks.indexOf('zona') > ks.indexOf('necesidad') && ks.indexOf('zona') < ks.indexOf('prioridad'), String(necesidad))
  }
  const ks = preguntasPara({ necesidad: 'independencia' }).map(p => p.k)
  assert.equal(ks.indexOf('zona'), ks.indexOf('sitio_familiar') + 1)
  const z = P('zona')
  assert.deepEqual(z.op.map(o => o[0]), ['urbana', 'rural'])
  assert.ok(z.ns && !z.extra)
  assert.match(z.a, /5\.000 habitantes/)
  assert.match(z.por, /rural/)
  assert.equal(valTxt(z, { zona: 'rural' }), 'En el campo o en un pueblo chico')
  assert.equal(valTxt(z, { zona: null }), 'No lo sé')
  assert.equal(valTxt(z, {}), '')
})

test('el terreno tiene tres opciones: propio, de un familiar o no hay', () => {
  const t = P('sitio_familiar')
  assert.deepEqual(t.op.map(o => o[0]), ['propio', 'si', 'no'])
  assert.ok(t.ns && t.extra)
  assert.match(valTxt(t, { sitio_familiar: 'propio' }), /a mi nombre/)
  assert.match(valTxt(t, { sitio_familiar: 'si' }), /familiar/)
})

test('la zona y el terreno propio van en la situación y no entran a las reglas de requisitos', () => {
  const r = separarRespuestas({ cut: '13127', age: 50, owns_home: false, necesidad: 'independencia', sitio_familiar: 'propio', zona: 'rural', prioridad: 'trabajo' })
  assert.deepEqual(r.hogar, { age: 50, owns_home: false })
  assert.deepEqual(r.situacion, { necesidad: 'independencia', tipo_mejora: null, sitio_familiar: 'propio', zona: 'rural', prioridad: 'trabajo' })
  const m = separarRespuestas({ necesidad: 'mejorar', sitio_familiar: 'propio', zona: 'urbana' })
  assert.deepEqual(m.situacion, { necesidad: 'mejorar', tipo_mejora: null, sitio_familiar: null, zona: 'urbana', prioridad: null })
  assert.equal(separarRespuestas({ necesidad: 'arriendo', zona: null }).situacion.zona, null)
})

test('para mejorar la vivienda cambian las explicaciones, no las preguntas ni sus valores', () => {
  // quien quiere mejorar recibe una sola pregunta más (qué cambio necesita); las demás son las mismas
  const normal = preguntasPara({ necesidad: 'arriendo' }), todas = preguntasPara({ necesidad: 'mejorar' })
  assert.deepEqual(todas.filter(p => !normal.some(n => n.k === p.k)).map(p => [p.k, Boolean(p.extra)]), [['tipo_mejora', true]])
  assert.equal(todas.findIndex(p => p.k === 'tipo_mejora'), todas.findIndex(p => p.k === 'necesidad') + 1)
  const mejorar = todas.filter(p => p.k !== 'tipo_mejora')
  assert.deepEqual(mejorar.map(p => p.k), normal.map(p => p.k))
  assert.deepEqual(mejorar.map(p => p.op), normal.map(p => p.op))
  const de = (lista, k) => lista.find(p => p.k === k)
  assert.match(de(mejorar, 'owns_home').a, /a tu nombre/)
  assert.notEqual(de(mejorar, 'owns_home').a, de(normal, 'owns_home').a)
  assert.doesNotMatch(de(mejorar, 'family_size').a, /nueva vivienda/)
  assert.equal(de(mejorar, 'owns_home').t, de(normal, 'owns_home').t)
  // la lista fija no se toca: otra necesidad sigue viendo los textos de siempre
  assert.equal(de(preguntasPara({ necesidad: 'independencia' }), 'owns_home').a, P('owns_home').a)
})

test('el contador sigue estable con la zona: mismo total para toda necesidad', () => {
  const sin = preguntasPara({}), total = sin.length
  assert.equal(total, PREGUNTAS.filter(p => !p.extra).length)
  for (const necesidad of ['independencia', 'mejorar', 'arriendo']) {
    const ps = preguntasPara({ necesidad })
    ps.forEach((_, i) => assert.equal(contador(ps, i).total, total, `${necesidad} paso ${i}`))
    assert.equal(contador(ps, ps.length - 1).texto, `Pregunta ${total} de ${total}`)
    const z = ps.findIndex(p => p.k === 'zona')
    assert.equal(contador(ps, z).texto, `Pregunta 3 de ${total}`)
  }
})

test('el avance guarda y recupera la zona y el terreno propio', () => {
  const hogar = { ...COMPLETO, necesidad: 'independencia', sitio_familiar: 'propio', zona: 'rural' }
  assert.deepEqual(restaurarAvance(guardarAvance({ hogar, pasoN: 0, enResultado: true })),
    { hogar, pasoN: 0, enResultado: true, enviado: null })
  assert.deepEqual(limpiarRespuestas({ zona: null, necesidad: 'independencia', sitio_familiar: 'propio' }),
    { necesidad: 'independencia', sitio_familiar: 'propio', zona: null })
  assert.deepEqual(limpiarRespuestas({ zona: 'costa', necesidad: 'mejorar', sitio_familiar: 'propio' }), { necesidad: 'mejorar' })
})

test('un avance antiguo, sin zona, se recupera y vuelve a la pregunta que falta', () => {
  const { zona: _, ...antiguo } = COMPLETO
  const texto = JSON.stringify({ v: 1, hogar: antiguo, pasoN: 6, enResultado: true, enviado: { codigo: 'HAB-127-1234', comuna: 'Recoleta' } })
  const r = restaurarAvance(texto)
  assert.deepEqual(r.hogar, antiguo)
  assert.equal(r.enResultado, false)
  assert.equal(r.enviado, null)
  assert.equal(preguntasPara(r.hogar)[r.pasoN].k, 'zona')
  // con terreno de un familiar («si»), el valor antiguo sigue siendo válido
  const viejo = restaurarAvance(JSON.stringify({ v: 1, hogar: { cut: '13127', necesidad: 'independencia', sitio_familiar: 'si', prioridad: 'cuidados' }, pasoN: 3, enResultado: false }))
  assert.equal(viejo.hogar.sitio_familiar, 'si')
  assert.equal(preguntasPara(viejo.hogar)[viejo.pasoN].k, 'zona')
})

test('la fecha de cierre se escribe a la chilena y lo que queda, en palabras', () => {
  assert.equal(fechaLarga('2026-12-15'), '15 de diciembre de 2026')
  assert.equal(fechaLarga('2027-01-02'), '2 de enero de 2027')
  assert.equal(fechaLarga('2026-12-15T23:59:00'), '15 de diciembre de 2026')
  assert.equal(fechaLarga('pronto'), 'pronto')
  assert.equal(fechaLarga(undefined), '')
  assert.equal(cuantoQueda(0), 'cierra hoy')
  assert.equal(cuantoQueda(1), 'cierra mañana')
  assert.equal(cuantoQueda(2), 'quedan 2 días')
  assert.equal(cuantoQueda(30), 'quedan 30 días')
  for (const raro of [-1, 1.5, null, undefined, '3', NaN]) assert.equal(cuantoQueda(raro), '')
  assert.equal(textoCierre('2026-12-15', 9), 'Cierra el 15 de diciembre de 2026 (quedan 9 días)')
  assert.equal(textoCierre('2026-12-06', 0), 'Cierra el 6 de diciembre de 2026 (cierra hoy)')
  assert.equal(textoCierre('2026-12-07', 1), 'Cierra el 7 de diciembre de 2026 (cierra mañana)')
  assert.equal(textoCierre('2026-12-15', null), 'Cierra el 15 de diciembre de 2026')
})

test('los días hasta el cierre se cuentan por fecha, sin importar la hora', () => {
  const hoy = new Date(2026, 11, 6, 23, 50)
  assert.equal(diasHasta('2026-12-06', hoy), 0)
  assert.equal(diasHasta('2026-12-07', hoy), 1)
  assert.equal(diasHasta('2027-01-05', hoy), 30)
  assert.equal(diasHasta('2026-12-01', hoy), -5)
  assert.equal(diasHasta('2026-12-07', new Date(2026, 11, 6, 0, 5)), 1)
  assert.equal(diasHasta('sin fecha', hoy), null)
})

test('los llamados de una ruta toleran que no venga nada y descartan los ya cerrados', () => {
  const hoy = new Date(2026, 11, 6, 12)
  for (const nada of [undefined, null, {}, { mejorar: null }, { mejorar: 'x' }, 'x', []]) assert.deepEqual(llamadosDe(nada, 'mejorar', hoy), [])
  const llamados = { mejorar: [
    { nombre: 'Llamado A', cierra: '2026-12-15', dias: 9, alcance: 'Nacional', url: 'https://ejemplo.cl/a', consultada: '2026-12-06', nota: '', programa_key: 'ds27_mejoramiento' },
    { nombre: 'Llamado sin días', cierra: '2026-12-07' },
    { nombre: 'Llamado cerrado', cierra: '2026-12-01' },
    { cierra: '2026-12-20', dias: 14 }, null,
  ], arriendo: [] }
  const r = llamadosDe(llamados, 'mejorar', hoy)
  assert.deepEqual(r.map(l => [l.nombre, l.dias]), [['Llamado A', 9], ['Llamado sin días', 1]])
  assert.equal(r[0].url, 'https://ejemplo.cl/a')
  assert.deepEqual(llamadosDe(llamados, 'arriendo', hoy), [])
  assert.deepEqual(llamadosDe(llamados, 'otra_vivienda', hoy), [])
})

test('cada programa, también los nuevos, tiene su explicación en el glosario', () => {
  const casos = [
    ['DS 49, compra de vivienda de hasta 950 UF (llamado individual)', 'ds49'],
    ['DS 49, construcción en sitio propio', 'sitio'],
    ['DS 1 tramo 2, vivienda de hasta 1.600 UF', 'ds1'],
    ['DS 52, subsidio de arriendo (llamado regular)', 'ds52'],
    ['DS 27, mejoramiento de la vivienda', 'ds27'],
    ['DS 27, tarjeta Banco de Materiales', 'banco'],
    ['DS 10, construcción en sitio del residente', 'ds10'],
    ['DS 10, mejoramiento de la vivienda rural', 'ds10'],
  ]
  for (const [nombre, clave] of casos) {
    assert.equal(TERM(nombre), clave, nombre)
    assert.ok(GLOSARIO[clave]?.[0] && GLOSARIO[clave][1], clave)
  }
  // el «?» abre el asistente buscando por el título: no puede haber dos entradas con el mismo
  const titulos = Object.values(GLOSARIO).map(g => g[0])
  assert.equal(new Set(titulos).size, titulos.length)
  for (const p of PREGUNTAS) if (p.g) assert.ok(GLOSARIO[p.g], p.k)
  assert.deepEqual(Object.keys(NOMBRE_RUTA).sort(), ['adecuacion', 'ampliacion', 'arriendo', 'diagnostico_reconstruccion', 'mejoramiento', 'mejorar', 'otra_vivienda', 'proyecto_nuevo', 'sitio_familiar'])
})

test('precisa la mejora solo si la familia quiere intervenir su vivienda', () => {
  assert.ok(preguntasPara({ necesidad:'mejorar' }).some(p => p.k==='tipo_mejora'))
  assert.ok(!preguntasPara({ necesidad:'independencia' }).some(p => p.k==='tipo_mejora'))
  const a = separarRespuestas({ necesidad:'mejorar',tipo_mejora:'ampliar',owns_home:true })
  assert.equal(a.situacion.tipo_mejora,'ampliar')
  assert.deepEqual(a.hogar,{owns_home:true})
  assert.equal(separarRespuestas({ necesidad:'arriendo',tipo_mejora:'ampliar' }).situacion.tipo_mejora,null)
  // el avance guardado tampoco arrastra el tipo de mejora a otra necesidad, y «No lo sé todavía» se conserva
  assert.deepEqual(limpiarRespuestas({ necesidad:'arriendo',tipo_mejora:'ampliar' }),{ necesidad:'arriendo' })
  assert.deepEqual(limpiarRespuestas({ necesidad:'mejorar',tipo_mejora:null }),{ necesidad:'mejorar',tipo_mejora:null })
  assert.deepEqual(limpiarRespuestas({ necesidad:'mejorar',tipo_mejora:'demoler' }),{ necesidad:'mejorar' })
})
