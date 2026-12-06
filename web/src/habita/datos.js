// Datos fijos del portal: navegación, glosario, preguntas del diagnóstico y casos de ejemplo.

export const fmt = n => (n == null ? 's/d' : Number(n).toLocaleString('es-CL'))
export const dec = v =>
  v == null ? 's/d' : Number(v).toLocaleString('es-CL', { minimumFractionDigits: 1, maximumFractionDigits: 1 })
export const pc = v => (v == null ? 's/d' : dec(v) + ' %')
export const plano = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()

export const HILO = 'habita-' + Math.random().toString(36).slice(2, 8)

export const NAV = {
  vecino: [['v-diag', 'Mi diagnóstico']],
  muni: [['m-casos', 'Bandeja de casos'], ['m-resumen', 'Mi comuna'], ['m-sim', 'Escenario hipotético'], ['m-proy', 'Contexto de proyectos'], ['m-metricas', 'Uso en vivo']],
}
export const VISTAS = [...NAV.vecino, ...NAV.muni].map(([id]) => id).concat('v-caso', 'm-login')

/* funcionario: una cuenta por comuna, «funcionario.<comuna>» (sin tildes ni espacios: funcionario.maipu,
   funcionario.estacioncentral). La comuna viene con la cuenta, así cada oficina ve solo sus casos. El ingreso
   lo decide el servidor (/api/oficina/sesion), que entrega el token de la sesión: en modo demostración entra
   solo con el usuario; si el servidor define OFICINA_CLAVE, además pide la clave. Aquí no hay ninguna clave.
   usuarioDe y cuentaPara repiten la regla del servidor (usuario_de y cuenta_para en server.py) para sugerir
   las cuentas en la pantalla de ingreso. */
export const CUENTA_DEMO = { usuario: 'funcionario.recoleta', cut: '13127' }
export const usuarioDe = comuna => 'funcionario.' + plano(comuna).replace(/[^a-z0-9]/g, '')

// Busca la comuna de una cuenta; acepta mayúsculas, tildes y espacios («funcionario.Estación Central»).
export function cuentaPara(usuario, comunas) {
  const u = plano(usuario).replace(/[^a-z0-9.]/g, '')
  const c = comunas.find(x => usuarioDe(x.comuna) === u)
  return c ? { usuario: usuarioDe(c.comuna), cut: c.cut, comuna: c.comuna } : null
}

/* nombre de cada comuna por código; se llena al cargar la lista desde /api/comunas */
export const NOMBRE_COMUNA = {}

/* glosario: explicaciones en simple. Contrastadas el 2026-12-06 con docs/caminos-requisitos.md, las fichas de
   ChileAtiende y los decretos de datos_demo/chunks.jsonl. `allegado`, `demanda` y la segunda frase de `rural` son
   explicaciones del servicio, no de una norma. */
