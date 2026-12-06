// Datos fijos del portal: navegación, glosario, preguntas del diagnóstico y casos de ejemplo.

export const fmt = n => (n == null ? 's/d' : Number(n).toLocaleString('es-CL'))
export const dec = v =>
  v == null ? 's/d' : Number(v).toLocaleString('es-CL', { minimumFractionDigits: 1, maximumFractionDigits: 1 })
export const pc = v => (v == null ? 's/d' : dec(v) + ' %')
export const plano = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()

export const HILO = 'habita-' + Math.random().toString(36).slice(2, 8)

export const NAV = {
  vecino: [['v-diag', 'Mi diagnóstico']],
  muni: [['m-casos', 'Bandeja de casos'], ['m-resumen', 'Mi comuna'], ['m-sim', 'Simulador'], ['m-proy', 'Proyectos']],
}
export const VISTAS = [...NAV.vecino, ...NAV.muni].map(([id]) => id).concat('v-caso', 'm-login')

/* funcionario: cuenta de demostración. El ingreso es simulado: no hay autenticación real y la comuna
   viene con la cuenta, así cada oficina ve solo sus casos. En producción sería la cuenta municipal. */
export const CUENTA_DEMO = {
  usuario: 'funcionaria.recoleta', clave: 'demo2026', nombre: 'Funcionaria demo', iniciales: 'FD',
  cargo: 'Oficina de Vivienda', cut: '13127', comuna: 'Recoleta',
}

/* nombre de cada comuna por código; se llena al cargar la lista desde /api/comunas */
export const NOMBRE_COMUNA = {}

/* glosario: explicaciones en simple, escritas por el equipo (revisar antes de publicar) */
export const GLOSARIO = {
  rsh: ['¿Qué es el tramo del Registro Social de Hogares?', 'Es un porcentaje (40 %, 50 %… hasta 100 %) que indica cuán vulnerable es tu hogar comparado con el resto del país. Mientras más bajo, más apoyo del Estado te corresponde. Lo ves gratis en registrosocial.gob.cl o en tu municipalidad.'],
  uf: ['¿Qué es una UF?', 'La Unidad de Fomento es una medida en pesos que sube un poco cada día con la inflación. Los subsidios y el ahorro se expresan en UF para que no pierdan valor. Tu banco te muestra cuántas UF tienes en tu libreta de ahorro para la vivienda.'],
  ahorro: ['¿Por qué me piden ahorro?', 'Casi todos los subsidios exigen un ahorro mínimo en una cuenta de ahorro para la vivienda a tu nombre. Es tu aporte. Algunos programas además piden que la cuenta tenga al menos 12 meses.'],
  cuenta: ['¿Qué es la antigüedad de la cuenta?', 'Son los meses que han pasado desde que abriste tu cuenta de ahorro para la vivienda. Algunos programas exigen 12 meses o más, aunque ya tengas el dinero.'],
  serviu: ['¿Qué es el SERVIU?', 'El Servicio de Vivienda y Urbanización es el organismo regional del Ministerio de Vivienda que revisa las postulaciones, entrega los subsidios y los paga. La municipalidad te orienta; quien selecciona es el SERVIU.'],
  ep: ['¿Qué es una entidad patrocinante?', 'Es la organización autorizada que acompaña a un comité o a una familia: arma el proyecto, lo presenta al SERVIU y supervisa la obra. Puede ser la propia municipalidad. No puede cobrarle a las familias.'],
  cobros: ['¿Por qué es gratuito?', 'Postular a un subsidio no tiene costo y la entidad patrocinante no puede cobrarle a las familias: su pago viene del Estado. Si alguien pide dinero por inscribirte o «asegurar un cupo», es una señal de estafa.'],
  cumple: ['¿Qué significa «cumples los requisitos básicos»?', 'Que con lo que nos contaste puedes postular. No significa que ganaste: después el SERVIU ordena a los postulantes por puntaje y hay menos cupos que familias.'],
  ds49: ['¿Qué es el DS 49?', 'Es el subsidio para familias de mayor vulnerabilidad (hasta el tramo 40 %). Casi no usa crédito hipotecario: el Estado financia la mayor parte de la vivienda. Normalmente se postula en grupo, a través de un comité.'],
  ds1: ['¿Qué es el DS 1?', 'Es el subsidio para sectores medios. El Estado pone una parte, tú pones tu ahorro y el resto se cubre con un crédito hipotecario. Tiene tres tramos según el valor de la vivienda.'],
  ds52: ['¿Qué es el subsidio de arriendo?', 'El DS 52 te ayuda a pagar una parte del arriendo cada mes por un tiempo. No es una vivienda propia, pero se puede usar rápido y es compatible con seguir ahorrando.'],
  ds27: ['¿Qué es el DS 27?', 'Es el programa para mejorar o ampliar una vivienda que ya existe: por ejemplo, agregar un dormitorio cuando la familia vive hacinada.'],
  allegado: ['¿Qué es un hogar allegado?', 'Una familia que vive en la casa de otra porque no tiene vivienda propia: por ejemplo, en una pieza o al fondo del sitio de sus padres.'],
  demanda: ['¿Qué es «hogares con perfil»?', 'Es una estimación de cuántos hogares de la comuna tienen una necesidad y un tramo que calzan con un programa. Sirve para decidir dónde difundir; no es una lista de familias que califican.'],
  vence: ['¿Un subsidio ganado se vence?', 'Sí. El certificado tiene un plazo de vigencia (21 meses en los programas principales). Si no se usa a tiempo se puede perder, aunque en algunos casos se puede pedir un nuevo plazo.'],
}

