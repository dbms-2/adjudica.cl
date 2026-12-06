// Lógica pura de la guía imprimible: qué programa conviene mirar primero, qué le falta al hogar
// y qué hacer con cada cosa que falta. Sin React, para poder probarla con `node --test`.
// Las recomendaciones se deducen de las razones que entrega el motor de reglas: `faltas` (cada razón como dato)
// y, en resultados guardados antes de que existiera, el texto de `fails` leído con expresiones regulares.

import { grupoRuta } from './datos.js'

const CUMPLE = 'cumple_requisitos_basicos'
const num = t => Number(String(t).replace(',', '.'))

/* El programa por el que conviene partir: uno que cumpla lo básico dentro del camino sugerido;
   si no hay, uno que cumpla en cualquier camino; si no, el del camino sugerido al que le falta menos. */
export const programaObjetivo = r => {
  const ps = r?.programas || [], sugerida = r?.evaluacion?.sugerida
  const delCamino = ps.filter(p => p.ruta === grupoRuta(sugerida))
  const menosFaltas = lista => [...lista].sort((a, b) => (a.fails?.length || 0) + (a.missing?.length || 0) - (b.fails?.length || 0) - (b.missing?.length || 0))[0]
  return delCamino.find(p => p.status === CUMPLE) || ps.find(p => p.status === CUMPLE) || menosFaltas(delCamino.length ? delCamino : ps) || null
}

// Cada razón del motor, llevada a un dato: { tipo, programa, ... }.
const PATRONES = [
  [/Ahorro mínimo de ([\d.,]+) UF \(le faltan ([\d.,]+) UF\)/, m => ({ tipo: 'ahorro', minimo: num(m[1]), falta: num(m[2]) })],
  [/al menos (\d+) meses de antigüedad/, m => ({ tipo: 'antiguedad', meses: Number(m[1]) })],
  [/tramo del RSH no puede superar el (\d+)/, m => ({ tipo: 'tramo', maximo: Number(m[1]) })],
  [/Edad mínima (\d+)/, m => ({ tipo: 'edad', minima: Number(m[1]) })],
  [/No ser propietario/, () => ({ tipo: 'propietario' })],
  [/grupo familiar \(no persona sola\)/, () => ({ tipo: 'grupo' })],
  [/Ingreso familiar entre ([\d.,]+) y ([\d.,]+) UF/, m => ({ tipo: 'ingreso', desde: num(m[1]), hasta: num(m[2]) })],
  [/Ingreso mínimo de ([\d.,]+) UF/, m => ({ tipo: 'ingreso', desde: num(m[1]) })],
  [/residencia definitiva/, () => ({ tipo: 'residencia' })],
]
export const leerFalta = texto => {
  for (const [re, f] of PATRONES) { const m = String(texto).match(re); if (m) return f(m) }
  return { tipo: 'otro', texto: String(texto) }
}
// Las razones de un programa como datos: las que manda el motor si vienen completas; si no, las leídas del texto.
export const faltasDe = p => {
  const fails = p?.fails || [], faltas = p?.faltas
  return Array.isArray(faltas) && faltas.length === fails.length && faltas.every(f => f && typeof f.tipo === 'string')
    ? faltas : fails.map(leerFalta)
}

const pesos = n => '$' + Math.round(n).toLocaleString('es-CL')
const uf = n => Number(n).toLocaleString('es-CL', { maximumFractionDigits: 2 })

/* Recomendaciones personales, de la más útil a la menos. `valorUf` (pesos por UF) es opcional.
   Primero las del programa objetivo; después las de otros programas que no repitan el mismo tipo. */