export const GLOSARIO = {
  rsh: ['¿Qué es el tramo del Registro Social de Hogares?', 'Es un porcentaje (40 %, 50 %… hasta 100 %) que ubica a tu hogar según sus ingresos y condiciones: el 40 % es el grupo de menores ingresos. Cada subsidio fija un tramo máximo. Lo ves gratis en registrosocial.gob.cl o en tu municipalidad.'],
  uf: ['¿Qué es una UF?', 'La Unidad de Fomento es una medida en pesos que sube un poco cada día con la inflación. Los subsidios y el ahorro se expresan en UF para que no pierdan valor. Tu banco te muestra cuántas UF tienes en tu libreta de ahorro para la vivienda.'],
  ahorro: ['¿Por qué me piden ahorro?', 'Casi todos los subsidios exigen un ahorro mínimo en una cuenta de ahorro para la vivienda. Es tu aporte. Tiene que estar depositado antes de postular, en la fecha que fija cada llamado. Algunos programas además piden que la cuenta tenga al menos 12 meses.'],
  cuenta: ['¿Qué es la antigüedad de la cuenta?', 'Son los meses que han pasado desde que abriste tu cuenta de ahorro para la vivienda. El subsidio para sectores medios (DS 1, tramos 1 a 3) exige 12 meses, aunque ya tengas el dinero.'],
  serviu: ['¿Qué es el SERVIU?', 'El Servicio de Vivienda y Urbanización es el organismo de cada región que recibe las postulaciones, revisa los proyectos y paga los subsidios. La municipalidad te orienta, pero no decide quién es seleccionado.'],
  ep: ['¿Qué es una entidad patrocinante?', 'Es una organización con convenio con el Ministerio de Vivienda que acompaña a un comité o a una familia: arma el proyecto, lo presenta al SERVIU y acompaña hasta el final de la obra. Puede ser la propia municipalidad. No puede cobrarle a las familias.'],
  cobros: ['¿Por qué es gratuito?', 'Postular a un subsidio no tiene costo y la entidad patrocinante no puede cobrarle a las familias: su pago viene del Estado. Si alguien pide dinero por inscribirte o «asegurar un cupo», es una señal de estafa.'],
  cumple: ['¿Qué significa «cumples los requisitos básicos»?', 'Que con lo que nos contaste cumples lo básico para postular cuando haya un llamado abierto. No significa que ganaste: en la mayoría de los programas se ordena a los postulantes por puntaje y hay menos cupos que familias.'],
  ds49: ['¿Qué es el DS 49?', 'Es el subsidio para familias de mayor vulnerabilidad (en general, hasta el tramo 40 %). No usa crédito hipotecario: el Estado financia la mayor parte de la vivienda. Normalmente se postula en grupo, a través de un comité.'],
  ds1: ['¿Qué es el DS 1?', 'Es el subsidio para sectores medios. El Estado pone una parte, tú pones tu ahorro y el resto se cubre con un crédito hipotecario o con recursos propios. Tiene tramos según el valor de la vivienda.'],
  ds52: ['¿Qué es el subsidio de arriendo?', 'El DS 52 te ayuda a pagar una parte del arriendo cada mes, por un máximo de ocho años. No es una vivienda propia: es para quienes no son dueños de una, y después puedes postular a un subsidio para comprar.'],
  ds27: ['¿Qué es el DS 27?', 'Es el programa para mejorar o ampliar una vivienda que ya existe: por ejemplo, arreglar el techo o agregar un dormitorio cuando falta espacio. Es para la vivienda de quien postula; no sirve para comprar otra. Es para ciudades y pueblos de más de 5.000 habitantes; en el campo y en localidades más chicas corresponde el DS 10.'],
  banco: ['¿Qué es el Banco de Materiales?', 'Es una ayuda del programa DS 27 que se entrega como una tarjeta para comprar materiales de construcción y arreglar tu vivienda. Solo paga materiales: no paga mano de obra. Se postula por internet con ClaveÚnica, sin comité ni entidad, y solo mientras hay un llamado abierto. Los requisitos cambian en cada llamado.'],
  ds10: ['¿Qué es el DS 10?', 'Es el programa de vivienda rural. Es para familias que viven en el campo o en localidades de hasta 5.000 habitantes. Sirve para construir una vivienda en el terreno donde vives o para mejorar o ampliar la que ya tienes. Se postula con una Entidad de Gestión Rural, que paga el Ministerio de Vivienda. Cada llamado define si se puede postular solo o en grupo.'],
  sitio: ['¿Qué es construir en sitio propio?', 'Es una forma de usar el subsidio DS 49: en vez de comprar una vivienda, el Estado financia la construcción de una casa en un terreno que ya es tuyo o, en algunos casos, de un familiar. Puedes ser dueño del terreno, pero no de otra vivienda. Antes hay que comprobar de quién es el terreno y si se puede construir ahí. Se postula con una entidad patrocinante.'],
  rural: ['¿Qué cuenta como campo o pueblo chico?', 'Para el programa de vivienda rural cuenta el campo y también las localidades de hasta 5.000 habitantes, aunque sean urbanas. Si no sabes cuánta gente vive en tu localidad, no importa: la Oficina de Vivienda lo revisa contigo.'],
  llamado: ['¿Qué es un llamado?', 'Es el período en que se puede postular a un subsidio. Normalmente tiene una fecha de apertura y una de cierre. Fuera de ese período no se reciben postulaciones, pero puedes ir preparando tus papeles y tu ahorro. Cada llamado fija sus propias reglas (tramo, ahorro, a quiénes va dirigido), que pueden ser distintas de las generales del programa.'],
  allegado: ['¿Qué es un hogar allegado?', 'Una familia que vive en la casa de otra porque no tiene vivienda propia: por ejemplo, en una pieza o al fondo del sitio de sus padres.'],
  demanda: ['¿Qué es «hogares con perfil»?', 'Es una estimación de cuántos hogares de la comuna tienen una necesidad y un tramo que calzan con un programa. Sirve para decidir dónde difundir; no es una lista de familias que califican.'],
  vence: ['¿Un subsidio ganado se vence?', 'Sí. El subsidio tiene un plazo para usarse: 21 meses en los de compra (DS 49 y DS 1), 24 meses para firmar el primer contrato en el de arriendo y 18 meses en el de mejoramiento (DS 27). Si no se usa a tiempo se puede perder, aunque en algunos casos se puede pedir una prórroga.'],
}

