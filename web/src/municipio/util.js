// Utilidades compartidas por las vistas del panel municipal (mismas reglas que el municipio.html original).

export const fmt = n => (n == null ? 's/d' : Number(n).toLocaleString('es-CL'))
export const dec = (v, d = 1) =>
  v == null ? 's/d' : Number(v).toLocaleString('es-CL', { minimumFractionDigits: d, maximumFractionDigits: d })
export const pc = v => (v == null ? 's/d' : dec(v) + ' %')

// Texto que viene de los datos: el espacio antes de «%» no se corta. React ya escapa el HTML.
export const t = s => String(s ?? '').replace(/(\d) %/g, '$1 %')
export const sinPunto = s => t(String(s ?? '').replace(/\.\s*$/, ''))
// Solo para los tooltips de Leaflet, que reciben HTML como texto.
export const esc = s =>
  String(s ?? '')
    .replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c])
    .replace(/(\d) %/g, '$1 %')
export const plano = s =>
  String(s)
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .toLowerCase()

export const RAMPA = ['#e4e8c4', '#bdd3a4', '#8bb98a', '#4d8f69', '#1f5c43']
export const SIN = '#ffffff'
export const GRAV = { alta: 'Urgente', media: 'Atención', info: 'Dato' }
export const VISTAS = ['comuna', 'catastro', 'comparar', 'region', 'informe']
export const COLOR_LISTA = {
  por_vencer: '#b8472a',
  vencido: '#5b1f10',
  listo: '#1f5c43',
  falta_poco: '#c9951c',
  ampliacion: '#3d6f8e',
  no_cumple: '#7d9186',
  sin_programa: '#c9c2b0',
  vigente: '#8bb98a',
}

export const valorInd = (ind, v) => (v == null ? 's/d' : dec(v) + (ind.unidad ? ' ' + ind.unidad : ''))
export const peor = (ind, v, med) => v != null && (ind.mejor === 'bajo' ? v > med : v < med)
export const rango = tr => (tr.desde === tr.hasta ? fmt(tr.desde) : fmt(tr.desde) + ' a ' + fmt(tr.hasta))

/* Clases del mapa: quintiles de las unidades con al menos un hogar; el cero va aparte. */
export function clases(vals) {
  const s = vals.filter(v => v > 0).sort((a, b) => a - b)
  const cortes = [
    ...new Set(
      [0.2, 0.4, 0.6, 0.8].map(q => s[Math.floor(q * (s.length - 1))]).filter(v => v != null && v < s[s.length - 1]),
    ),
  ]
  const n = cortes.length
  const tono = c => RAMPA[n ? Math.round((c * 4) / n) : 4]
  return {
    clase: v => cortes.filter(x => v > x).length,
    color: v => (v <= 0 ? SIN : tono(cortes.filter(x => v > x).length)),
    tramos: s.length
      ? Array.from({ length: n + 1 }, (_, c) => ({
          color: tono(c),
          desde: c ? cortes[c - 1] + 1 : s[0],
          hasta: c < n ? cortes[c] : s[s.length - 1],
        }))
      : [],
    hayCero: vals.some(v => v <= 0),
  }
}

// Como getJson de ../lib/api.js, pero distingue los errores para poder explicarlos en pantalla.
export async function pedir(ruta) {
  let r
  try {
    r = await fetch(ruta)
  } catch {
    throw new Error('no hay conexión con el servidor')
  }
  if (!r.ok) throw new Error(r.status === 404 ? 'la comuna no tiene datos' : 'el servidor respondió ' + r.status)
  return r.json()
}