export const recomendaciones = (r, hogar = {}, valorUf = null) => {
  const ps = r?.programas || [], objetivo = programaObjetivo(r)
  // Solo cuentan las faltas del camino sugerido: lo que le falta a un subsidio de otro camino no es tarea de esta persona.
  const sugerida = r?.evaluacion?.sugerida, delCamino = ps.filter(p => p.ruta === grupoRuta(sugerida))
  const orden = [objetivo, ...(delCamino.length ? delCamino : ps).filter(p => p !== objetivo)].filter(Boolean)
  const vistas = new Set(), lista = []
  const agregar = (tipo, rec) => { if (!vistas.has(tipo)) { vistas.add(tipo); lista.push({ tipo, ...rec }) } }

  // Un dato que el vecino no sabía: sin él, varios programas quedan «sin poder revisar».
  if (hogar.rsh_percent === null || ps.some(p => (p.por_saber || []).some(d => d?.campo === 'rsh_percent') || (p.missing || []).some(m => /tramo del Registro Social/.test(m)))) {
    agregar('saber_tramo', {
      titulo: 'Averigua tu tramo del Registro Social de Hogares',
      texto: 'Sin tu tramo no podemos decirte a qué subsidios puedes postular. Verlo es gratis.',
      pasos: ['Entra a registrosocial.gob.cl con tu ClaveÚnica y descarga tu «Cartola Hogar». Ahí aparece el tramo: 40 %, 50 %, 60 %, 70 %, 80 %, 90 % o 100 %.',
        'Si no tienes ClaveÚnica o no estás en el Registro, pídelo en tu municipalidad con tu cédula. Inscribirse o corregir datos puede demorar algunas semanas: hazlo con tiempo.',
        'Con el tramo en la mano, vuelve a este sitio y cambia esa respuesta.'] })
  }
  for (const p of orden) {
    for (const f of faltasDe(p)) {
      const en = `«${p.program}»`
      if (f.tipo === 'ahorro') {
        agregar('ahorro', {
          titulo: (hogar.savings_uf || 0) > 0 ? 'Completa tu ahorro para la vivienda' : 'Empieza hoy tu ahorro para la vivienda',
          texto: `Para ${en} necesitas ${uf(f.minimo)} UF ahorradas y te faltan ${uf(f.falta)} UF` + (valorUf ? ` (cerca de ${pesos(f.falta * valorUf)})` : '') + '.',
          pasos: [(hogar.savings_account_months || 0) > 0 ? 'Usa la cuenta de ahorro para la vivienda que ya tienes.' : 'Abre una «cuenta de ahorro para la vivienda» con tu cédula. Conviene abrirla en BancoEstado, Scotiabank, Coopeuch o Caja Los Andes: son las que el Ministerio de Vivienda consulta en línea al postular.',
            'Tiene que ser una cuenta de ahorro para la vivienda: la CuentaRUT, una cuenta vista o una cuenta corriente no sirven para postular.',
            'Deposita aunque sea de a poco. El ahorro tiene que estar depositado antes de postular: en general, a más tardar el último día hábil del mes anterior. La fecha exacta la fija cada llamado: pregúntala en la oficina.',
            'Después de esa fecha no retires plata de la cuenta: un giro puede dejarte fuera.',
            'Guarda cada comprobante de depósito.'] })
      } else if (f.tipo === 'antiguedad') {
        agregar('antiguedad', {
          titulo: (hogar.savings_account_months || 0) > 0 ? 'Mantén abierta tu cuenta de ahorro' : 'Abre tu cuenta de ahorro lo antes posible',
          texto: `${en} pide que la cuenta de ahorro para la vivienda tenga al menos ${f.meses} meses. En el subsidio para sectores medios (DS 1) el tiempo se cuenta desde el primer día del mes siguiente a la apertura.`,
          pasos: [(hogar.savings_account_months || 0) > 0 ? `Tu cuenta tiene ${hogar.savings_account_months} meses: te faltan cerca de ${Math.max(0, f.meses - hogar.savings_account_months)}. No la cierres ni la cambies por otra, porque el tiempo partiría de cero.`
            : 'Ábrela ahora aunque todavía no puedas depositar mucho: así empieza a correr el tiempo.'] })
      } else if (f.tipo === 'tramo') {
        agregar('tramo', {
          titulo: 'Revisa que tu Registro Social de Hogares esté al día',
          texto: `${en} acepta hasta el tramo ${f.maximo} %` + (hogar.rsh_percent ? ` y tu hogar está en el ${hogar.rsh_percent} %` : '') + '. El Registro tiene que mostrar tu situación real de hoy; si está desactualizado, tu tramo puede no corresponder.',
          pasos: ['Revisa en tu Cartola Hogar quiénes aparecen en tu hogar y qué ingresos figuran. Si alguien ya no vive contigo, nació un hijo, o alguien perdió el trabajo, pide la actualización en registrosocial.gob.cl o en tu municipalidad.',
            'Si tú y tu grupo viven de allegados en la casa de otra familia y pagan sus gastos de comida aparte, pregunta en la municipalidad si les corresponde estar inscritos como un hogar propio.',
            'Declara solo lo que es cierto: no cambies ni omitas datos para bajar de tramo.',
            'Un cambio en el Registro puede demorar algunas semanas en verse en tu tramo.',
            'Mientras tanto, mira los subsidios que sí aceptan tu tramo actual.'] })
      } else if (f.tipo === 'propietario') {
        agregar('propietario', {
          titulo: 'Con una vivienda a tu nombre, mira el camino de mejorar o ampliar',
          texto: 'Los subsidios para comprar o construir una vivienda nueva, y también el de arriendo, son para quienes no tienen una. Ser dueño no te deja fuera de todo.',
          pasos: ['Pregunta en la oficina por los subsidios para mejorar o ampliar la vivienda donde vives.',
            'Si respondiste «Sí» por la casa de un familiar que no postula contigo, cambia esa respuesta: cuenta solo la vivienda tuya o de quienes postulan contigo.'] })
      } else if (f.tipo === 'no_propietario') {
        agregar('no_propietario', {
          titulo: 'Este subsidio es para una vivienda que esté a tu nombre',
          texto: `${en} pide ser dueño de la vivienda que se va a mejorar, o que te la hayan asignado.`,
          pasos: ['Si la vivienda es de una herencia sin repartir, de una comunidad o te la cedió un familiar, pregunta en la oficina: el programa acepta algunas de esas situaciones con sus documentos.',
            'Si vives en el campo o en una localidad de hasta 5.000 habitantes, pregunta por el programa de Habitabilidad Rural (DS 10): pide mostrar que puedes disponer de la vivienda, no que seas el dueño inscrito.'] })
      } else if (f.tipo === 'grupo') {
        agregar('grupo', {
          titulo: 'Este subsidio se postula con grupo familiar',
          texto: `${en} no acepta postular solo, salvo excepciones (por ejemplo, personas de 60 años o más).`,
          pasos: ['Si en realidad postularías con alguien más (hijos, pareja u otro familiar que viviría contigo), cambia esa respuesta.', 'Si postulas por tu cuenta, pregunta en la oficina si te corresponde alguna excepción.'] })
      } else if (f.tipo === 'ingreso') {
        agregar('ingreso', {
          titulo: 'Tu ingreso no calza con este subsidio',
          texto: `${en} pide un ingreso familiar ` + (f.hasta ? `entre ${uf(f.desde)} y ${uf(f.hasta)} UF al mes` : `de al menos ${uf(f.desde)} UF al mes`) + (valorUf ? ` (${f.hasta ? `entre ${pesos(f.desde * valorUf)} y ${pesos(f.hasta * valorUf)}` : `cerca de ${pesos(f.desde * valorUf)}`})` : '') + '.',
          pasos: ['Revisa que sumaste el ingreso de todas las personas que postulan contigo y que lo pasaste bien a UF.', 'Si aun así no calza, mira los otros subsidios de esta guía.'] })
      } else if (f.tipo === 'edad') {
        agregar('edad', { titulo: 'La edad mínima', texto: `${en} pide tener ${f.minima} años o más.`, pasos: [] })
      } else if (f.tipo === 'residencia') {
        agregar('residencia', { titulo: 'Cédula con residencia definitiva', texto: `${en} pide, a personas extranjeras, cédula de identidad con residencia definitiva.`, pasos: ['Consulta el estado de tu residencia en el Servicio Nacional de Migraciones.'] })
      }
    }
  }
  return lista
}