/* vecino: diagnóstico. `a` dice cómo responder; `por`, para qué sirve el dato (sale de motor/rules.py).
   En las preguntas numéricas, `min` y `max` son los límites de lo que se puede escribir y `entero` prohíbe decimales.
   Son los mismos de LIMITES_HOGAR en server.py: si cambias uno, cambia el otro. No son requisitos de los subsidios:
   un menor de 18 puede responder y recibe su «hoy no cumples» con la explicación.
   `extra` marca una pregunta que solo aparece según la respuesta anterior: no cuenta en el total (ver `contador`). */
export const PREGUNTAS = [
  { k: 'cut', c: 'Comuna', t: '¿En qué comuna vives?', a: 'La comuna donde vive hoy tu familia.', tipo: 'comuna',
    por: 'Si envías tu caso, llega a la Oficina de Vivienda de tu comuna, que es la que te orienta.' },
  { k: 'necesidad', c: 'Qué necesitas', ns: 1, t: '¿Qué necesita resolver tu familia?',
    a: 'Elige lo más importante para ti hoy.',
    op: [['independencia', 'Tener una vivienda independiente'], ['mejorar', 'Mejorar o ampliar donde vivimos'], ['arriendo', 'Ayuda para pagar un arriendo']],
    por: 'Con esto comparamos los caminos posibles. Si cumples los requisitos de un subsidio se revisa aparte.' },
  { k: 'sitio_familiar', c: 'Terreno de la familia', ns: 1, extra: 1, t: '¿Tu familia tiene un terreno donde quizás se pueda construir?',
    a: 'Puede ser el terreno donde viven tus familiares. Decir que sí no prueba de quién es el terreno ni que haya permiso para construir.',
    op: [['si', 'Sí, hay un terreno'], ['no', 'No']],
    por: 'La oficina tendrá que revisar de quién es el terreno y si se puede construir ahí.' },
  { k: 'prioridad', c: 'Cerca de tu barrio', ns: 1, t: '¿Qué te importa mantener cerca de tu vivienda?',
    a: 'Elige lo más importante para ti. Sirve para conversar con la oficina.',
    op: [['cuidados', 'Familia o personas que nos cuidan'], ['colegio', 'Colegio'], ['trabajo', 'Trabajo'], ['flexible', 'Podemos evaluar otro barrio']],
    por: 'Con tu respuesta ordenamos los caminos. No cambia los requisitos de los subsidios.' },
  { k: 'age', c: 'Edad', t: '¿Qué edad tienes?', a: 'La edad de la persona que postula.', tipo: 'num', u: 'años', min: 1, max: 120, entero: 1,
    por: 'Todos los programas piden ser mayor de edad, y el arriendo para personas mayores pide 60 años o más.' },
  { k: 'family_size', c: 'Personas', t: '¿Cuántas personas postularían contigo, contándote?', a: 'Cuenta solo a quienes se irían a vivir contigo a la nueva vivienda: por ejemplo tus hijos o tu pareja, si tienes. Si hoy vives con tus abuelos, tus padres u otros familiares y ellos no se irían contigo, no los cuentes. Si postulas por tu cuenta, elige «Solo yo».', op: [[1, 'Solo yo'], [2, '2 personas'], [3, '3 personas'], [4, '4 personas'], [5, '5 o más']],
    por: 'Algunos programas exigen postular con un grupo familiar.' },
  { k: 'rsh_percent', c: 'Tramo del registro social', ns: 1, corta: 1, t: '¿En qué tramo del Registro Social de Hogares está tu hogar?', a: 'Lo ves gratis en registrosocial.gob.cl o en tu municipalidad. Si no lo sabes, elige «No lo sé todavía» y seguimos igual.', g: 'rsh', op: [[40, '40 %'], [50, '50 %'], [60, '60 %'], [70, '70 %'], [80, '80 %'], [90, '90 %'], [100, '100 %']],
    por: 'Cada programa tiene un tramo máximo: por ejemplo, el DS 49 llega hasta el 40 % y el arriendo hasta el 70 %.' },
  { k: 'savings_uf', c: 'Ahorro', t: '¿Cuánto tienes ahorrado para la vivienda, en UF?', a: 'Lo que hay en tu cuenta de ahorro para la vivienda; tu banco te lo muestra en UF. Si no tienes, escribe 0.', g: 'uf', tipo: 'num', u: 'UF', min: 0, max: 10000,
    por: 'Casi todos los subsidios piden un ahorro mínimo: desde 4 UF en el arriendo hasta 80 UF en el tramo más alto del DS 1.' },
  { k: 'savings_account_months', c: 'Antigüedad de la cuenta', t: '¿Hace cuántos meses abriste esa cuenta?', a: 'Aproximado está bien. Si no tienes cuenta, escribe 0.', g: 'cuenta', tipo: 'num', u: 'meses', min: 0, max: 720, entero: 1,
    por: 'El subsidio para sectores medios (DS 1) pide que la cuenta tenga al menos 12 meses.' },
  { k: 'monthly_income_uf', c: 'Ingreso familiar', t: '¿Cuánto es el ingreso mensual de tu familia, en UF?', a: 'La suma de lo que reciben al mes todos los que postulan contigo. Si lo sabes en pesos, divídelo por el valor de la UF del día, que publican el SII y el Banco Central.', g: 'uf', tipo: 'num', u: 'UF al mes', min: 0, max: 1000,
    por: 'El subsidio de arriendo pide un ingreso dentro de un rango, para que el arriendo se pueda pagar.' },
  { k: 'owns_home', c: 'Vivienda propia', t: '¿Tienes una vivienda a tu nombre?', a: 'Responde «Sí» si tú, o alguna de las personas que postulan contigo, es dueño de una vivienda. La casa de tus abuelos, tus padres u otro familiar donde vives hoy no cuenta si ellos no postulan contigo.', op: [[false, 'No'], [true, 'Sí']],
    por: 'Los subsidios para comprar o construir son para quienes todavía no tienen vivienda. El de arriendo no lo exige.' },
]