/* vecino: diagnóstico. `a` dice cómo responder; `por`, para qué sirve el dato (sale de motor/rules.py).
   En las preguntas numéricas, `min` y `max` son los límites de lo que se puede escribir y `entero` prohíbe decimales.
   Son los mismos de LIMITES_HOGAR en server.py: si cambias uno, cambia el otro. No son requisitos de los subsidios:
   un menor de 18 puede responder y recibe su «hoy no cumples» con la explicación.
   `extra` marca una pregunta que solo aparece según la respuesta anterior: no cuenta en el total (ver `contador`).
   `mejorar` trae los textos que cambian cuando la familia quiere mejorar o ampliar su vivienda (ver `preguntasPara`):
   la pregunta y sus valores son los mismos; solo cambia cómo se explica. */
export const PREGUNTAS = [
  { k: 'cut', c: 'Comuna', t: '¿En qué comuna vives?', a: 'La comuna donde vive hoy tu familia.', tipo: 'comuna',
    por: 'Si envías tu caso, llega a la Oficina de Vivienda de tu comuna, que es la que te orienta.' },
  { k: 'necesidad', c: 'Qué necesitas', ns: 1, t: '¿Qué necesita resolver tu familia?',
    a: 'Elige lo más importante para ti hoy.',
    op: [['independencia', 'Tener una vivienda independiente (comprar o construir)'], ['mejorar', 'Reparar, ampliar o adaptar la vivienda donde vivo'], ['arriendo', 'Ayuda para pagar un arriendo']],
    por: 'Con esto comparamos los caminos posibles. Si cumples los requisitos de un subsidio se revisa aparte.' },
  /* solo se pregunta a quien quiere intervenir su vivienda; «No lo sé todavía» deja que la oficina lo precise */
  { k: 'tipo_mejora', c: 'Cambio en la vivienda', ns: 1, extra: 1, t: '¿Qué necesitas cambiar en tu vivienda?',
    a: 'Elige lo principal. Si no lo sabes, elige «No lo sé todavía»: la oficina te ayuda a verlo.',
    op: [['reparar', 'Reparar daños o instalaciones'], ['ampliar', 'Ampliar porque falta espacio'], ['adaptar', 'Adaptar para moverse con mayor facilidad'], ['reconstruir', 'Evaluar daños graves o reconstrucción']],
    por: 'Cada cambio se revisa de forma distinta. Decir que hay daños graves no define por sí solo un subsidio.' },
  /* el campo se sigue llamando `sitio_familiar` (así lo espera el servidor): «propio» = terreno a nombre de quien postula,
     «si» = terreno de un familiar, «no» = no hay terreno */
  { k: 'sitio_familiar', c: 'Terreno', ns: 1, extra: 1, t: '¿Tienes un terreno donde quizás se pueda construir?',
    a: 'Puede ser un terreno tuyo o el de un familiar, por ejemplo donde viven tus padres. Tu respuesta no prueba de quién es el terreno ni que haya permiso para construir.',
    g: 'sitio', op: [['propio', 'Sí, un terreno que está a mi nombre'], ['si', 'Sí, un terreno de un familiar'], ['no', 'No hay terreno']],
    por: 'Si hay un terreno, se puede revisar el camino de construir ahí. La oficina tendrá que comprobar de quién es y si se puede construir.' },
  { k: 'zona', c: 'Ciudad o campo', ns: 1, t: '¿Dónde vives: en una ciudad, o en el campo o un pueblo chico?',
    a: 'Un pueblo chico es una localidad de hasta 5.000 habitantes. Si no sabes cuánta gente vive ahí, elige «No lo sé todavía» y seguimos igual.',
    g: 'rural', op: [['urbana', 'En una ciudad'], ['rural', 'En el campo o en un pueblo chico']],
    por: 'Existe un programa de vivienda rural para quienes viven en el campo o en localidades chicas. Con tu respuesta sabemos si mostrártelo.' },
  { k: 'prioridad', c: 'Cerca de tu barrio', ns: 1, t: '¿Qué te importa mantener cerca de tu vivienda?',
    a: 'Elige lo más importante para ti. Sirve para conversar con la oficina.',
    mejorar: { a: 'Elige lo más importante para ti. Mejorar tu vivienda no te obliga a cambiarte de barrio: esto solo sirve para conversar con la oficina.' },
    op: [['cuidados', 'Familia o personas que nos cuidan'], ['colegio', 'Colegio'], ['trabajo', 'Trabajo'], ['flexible', 'Podemos evaluar otro barrio']],
    por: 'Con tu respuesta ordenamos los caminos. No cambia los requisitos de los subsidios.' },
  { k: 'age', c: 'Edad', t: '¿Qué edad tienes?', a: 'La edad de la persona que postula.', tipo: 'num', u: 'años', min: 1, max: 120, entero: 1,
    por: 'Todos los programas piden ser mayor de edad, y el arriendo para personas mayores pide 60 años o más.' },
  { k: 'family_size', c: 'Personas', t: '¿Cuántas personas postularían contigo, contándote?', a: 'Cuenta solo a quienes se irían a vivir contigo a la nueva vivienda: por ejemplo tus hijos o tu pareja, si tienes. Si hoy vives con tus abuelos, tus padres u otros familiares y ellos no se irían contigo, no los cuentes. Si postulas por tu cuenta, elige «Solo yo».', op: [[1, 'Solo yo'], [2, '2 personas'], [3, '3 personas'], [4, '4 personas'], [5, '5 o más']],
    mejorar: { a: 'Cuenta a las personas de tu hogar que viven en la vivienda que quieres mejorar o ampliar. Si vives por tu cuenta, elige «Solo yo».' },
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
    mejorar: { a: 'Para mejorar o ampliar con un subsidio, la vivienda tiene que estar a tu nombre o a nombre de alguien que postula contigo. Responde «Sí» si es así. Si la casa es de otro familiar o la arriendas, responde «No»: igual te mostramos qué caminos hay.',
      por: 'Los subsidios para mejorar o ampliar son para la vivienda de quien postula. Los de comprar o construir son para quienes todavía no tienen vivienda.' },
    por: 'Los subsidios para comprar, construir o arrendar son para quienes todavía no tienen vivienda. Los de mejorar o ampliar son para quienes sí la tienen.' },
]

