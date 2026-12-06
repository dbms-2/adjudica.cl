// Adi: el asistente de adjudica.cl. Cercano, tutea, habla corto y en simple, y siempre termina
// con algo concreto que hacer. Sus recomendaciones salen de reglas fijas sobre el resultado del
// diagnóstico o la bandeja (nunca del modelo de lenguaje), así que no promete nada que no se pueda verificar.

// El robot del equipo, redibujado en SVG para que se vea nítido en cualquier tamaño.
// Las partes van en grupos para animarlas por CSS: flota, parpadea, mueve las antenas y
// saluda al pasar el mouse. `pensando` lo hace mirar a los lados mientras busca una respuesta.
import { cierraPronto, ordenar, textoLlamado } from './bandeja.js'

export function Robot({ className = 'robot', titulo, pensando = false }) {
  return (
    <svg className={className + (pensando ? ' pensando' : '')} viewBox="180 60 664 880" role={titulo ? 'img' : undefined}
      aria-hidden={titulo ? undefined : true} fill="none" stroke="currentColor" strokeWidth="28" strokeLinecap="round" strokeLinejoin="round">
      {titulo && <title>{titulo}</title>}
      <g className="r-todo">
        <path className="r-cuerpo" d="M380 600C310 650 275 760 272 850Q512 940 752 850C749 760 714 650 644 600Z" fill="#fff" />
        <g className="r-cabeza">
          <path className="r-antena izq" d="M224 110 287 258" />
          <path className="r-antena der" d="M800 110 737 258" />
          <rect x="256" y="226" width="512" height="372" rx="130" fill="#fff" />
          <circle cx="390" cy="412" r="67" strokeWidth="26" />
          <circle cx="634" cy="412" r="67" strokeWidth="26" />
          <path d="M458 412H566" />
          <g className="r-ojos">
            <circle cx="390" cy="412" r="36" fill="currentColor" stroke="none" />
            <circle cx="634" cy="412" r="36" fill="currentColor" stroke="none" />
          </g>
        </g>
      </g>
    </svg>
  )
}

export const SALUDO_VECINO = '¡Hola! Soy Adi. Te explico en simple cada paso y, cuando termines las preguntas, te digo qué te conviene hacer. Nunca te pido RUT ni claves.'
export const SALUDO_MUNI = 'Hola, soy Adi. Te ayudo a ordenar el trabajo de la oficina: a quién llamar primero y qué mirar en la comuna.'

const faltanUF = f => Number((f.match(/le faltan ([\d.,]+) UF/) || [])[1]?.replace(/\./g, '').replace(',', '.'))
const soloAhorro = p => p.fails.length > 0 && p.fails.every(f => /^(Ahorro mínimo|Cuenta de ahorro)/.test(f))
// «DS 27, mejoramiento o ampliación de la vivienda (capítulo II)» -> «DS 27 (mejoramiento o ampliación de la vivienda)».
// Solo la sigla no basta: hay dos programas DS 27, dos DS 49, dos DS 52 y dos DS 10, y salía «calzas con DS 27 y DS 27».
const corto = nombre => {
  const [sigla, ...resto] = nombre.split(' (')[0].split(', ')
  return resto.length ? `${sigla} (${resto.join(', ')})` : sigla
}

// Recomendación para el vecino según su resultado: una idea principal y, si hay, un «además».
export function recomendarVecino(r) {
  // El resumen escrito para la familia; un resultado antiguo sin bloque `vecino` cae al resumen técnico.
  if (r?.evaluacion) return `${r.evaluacion.vecino?.resumen || r.evaluacion.resumen} Es una orientación preliminar: no asegura un subsidio. Envía tu caso para que la Oficina de Vivienda revise contigo los requisitos y te diga qué hacer después.`
  const ps = r?.programas || []
  const si = ps.filter(p => p.status === 'cumple_requisitos_basicos')
  const duda = ps.filter(p => p.status === 'falta_dato')
  // El programa más cercano entre los que solo fallan por ahorro: el de menor brecha.
  const cerca = ps.filter(p => p.status === 'no_cumple' && soloAhorro(p))
    .map(p => ({ p, uf: Math.max(0, ...p.fails.map(faltanUF).filter(n => !Number.isNaN(n))) }))
    .sort((a, b) => a.uf - b.uf)[0]
  const ademas = cerca && cerca.uf > 0
    ? ` Además, al ${corto(cerca.p.program)} solo te faltan ${cerca.uf} UF de ahorro: con 1 UF al mes llegas en unos ${Math.ceil(cerca.uf)} meses.`
    : ''
  if (si.length) {
    const nombres = si.map(p => corto(p.program)).join(' y ')
    return `Mi recomendación: calzas con ${nombres}. Envía tu caso a la Oficina de Vivienda con el botón «Enviar mi caso»; así te llaman cuando abra el próximo llamado. Mientras, no retires plata de tu cuenta de ahorro.${ademas}`
  }
  if (duda.length) {
    const dato = [...new Set(duda.flatMap(p => p.missing))][0]
    const cual = dato ? `: ${dato}${/[.?]$/.test(dato) ? '' : '.'}` : '.'
    return `Estamos a un paso, nos falta un dato${cual} Consíguelo y vuelve a responder, toma dos minutos. Si no sabes cómo, pregúntame y te explico dónde sale.${ademas}`
  }
  if (cerca && cerca.uf > 0) {
    return `Estás más cerca de lo que parece: al ${corto(cerca.p.program)} solo le falta ahorro, ${cerca.uf} UF. Te recomiendo depositar todos los meses en tu cuenta de ahorro para la vivienda; con 1 UF al mes llegas en unos ${Math.ceil(cerca.uf)} meses. Envía tu caso y la oficina te orienta.`
  }
  return 'Hoy no calzas con los programas que reviso, pero eso no cierra la puerta: envía tu caso y la Oficina de Vivienda revisa contigo otras opciones, como el arriendo o la ampliación.'
}