export const preguntasPara = hogar => PREGUNTAS.filter(p => p.k !== 'sitio_familiar' || hogar.necesidad === 'independencia')

// La evaluación trae cada texto dos veces: el técnico (oficina) y el del bloque `vecino` («tú», sin jerga).
// Esto deja a la vista los del vecino. Un expediente antiguo («rutas-1») no los trae: se ve el texto técnico.
export const paraVecino = e => e && { ...e, ...e.vecino, rutas: (e.rutas || []).map(r => ({ ...r, ...r.vecino })) }

/* Contador estable: el total son las preguntas que responde todo el mundo, así no cambia a mitad de camino.
   La pregunta `extra` conserva el número de la anterior y se anuncia como «una más sobre lo que elegiste». */
export const contador = (preguntas, pasoN) => {
  const n = Math.max(1, preguntas.slice(0, pasoN + 1).filter(p => !p.extra).length)
  const total = preguntas.filter(p => !p.extra).length
  const extra = Boolean(preguntas[pasoN]?.extra)
  return { n, total, extra, texto: extra ? `Pregunta ${n} de ${total} · una más sobre lo que elegiste` : `Pregunta ${n} de ${total}` }
}

/* Lee lo que el vecino escribió en una pregunta numérica. Devuelve { valor } o { error } con la forma de corregirlo.
   Acepta coma o punto decimal («7,5» o «7.5»). Un punto seguido de tres cifras («1.500») es ambiguo en Chile
   (¿mil quinientos o uno coma cinco?): se pide escribirlo sin puntos en vez de adivinar. */