// Las preguntas que le tocan a este hogar, en orden. El terreno solo se pregunta si se busca una vivienda
// independiente y el tipo de mejora, si se quiere intervenir la vivienda; en ese caso, además, algunas preguntas
// se explican de otra forma (`mejorar`).
export const preguntasPara = hogar => PREGUNTAS
  .filter(p => (p.k !== 'sitio_familiar' || hogar.necesidad === 'independencia') &&
    (p.k !== 'tipo_mejora' || hogar.necesidad === 'mejorar'))
  .map(p => (hogar.necesidad === 'mejorar' && p.mejorar ? { ...p, ...p.mejorar } : p))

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

// La necesidad, el terreno, la zona y las preferencias no son requisitos del subsidio: van aparte, en `situacion`.
export const separarRespuestas = respuestas => {
  const { cut, necesidad, tipo_mejora, sitio_familiar, zona, prioridad, ...hogar } = respuestas
  return { cut, hogar, situacion: { necesidad: necesidad ?? null,
    tipo_mejora: necesidad === 'mejorar' ? tipo_mejora ?? null : null,
    sitio_familiar: necesidad === 'independencia' ? sitio_familiar ?? null : null,
    zona: zona ?? null, prioridad: prioridad ?? null } }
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
  if (h.necesidad !== 'mejorar') delete h.tipo_mejora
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
// Entrada del glosario que explica un programa, según su nombre («DS 27, mejoramiento…»).
export const TERM = p => (/banco de materiales/i.test(p) ? 'banco' : /DS 27/.test(p) ? 'ds27' : /DS 10/.test(p) ? 'ds10'
  : /DS 49/.test(p) ? (/sitio/i.test(p) ? 'sitio' : 'ds49') : /DS 52/.test(p) ? 'ds52' : 'ds1')
export const ORDEN = { cumple_requisitos_basicos: 0, falta_dato: 1, no_cumple: 2 }

/* caminos: nombre de respaldo de cada ruta, por si la evaluación no lo trae ([para la familia, para la oficina]) */
export const NOMBRE_RUTA = {
  sitio_familiar: ['Construir en un terreno tuyo o de tu familia', 'Evaluar una solución en sitio propio o familiar'],
  otra_vivienda: ['Buscar otra vivienda', 'Evaluar otra vivienda'],
  arriendo: ['Ayuda para pagar un arriendo', 'Evaluar apoyo de arriendo'],
  mejorar: ['Mejorar o ampliar tu vivienda', 'Evaluar mejoramiento o ampliación de la vivienda'],
  proyecto_nuevo: ['Sumarte a un proyecto de viviendas nuevas', 'Evaluar un proyecto en terreno nuevo'],
  mejoramiento: ['Reparar tu vivienda', 'Evaluar reparación de la vivienda'],
  ampliacion: ['Ampliar tu vivienda', 'Evaluar ampliación de la vivienda'],
  adecuacion: ['Adaptar tu vivienda para moverse mejor', 'Evaluar adaptación y accesibilidad'],
  diagnostico_reconstruccion: ['Revisar daños graves en tu vivienda', 'Evaluar daños graves y posible reconstrucción'],
}

// Reparar, ampliar y adaptar comparten los requisitos y los llamados de mejoramiento: los programas evaluados dicen
// `ruta: 'mejorar'` (el mismo grupo que `rutas.grupo` en el servidor). Cualquier otra ruta es su propio grupo.
const GRUPO_RUTA = { mejoramiento: 'mejorar', ampliacion: 'mejorar', adecuacion: 'mejorar' }
export const grupoRuta = id => GRUPO_RUTA[id] || id

/* llamados abiertos: el servidor manda, por ruta, los llamados en que hoy se puede postular */
const MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
const partesFecha = iso => {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(typeof iso === 'string' ? iso : '')
  if (!m) return null
  const [a, mes, d] = [Number(m[1]), Number(m[2]), Number(m[3])]
  return mes >= 1 && mes <= 12 && d >= 1 && d <= 31 ? { a, mes, d } : null
}
// «2026-12-15» → «15 de diciembre de 2026». Si no es una fecha, se devuelve tal cual para no inventar.
export const fechaLarga = iso => {
  const f = partesFecha(iso)
  return f ? `${f.d} de ${MESES[f.mes - 1]} de ${f.a}` : String(iso ?? '')
}
// Días corridos desde `hoy` (un Date, en la hora de quien mira) hasta la fecha de cierre; null si no hay fecha.
export const diasHasta = (iso, hoy = new Date()) => {
  const f = partesFecha(iso)
  if (!f) return null
  return Math.round((Date.UTC(f.a, f.mes - 1, f.d) - Date.UTC(hoy.getFullYear(), hoy.getMonth(), hoy.getDate())) / 86400000)
}
// Cuánto queda, en palabras: 0 = cierra hoy. Con un número que no sirve no se dice nada.
export const cuantoQueda = dias => (!Number.isInteger(dias) || dias < 0 ? ''
  : dias === 0 ? 'cierra hoy' : dias === 1 ? 'cierra mañana' : `quedan ${dias} días`)
// La frase completa del aviso: «Cierra el 15 de diciembre de 2026 (quedan 9 días)».
export const textoCierre = (cierra, dias) => {
  const queda = cuantoQueda(dias)
  return `Cierra el ${fechaLarga(cierra)}` + (queda ? ` (${queda})` : '')
}
/* Los llamados abiertos de una ruta, listos para mostrar. Tolera que no venga nada (respuesta o expediente antiguo).
   `dias` es el que calculó el servidor; si no viene, se calcula con la fecha de cierre. Un llamado ya cerrado no se muestra. */
export const llamadosDe = (llamados, rutaId, hoy = new Date()) => {
  const lista = llamados && typeof llamados === 'object' ? llamados[rutaId] : null
  if (!Array.isArray(lista)) return []
  return lista.filter(l => l && typeof l === 'object' && l.nombre)
    .map(l => ({ ...l, dias: Number.isInteger(l.dias) ? l.dias : diasHasta(l.cierra, hoy) }))
    .filter(l => l.dias === null || l.dias >= 0)
}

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
export const SUG_RESULTADO = ['¿Qué significa «cumples los requisitos básicos»?', '¿Qué es un llamado?', '¿Qué es una UF?', '¿Un subsidio ganado se vence?']