/* Lo que conviene tener a mano antes de entrar a postular. Es una lista general:
   la exacta de cada llamado está en su ficha oficial, y así se dice en la guía. */
export const documentos = (r, hogar = {}) => {
  const p = programaObjetivo(r), sugerida = r?.evaluacion?.sugerida
  const lista = ['Tu cédula de identidad vigente.',
    'Tu ClaveÚnica activa. Si no la tienes, se pide en una oficina del Registro Civil con tu cédula vigente.',
    'Tu Cartola Hogar del Registro Social de Hogares (registrosocial.gob.cl).']
  if (!p || !/arriendo/i.test(p.program) || (hogar.savings_uf || 0) > 0) lista.push('El comprobante de tu cuenta de ahorro para la vivienda, con el saldo y la fecha en que la abriste.')
  if ((hogar.family_size || 1) > 1) lista.push('La cédula de cada persona que postula contigo. Todas deben aparecer en tu Registro Social de Hogares.')
  if (sugerida === 'sitio_familiar') lista.push('Los papeles del terreno, que muestren de quién es. La oficina te dice cuáles sirven.')
  if (grupoRuta(sugerida) === 'mejorar' || sugerida === 'diagnostico_reconstruccion') lista.push('Los papeles de la vivienda que quieres mejorar, que muestren que es tuya o que puedes disponer de ella. La oficina te dice cuáles sirven.')
  if (sugerida === 'arriendo') lista.push('Un comprobante de tus ingresos (por ejemplo liquidaciones de sueldo, boletas de honorarios o el comprobante de pago de tu pensión).')
  return lista
}
