/* Lógica pura de la bandeja de la oficina: qué caso atender primero, cómo ordenar, filtrar y buscar, y los textos
   de partida para la orientación. Sin React ni DOM: se prueba con `node --test web/src/habita/bandeja.test.js`.
   La necesidad y la tarea de gestión de cada expediente viven en `bandeja-datos.js` (y su `bandeja-datos.test.js`);
   las dos se usan juntas en `bandeja.jsx`. */
import { cuantoQueda, diasHasta, fechaLarga, llamadosDe, NOMBRE_RUTA, plano } from './datos.js'

// Un llamado «cierra pronto» si quedan estos días o menos. Es un criterio de la oficina, no una regla del MINVU.
export const DIAS_PRONTO = 7

export const estadoDe = c => c?.estado || 'recibido'
// La ruta que está en juego: la que dejó la oficina en su orientación o, si aún no hay, la sugerida por las reglas.
export const rutaEnJuego = c => c?.orientacion?.ruta_id || c?.evaluacion?.sugerida || null
export const rutaDe = (c, id = rutaEnJuego(c)) => (c?.evaluacion?.rutas || []).find(r => r.id === id) || null
export const nombreRuta = (c, id = rutaEnJuego(c)) => (id ? rutaDe(c, id)?.nombre || NOMBRE_RUTA[id]?.[1] || id : '')
// Un expediente antiguo no trae la zona: se devuelve vacío en vez de inventarla.
export const zonaDe = c => {
  const z = (c?.evaluacion?.situacion || c?.situacion || {}).zona
  return z === 'rural' ? 'Zona rural' : z === 'urbana' ? 'Zona urbana' : ''
}

/* ---------- tiempo sin respuesta ---------- */

// Días corridos desde una fecha ISO hasta hoy; nunca negativo. null si no es una fecha.
export const diasDesde = (iso, hoy = new Date()) => {
  const d = diasHasta(iso, hoy)
  return d === null ? null : Math.max(0, -d)
}
// Un caso sin contactar espera desde que llegó; uno ya contactado, desde la última vez que la oficina anotó algo.
export const espera = (c, hoy = new Date()) => {
  const sinContactar = estadoDe(c) === 'recibido'
  return { dias: diasDesde(sinContactar ? c?.recibido : c?.actualizado || c?.recibido, hoy), sinContactar }
}
export const textoEspera = (c, hoy = new Date()) => {
  const { dias, sinContactar } = espera(c, hoy)
  if (dias === null) return ''
  if (sinContactar) return dias === 0 ? 'Llegó hoy' : dias === 1 ? 'Espera desde ayer' : `Espera hace ${dias} días`
  return dias === 0 ? 'Con movimiento hoy' : dias === 1 ? 'Sin novedades desde ayer' : `Sin novedades hace ${dias} días`
}

/* ---------- llamado que corre para el caso ---------- */

// El llamado abierto que cierra antes para la ruta en juego. Si el llamado es de un programa cuyos requisitos
// básicos la familia hoy no cumple, no cuenta: ese plazo no es para este caso.
export const llamadoProximo = (c, hoy = new Date()) => {
  const estadoPrograma = key => (c?.programas || []).find(p => p.key === key)?.status
  return llamadosDe(c?.llamados, rutaEnJuego(c), hoy)
    .filter(l => !l.programa_key || estadoPrograma(l.programa_key) !== 'no_cumple')
    .sort((a, b) => (a.dias ?? Infinity) - (b.dias ?? Infinity))[0] || null
}
export const cierraPronto = (c, hoy = new Date()) => {
  const l = llamadoProximo(c, hoy)
  return Boolean(l) && l.dias !== null && l.dias <= DIAS_PRONTO
}
export const textoLlamado = (c, hoy = new Date()) => {
  const l = llamadoProximo(c, hoy)
  return l ? `Llamado abierto: ${cuantoQueda(l.dias) || `cierra el ${fechaLarga(l.cierra)}`}` : ''
}