// Recomendación para el funcionario según la vista: la bandeja o la situación de la comuna.
export function recomendarMuni({ vista, recibidos, comuna }) {
  if (vista === 'm-casos') {
    const casos = recibidos?.casos || []
    if (!casos.length) return null
    const pendientes = casos.filter(c => ['por_revisar','por_orientar','revisar_alternativa'].includes(c.trabajo?.estado)).length
    // Si corre un llamado que cierra pronto, ese caso va primero: es el mismo orden «Más urgente primero» de la bandeja.
    const primero = ordenar(casos, 'urgencia')[0]
    const partir = primero && cierraPronto(primero)
      ? ` Parte por ${primero.codigo}: en su ruta hay un ${textoLlamado(primero).replace('Llamado abierto: ', 'llamado abierto y ')}. Está primero en la bandeja.`
      : ' La bandeja muestra primero lo más urgente; a igual urgencia, a quien más espera.'
    return `Hay ${pendientes} ${pendientes === 1 ? 'expediente que requiere' : 'expedientes que requieren'} revisión de la oficina.${partir} Abre un caso, revisa su necesidad y registra los antecedentes y el siguiente paso.`
  }
  const urgente = comuna?.hallazgos?.find(h => h.gravedad === 'alta') || comuna?.hallazgos?.[0]
  return urgente ? `Lo primero que miraría en ${comuna.comuna}: ${urgente.titulo.charAt(0).toLowerCase() + urgente.titulo.slice(1)}. Mi recomendación: ${urgente.accion.charAt(0).toLowerCase() + urgente.accion.slice(1)}` : null
}

// Frases cortas que Adi dice de vez en cuando en un globo junto a su cara, según dónde está la persona.
export function consejosAdi({ vista, fase, recibidos, aviso }) {
  if (vista?.[0] === 'm') {
    const casos = recibidos?.casos || []
    const nuevos = casos.filter(c => c.trabajo?.estado === 'por_revisar').length
    const sinOrientar = casos.filter(c => !c.orientacion || c.orientacion_desactualizada).length
    return [
      nuevos ? `Tienes ${nuevos} ${nuevos === 1 ? 'caso' : 'casos'} por revisar.` : 'Revisa las tareas pendientes de la bandeja.',
      sinOrientar ? `${sinOrientar} ${sinOrientar === 1 ? 'caso espera' : 'casos esperan'} tu orientación.` : 'Todas las orientaciones están listas.',
      '¿Te ayudo a decidir a quién llamar primero?',
      'Registra qué comprobaste y el siguiente paso.',
      'En «Mi comuna» puedes ver las necesidades recibidas.',
    ]
  }
  if (fase === 'resultado') {
    return [
      aviso ? 'Tengo una recomendación para ti.' : '¿Te explico tu resultado?',
      'Envía tu caso y la oficina te llama.',
      'No retires plata de tu cuenta de ahorro.',
      '¿Dudas con una palabra? Pregúntame.',
    ]
  }
  return [
    '¡Hola! Soy Adi. ¿Te ayudo?',
    '¿No sabes tu tramo? Pregúntame.',
    'Postular es gratis: nadie puede cobrarte.',
    'Nunca te pido RUT ni claves.',
    'Una pregunta a la vez, sin apuro.',
    '¿Qué es una UF? Te lo explico.',
  ]
}
