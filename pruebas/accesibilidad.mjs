#!/usr/bin/env node
// Auditoría de accesibilidad, legibilidad y rendimiento del lado vecino. Sin navegador y sin dependencias nuevas:
// usa esbuild, postcss y react-dom/server, que ya vienen con web/node_modules.
//
//   node pruebas/accesibilidad.mjs                 informe completo (levanta el servidor en P, por defecto 8984)
//   node pruebas/accesibilidad.mjs --json f.json   además guarda las medidas, para comparar antes → después
//   node pruebas/accesibilidad.mjs --detalle       lista cada hallazgo (por defecto, los 12 primeros de cada tipo)
//   node pruebas/accesibilidad.mjs --sin-servidor  solo lo estático; necesita pruebas/accesibilidad-casos.json, que se
//                                                  crea una vez con --guardar-casos (respuestas reales del motor)
//
// Qué mide:
//   1. Contraste WCAG AA de cada par texto/fondo que de verdad se pinta: se renderiza la aplicación real en cada
//      estado (preguntas, resultado, envío, guía, chat, «mi caso»), se resuelve la cascada CSS con los tokens
//      (también con `body.contraste`) y se calcula el contraste contra el fondo opaco más cercano.
//   2. Texto bajo 14 px y controles con menos de 44 px declarados (alto o ancho).
//   3. Semántica del HTML: encabezados, regiones, nombres accesibles, etiquetas, ids repetidos, aria-live,
//      diálogos, movimiento reducido, idioma, zoom.
//   4. Nivel de lectura de los textos que ve el vecino (palabras por frase, índice INFLESZ, siglas).
//   5. Rendimiento: bundles (raw y gzip), CSS sin usar, código del funcionario en la carga inicial, cabeceras de
//      cache y compresión, tiempo de /api/chequeo (p50 y p95 con 200 peticiones).
//   6. Hoja imprimible: qué texto dejaría de leerse si la impresora no pinta fondos, saltos de página.
// Lo que NO puede medir un script (foco real, lector de pantalla, zoom del navegador) queda listado al final.
import { spawn } from 'node:child_process'
import { existsSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { gzipSync } from 'node:zlib'
import http from 'node:http'

const RAIZ = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const WEB = join(RAIZ, 'web'), SRC = join(WEB, 'src', 'habita'), DIST = join(WEB, 'dist')
const req = createRequire(join(WEB, 'package.json'))
const postcss = req('postcss'), esbuild = req('esbuild')
const ARG = process.argv.slice(2)
const DETALLE = ARG.includes('--detalle'), SIN_SERVIDOR = ARG.includes('--sin-servidor')
const SALIDA_JSON = ARG.includes('--json') ? ARG[ARG.indexOf('--json') + 1] : null
const PUERTO = Number(process.env.P || 8984), URL_BASE = `http://127.0.0.1:${PUERTO}`
const CASOS_FIJOS = join(RAIZ, 'pruebas', 'accesibilidad-casos.json')
const MEDIDAS = {}
const titulo = t => console.log(`\n=== ${t} ===`)
const lista = (items, pinta) => {
  const tope = DETALLE ? items.length : 12
  items.slice(0, tope).forEach(x => console.log('  - ' + pinta(x)))
  if (items.length > tope) console.log(`  … y ${items.length - tope} más (usa --detalle)`)
}

/* ------------------------------------------------------------------ HTML mínimo (salida de react-dom/server) */
const VACIOS = new Set(['area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'])
const entidades = s => s.replace(/&(amp|lt|gt|quot|#x27|#39|nbsp);/g, (_, e) => ({ amp: '&', lt: '<', gt: '>', quot: '"', '#x27': "'", '#39': "'", nbsp: ' ' })[e])
function leerHtml(html) {
  const raiz = { tag: '#raiz', attrs: {}, hijos: [], padre: null }
  let actual = raiz
  const re = /<!--[\s\S]*?-->|<\/([a-zA-Z0-9]+)>|<([a-zA-Z0-9]+)((?:\s+[^\s=>\/]+(?:="[^"]*")?)*)\s*(\/?)>|([^<]+)/g
  let m
  while ((m = re.exec(html))) {
    if (m[1]) { actual = actual.padre || raiz } else if (m[2]) {
      const el = { tag: m[2].toLowerCase(), attrs: {}, hijos: [], padre: actual }
      for (const a of m[3].matchAll(/([^\s=]+)(?:="([^"]*)")?/g)) el.attrs[a[1]] = a[2] === undefined ? '' : entidades(a[2])
      el.clases = new Set((el.attrs.class || '').split(/\s+/).filter(Boolean))
      actual.hijos.push(el)
      if (!VACIOS.has(el.tag) && !m[4]) actual = el
    } else if (m[5] !== undefined) actual.hijos.push({ texto: entidades(m[5]), padre: actual })
  }
  return raiz
}
const elementos = (n, f, salida = []) => { for (const h of n.hijos || []) if (h.tag) { if (!f || f(h)) salida.push(h); elementos(h, f, salida) } return salida }
const textoDe = n => (n.texto !== undefined ? n.texto : (n.hijos || []).map(textoDe).join(''))
const hijosEl = n => n.hijos.filter(h => h.tag)
const ruta = el => { const p = []; for (let x = el; x && x.tag !== '#raiz' && p.length < 4; x = x.padre) p.unshift(x.tag + (x.attrs.id ? '#' + x.attrs.id : '') + [...x.clases].map(c => '.' + c).join('')); return p.join(' > ') }

/* ------------------------------------------------------------------ selectores CSS */
const PSEUDO_EL = new Set(['before', 'after', 'marker', 'placeholder', 'selection', 'first-line', 'first-letter', 'backdrop'])
const DE_ESTADO = new Set(['hover', 'focus', 'focus-visible', 'focus-within', 'active', 'visited', 'target', 'placeholder-shown', 'invalid', 'indeterminate'])
const memoSel = new Map()
function leerSelector(s) {
  if (memoSel.has(s)) return memoSel.get(s)
  const partes = []; let i = 0, comb = null, pseudoEl = null
  const ident = () => { const m = /^(?:\\.|[\w-])+/.exec(s.slice(i)); if (!m) return ''; i += m[0].length; return m[0].replace(/\\/g, '') }
  const parentesis = () => { let n = 1, j = i + 1; while (j < s.length && n) { if (s[j] === '(') n++; else if (s[j] === ')') n--; j++ } const a = s.slice(i + 1, j - 1); i = j; return a }
  while (i < s.length) {
    if (/\s/.test(s[i])) { while (/\s/.test(s[i] || '')) i++; if (partes.length && !comb) comb = ' '; continue }
    if ('>+~'.includes(s[i])) { comb = s[i]; i++; continue }
    const c = { tag: null, id: null, clases: [], attrs: [], pseudos: [] }
    for (;;) {
      const ch = s[i]
      if (ch === '*') i++
      else if (ch === '.') { i++; c.clases.push(ident()) } else if (ch === '#') { i++; c.id = ident() } else if (ch === '[') {
        const fin = s.indexOf(']', i), m = /^\s*([\w-]+)\s*(?:([~|^$*]?=)\s*"?([^"\]]*)"?)?/.exec(s.slice(i + 1, fin))
        c.attrs.push({ n: m[1], op: m[2], v: m[3] }); i = fin + 1
      } else if (ch === ':') {
        const doble = s[i + 1] === ':'; i += doble ? 2 : 1
        const n = ident(), arg = s[i] === '(' ? parentesis() : null
        if (doble || PSEUDO_EL.has(n) || n.startsWith('-webkit-') || n.startsWith('-moz-')) pseudoEl = n
        else c.pseudos.push({ n, arg })
      } else if (ch && /[\w-]/.test(ch)) c.tag = ident().toLowerCase()
      else break
    }
    partes.push({ comb: partes.length ? comb || ' ' : null, c }); comb = null
  }
  const r = { partes, pseudoEl }
  memoSel.set(s, r)
  return r
}
const cortar = s => { const out = []; let n = 0, a = ''; for (const ch of s) { if (ch === '(' || ch === '[') n++; if (ch === ')' || ch === ']') n--; if (ch === ',' && !n) { out.push(a.trim()); a = '' } else a += ch } if (a.trim()) out.push(a.trim()); return out }
const desconocidos = new Set()
function cumpleCompuesto(el, c) {
  if (c.tag && c.tag !== el.tag) return false
  if (c.id && el.attrs.id !== c.id) return false
  for (const k of c.clases) if (!el.clases.has(k)) return false
  for (const a of c.attrs) {
    const v = el.attrs[a.n]
    if (v === undefined) return false
    if (a.op === '=' && v !== a.v) return false
    if (a.op === '~=' && !v.split(/\s+/).includes(a.v)) return false
    if (a.op === '^=' && !v.startsWith(a.v)) return false
    if (a.op === '$=' && !v.endsWith(a.v)) return false
    if (a.op === '*=' && !v.includes(a.v)) return false
  }
  for (const p of c.pseudos) {
    const hermanos = el.padre ? hijosEl(el.padre) : [el], pos = hermanos.indexOf(el) + 1
    if (DE_ESTADO.has(p.n)) return false
    else if (p.n === 'is' || p.n === 'where') { if (!cortar(p.arg).some(x => cumple(el, x))) return false } else if (p.n === 'not') { if (cortar(p.arg).some(x => cumple(el, x))) return false } else if (p.n === 'has') { if (!elementos(el).some(d => cortar(p.arg).some(x => cumple(d, x.replace(/^>\s*/, ''))))) return false } else if (p.n === 'root') { if (el.tag !== 'html') return false } else if (p.n === 'first-child') { if (pos !== 1) return false } else if (p.n === 'last-child') { if (pos !== hermanos.length) return false } else if (p.n === 'only-child') { if (hermanos.length !== 1) return false } else if (p.n === 'empty') { if (el.hijos.length) return false } else if (p.n === 'nth-child') {
      const a = p.arg.replace(/\s/g, '')
      const m = a === 'odd' ? [0, 2, 1] : a === 'even' ? [0, 2, 0] : /^(-?\d*)n(?:\+?(-?\d+))?$/.exec(a)?.slice(0, 3).map((x, i) => (i === 1 ? (x === '' ? 1 : x === '-' ? -1 : Number(x)) : i === 2 ? Number(x || 0) : 0)) || [0, 0, Number(a)]
      const [, A, B] = m
      if (A === 0 ? pos !== B : (pos - B) / A < 0 || (pos - B) % A !== 0) return false
    } else if (p.n === 'disabled') { if (el.attrs.disabled === undefined) return false } else if (p.n === 'checked') { if (el.attrs.checked === undefined) return false } else if (p.n === 'enabled') { if (el.attrs.disabled !== undefined) return false } else { desconocidos.add(':' + p.n); return false }
  }
  return true
}
function cumple(el, sel) {
  const { partes, pseudoEl } = typeof sel === 'string' ? leerSelector(sel) : sel
  if (typeof sel === 'string' && pseudoEl) return false
  const paso = (e, i) => {
    if (!e || !e.tag || e.tag === '#raiz' || !cumpleCompuesto(e, partes[i].c)) return false
    if (i === 0) return true
    const comb = partes[i].comb
    if (comb === '>') return paso(e.padre, i - 1)
    if (comb === ' ') { for (let a = e.padre; a && a.tag !== '#raiz'; a = a.padre) if (paso(a, i - 1)) return true; return false }
    const h = hijosEl(e.padre), k = h.indexOf(e)
    if (comb === '+') return k > 0 && paso(h[k - 1], i - 1)
    for (let j = k - 1; j >= 0; j--) if (paso(h[j], i - 1)) return true
    return false
  }
  return paso(el, partes.length - 1)
}
function especificidad(s) {
  const { partes } = leerSelector(s); let a = 0, b = 0, c = 0
  for (const { c: k } of partes) {
    if (k.id) a++
    b += k.clases.length + k.attrs.length
    if (k.tag) c++
    for (const p of k.pseudos) {
      if (p.n === 'where') continue
      if (['is', 'not', 'has'].includes(p.n)) { const m = cortar(p.arg).map(especificidad).sort((x, y) => y - x)[0] || 0; a += Math.floor(m / 1e4); b += Math.floor(m / 100) % 100; c += m % 100 } else b++
    }
  }
  return a * 1e4 + b * 100 + c
}

/* ------------------------------------------------------------------ hojas de estilo y cascada */
const HOJAS = ['estilos.css', 'uf.css', 'guia.css'] // el mismo orden en que los importa la aplicación
function leerCss() {
  const reglas = []; let orden = 0
  for (const archivo of HOJAS) {
    const raiz = postcss.parse(readFileSync(join(SRC, archivo), 'utf8'))
    raiz.walkRules(r => {
      const medios = []
      for (let p = r.parent; p && p.type !== 'root'; p = p.parent) {
        if (p.type === 'atrule' && /keyframes/.test(p.name)) return
        if (p.type === 'atrule' && p.name === 'media') medios.push(p.params)
      }
      const decl = []
      r.each(d => { if (d.type === 'decl') decl.push({ p: d.prop.toLowerCase(), v: d.value, imp: Boolean(d.important) }) })
      for (const s of r.selectors) reglas.push({ s: s.trim(), sel: leerSelector(s.trim()), esp: especificidad(s.trim()), decl, medios, archivo, linea: r.source.start.line, orden: orden++ })
    })
  }
  return reglas
}
function medioVale(params, amb) {
  return params.split(',').some(alt => alt.split(/\band\b/).every(parte => {
    const t = parte.trim().replace(/\s/g, '')
    if (t === 'print') return amb.print
    if (t === 'screen' || t === 'all') return !amb.print || t === 'all'
    let m
    if ((m = /^\(max-width:([\d.]+)px\)$/.exec(t))) return amb.ancho <= Number(m[1])
    if ((m = /^\(min-width:([\d.]+)px\)$/.exec(t))) return amb.ancho >= Number(m[1])
    if ((m = /^\(max-height:([\d.]+)px\)$/.exec(t))) return amb.alto <= Number(m[1])
    if ((m = /^\(min-height:([\d.]+)px\)$/.exec(t))) return amb.alto >= Number(m[1])
    if (t === '(prefers-reduced-motion:reduce)') return Boolean(amb.reduce)
    if (t === '(prefers-reduced-motion:no-preference)') return !amb.reduce
    if (t === '(hover:hover)' || t === '(pointer:fine)') return amb.ancho > 820
    desconocidos.add('@media ' + t); return false
  }))
}

const NOMBRES = { white: '#fff', black: '#000', red: '#f00', transparent: 'rgba(0,0,0,0)', gray: '#808080', grey: '#808080' }
function color(v) {
  if (!v) return null
  v = v.trim().toLowerCase()
  if (NOMBRES[v]) v = NOMBRES[v]
  let m
  if ((m = /^#([0-9a-f]{3,8})$/.exec(v))) {
    let h = m[1]; if (h.length <= 4) h = [...h].map(x => x + x).join('')
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16), h.length === 8 ? parseInt(h.slice(6, 8), 16) / 255 : 1]
  }
  if ((m = /^rgba?\(([^)]+)\)$/.exec(v))) { const n = m[1].split(/[\s,\/]+/).filter(Boolean).map(Number); return [n[0], n[1], n[2], n[3] === undefined ? 1 : n[3]] }
  return null
}
const sobre = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1)
const lum = c => { const f = x => { x /= 255; return x <= 0.03928 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4 }; return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]) }
const contraste = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05) }
const hex = c => '#' + c.slice(0, 3).map(x => Math.round(x).toString(16).padStart(2, '0')).join('')
const coloresEn = v => [...v.matchAll(/#[0-9a-f]{3,8}\b|rgba?\([^)]*\)|\b(?:white|black|transparent)\b/gi)].map(m => color(m[0])).filter(Boolean)

const HEREDA = new Set(['color', 'font-size', 'font-weight', 'line-height', 'visibility', 'font-family', 'text-transform', 'letter-spacing'])
const UA = {
  h1: { 'font-size': '2em', 'font-weight': '700' }, h2: { 'font-size': '1.5em', 'font-weight': '700' }, h3: { 'font-size': '1.17em', 'font-weight': '700' },
  h4: { 'font-weight': '700' }, b: { 'font-weight': '700' }, strong: { 'font-weight': '700' }, th: { 'font-weight': '700' }, small: { 'font-size': '0.8333em' },
  a: { color: '#0000ee' }, button: { 'background-color': '#efefef', 'padding': '1px 6px' }, input: { 'background-color': '#fff' }, select: { 'background-color': '#fff' },
  textarea: { 'background-color': '#fff' }, summary: {}, code: { 'font-size': '13px' },
}
function estilos(arbol, reglas, amb) {
  const activas = reglas.filter(r => r.medios.every(m => medioVale(m, amb)))
  const memo = new Map()
  const variable = (v, vars, n = 0) => {
    if (n > 12 || !v || !v.includes('var(')) return v
    let i = v.indexOf('var('), k = i + 4, p = 1
    while (k < v.length && p) { if (v[k] === '(') p++; else if (v[k] === ')') p--; k++ }
    const dentro = v.slice(i + 4, k - 1), coma = dentro.indexOf(','), nombre = (coma < 0 ? dentro : dentro.slice(0, coma)).trim()
    const valor = vars[nombre] !== undefined ? vars[nombre] : coma < 0 ? '' : dentro.slice(coma + 1).trim()
    return variable(v.slice(0, i) + valor + v.slice(k), vars, n + 1)
  }
  const largo = (v, fs, base) => {
    if (v == null) return NaN
    v = String(v).trim()
    let m
    if ((m = /^(-?[\d.]+)px$/.exec(v))) return Number(m[1])
    if ((m = /^(-?[\d.]+)pt$/.exec(v))) return Number(m[1]) * 4 / 3
    if ((m = /^(-?[\d.]+)rem$/.exec(v))) return Number(m[1]) * 16
    if ((m = /^(-?[\d.]+)em$/.exec(v))) return Number(m[1]) * fs
    if ((m = /^(-?[\d.]+)%$/.exec(v))) return base === undefined ? NaN : Number(m[1]) * base / 100
    if ((m = /^(-?[\d.]+)vw$/.exec(v))) return Number(m[1]) * amb.ancho / 100
    if ((m = /^(-?[\d.]+)d?vh$/.exec(v))) return Number(m[1]) * amb.alto / 100
    if (v === '0') return 0
    if ((m = /^clamp\(([^,]+),([^,]+),([^,]+)\)$/.exec(v))) return Math.min(largo(m[3], fs, base), Math.max(largo(m[1], fs, base), largo(m[2], fs, base)))
    if ((m = /^(min|max)\((.+)\)$/.exec(v))) { const xs = cortar(m[2]).map(x => largo(x, fs, base)).filter(x => !Number.isNaN(x)); return xs.length ? Math[m[1]](...xs) : NaN }
    return NaN
  }
  const de = el => {
    if (memo.has(el)) return memo.get(el)
    const padre = el.padre && el.padre.tag !== '#raiz' ? de(el.padre) : null
    const dec = {}, pseudo = {}
    const poner = (destino, p, v, rango, origen) => { if (!destino[p] || rango >= destino[p].rango) destino[p] = { v, rango, origen } }
    for (const [p, v] of Object.entries(UA[el.tag] || {})) poner(dec, p, v, -1)
    for (const r of activas) {
      if (!cumple(el, r.sel)) continue
      const destino = r.sel.pseudoEl ? (pseudo[r.sel.pseudoEl] ||= {}) : dec
      for (const d of r.decl) poner(destino, d.p, d.v, (d.imp ? 1e12 : 0) + r.esp * 1e5 + r.orden, `${r.archivo}:${r.linea}`)
    }
    for (const d of (el.attrs.style || '').split(';')) { const i = d.indexOf(':'); if (i > 0) poner(dec, d.slice(0, i).trim().toLowerCase(), d.slice(i + 1).trim(), 5e11, 'style') }
    const vars = Object.create(padre ? padre.vars : null)
    for (const p in dec) if (p.startsWith('--')) vars[p] = dec[p].v
    const gana = (...ps) => ps.map(p => dec[p] && { p, ...dec[p] }).filter(Boolean).sort((a, b) => b.rango - a.rango)[0]
    const val = (...ps) => { const g = gana(...ps); return g ? { ...g, v: variable(g.v, vars).trim() } : null }
    const e = { vars, dec, pseudo, el, padre }
    // tamaño de letra
    const pfs = padre ? padre.fs : 16
    const f = val('font-size', 'font')
    e.fs = pfs
    if (f && f.v !== 'inherit') {
      const t = f.p === 'font' ? (/(?:^|\s)([\d.]+(?:px|em|rem|pt|%))(?:\/|\s|$)/.exec(f.v) || [])[1] : f.v
      const n = t ? largo(t, pfs, pfs) : NaN
      if (!Number.isNaN(n)) e.fs = n
      e.fsOrigen = f.origen
    } else e.fsOrigen = padre?.fsOrigen
    const w = val('font-weight', 'font')
    e.peso = padre ? padre.peso : 400
    if (w && w.v !== 'inherit') { const n = w.p === 'font' ? (/\b([1-9]00|bold)\b/.exec(w.v) || [])[1] : w.v; if (n) e.peso = n === 'bold' ? 700 : n === 'normal' ? 400 : Number(n) || e.peso }
    const lh = val('line-height', 'font')
    e.lh = padre ? padre.lh : 1.2
    if (lh && lh.v !== 'inherit') { const t = lh.p === 'font' ? (/\/([\d.]+(?:px|em)?)/.exec(lh.v) || [])[1] : lh.v; if (t) e.lh = /px$/.test(t) ? { px: parseFloat(t) } : parseFloat(t) || e.lh }
    e.lhPx = typeof e.lh === 'object' ? e.lh.px : e.lh * e.fs
    // color del texto
    const c = val('color')
    const cv = c && c.v !== 'inherit' ? (c.v.toLowerCase() === 'currentcolor' ? null : color(c.v)) : null
    e.color = cv || (padre ? padre.color : [0, 0, 0, 1]); e.colorOrigen = cv ? c.origen : padre?.colorOrigen
    // fondo: capas candidatas (un degradado aporta cada uno de sus colores)
    const bc = val('background-color', 'background'), bi = val('background-image', 'background')
    // Cada capa de `background` se mira aparte: una franja decorativa (de 8 px o menos) no es el fondo del texto.
    let capas = [], base = [0, 0, 0, 0]
    const sinDegradado = t => { let o = '', n = 0, dentro = false; for (let i = 0; i < t.length; i++) { if (!dentro && /^[\w-]*gradient\(/.test(t.slice(i))) { dentro = true; n = 0 } if (dentro) { if (t[i] === '(') n++; if (t[i] === ')' && --n === 0) dentro = false; continue } o += t[i] } return o }
    const degradados = t => { const o = []; for (const capa of cortar(t)) { if (!/gradient\(/.test(capa)) continue; const tam = /\/\s*\S+\s+([\d.]+)px/.exec(sinDegradado(capa)); if (tam && Number(tam[1]) <= 8) continue; o.push(...coloresEn(capa.slice(capa.indexOf('gradient('), capa.lastIndexOf(')') + 1))) } return o }
    if (bc) { const cs = coloresEn(bc.p === 'background' ? cortar(bc.v).map(sinDegradado).join(' ') : bc.v); if (cs.length) base = cs[cs.length - 1]; else if (bc.p === 'background' && !/gradient\(/.test(bc.v)) base = [0, 0, 0, 0] }
    if (bi && /gradient\(/.test(bi.v) && !(bi.p === 'background-image' && /^[\d.]+px\s+[\d.]+px$/.test(val('background-size')?.v || ''))) capas = degradados(bi.v).map(x => (x[3] < 1 && base[3] ? sobre(x, base) : x))
    if (base[3] && (!capas.length || capas.some(x => x[3] < 1))) capas.push(base)
    if (base[3] && capas.length > 1 && bi?.p === 'background-image') capas.push(base)
    e.imagen = Boolean(bi && /url\(/.test(bi.v) && !/gradient/.test(bi.v) && !capas.length)
    const detras = padre ? padre.fondo : [[255, 255, 255, 1]]
    e.fondo = !capas.length ? detras : capas.flatMap(x => (x[3] >= 1 ? [x] : x[3] <= 0 ? detras : detras.map(d => sobre(x, d))))
    e.fondo = [...new Map(e.fondo.map(x => [hex(x), x])).values()].slice(0, 6)
    e.fondoOrigen = capas.length ? (bc || bi).origen : padre?.fondoOrigen
    const op = val('opacity'); e.opacidad = (padre ? padre.opacidad : 1) * (op ? Number(op.v) || 1 : 1)
    const disp = val('display'); e.oculto = Boolean(padre?.oculto) || el.attrs.hidden !== undefined || disp?.v === 'none' || val('visibility')?.v === 'hidden'
    e.display = disp?.v || (['span', 'a', 'b', 'i', 'small', 'strong', 'em', 'cite', 'label', 'svg', 'button', 'input', 'select'].includes(el.tag) ? 'inline' : 'block')
    // caja: lo declarado, para estimar el área de toque
    const lado = (nombre, i) => {
      const corto = val(nombre), largoP = val(`${nombre}-${['top', 'right', 'bottom', 'left'][i]}`)
      const g = [corto, largoP].filter(Boolean).sort((a, b) => b.rango - a.rango)[0]
      if (!g) return 0
      if (g.p !== nombre) return largo(g.v, e.fs) || 0
      const xs = g.v.split(/\s+/).map(x => largo(x, e.fs) || 0)
      return xs[[0, 1, 2, 3][i] % xs.length === i ? i : i === 3 ? (xs.length > 1 ? 1 : 0) : i === 2 ? 0 : i] ?? xs[0]
    }
    e.pad = [0, 1, 2, 3].map(i => lado('padding', i))
    const n = p => { const x = val(p); return x ? largo(x.v, e.fs) : NaN }
    e.minAlto = n('min-height'); e.alto = n('height'); e.minAncho = n('min-width'); e.ancho = n('width')
    e.posicion = val('position')?.v
    // área de toque ampliada con ::after{inset:-N}
    e.extra = [0, 0]
    for (const k of ['after', 'before']) {
      const ins = pseudo[k]?.inset
      if (ins) { const xs = variable(ins.v, vars).split(/\s+/).map(x => largo(x, e.fs)); const y = -(xs[0] || 0), x = -(xs[1] ?? xs[0] ?? 0); if (y > 0 || x > 0) e.extra = [Math.max(0, x) * 2, Math.max(0, y) * 2] }
    }
    memo.set(el, e)
    return e
  }
  return de
}

/* ------------------------------------------------------------------ render de la aplicación real */
// Para pintar cada estado sin navegador, al compilar se le pone a cada `useState` un valor inicial elegido por el
// script (los efectos no corren en el servidor). No cambia el código fuente: solo la copia que se compila aquí.
async function compilar() {
  const dir = mkdtempSync(join(tmpdir(), 'acc-'))
  const salida = join(dir, 'app.mjs')
  const estado = {
    name: 'estado-inicial',
    setup(b) {
      b.onLoad({ filter: /src[\\/]habita[\\/][\w-]+\.jsx$/ }, a => {
        const base = a.path.split(/[\\/]/).pop().replace('.jsx', '')
        let codigo = readFileSync(a.path, 'utf8')
          .replace(/^(\s*const \[(\w+)(?:, \w+)?\] = useState\()(.*)\)(\s*(?:\/\/.*)?)$/gm, (_, ini, nombre, valor, fin) => `${ini}globalThis.__ini(${JSON.stringify(base)}, ${JSON.stringify(nombre)}, ${valor}))${fin}`)
          .replace(/createPortal\(([\s\S]*?), document\.body\)/g, '$1')
        return { contents: codigo, loader: 'jsx' }
      })
    },
  }
  await esbuild.build({
    stdin: {
      contents: `export { renderToStaticMarkup } from 'react-dom/server'\nexport { createElement } from 'react'\nexport { default as App } from './App.jsx'\nexport * as datos from './datos.js'\nexport * as guia from './guia.js'\nexport * as adi from './adi.jsx'\n`,
      resolveDir: SRC, loader: 'js',
    },
    bundle: true, format: 'esm', platform: 'node', outfile: salida, jsx: 'automatic', loader: { '.css': 'empty' }, logLevel: 'silent',
    define: { 'process.env.NODE_ENV': '"production"' }, plugins: [estado],
    banner: { js: "import { createRequire as __cr } from 'node:module'; const require = __cr(import.meta.url);" },
  })
  const m = await import(pathToFileURL(salida).href)
  rmSync(dir, { recursive: true, force: true })
  return m
}
const usados = new Set(), pedidos = new Set()
function pintar(m, est, clasesBody = '') {
  Object.keys(est).forEach(k => pedidos.add(k))
  globalThis.__ini = (archivo, nombre, valor) => {
    for (const k of [`${archivo}:${nombre}`, nombre]) if (k in est) { usados.add(k); return est[k] }
    return valor
  }
  const html = m.renderToStaticMarkup(m.createElement(m.App))
  const doc = leerHtml(`<html lang="es"><body class="${clasesBody}"><div id="root">${html}</div></body></html>`)
  // La hoja de la guía se dibuja en un portal sobre <body>.
  const body = elementos(doc, e => e.tag === 'body')[0]
  for (const g of elementos(doc, e => e.clases.has('guia-fondo'))) { g.padre.hijos.splice(g.padre.hijos.indexOf(g), 1); g.padre = body; body.hijos.push(g); body.clases.add('con-guia') }
  return doc
}

/* ------------------------------------------------------------------ servidor local */
async function conServidor(f) {
  if (SIN_SERVIDOR) return f(null)
  const casos = join(tmpdir(), `acc-casos-${process.pid}.json`)
  const py = join(RAIZ, '.venv', 'bin', 'python')
  const s = spawn(existsSync(py) ? py : 'python3', ['server.py', '--puerto', String(PUERTO)], { cwd: RAIZ, env: { ...process.env, DEMO_NO_ENV: '1', HABITA_CASOS: casos }, stdio: 'ignore' })
  try {
    let listo = false
    for (let i = 0; i < 60 && !listo; i++) { try { listo = (await fetch(URL_BASE + '/api/comunas')).ok } catch { await new Promise(r => setTimeout(r, 500)) } }
    if (!listo) throw new Error(`el servidor no respondió en ${URL_BASE} (¿puerto ocupado? usa P=otro)`)
    return await f(URL_BASE)
  } finally { s.kill(); rmSync(casos, { force: true }); rmSync(casos + '.tmp', { force: true }) }
}
const post = async (u, cuerpo) => (await fetch(u, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(cuerpo) })).json()

const HOGARES = {
  compra: { cut: '13127', necesidad: 'independencia', sitio_familiar: 'no', zona: 'urbana', prioridad: 'colegio', age: 34, family_size: 3, rsh_percent: 40, savings_uf: 12, savings_account_months: 14, monthly_income_uf: 14, owns_home: false },
  mejora: { cut: '13127', necesidad: 'mejorar', zona: 'rural', prioridad: 'cuidados', age: 72, family_size: 1, rsh_percent: 40, savings_uf: 0, savings_account_months: 0, monthly_income_uf: 8, owns_home: true },
  falta: { cut: '13127', necesidad: 'arriendo', zona: null, prioridad: null, age: 29, family_size: 2, rsh_percent: null, savings_uf: 3, savings_account_months: 2, monthly_income_uf: 20, owns_home: false },
}

/* ------------------------------------------------------------------ 1 y 2: contraste, tamaños, toque */
const INTERACTIVO = new Set(['button', 'a', 'input', 'select', 'textarea', 'summary'])
function medirVisual(doc, reglas, amb, nombreEstado, acum) {
  const de = estilos(doc, reglas, amb)
  for (const el of elementos(doc)) {
    const e = de(el)
    if (e.oculto || ['svg', 'path', 'rect', 'circle', 'g', 'option', 'title'].includes(el.tag)) continue
    let enSvg = false; for (let p = el.padre; p; p = p.padre) if (p.tag === 'svg') enSvg = true
    if (enSvg) continue
    const propio = el.hijos.filter(h => h.texto !== undefined).map(h => h.texto).join('').trim()
    const inactivo = el.attrs.disabled !== undefined || (el.padre && de(el.padre).el.attrs?.disabled !== undefined)
    if (propio && !inactivo) {
      const grande = e.fs >= 24 || (e.fs >= 18.66 && e.peso >= 700)
      const minimo = grande ? 3 : 4.5
      let peor = Infinity, fondoPeor = null
      for (const f of e.fondo) { const c = e.opacidad < 1 ? sobre([...e.color.slice(0, 3), e.color[3] * e.opacidad], f) : e.color[3] < 1 ? sobre(e.color, f) : e.color; const r = contraste(c, f); if (r < peor) { peor = r; fondoPeor = f } }
      const clave = `${hex(e.color)}${e.opacidad < 1 ? '@' + e.opacidad : ''} sobre ${hex(fondoPeor)}|${grande ? 'G' : 'N'}|${amb.contraste ? 'C' : ''}`
      const reg = acum.pares.get(clave) || { texto: hex(e.color) + (e.opacidad < 1 ? ` (opacidad ${e.opacidad})` : ''), fondo: hex(fondoPeor), ratio: peor, minimo, grande, contraste: Boolean(amb.contraste), n: 0, ejemplo: ruta(el), estado: nombreEstado, muestra: propio.slice(0, 40), origen: `color ${e.colorOrigen || '?'} · fondo ${e.fondoOrigen || '?'}`, fs: e.fs }
      reg.n++; acum.pares.set(clave, reg)
      if (e.fs < 14) { const k = ruta(el) + '|' + e.fs; if (!acum.chicos.has(k)) acum.chicos.set(k, { fs: e.fs, ejemplo: ruta(el), muestra: propio.slice(0, 40), origen: e.fsOrigen, estado: nombreEstado }) }
    }
    if (INTERACTIVO.has(el.tag) && !(el.tag === 'input' && el.attrs.type === 'hidden') && amb.ancho <= 520 && !amb.contraste) {
      const txt = textoDe(el).trim()
      const svg = elementos(el, x => x.tag === 'svg')[0]
      const svgE = svg ? de(svg) : null
      const contenidoAlto = txt || ['input', 'select', 'textarea'].includes(el.tag) ? e.lhPx : svgE ? (svgE.alto || 0) : 0
      const alto = Math.max(e.minAlto || 0, e.alto || 0, contenidoAlto + e.pad[0] + e.pad[2]) + e.extra[1]
      const anchoTexto = txt ? txt.length * e.fs * 0.5 : svgE ? (svgE.ancho || 0) : 0
      const sabeAncho = !['input', 'select', 'textarea'].includes(el.tag) && (!Number.isNaN(e.ancho) || !Number.isNaN(e.minAncho) || txt.length <= 3)
      const ancho = Math.max(e.minAncho || 0, e.ancho || 0, anchoTexto + e.pad[1] + e.pad[3]) + e.extra[0]
      // casilla y archivo: el área de toque es la etiqueta que los envuelve
      let caja = el
      if (el.tag === 'input' && ['checkbox', 'radio'].includes(el.attrs.type)) for (let p = el.padre; p; p = p.padre) if (p.tag === 'label') caja = p
      const enLinea = el.tag === 'a' && e.display === 'inline' && el.padre && textoDe(el.padre).trim().length > txt.length + 12
      if (caja === el && (alto < 44 || (sabeAncho && ancho < 44))) {
        const k = ruta(el).replace(/\[.*?\]/g, '')
        if (!acum.toque.has(k)) acum.toque.set(k, { alto: Math.round(alto * 10) / 10, ancho: sabeAncho ? Math.round(ancho) : null, ejemplo: ruta(el), muestra: (txt || el.attrs['aria-label'] || el.attrs.type || '').slice(0, 36), enLinea, estado: nombreEstado })
      }
    }
  }
}

/* ------------------------------------------------------------------ 3: semántica */
function nombreAccesible(el, doc) {
  const porId = id => elementos(doc, x => x.attrs.id === id)[0]
  if (el.attrs['aria-labelledby']) return el.attrs['aria-labelledby'].split(/\s+/).map(i => textoDe(porId(i) || { hijos: [] })).join(' ').trim()
  if (el.attrs['aria-label']) return el.attrs['aria-label'].trim()
  if (['input', 'select', 'textarea'].includes(el.tag)) {
    if (el.attrs.id) { const l = elementos(doc, x => x.tag === 'label' && x.attrs.for === el.attrs.id)[0]; if (l) return textoDe(l).trim() }
    for (let p = el.padre; p; p = p.padre) if (p.tag === 'label') return textoDe(p).trim()
    return (el.attrs.title || '').trim() // el placeholder no cuenta como etiqueta
  }
  const visible = n => (n.texto !== undefined ? n.texto : n.attrs['aria-hidden'] === 'true' ? '' : n.tag === 'svg' ? (elementos(n, x => x.tag === 'title').map(textoDe).join(' ')) : n.hijos.map(visible).join(''))
  return (visible(el).trim() || el.attrs.title || '').trim()
}
function medirSemantica(doc, nombreEstado, acum) {
  const visibles = elementos(doc, el => { for (let p = el; p; p = p.padre) if (p.attrs?.hidden !== undefined) return false; return true })
  const falla = (tipo, detalle) => { const k = tipo + '|' + detalle; if (!acum.sem.has(k)) acum.sem.set(k, { tipo, detalle, estado: nombreEstado }) }
  // encabezados: dentro de un diálogo modal se cuenta solo el diálogo (el resto queda inerte)
  const dialogo = visibles.find(e => e.attrs.role === 'dialog' && e.attrs['aria-modal'] === 'true')
  const ambito = dialogo ? elementos(dialogo) : visibles
  const hs = ambito.filter(e => /^h[1-6]$/.test(e.tag))
  const niveles = hs.map(h => Number(h.tag[1]))
  if (niveles.filter(n => n === 1).length !== 1) falla('encabezados', `${niveles.filter(n => n === 1).length} <h1> en «${nombreEstado}» (debe haber uno)`)
  niveles.forEach((n, i) => { const previo = i ? niveles[i - 1] : 0; if (n > previo + 1) falla('encabezados', `salto de h${previo || '0'} a h${n}: «${textoDe(hs[i]).trim().slice(0, 50)}» (${nombreEstado})`) })
  acum.encabezados[nombreEstado] = hs.map(h => `${h.tag} ${textoDe(h).trim().slice(0, 44)}`)
  // regiones
  const cuenta = t => visibles.filter(e => e.tag === t).length
  if (cuenta('main') !== 1) falla('regiones', `${cuenta('main')} <main>`)
  for (const e of visibles.filter(x => ['nav', 'aside', 'section', 'form'].includes(x.tag))) {
    const iguales = visibles.filter(x => x.tag === e.tag && !(x.tag === 'section' && !x.attrs['aria-label'] && !x.attrs['aria-labelledby']))
    if (['nav', 'aside'].includes(e.tag) && iguales.length > 1 && !nombreAccesible(e, doc)) falla('regiones', `<${e.tag}> sin nombre habiendo ${iguales.length}: ${ruta(e)}`)
  }
  // nombres accesibles y etiquetas
  for (const e of visibles) {
    if (['button', 'a', 'input', 'select', 'textarea', 'summary'].includes(e.tag) || ['button', 'link'].includes(e.attrs.role)) {
      if (e.tag === 'input' && e.attrs.type === 'hidden') continue
      const n = nombreAccesible(e, doc)
      if (!n) falla('nombre', `control sin nombre accesible: ${ruta(e)}`)
      else if (/^[?✕×+−-]$/.test(n)) falla('nombre', `el nombre es solo un símbolo («${n}»): ${ruta(e)}`)
      if (e.tag === 'a' && e.attrs.target === '_blank' && !/nueva|pestaña|ventana/i.test(n + (e.attrs.title || ''))) acum.blank.add(n.slice(0, 50))
      if (e.tag === 'a' && (e.attrs.href === '#' || e.attrs.href === undefined)) falla('nombre', `enlace sin destino real (href="#"): «${n.slice(0, 40)}» — debería ser un botón`)
    }
    if (e.attrs['aria-labelledby'] || e.attrs['aria-describedby'] || e.attrs['aria-controls']) for (const a of ['aria-labelledby', 'aria-describedby', 'aria-controls']) for (const id of (e.attrs[a] || '').split(/\s+/).filter(Boolean)) if (!elementos(doc, x => x.attrs.id === id).length) falla('referencia', `${a}="${id}" no existe: ${ruta(e)}`)
    if (e.attrs['aria-invalid'] === 'true' && !e.attrs['aria-describedby'] && !e.attrs['aria-errormessage']) falla('formulario', `campo con error sin aria-describedby hacia el mensaje: ${ruta(e)}`)
    if (e.attrs.role === 'dialog' || e.attrs.role === 'alertdialog') {
      if (!nombreAccesible(e, doc)) falla('diálogo', `diálogo sin nombre: ${ruta(e)}`)
      if (e.attrs.role === 'dialog' && e.attrs['aria-modal'] !== 'true') falla('diálogo', `diálogo sin aria-modal: ${ruta(e)}`)
    }
    if (e.tag === 'img' && e.attrs.alt === undefined) falla('nombre', `imagen sin alt: ${ruta(e)}`)
    if (e.attrs.role === 'img' && !nombreAccesible(e, doc)) falla('nombre', `role=img sin nombre: ${ruta(e)}`)
  }
  const ids = {}
  for (const e of visibles) if (e.attrs.id) ids[e.attrs.id] = (ids[e.attrs.id] || 0) + 1
  for (const [id, n] of Object.entries(ids)) if (n > 1) falla('ids', `id="${id}" repetido ${n} veces (${nombreEstado})`)
  for (const e of visibles) if (e.attrs['aria-live'] || ['status', 'alert', 'log'].includes(e.attrs.role)) acum.vivas.add(`${e.attrs.role ? 'role=' + e.attrs.role : 'aria-live=' + e.attrs['aria-live']} ${ruta(e).split(' > ').pop()}`)
}

/* ------------------------------------------------------------------ 4: nivel de lectura */
const BLOQUE = new Set(['p', 'li', 'h1', 'h2', 'h3', 'h4', 'label', 'button', 'summary', 'dt', 'dd', 'cite', 'small', 'td', 'th', 'a', 'option', 'legend'])
const conEspacios = n => (n.texto !== undefined ? n.texto : n.hijos.map(h => (h.tag && h.clases.size && ['span', 'small', 'div'].includes(h.tag) ? ` ${conEspacios(h)}. ` : conEspacios(h))).join(''))
function bloquesDeTexto(doc) {
  const out = []
  const andar = n => {
    if (n.texto !== undefined) return
    if (n.attrs.hidden !== undefined || n.attrs['aria-hidden'] === 'true' || ['svg', 'select', 'input'].includes(n.tag)) return
    if (BLOQUE.has(n.tag) && !elementos(n, x => ['p', 'li', 'ul', 'ol', 'div'].includes(x.tag)).length) { const t = conEspacios(n).replace(/\s+/g, ' ').trim(); if (t) out.push(t); return }
    const suelto = n.hijos.filter(h => h.texto !== undefined || ['b', 'span', 'strong', 'i', 'em'].includes(h.tag)).map(textoDe).join(' ').replace(/\s+/g, ' ').trim()
    if (suelto && n.hijos.some(h => h.texto !== undefined && h.texto.trim())) out.push(suelto)
    n.hijos.forEach(h => { if (h.tag && !(suelto && ['b', 'span', 'strong', 'i', 'em'].includes(h.tag) && n.hijos.some(x => x.texto !== undefined && x.texto.trim()))) andar(h) })
  }
  andar(doc)
  return out
}
function silabas(palabra) {
  const p = palabra.toLowerCase().replace(/[^a-záéíóúüñ]/g, '')
  if (!p) return 0
  // cada grupo de vocales es una sílaba; un hiato (dos fuertes, o débil con tilde) suma otra
  let n = 0
  for (const g of p.match(/[aeiouáéíóúü]+/g) || []) { n++; for (let i = 1; i < g.length; i++) { const a = g[i - 1], b = g[i]; if (('aeoáéó'.includes(a) && 'aeoáéó'.includes(b)) || 'íú'.includes(a) || 'íú'.includes(b)) n++ } }
  return Math.max(1, n)
}
function lectura(bloques) {
  const frases = []
  for (const b of bloques) for (const f of b.replace(/(\d)\.(\d)/g, '$1$2').replace(/\b(DS|Ej|N|art)\.\s/g, '$1 ').replace(/\.(cl|gob)\b/g, ' punto $1').split(/(?<=[.!?…])\s+|:\s+(?=[A-ZÁÉÍÓÚ¿¡«])/)) { const t = f.trim(); if (t) frases.push(t) }
  const pal = f => f.match(/[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+(?:[.,]\d+)?|\d+(?:[.,]\d+)?/g) || []
  const conPalabras = frases.map(f => ({ f, p: pal(f) })).filter(x => x.p.length >= 3) // rótulos de 1 o 2 palabras no son frases
  const palabras = conPalabras.flatMap(x => x.p)
  const sil = palabras.reduce((a, w) => a + (/\d/.test(w) ? 2 : silabas(w)), 0)
  const largas = conPalabras.filter(x => x.p.length > 25).sort((a, b) => b.p.length - a.p.length)
  const ppf = palabras.length / conPalabras.length
  return {
    frases: conPalabras.length, palabras: palabras.length, palabrasPorFrase: Math.round(ppf * 10) / 10,
    letrasPorPalabra: Math.round(palabras.join('').length / palabras.length * 100) / 100,
    inflesz: Math.round((206.835 - 62.3 * sil / palabras.length - ppf) * 10) / 10, // Szigriszt-Pazos; escala INFLESZ: 55–65 normal, 65–80 bastante fácil
    frasesLargas: largas.length, pctLargas: Math.round(largas.length / conPalabras.length * 1000) / 10,
    masLarga: largas[0] ? largas[0].p.length : Math.max(...conPalabras.map(x => x.p.length)), ejemplosLargas: largas.slice(0, 8).map(x => `${x.p.length} palabras: ${x.f.slice(0, 140)}`),
  }
}
const SIGLA = /\b(?:DS ?\d+|[A-ZÁÉÍÓÚÑ]{2,6})\b/g
const NO_SIGLA = new Set(['HAB', 'SI', 'NO', 'A', 'OK'])
const EXPANSION = { RUT: /RUT/, UF: /Unidad de Fomento/i, SERVIU: /Servicio de Vivienda y Urbanizaci[oó]n/i, RSH: /Registro Social de Hogares/i, SII: /Impuestos Internos/i, OIRS: /Informaciones, Reclamos y Sugerencias/i, PDF: /PDF/, EGR: /Entidad de Gesti[oó]n Rural/i, MINVU: /Ministerio de Vivienda/i, CUT: /c[oó]digo/i }
function siglas(bloquesPantalla, glosario) {
  const todo = bloquesPantalla.join('\n'), out = {}
  const preguntas = Object.values(glosario).map(g => g[0] + ' ' + g[1]).join('\n')
  for (const b of bloquesPantalla) for (const s of b.match(SIGLA) || []) {
    const k = s.replace(/\s/, ' ')
    if (NO_SIGLA.has(k) || /^[A-ZÁÉÍÓÚÑ]{2,}$/.test(b.replace(/[^A-Za-zÁÉÍÓÚÑáéíóúñ]/g, '')) ) continue
    out[k] ||= { veces: 0, explicada: '' }
    out[k].veces++
  }
  for (const k of Object.keys(out)) {
    const enPantalla = EXPANSION[k] ? EXPANSION[k].test(todo) && k !== 'RUT' && k !== 'PDF' : false
    const enGlosario = Boolean(glosario[k.toLowerCase().replace(' ', '')]) || new RegExp(`¿Qué es (el|la|una|un) ${k.replace(' ', ' ?')}\\?`).test(preguntas) || (EXPANSION[k] && k !== 'RUT' && k !== 'PDF' && EXPANSION[k].test(preguntas))
    out[k].explicada = k === 'RUT' || k === 'PDF' ? 'de uso común' : enPantalla ? 'sí, en pantalla' : enGlosario ? 'solo en el glosario (botón «?» o Adi)' : 'NO'
  }
  return out
}

/* ------------------------------------------------------------------ 5: rendimiento */
// Petición sin descomprimir: cuenta los bytes tal como viajan por la red.
const cruda = (url, { metodo = 'GET', cuerpo = null, cabeceras = {} } = {}) => new Promise((ok, mal) => {
  const t = performance.now()
  const r = http.request(url, { method: metodo, agent: AGENTE, headers: { 'Accept-Encoding': 'gzip', ...(cuerpo ? { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(cuerpo) } : {}), ...cabeceras } }, res => {
    let n = 0
    res.on('data', d => { n += d.length })
    res.on('end', () => ok({ estado: res.statusCode, cab: res.headers, bytes: n, ms: performance.now() - t }))
  })
  r.on('error', mal)
  r.end(cuerpo || undefined)
})
const AGENTE = new http.Agent({ keepAlive: true })
function bundles() {
  if (!existsSync(join(DIST, 'habita.html'))) return null
  const peso = f => { const b = readFileSync(f); return { raw: b.length, gzip: gzipSync(b, { level: 9 }).length } }
  const html = readFileSync(join(DIST, 'habita.html'), 'utf8')
  const iniciales = [...html.matchAll(/(?:src|href)="\/(assets\/[^"]+)"/g)].map(m => m[1])
  const archivos = readdirSync(join(DIST, 'assets')).map(f => ({ f: 'assets/' + f, ...peso(join(DIST, 'assets', f)) }))
  // lo que la página del vecino pide al cargar: sus <script>/<link> y los import estáticos de esos archivos
  const carga = new Set(iniciales)
  for (const f of carga) if (f.endsWith('.js')) for (const m of readFileSync(join(DIST, f), 'utf8').matchAll(/(?:from|import)\s*"\.\/([^"]+\.js)"/g)) carga.add('assets/' + m[1])
  const dinamicos = new Set()
  for (const f of carga) if (f.endsWith('.js')) for (const m of readFileSync(join(DIST, f), 'utf8').matchAll(/import\("\.\/([^"]+\.js)"\)/g)) dinamicos.add('assets/' + m[1])
  const jsInicial = [...carga].filter(f => f.endsWith('.js')).map(f => readFileSync(join(DIST, f), 'utf8')).join('\n')
  // ¿viaja el panel del funcionario en la carga inicial? Se buscan textos que solo existen en municipio.jsx
  const fuenteMuni = readFileSync(join(SRC, 'municipio.jsx'), 'utf8')
  const otras = readdirSync(SRC).filter(f => /\.(jsx|js)$/.test(f) && f !== 'municipio.jsx' && !f.includes('.test.')).map(f => readFileSync(join(SRC, f), 'utf8')).join('\n')
  const marcas = [...new Set([...fuenteMuni.matchAll(/>([^<>{}\n]{24,90})</g)].map(m => m[1].trim()))].filter(t => !otras.includes(t)).slice(0, 40)
  const suma = fs => fs.reduce((a, f) => { const x = archivos.find(y => y.f === f); return x ? { raw: a.raw + x.raw, gzip: a.gzip + x.gzip } : a }, { raw: 0, gzip: 0 })
  return {
    archivos, carga: [...carga], dinamicos: [...dinamicos],
    jsInicial: suma([...carga].filter(f => f.endsWith('.js'))), cssInicial: suma([...carga].filter(f => f.endsWith('.css'))),
    htmlInicial: peso(join(DIST, 'habita.html')), marcasMuni: marcas.length, marcasMuniEnInicial: marcas.filter(t => jsInicial.includes(t)).length,
    fuentesExternas: [...html.matchAll(/href="(https:\/\/fonts[^"]+)"/g)].map(m => m[1]), bloqueaRender: /rel="stylesheet"[^>]*fonts\.googleapis|fonts\.googleapis[^>]*rel="stylesheet"/.test(html),
    preconnectGstatic: /fonts\.gstatic\.com/.test(html),
  }
}
function cssSinUsar(reglas) {
  const fuentes = readdirSync(SRC).filter(f => /\.(jsx|js)$/.test(f) && !f.includes('.test.')).map(f => readFileSync(join(SRC, f), 'utf8')).join('\n')
  const fuentesVecino = readdirSync(SRC).filter(f => /\.(jsx|js)$/.test(f) && !f.includes('.test.') && f !== 'municipio.jsx').map(f => readFileSync(join(SRC, f), 'utf8')).join('\n')
  const usada = (c, texto) => new RegExp(`(^|[^\\w-])${c.replace(/[-/\\^$*+?.()|[\]{}]/g, '\\$&')}([^\\w-]|$)`).test(texto)
  const clases = new Map()
  for (const r of reglas) for (const { c } of r.sel.partes) for (const k of [...c.clases, ...(c.id ? ['#' + c.id] : [])]) clases.set(k, (clases.get(k) || 0) + 1)
  const sin = [...clases.keys()].filter(k => !usada(k.replace('#', ''), fuentes) && !['contraste', 'adi-abierto', 'con-guia'].includes(k))
  const soloMuni = [...clases.keys()].filter(k => usada(k.replace('#', ''), fuentes) && !usada(k.replace('#', ''), fuentesVecino))
  const bytes = nombres => { const s = new Set(nombres); let n = 0; const vistas = new Set(); for (const r of reglas) { const propias = r.sel.partes.flatMap(p => [...p.c.clases, ...(p.c.id ? ['#' + p.c.id] : [])]); if (propias.some(k => s.has(k))) { const k = r.s + r.linea; if (!vistas.has(k)) { vistas.add(k); n += r.s.length + r.decl.reduce((a, d) => a + d.p.length + d.v.length + 2, 2) } } } return n }
  return { clases: clases.size, sinUsar: sin, bytesSinUsar: bytes(sin), soloMuni: soloMuni.length, bytesSoloMuni: bytes(soloMuni) }
}
async function medirServidor(url) {
  const cab = async ruta => { const r = await cruda(url + ruta); return { ruta, estado: r.estado, cache: r.cab['cache-control'] || '(ninguna)', codificacion: r.cab['content-encoding'] || '(sin comprimir)', bytes: r.bytes, etag: Boolean(r.cab.etag) } }
  const activos = existsSync(join(DIST, 'assets')) ? readdirSync(join(DIST, 'assets')).filter(f => /^(habita|index)-.*\.(js|css)$/.test(f)) : []
  const cabeceras = [await cab('/habita'), ...(await Promise.all(activos.map(f => cab('/assets/' + f)))), await cab('/api/comunas')]
  const { separarRespuestas } = (await compilado).datos
  const cuerpo = JSON.stringify((({ cut, hogar, situacion }) => ({ ...hogar, cut, situacion }))(separarRespuestas(HOGARES.compra)))
  const una = async () => { const r = await cruda(url + '/api/chequeo', { metodo: 'POST', cuerpo }); return { ms: r.ms, bytes: r.bytes, comprimido: r.cab['content-encoding'] || '' } }
  for (let i = 0; i < 10; i++) await una()
  const ts = []; let ultimo
  for (let i = 0; i < 200; i++) { ultimo = await una(); ts.push(ultimo.ms) }
  ts.sort((a, b) => a - b)
  const p = q => Math.round(ts[Math.min(ts.length - 1, Math.floor(q * ts.length))] * 100) / 100
  return { cabeceras, chequeo: { n: 200, p50: p(0.5), p95: p(0.95), max: p(1), bytesEnRed: ultimo.bytes, codificacion: ultimo.comprimido || '(sin comprimir)' } }
}

/* ------------------------------------------------------------------ principal */
let compilado
async function main() {
  compilado = compilar()
  const m = await compilado
  const reglas = leerCss()
  const { separarRespuestas, preguntasPara, GLOSARIO, SUG_RESULTADO } = m.datos

  // Resultados reales del motor para pintar las pantallas (o los guardados, si no hay servidor).
  let casos, servidor = null
  await conServidor(async url => {
    if (!url) { if (!existsSync(CASOS_FIJOS)) throw new Error('sin servidor hace falta pruebas/accesibilidad-casos.json: créalo una vez con --guardar-casos'); casos = JSON.parse(readFileSync(CASOS_FIJOS, 'utf8')); return }
    casos = {}
    for (const [k, h] of Object.entries(HOGARES)) { const { cut, hogar, situacion } = separarRespuestas(h); casos[k] = await post(url + '/api/chequeo', { ...hogar, cut, situacion }) }
    const enviado = await post(url + '/api/casos', { ...separarRespuestas(HOGARES.compra), contacto: { nombre: 'Prueba', telefono: '912345678', correo: '' }, autoriza: true })
    casos.enviado = enviado
    casos.consulta = enviado.codigo ? await post(`${url}/api/casos/${enviado.codigo}/consulta`, { telefono4: '5678' }) : null
    casos.comunas = (await (await fetch(url + '/api/comunas')).json()).comunas
    servidor = await medirServidor(url)
    if (ARG.includes('--guardar-casos')) writeFileSync(CASOS_FIJOS, JSON.stringify(casos))
  })
  for (const c of casos.comunas || []) m.datos.NOMBRE_COMUNA[c.cut] = c.comuna
  const uf = { valor: 39500, fecha: '2026-12-06', fuente: 'mindicador.cl' }
  const rec = k => [{ id: 1, quien: 'el', texto: m.adi.SALUDO_VECINO }, { id: 2, quien: 'el', texto: m.adi.recomendarVecino(casos[k]), recomienda: true, firma: 'x' }]
  const base = { 'App:vista': 'v-diag', comunas: casos.comunas || [], uf, disponible: true }
  const resultado = k => ({ ...base, fase: 'resultado', res: { r: casos[k], hogar: HOGARES[k] }, hogar: HOGARES[k], mensajes: rec(k), sugeridas: SUG_RESULTADO })
  const nPaso = (h, k) => preguntasPara(h).findIndex(p => p.k === k)
  const consultaOrientada = casos.consulta && !casos.consulta.error ? { ...casos.consulta, orientacion: { ruta: 'Comprar o construir otra vivienda', motivo: 'Revisamos tu caso y coincide con lo que respondiste.', siguiente_paso: 'Ven a la oficina con tu cédula y tu libreta de ahorro.', pendientes: ['Confirmar el tramo del Registro Social de Hogares'], fecha: '2026-12-05T10:00:00', version_reglas: 'rutas-3' } } : null
  const ESTADOS = {
    'preguntas: comuna': { ...base, hogar: {}, pasoN: 0 },
    'preguntas: opciones': { ...base, hogar: { cut: '13127' }, pasoN: 1, control: { tipo: 'restaurado' } },
    'preguntas: tramo': { ...base, hogar: { ...HOGARES.compra, rsh_percent: 40 }, pasoN: nPaso(HOGARES.compra, 'rsh_percent'), control: { tipo: 'borrado', previo: {} } },
    'preguntas: ahorro con error': { ...base, hogar: HOGARES.compra, pasoN: nPaso(HOGARES.compra, 'savings_uf'), 'vecino:error': 'Escribe solo números, sin letras ni signos.', 'documento:abierto': true, 'documento:estado': { valor: 12, cita: 'Saldo 12 UF' }, enPesos: '500000', errorDiagnostico: 'No pudimos calcular tu orientación. Tus respuestas siguen aquí; intenta continuar otra vez.' },
    'resultado: compra': resultado('compra'),
    'resultado: mejora rural': resultado('mejora'),
    'resultado: falta un dato': resultado('falta'),
    'resultado: formulario de envío': { ...resultado('compra'), envio: 'form', errores: { nombre: 'Escribe cómo te llamamos.', telefono: 'Escribe un teléfono de 8 a 12 dígitos, por ejemplo +56 9 1234 5678.', autoriza: 'Sin tu autorización la oficina no puede contactarte.' }, errorEnvio: 'No pudimos conectar con la oficina. Revisa tu conexión e intenta de nuevo.' },
    'resultado: caso enviado': { ...resultado('compra'), enviado: casos.enviado?.codigo ? casos.enviado : { codigo: 'HAB-127-0001', comuna: 'Recoleta' } },
    'guía para postular': { ...resultado('compra'), abierta: true },
    'guía: mejora rural': { ...resultado('mejora'), abierta: true },
    'chat con Adi': { ...resultado('compra'), 'App:abierto': true, confirma: true, consejo: null, mensajes: [...rec('compra'), { id: 3, quien: 'yo', texto: '¿Qué es una UF?' }, { id: 4, quien: 'el', texto: GLOSARIO.uf[1], oficial: '¿Qué es una UF?' }, { id: 5, quien: 'el', texto: 'El ahorro mínimo es de 10 UF.', firma: 'x', fuentes: [{ quote: 'Ahorro mínimo de 10 UF', doc: 'DS 49', article: 'art. 3', url: 'https://www.chileatiende.gob.cl/' }] }, { id: 6, quien: 'el', texto: 'Déjame revisar los textos oficiales…', pensando: true }] },
    'globo de Adi': { ...base, hogar: {}, pasoN: 0, consejo: { texto: 'Postular es gratis: nadie puede cobrarte.', sale: false, escribiendo: false }, aviso: true },
    'mi caso: formulario': { ...base, 'App:vista': 'v-caso', hogar: {}, 'vecino:error': 'El código o los dígitos no coinciden.' },
    ...(consultaOrientada ? { 'mi caso: revisado por la oficina': { ...base, 'App:vista': 'v-caso', hogar: {}, caso: consultaOrientada, codigo: consultaOrientada.codigo, tel4: '5678' }, 'mi caso: en espera': { ...base, 'App:vista': 'v-caso', hogar: {}, caso: casos.consulta, codigo: casos.consulta.codigo, tel4: '5678' } } : {}),
  }
  const AMBIENTES = [{ ancho: 390, alto: 800 }, { ancho: 1280, alto: 800 }, { ancho: 390, alto: 800, contraste: true }, { ancho: 1280, alto: 800, contraste: true }]
  const acum = { pares: new Map(), chicos: new Map(), toque: new Map(), sem: new Map(), encabezados: {}, vivas: new Set(), blank: new Set() }
  const bloques = new Set(), docs = {}
  for (const [nombre, est] of Object.entries(ESTADOS)) {
    for (const amb of AMBIENTES) {
      const doc = pintar(m, est, amb.contraste ? 'contraste' : '')
      medirVisual(doc, reglas, amb, nombre, acum)
      if (amb === AMBIENTES[0]) { medirSemantica(doc, nombre, acum); bloquesDeTexto(doc).forEach(b => bloques.add(b)); docs[nombre] = doc }
    }
  }

  for (const k of pedidos) if (!usados.has(k)) throw new Error(`el estado «${k}» ya no existe en el código: actualiza pruebas/accesibilidad.mjs`)

  /* ---- 1 ---- */
  titulo('1. Contraste WCAG AA (texto 4.5:1; texto grande 3:1)')
  const pares = [...acum.pares.values()]
  const fallan = pares.filter(p => p.ratio < p.minimo - 0.005).sort((a, b) => a.ratio - b.ratio)
  const normal = fallan.filter(p => !p.contraste), alto = fallan.filter(p => p.contraste)
  console.log(`Estados pintados: ${Object.keys(ESTADOS).length} × ${AMBIENTES.length} (390 y 1280 px, normal y «Alto contraste»).`)
  console.log(`Pares texto/fondo distintos: ${pares.filter(p => !p.contraste).length} normal, ${pares.filter(p => p.contraste).length} en alto contraste.`)
  console.log(`Fallan AA: ${normal.length} en modo normal, ${alto.length} en alto contraste.`)
  lista(fallan, p => `${p.ratio.toFixed(2)}:1 (mín. ${p.minimo}) ${p.texto} sobre ${p.fondo}${p.contraste ? ' [alto contraste]' : ''} · ${Math.round(p.fs * 10) / 10}px · «${p.muestra}» · ${p.ejemplo} · ${p.origen} · ${p.estado}`)
  console.log('  Los pares más justos que sí pasan: ' + pares.filter(p => p.ratio >= p.minimo - 0.005).sort((a, b) => a.ratio / a.minimo - b.ratio / b.minimo).slice(0, 5).map(p => `${p.ratio.toFixed(2)}:1 ${p.texto} sobre ${p.fondo}${p.grande ? ' (texto grande)' : ''}${p.contraste ? ' [alto contraste]' : ''} «${p.muestra.slice(0, 18)}»`).join(' · '))
  if (DETALLE) lista(pares.filter(p => p.contraste && p.ratio < 7).sort((a, b) => a.ratio - b.ratio), p => `[alto contraste, bajo 7:1] ${p.ratio.toFixed(2)}:1 ${p.texto} sobre ${p.fondo} «${p.muestra}» · ${p.ejemplo} · ${p.origen}`)
  const minC = pares.filter(p => p.contraste).reduce((a, p) => Math.min(a, p.ratio), 99)
  console.log(`Menor contraste en modo «Alto contraste»: ${minC.toFixed(2)}:1 (AAA pide 7:1 para texto normal).`)
  MEDIDAS.contraste = { pares: pares.length, fallanNormal: normal.length, fallanAlto: alto.length, peor: fallan[0]?.ratio ?? null, minimoEnAltoContraste: Math.round(minC * 100) / 100, bajo7EnAlto: pares.filter(p => p.contraste && p.ratio < 7).length }

  /* ---- 2 ---- */
  titulo('2. Tamaños: texto bajo 14 px y controles bajo 44 px (teléfono, 390 px)')
  const chicos = [...acum.chicos.values()].sort((a, b) => a.fs - b.fs)
  console.log(`Textos con menos de 14 px: ${chicos.length}`)
  lista(chicos, c => `${Math.round(c.fs * 10) / 10}px «${c.muestra}» · ${c.ejemplo} · ${c.origen} · ${c.estado}`)
  const toque = [...acum.toque.values()].sort((a, b) => a.alto - b.alto)
  const toqueCtl = toque.filter(t => !t.enLinea), toqueLinea = toque.filter(t => t.enLinea)
  console.log(`Controles con área de toque declarada bajo 44 px: ${toqueCtl.length} (más ${toqueLinea.length} enlaces dentro de un párrafo, exentos en WCAG 2.5.8)`)
  lista(toqueCtl, t => `alto ${t.alto}px${t.ancho !== null && t.ancho < 44 ? `, ancho ${t.ancho}px` : ''} «${t.muestra}» · ${t.ejemplo} · ${t.estado}`)
  if (DETALLE) lista(toqueLinea, t => `(en línea) alto ${t.alto}px «${t.muestra}» · ${t.ejemplo}`)
  MEDIDAS.tamanos = { textoBajo14: chicos.length, toqueBajo44: toqueCtl.length, enlacesEnLineaBajo44: toqueLinea.length }

  /* ---- 3 ---- */
  titulo('3. Semántica del HTML renderizado')
  const sem = [...acum.sem.values()]
  const porTipo = {}
  for (const s of sem) (porTipo[s.tipo] ||= []).push(s)
  console.log(`Hallazgos: ${sem.length}` + (sem.length ? ' → ' + Object.entries(porTipo).map(([k, v]) => `${k}: ${v.length}`).join(', ') : ''))
  lista(sem, s => `[${s.tipo}] ${s.detalle}`)
  if (DETALLE) for (const [k, v] of Object.entries(acum.encabezados)) console.log(`  ${k}: ${v.join(' | ')}`)
  console.log(`Regiones que anuncian cambios (aria-live / status / alert): ${[...acum.vivas].join(' · ') || 'ninguna'}`)
  // comprobaciones puntuales sobre los estados y las fuentes
  const fuente = f => readFileSync(join(SRC, f), 'utf8')
  const css = HOJAS.map(fuente).join('\n')
  const tiene = (doc, f) => elementos(doc, f).length > 0
  const docRes = docs['resultado: compra'], docGuia = docs['guía para postular'], docChat = docs['chat con Adi']
  const titRes = elementos(docRes, e => e.attrs.id === 'res-titulo')[0]
  const animaciones = (css.match(/animation(-name)?:|transition:/g) || []).length
  let trampa = null
  try { const f = await import(pathToFileURL(join(SRC, 'foco.js')).href); trampa = f.destinoTab } catch { /* todavía no existe */ }
  const pruebaTrampa = trampa ? [trampa(3, 2, false) === 0, trampa(3, 0, true) === 2, trampa(3, 1, false) === -1, trampa(3, 1, true) === -1, trampa(3, -1, false) === 0, trampa(3, -1, true) === 2, trampa(0, -1, false) === -1].every(Boolean) : false
  const puntuales = {
    'html lang="es" en las tres páginas': ['index.html', 'habita.html', 'municipio.html'].every(f => /<html lang="es"/.test(readFileSync(join(WEB, f), 'utf8'))),
    'el resultado recibe el foco al aparecer (#res-titulo con tabindex=-1 y foco en vecino.jsx)': Boolean(titRes && titRes.attrs.tabindex === '-1') && /res-titulo|refTitulo/.test(fuente('vecino.jsx')) && /refTitulo\.current\?\.focus|getElementById\('res-titulo'\)\?\.focus/.test(fuente('vecino.jsx')),
    'se anuncia «calculando» mientras se espera el resultado': /fase === 'cargando'[^\n]*role="status"|role="status"[^\n]*cargando|Calculando/.test(fuente('App.jsx')),
    'la guía es un diálogo modal con nombre': tiene(docGuia, e => e.attrs.role === 'dialog' && e.attrs['aria-modal'] === 'true' && e.attrs['aria-labelledby'] === 'guia-titulo'),
    'la guía atrapa el foco (Tab no sale de la hoja)': pruebaTrampa && /atraparFoco|destinoTab/.test(fuente('guia.jsx')),
    'el chat abierto es un diálogo con nombre': tiene(docChat, e => e.attrs.id === 'asistente' && ['dialog', 'complementary'].includes(e.attrs.role || 'complementary') && Boolean(e.attrs['aria-label'])),
    'el chat en teléfono atrapa el foco (allí tapa la página)': pruebaTrampa && /atraparFoco|destinoTab/.test(fuente('App.jsx')),
    'los mensajes del chat se anuncian (aria-live en #hilo)': tiene(docChat, e => e.attrs.id === 'hilo' && (e.attrs['aria-live'] === 'polite' || e.attrs.role === 'log')),
    'movimiento reducido: regla global que apaga animaciones y transiciones': /prefers-reduced-motion:\s*reduce\)\{\*,\*::before,\*::after\{animation:none!important;transition:none!important/.test(css),
    'movimiento reducido: los desplazamientos suaves de JS lo respetan': !/behavior: 'smooth'/.test(fuente('vecino.jsx') + fuente('App.jsx')) || /prefers-reduced-motion/.test(fuente('vecino.jsx') + fuente('App.jsx')),
    'zoom A+: los paneles fijos descuentan el zoom (variable --zoom)': /--zoom/.test(css) && /--zoom/.test(fuente('App.jsx')),
    'enlaces que abren otra pestaña lo avisan': acum.blank.size === 0,
  }
  for (const [k, v] of Object.entries(puntuales)) console.log(`  ${v ? 'sí' : 'NO'}  ${k}`)
  if (acum.blank.size) console.log(`       sin aviso de pestaña nueva: ${[...acum.blank].slice(0, 6).map(x => `«${x}»`).join(', ')}`)
  console.log(`  (${animaciones} declaraciones de animación o transición en el CSS)`)
  if (desconocidos.size) console.log(`  Aviso: el script no entiende ${[...desconocidos].join(', ')}; esas reglas no se aplicaron.`)
  MEDIDAS.semantica = { hallazgos: sem.length, porTipo: Object.fromEntries(Object.entries(porTipo).map(([k, v]) => [k, v.length])), puntualesOk: Object.values(puntuales).filter(Boolean).length, puntualesTotal: Object.keys(puntuales).length, puntuales }

  /* ---- 4 ---- */
  titulo('4. Nivel de lectura de lo que ve el vecino')
  const pantalla = [...bloques]
  const glos = Object.values(GLOSARIO).filter((_, i) => !['demanda', 'ep'].includes(Object.keys(GLOSARIO)[i])).map(g => g[1])
  const preg = m.datos.PREGUNTAS.flatMap(p => [p.t, p.a, p.por, p.mejorar?.a, p.mejorar?.por].filter(Boolean))
  const L = { pantallas: lectura(pantalla), preguntas: lectura(preg), glosario: lectura(glos) }
  for (const [k, v] of Object.entries(L)) console.log(`  ${k.padEnd(10)} ${v.frases} frases · ${v.palabrasPorFrase} palabras por frase · ${v.letrasPorPalabra} letras por palabra · INFLESZ ${v.inflesz} · frases de más de 25 palabras: ${v.frasesLargas} (${v.pctLargas} %) · la más larga: ${v.masLarga}`)
  console.log('  (INFLESZ: 40–55 algo difícil, 55–65 normal, 65–80 bastante fácil, más de 80 muy fácil)')
  const largas = [...new Set([...L.pantallas.ejemplosLargas, ...L.preguntas.ejemplosLargas, ...L.glosario.ejemplosLargas])]
  if (largas.length) { console.log('  Frases de más de 25 palabras:'); lista(largas, x => x) }
  const sig = siglas(pantalla, GLOSARIO)
  console.log('  Siglas en pantalla: ' + Object.entries(sig).sort((a, b) => b[1].veces - a[1].veces).map(([k, v]) => `${k} ×${v.veces} (${v.explicada})`).join(' · '))
  MEDIDAS.lectura = { ...Object.fromEntries(Object.entries(L).map(([k, v]) => [k, { frases: v.frases, palabrasPorFrase: v.palabrasPorFrase, inflesz: v.inflesz, frasesLargas: v.frasesLargas, masLarga: v.masLarga }])), siglasSinExplicar: Object.entries(sig).filter(([, v]) => v.explicada === 'NO').map(([k]) => k), siglasSoloGlosario: Object.entries(sig).filter(([, v]) => v.explicada.startsWith('solo')).map(([k]) => k) }

  /* ---- 5 ---- */
  titulo('5. Rendimiento')
  const b = bundles()
  if (!b) console.log('  Falta web/dist: corre «cd web && npm run build» y repite.')
  else {
    const kb = n => (n / 1024).toFixed(1) + ' kB'
    console.log('  Carga inicial de /habita (lo que baja un vecino antes de ver la página):')
    for (const f of b.carga) { const a = b.archivos.find(x => x.f === f); if (a) console.log(`    ${f.padEnd(38)} ${kb(a.raw).padStart(9)} · gzip ${kb(a.gzip).padStart(8)}`) }
    console.log(`    JS inicial ${kb(b.jsInicial.raw)} (gzip ${kb(b.jsInicial.gzip)}) · CSS inicial ${kb(b.cssInicial.raw)} (gzip ${kb(b.cssInicial.gzip)})`)
    console.log(`  Trozos que se piden después (import dinámico): ${b.dinamicos.length ? b.dinamicos.map(f => { const a = b.archivos.find(x => x.f === f); return `${f} ${a ? kb(a.raw) : ''}` }).join(', ') : 'ninguno'}`)
    console.log(`  Textos del panel del funcionario presentes en el JS inicial del vecino: ${b.marcasMuniEnInicial} de ${b.marcasMuni}`)
    console.log(`  Fuentes: ${b.fuentesExternas.length ? `Google Fonts por <link> (${b.bloqueaRender ? 'bloquea el primer pintado hasta que responde' : 'no bloquea'}; preconnect a fonts.gstatic.com: ${b.preconnectGstatic ? 'sí' : 'no'})` : 'ninguna externa'} · imágenes: solo SVG en línea`)
    MEDIDAS.bundles = { jsInicial: b.jsInicial, cssInicial: b.cssInicial, dinamicos: b.dinamicos.length, textosFuncionarioEnInicial: `${b.marcasMuniEnInicial}/${b.marcasMuni}`, fuenteBloqueaRender: b.bloqueaRender }
  }
  const u = cssSinUsar(reglas)
  console.log(`  CSS: ${u.clases} clases e ids en las hojas; ${u.sinUsar.length} no aparecen en ningún .jsx/.js (≈${u.bytesSinUsar} bytes); ${u.soloMuni} solo las usa municipio.jsx (≈${u.bytesSoloMuni} bytes que el vecino baja sin usar)`)
  if (u.sinUsar.length) console.log('    sin usar: ' + u.sinUsar.slice(0, DETALLE ? 999 : 30).join(' ') + (u.sinUsar.length > 30 && !DETALLE ? ' …' : ''))
  MEDIDAS.css = { clases: u.clases, sinUsar: u.sinUsar.length, bytesSinUsar: u.bytesSinUsar, soloMuni: u.soloMuni, bytesSoloMuni: u.bytesSoloMuni }
  if (servidor) {
    console.log('  Cabeceras que entrega server.py (pidiendo Accept-Encoding: gzip):')
    for (const c of servidor.cabeceras) console.log(`    ${c.ruta.padEnd(34)} ${String(c.bytes).padStart(7)} bytes en red · ${c.codificacion.padEnd(16)} · Cache-Control: ${c.cache}`)
    const enRed = servidor.cabeceras.filter(c => c.ruta !== '/api/comunas').reduce((a, c) => a + c.bytes, 0)
    console.log(`    Total en red para la primera visita a /habita (HTML + JS + CSS): ${(enRed / 1024).toFixed(1)} kB`)
    const q = servidor.chequeo
    console.log(`  /api/chequeo, ${q.n} peticiones seguidas: p50 ${q.p50} ms · p95 ${q.p95} ms · máx ${q.max} ms · ${q.bytesEnRed} bytes por respuesta (${q.codificacion})`)
    MEDIDAS.servidor = { primeraVisitaBytes: enRed, cabeceras: servidor.cabeceras.map(c => ({ ruta: c.ruta.replace(/-[\w-]{8}\./, '-*.'), bytes: c.bytes, codificacion: c.codificacion, cache: c.cache })), chequeo: q }
  } else console.log('  (sin servidor: no se midieron cabeceras ni /api/chequeo)')

  /* ---- 6 ---- */
  titulo('6. Hoja imprimible (@media print)')
  const papel = { ancho: 794, alto: 1123, print: true }
  const docPapel = pintar(m, ESTADOS['guía: mejora rural']), dePapel = estilos(docPapel, reglas, papel)
  const hoja = elementos(docPapel, e => e.clases.has('guia-hoja'))[0]
  const blanco = [255, 255, 255, 1], sinFondo = [], grises = []
  for (const el of elementos(hoja)) {
    const e = dePapel(el), propio = el.hijos.filter(h => h.texto !== undefined).map(h => h.texto).join('').trim()
    if (!propio || e.oculto) continue
    const r = contraste(e.color, blanco) // si la impresora no pinta fondos, queda el color del texto sobre papel blanco
    if (r < 4.5) sinFondo.push({ r, texto: propio.slice(0, 30), ejemplo: ruta(el), color: hex(e.color) })
    else if (r < 7) grises.push({ r, texto: propio.slice(0, 30), ejemplo: ruta(el), color: hex(e.color) })
  }
  const print = (fuente('guia.css').match(/@media print\{[\s\S]*$/) || [''])[0]
  const otrosVisibles = elementos(docPapel, e => e.padre?.tag === 'body' && !e.clases.has('guia-fondo')).filter(e => !dePapel(e).oculto).length
  const url = elementos(hoja, e => e.clases.has('guia-url'))[0], urlE = url ? dePapel(url) : null
  const imprimible = {
    'solo se imprime la hoja (el resto de la página se oculta)': otrosVisibles === 0,
    'la barra de botones no se imprime': elementos(docPapel, e => e.clases.has('guia-barra')).every(e => dePapel(e).oculto),
    'ningún texto depende de un color de fondo para leerse': sinFondo.length === 0,
    'la dirección de la ficha va escrita (no solo como enlace) y en 11 pt o más': Boolean(url) && textoDe(url).includes('.') && urlE.fs * 0.75 >= 11,
    'la dirección no se corta entre páginas ni se sale del margen': /\.guia-url\{[^}]*overflow-wrap:anywhere/.test(fuente('guia.css')) && /\.guia-url[^{]*\{[^}]*break-inside:avoid/.test(fuente('guia.css')),
    'títulos pegados a su contenido (break-after:avoid)': /h2\{[^}]*break-after:avoid/.test(fuente('guia.css')),
    'recomendaciones, pasos y casillas no se parten (break-inside:avoid)': ['guia-rec', 'guia-lista li', 'guia-pasos li'].every(s => new RegExp(`\\.${s}\\{[^}]*break-inside:avoid`).test(fuente('guia.css'))),
    'el aviso legal y las líneas de notas no se parten': /\.guia-aviso[^{]*\{[^}]*break-inside:avoid/.test(print + fuente('guia.css')) && /\.guia-pie[^{]*\{[^}]*break-inside:avoid/.test(print + fuente('guia.css')),
    'sin líneas huérfanas o viudas (orphans/widows)': /orphans:\s*[2-9]/.test(print) && /widows:\s*[2-9]/.test(print),
    'tamaño de página y márgenes declarados (@page)': /@page\{[^}]*margin/.test(print),
  }
  for (const [k, v] of Object.entries(imprimible)) console.log(`  ${v ? 'sí' : 'NO'}  ${k}`)
  if (sinFondo.length) lista(sinFondo, x => `sin fondo queda ${x.color} sobre blanco (${x.r.toFixed(2)}:1) «${x.texto}» · ${x.ejemplo}`)
  console.log(`  Textos en gris entre 4.5 y 7:1 sobre papel (una impresora láser de bajo tóner los deja pálidos): ${grises.length}` + (grises.length ? ` · p. ej. ${grises[0].color} «${grises[0].texto}»` : ''))
  if (urlE) console.log(`  Dirección de la ficha: «${textoDe(url)}» · ${(urlE.fs * 0.75).toFixed(1)} pt · ${textoDe(url).length} caracteres para copiar a mano`)
  MEDIDAS.imprimible = { ok: Object.values(imprimible).filter(Boolean).length, total: Object.keys(imprimible).length, textoQueDependeDelFondo: sinFondo.length, grisesPalidos: grises.length, largoUrl: url ? textoDe(url).length : null, detalle: imprimible }

  titulo('Resumen')
  console.log(JSON.stringify({ contraste: MEDIDAS.contraste, tamanos: MEDIDAS.tamanos, semantica: { hallazgos: MEDIDAS.semantica.hallazgos, puntuales: `${MEDIDAS.semantica.puntualesOk}/${MEDIDAS.semantica.puntualesTotal}` }, lectura: MEDIDAS.lectura, bundles: MEDIDAS.bundles, css: MEDIDAS.css, chequeo: MEDIDAS.servidor?.chequeo, imprimible: `${MEDIDAS.imprimible.ok}/${MEDIDAS.imprimible.total}` }, null, 1))
  console.log('\nNo lo puede medir un script (revisar en el navegador): orden real del foco con Tab, lectura con VoiceOver/TalkBack,\nA+ tres veces en un teléfono de 360 px, vista previa de impresión de la guía.')
  if (SALIDA_JSON) writeFileSync(SALIDA_JSON, JSON.stringify(MEDIDAS, null, 1))
}
main().then(() => AGENTE.destroy()).catch(e => { console.error('ERROR', e); process.exit(1) })