export const leerNumero = (p, texto) => {
  const t = String(texto ?? '').trim().replace(/\s+/g, '')
  const rango = `entre ${fmt(p.min)} y ${fmt(p.max)}`
  const ejemplo = p.entero ? '' : ' Para decimales usa coma, por ejemplo 7,5.'
  if (!t) return { error: `Escribe un número ${rango} para continuar.${p.min === 0 ? ' Si no tienes, escribe 0.' : ''}` }
  if (/^-/.test(t)) return { error: `El número no puede ser negativo. Escribe uno ${rango}.` }
  if (/^\d{1,3}(\.\d{3})+(,\d+)?$/.test(t)) return { error: `Escribe el número sin puntos de miles: por ejemplo 1500 en vez de 1.500.${ejemplo}` }
  if (!/^\d+([.,]\d+)?$/.test(t)) return { error: `Escribe solo números, sin letras ni signos.${ejemplo}` }
  const valor = Number(t.replace(',', '.'))
  if (p.entero && !Number.isInteger(valor)) return { error: `Escribe un número entero, sin decimales: por ejemplo ${Math.round(valor)}.` }
  if (valor < p.min || valor > p.max) {
    const pesos = /UF/.test(p.u || '') && valor > p.max ? ' Recuerda que es en UF, no en pesos.' : ''
    return { error: `Escribe un número ${rango} ${p.u}.${pesos}` }
  }
  return { valor }
}

// La necesidad y las preferencias no son requisitos del subsidio.
export const separarRespuestas = respuestas => {
  const { cut, necesidad, sitio_familiar, prioridad, ...hogar } = respuestas
  return { cut, hogar, situacion: { necesidad: necesidad ?? null,
    sitio_familiar: necesidad === 'independencia' ? sitio_familiar ?? null : null, prioridad: prioridad ?? null } }
}

/* vecino: el avance del diagnóstico se guarda en sessionStorage para no perderlo al recargar la página.
   Solo van las respuestas del cuestionario, el paso y el código del caso enviado: nunca datos de contacto. */
export const CLAVE_AVANCE = 'adjudica-avance'

const respuestaValida = (p, v) => {
  if (p.tipo === 'comuna') return typeof v === 'string' && /^\d{4,5}$/.test(v)
  if (p.op) return (v === null && Boolean(p.ns)) || p.op.some(o => o[0] === v)
  return typeof v === 'number' && Number.isFinite(v) && v >= 0
}

// Deja solo respuestas conocidas y con valores posibles: lo guardado pudo quedar viejo o dañado.
export const limpiarRespuestas = respuestas => {
  const h = {}
  if (!respuestas || typeof respuestas !== 'object') return h
  for (const p of PREGUNTAS) if (Object.hasOwn(respuestas, p.k) && respuestaValida(p, respuestas[p.k])) h[p.k] = respuestas[p.k]
  if (h.necesidad !== 'independencia') delete h.sitio_familiar
  return h
}

