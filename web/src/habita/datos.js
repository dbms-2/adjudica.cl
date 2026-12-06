// Datos fijos del portal: navegación, glosario, preguntas del diagnóstico y casos de ejemplo.

export const fmt = n => (n == null ? 's/d' : Number(n).toLocaleString('es-CL'))
export const dec = v =>
  v == null ? 's/d' : Number(v).toLocaleString('es-CL', { minimumFractionDigits: 1, maximumFractionDigits: 1 })
export const pc = v => (v == null ? 's/d' : dec(v) + ' %')
export const plano = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()

export const HILO = 'habita-' + Math.random().toString(36).slice(2, 8)

export const NAV = {
  vecino: [['v-inicio', 'Inicio'], ['v-diag', 'Mi diagnóstico'], ['v-seg', 'Seguimiento']],
  muni: [['m-resumen', 'Mi comuna'], ['m-casos', 'Bandeja de casos'], ['m-sim', 'Simulador'], ['m-proy', 'Proyectos']],
}
export const VISTAS = [...NAV.vecino, ...NAV.muni].map(([id]) => id)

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

/* vecino: diagnóstico */
export const PREGUNTAS = [
  { k: 'age', c: 'Edad', t: '¿Qué edad tienes?', a: 'La persona que postula debe ser mayor de 18 años.', tipo: 'num', u: 'años' },
  { k: 'family_size', c: 'Personas', t: '¿Cuántas personas viven contigo, contándote?', a: 'Tu grupo familiar: quienes postularían contigo.', op: [[1, 'Solo yo'], [2, '2 personas'], [3, '3 personas'], [4, '4 personas'], [5, '5 o más']] },
  { k: 'rsh_percent', c: 'Tramo del registro social', ns: 1, corta: 1, t: '¿En qué tramo del Registro Social de Hogares está tu hogar?', a: 'Lo ves gratis en registrosocial.gob.cl o en tu municipalidad. Si no lo sabes, elige «No lo sé» y seguimos igual.', g: 'rsh', op: [[40, '40 %'], [50, '50 %'], [60, '60 %'], [70, '70 %'], [80, '80 %'], [90, '90 %'], [100, '100 %']] },
  { k: 'savings_uf', c: 'Ahorro', t: '¿Cuánto tienes ahorrado para la vivienda, en UF?', a: 'Lo que hay en tu cuenta de ahorro para la vivienda. Si no tienes, escribe 0.', g: 'uf', tipo: 'num', u: 'UF' },
  { k: 'savings_account_months', c: 'Antigüedad de la cuenta', t: '¿Hace cuántos meses abriste esa cuenta?', a: 'Si no tienes cuenta, escribe 0.', g: 'cuenta', tipo: 'num', u: 'meses' },
  { k: 'monthly_income_uf', c: 'Ingreso familiar', t: '¿Cuánto es el ingreso mensual de tu familia, en UF?', a: 'La suma de lo que reciben al mes todos los que postulan contigo.', g: 'uf', tipo: 'num', u: 'UF al mes' },
  { k: 'owns_home', c: 'Vivienda propia', t: '¿Tú o tu pareja son dueños de una vivienda?', a: 'Cuenta también si la propiedad está a nombre de tu cónyuge o conviviente.', op: [[false, 'No'], [true, 'Sí']] },
]

export const valTxt = (p, hogar) => {
  const v = hogar[p.k]
  if (v === undefined) return ''
  if (v === null) return 'No lo sé'
  return p.op ? (p.op.find(o => o[0] === v) || [0, v])[1] : fmt(v) + ' ' + p.u
}

export const ETI = { cumple_requisitos_basicos: ['Puedes postular', 'ok'], no_cumple: ['Hoy no cumples', 'no'], falta_dato: ['Falta un dato', 'ojo2'] }
export const TERM = p => (/DS 49/.test(p) ? 'ds49' : /DS 52/.test(p) ? 'ds52' : 'ds1')
export const ORDEN = { cumple_requisitos_basicos: 0, falta_dato: 1, no_cumple: 2 }

/* vecino: seguimiento (casos de ejemplo) */
export const ETAPAS = [
  ['Caso recibido por la Oficina de Vivienda', 'La oficina revisa tus datos y te orienta sobre el programa que te conviene.'],
  ['Terreno identificado', 'Ya hay un terreno o una vivienda donde se haría el proyecto.'],
  ['Factibilidad de agua y alcantarillado', 'La empresa sanitaria confirma que el terreno se puede conectar a los servicios.'],
  ['Proyecto calificado por el SERVIU', 'El SERVIU revisa que el proyecto cumpla las normas antes de asignar los subsidios.'],
  ['Permiso de la Dirección de Obras', 'La municipalidad autoriza la construcción.'],
  ['Obra en construcción', 'La constructora levanta las viviendas y la entidad patrocinante supervisa.'],
  ['Entrega de la vivienda', 'Se recibe la obra y se entregan las llaves.'],
]
export const CODIGO_EJEMPLO = 'HAB-127-4182'
export const CASOS_EJEMPLO = {
  'HAB-127-4182': { n: 'Comité de ejemplo A', e: 3, dias: 41, quien: 'SERVIU', ep: 'Entidad Patrocinante Municipal' },
  'HAB-127-7730': { n: 'Comité de ejemplo B', e: 4, dias: 112, quien: 'Dirección de Obras Municipales', ep: 'Entidad Patrocinante Municipal' },
  'HAB-127-2209': { n: 'Postulación individual de ejemplo', e: 0, dias: 3, quien: 'Oficina de Vivienda', ep: 'Sin entidad: postulación individual' },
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
export const SUG_RESULTADO = ['¿Qué significa «cumples los requisitos básicos»?', '¿Qué es una UF?', '¿Un subsidio ganado se vence?']
export const SALUDO = 'Hola. Puedo explicarte en simple cualquier palabra o paso de esta página. No pido RUT ni claves.'