/* ---------- qué atender primero ---------- */

// 0: corre un llamado que cierra pronto · 1: sin contactar · 2: contactado, en curso · 3: derivado · 4: cerrado.
export const nivel = (c, hoy = new Date()) => {
  const e = estadoDe(c)
  if (e === 'cerrado') return 4
  if (e === 'derivado') return 3
  if (cierraPronto(c, hoy)) return 0
  return e === 'recibido' ? 1 : 2
}
const masEspera = (a, b, hoy) => (espera(b, hoy).dias ?? -1) - (espera(a, hoy).dias ?? -1) || String(a.recibido || '').localeCompare(String(b.recibido || ''))
const cierreDe = (c, hoy) => llamadoProximo(c, hoy)?.dias ?? Infinity
const CRITERIOS = {
  // Primero el llamado que cierra antes; a igual plazo (o sin llamado), quien lleva más tiempo esperando.
  urgencia: (a, b, hoy) => nivel(a, hoy) - nivel(b, hoy) || (nivel(a, hoy) === 0 ? cierreDe(a, hoy) - cierreDe(b, hoy) : 0) || masEspera(a, b, hoy),
  espera: (a, b, hoy) => (estadoDe(a) === 'cerrado') - (estadoDe(b) === 'cerrado') || masEspera(a, b, hoy),
  cierre: (a, b, hoy) => (cierreDe(a, hoy) === cierreDe(b, hoy) ? 0 : cierreDe(a, hoy) < cierreDe(b, hoy) ? -1 : 1) || masEspera(a, b, hoy),
  recientes: (a, b) => String(b.recibido || '').localeCompare(String(a.recibido || '')),
}
export const ORDENES = [
  ['urgencia', 'Más urgente primero'], ['espera', 'Más tiempo esperando'],
  ['cierre', 'Llamado que cierra antes'], ['recientes', 'Recién llegados primero'],
]
// Devuelve una lista nueva; no cambia la que recibe. Un criterio desconocido ordena por urgencia.
export const ordenar = (casos, criterio = 'urgencia', hoy = new Date()) => {
  const comparar = CRITERIOS[criterio] || CRITERIOS.urgencia
  return [...(casos || [])].sort((a, b) => comparar(a, b, hoy))
}

/* ---------- filtrar y buscar ---------- */

const soloDigitos = s => String(s ?? '').replace(/\D/g, '')
// Busca en el nombre, el código, el correo y el teléfono. Ignora tildes y mayúsculas; el teléfono se compara
// solo por sus dígitos, para que «9 1234 5678» encuentre «+56912345678».
export const coincide = (c, texto) => {
  const q = plano(String(texto ?? '').trim())
  if (!q) return true
  const en = plano([c?.contacto?.nombre, c?.codigo, c?.contacto?.correo].filter(Boolean).join(' '))
  if (q.split(/\s+/).every(palabra => en.includes(palabra))) return true
  const d = soloDigitos(q)
  return d.length >= 3 && d.length === q.replace(/[\s+\-().]/g, '').length && soloDigitos(c?.contacto?.telefono).includes(d)
}
export const filtrar = (casos, { estado = 'todos', clase = 'todas', ruta = 'todas', texto = '' } = {}) =>
  (casos || []).filter(c => (estado === 'todos' || estadoDe(c) === estado)
    && (clase === 'todas' || c.lista === clase)
    && (ruta === 'todas' || rutaEnJuego(c) === ruta)
    && coincide(c, texto))
// Rutas que aparecen en la bandeja, en el orden en que se presentan al vecino, con su nombre para la oficina.
export const rutasPresentes = casos => Object.keys(NOMBRE_RUTA)
  .filter(id => (casos || []).some(c => rutaEnJuego(c) === id))
  .map(id => [id, (casos.map(c => rutaDe(c, id)).find(r => r?.nombre) || {}).nombre || NOMBRE_RUTA[id][1]])