export const guardarAvance = ({ hogar, pasoN, enResultado, enviado }) => JSON.stringify({
  v: 1, hogar: limpiarRespuestas(hogar), pasoN, enResultado: Boolean(enResultado),
  enviado: enviado?.codigo ? { codigo: String(enviado.codigo), comuna: String(enviado.comuna ?? '') } : null,
})

// Devuelve null si no hay nada que recuperar. `enResultado` solo vale si están todas las respuestas.
export const restaurarAvance = texto => {
  let d
  try { d = JSON.parse(texto) } catch { return null }
  if (!d || typeof d !== 'object' || d.v !== 1) return null
  const hogar = limpiarRespuestas(d.hogar)
  if (!Object.keys(hogar).length) return null
  const preguntas = preguntasPara(hogar)
  const falta = preguntas.findIndex(p => hogar[p.k] === undefined)
  const enResultado = d.enResultado === true && falta < 0
  // No se puede quedar más adelante que la primera pregunta sin responder.
  const tope = falta < 0 ? preguntas.length - 1 : falta
  const pasoN = Number.isInteger(d.pasoN) ? Math.min(Math.max(d.pasoN, 0), tope) : tope
  const e = d.enviado
  const enviado = enResultado && e && typeof e.codigo === 'string' && /^[A-Z0-9-]{1,20}$/.test(e.codigo)
    ? { codigo: e.codigo, comuna: typeof e.comuna === 'string' ? e.comuna.slice(0, 60) : '' } : null
  return { hogar, pasoN, enResultado, enviado }
}

/* vecino: las tres etapas del recorrido, siempre visibles arriba del formulario */
export const ETAPAS_GUIA = [
  ['Responde', 'Tu necesidad y los datos de tu hogar'],
  ['Mira tu resultado', 'Qué caminos revisar con la oficina'],
  ['Envía tu caso', 'Opcional: la oficina te contacta'],
]

export const valTxt = (p, hogar) => {
  const v = hogar[p.k]
  if (v === undefined) return ''
  if (v === null) return 'No lo sé'
  if (p.tipo === 'comuna') return NOMBRE_COMUNA[v] || v
  return p.op ? (p.op.find(o => o[0] === v) || [0, v])[1] : fmt(v) + ' ' + p.u
}

export const ETI = { cumple_requisitos_basicos: ['Cumples lo básico', 'ok'], no_cumple: ['Hoy no cumples', 'no'], falta_dato: ['Falta un dato', 'ojo2'] }
export const TERM = p => (/DS 49/.test(p) ? 'ds49' : /DS 52/.test(p) ? 'ds52' : 'ds1')
export const ORDEN = { cumple_requisitos_basicos: 0, falta_dato: 1, no_cumple: 2 }

/* simulador: costos por solución en UF (iniciales del documento del equipo, sin verificar) */
export const INST = [
  { id: 'nuevo', t: 'Vivienda en terreno nuevo (DS 49)', uf: 1256, dem: d => d.ds49 },
  { id: 'micro', t: 'Micro radicación en sitio familiar (DS 49)', uf: 915, dem: (d, u) => u.allegados },
  { id: 'mejora', t: 'Ampliación o mejoramiento (DS 27)', uf: 215, dem: d => d.ds27 },
  { id: 'arriendo', t: 'Subsidio de arriendo (DS 52)', uf: 190, dem: d => d.ds52 },
]
export const SIM_INICIAL = { pres: 250000, mix: { nuevo: 40, micro: 30, mejora: 20, arriendo: 10 } }

export const COLS_PROYECTOS = [
  ['Sin inicio', /sin inicio/i], ['Con dificultades', /dificult/i], ['Avanza normalmente', /normal/i],
  ['Terminado', /terminad/i], ['Sin información', /.*/],
]

/* asistente */
export const SUG = {
  v: ['¿Qué es el tramo del Registro Social de Hogares?', '¿Qué es una UF?', '¿Por qué es gratuito?'],
  m: ['¿Qué es «hogares con perfil»?', '¿Qué es una entidad patrocinante?', '¿Un subsidio ganado se vence?'],
}
export const SUG_RESULTADO = ['¿Qué significa «cumples los requisitos básicos»?', '¿Qué es una UF?', '¿Un subsidio ganado se vence?']