// La línea de arriba de la bandeja: cuántos casos corren contra un plazo y cuánto lleva esperando el más antiguo.
export const resumenBandeja = (casos, hoy = new Date()) => {
  const abiertos = (casos || []).filter(c => !['cerrado', 'derivado'].includes(estadoDe(c)))
  const sinContactar = abiertos.filter(c => estadoDe(c) === 'recibido')
  return {
    total: (casos || []).length, sinContactar: sinContactar.length,
    pronto: abiertos.filter(c => cierraPronto(c, hoy)).length,
    sinOrientar: abiertos.filter(c => !c.orientacion).length,
    mayorEspera: sinContactar.reduce((m, c) => Math.max(m, espera(c, hoy).dias ?? 0), 0),
  }
}

/* ---------- qué falta, en una línea ---------- */

export const queFalta = c => {
  if (c?.lista && c.lista !== 'listo') return c.detalle || ''
  const p = rutaDe(c)?.pendientes || []
  return p.length ? `Por verificar: ${p[0]}${p.length > 1 ? ` (y ${p.length - 1} más)` : ''}` : c?.detalle || ''
}

/* ---------- textos de partida para el motivo de la orientación ---------- */

// Los lee la familia: van en «tú», hablan de «camino» como el portal y no prometen un subsidio.
const CAMINO = {
  sitio_familiar: 'la opción de construir en el terreno que nos contaste',
  otra_vivienda: 'la opción de buscar otra vivienda',
  arriendo: 'la ayuda para pagar un arriendo',
  mejorar: 'la opción de mejorar o ampliar tu vivienda',
  proyecto_nuevo: 'la opción de sumarte a un proyecto de viviendas nuevas',
  mejoramiento: 'la opción de reparar tu vivienda',
  ampliacion: 'la opción de ampliar tu vivienda',
  adecuacion: 'la opción de adaptar tu vivienda para moverse mejor',
  diagnostico_reconstruccion: 'una revisión técnica de los daños de tu vivienda',
}
export const LARGO_MOTIVO = 600
export const plantillasMotivo = (c, rutaId = rutaEnJuego(c), hoy = new Date()) => {
  if (!rutaId) return []
  const que = CAMINO[rutaId] || 'este camino'
  const sugerida = rutaId === c?.evaluacion?.sugerida
  const llamado = llamadosDe(c?.llamados, rutaId, hoy)[0]
  return [
    sugerida
      ? { id: 'camino', etiqueta: 'Camino sugerido', texto: `Con lo que nos contaste, partimos por revisar contigo ${que}. Todavía no es una postulación: primero hay que verificar tus antecedentes.` }
      : { id: 'camino', etiqueta: 'Otro camino', texto: `Después de revisar tu caso, preferimos partir por ${que}. Todavía no es una postulación: primero hay que verificar tus antecedentes.` },
    c?.lista === 'falta_dato' && { id: 'dato', etiqueta: 'Falta un dato', texto: 'Para avanzar nos falta un dato de tu hogar. Te ayudamos a conseguirlo.' },
    c?.lista === 'falta_poco' && { id: 'ahorro', etiqueta: 'Falta ahorro o antigüedad', texto: 'Hoy te falta ahorro o tiempo con tu cuenta de ahorro para la vivienda. Revisamos contigo cuánto falta y cómo seguir.' },
    llamado && { id: 'llamado', etiqueta: 'Hay un llamado abierto', texto: `Hoy hay un llamado abierto para este camino: cierra el ${fechaLarga(llamado.cierra)}. Que esté abierto no asegura un cupo: primero revisamos si alcanzas a reunir lo que pide.` },
  ].filter(Boolean)
}
// Agrega una frase al motivo sin repetirla ni pasarse del largo que acepta el servidor.
export const agregarTexto = (actual, frase, max = LARGO_MOTIVO) => {
  const a = String(actual ?? '').trim()
  if (!frase || a.includes(frase)) return String(actual ?? '')
  const junto = a ? `${a} ${frase}` : frase
  return junto.length <= max ? junto : String(actual ?? '')
}
