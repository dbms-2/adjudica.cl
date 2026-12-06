import { fechaLarga, llamadosDe, NOMBRE_RUTA, paraVecino, preguntasPara, textoCierre, valTxt } from './datos.js'

// Las etiquetas también van dos veces: precisas para la oficina, en «tú» para la familia.
const OFICINA = {
  estados: { por_verificar: 'Por verificar', requiere_datos: 'Falta información', no_aplica: 'Para otra necesidad' },
  sugerida: 'Primera opción para revisar', detalle: 'Qué falta verificar y fuentes', sinDato: 'Sin dato',
  modalidades: 'Modalidades que puede evaluar la oficina', otras: n => `Ver otras alternativas y cuándo corresponden (${n})`,
  chequeo: (si, total) => `Chequeo básico: ${si} de ${total} programas cumplen lo revisado. Esto no confirma acceso a esta ruta.`,
  sinLlamado: 'Hoy no hay un llamado abierto para esta ruta.', verLlamado: 'Ver el llamado en la fuente oficial', queEs: '',
}
// Texto solo para lectores de pantalla en los enlaces que abren otra pestaña.
export const OtraPestana = () => <span className="solo-lector"> (se abre en otra pestaña)</span>
const VECINO = {
  estados: { por_verificar: 'La oficina debe revisarlo contigo', requiere_datos: 'Nos falta un dato', no_aplica: 'No va con lo que nos contaste' },
  sugerida: 'Te sugerimos partir por aquí', detalle: 'Qué falta revisar y dónde leer más', sinDato: 'No lo sabemos todavía',
  modalidades: 'Formas de construir que puede revisar la oficina', otras: n => `Ver otros caminos y para quién son (${n})`,
  chequeo: (si, total) => `Con lo que nos contaste, cumples los requisitos básicos de ${si} de los ${total} subsidios de este camino. Eso no asegura que lo obtengas: la oficina tiene que revisarlo.`,
  sinLlamado: 'Hoy no hay un llamado abierto para este camino; pregunta en la oficina cuándo abre.', verLlamado: 'Ver el llamado en la página oficial',
  queEs: 'Un llamado es el período en que se puede postular.',
}

const ORDEN_ESTADO = { por_verificar: 0, requiere_datos: 1, no_aplica: 2 }
const SITUACION = ['necesidad', 'tipo_mejora', 'sitio_familiar', 'zona', 'prioridad']

// Llamados abiertos hoy para una ruta: qué llamado es, cuándo cierra y dónde leerlo. El aviso se reconoce por
// su título y su ícono, no solo por el color. Sin llamados no se dibuja nada.
export function Llamados({ items, verLlamado = OFICINA.verLlamado, queEs = '' }) {
  if (!items?.length) return null
  return (
    <div className="llamados">
      {items.map(l => (
        <div className="llamado" role="note" key={l.nombre + l.cierra}>
          <p className="llamado-titulo"><strong>Llamado abierto:</strong> {l.nombre}{/[.!?]$/.test(l.nombre) ? '' : '.'}</p>
          <p className="llamado-cierre">{textoCierre(l.cierra, l.dias)}.</p>
          {queEs && <p className="llamado-detalle">{queEs}</p>}
          {l.alcance && <p className="llamado-detalle"><b>Para quién:</b> {l.alcance}</p>}
          {l.nota && <p className="llamado-detalle">{l.nota}</p>}
          {(l.url || l.consultada) && (
            <p className="llamado-fuente">
              {l.url && <a href={l.url} target="_blank" rel="noopener noreferrer">{verLlamado}<OtraPestana /></a>}
              {l.consultada && <small>Consultado el {fechaLarga(l.consultada)}</small>}
            </p>
          )}
        </div>
      ))}
    </div>
  )
}

// Una alternativa: estado, programa, motivo, llamados abiertos y, a pedido, lo pendiente, las modalidades y las fuentes.
// La sugerida va destacada; lo que no corresponde o no tiene datos queda atenuado.
function TarjetaRuta({ r, e, T, vecino, llamados }) {
  const sugerida = e.sugerida === r.id
  const abiertos = llamadosDe(llamados, r.id)
  const hayLlamados = Boolean(llamados) && typeof llamados === 'object'
  return (
    <article className={`opcion-ruta ${sugerida ? 'sugerida' : r.estado === 'por_verificar' ? '' : 'atenuada'}`}>
      <span className={`sello ${sugerida || r.estado === 'por_verificar' ? 'az' : ''}`}>{sugerida ? T.sugerida : T.estados[r.estado] || r.estado}</span>
      <h3>{r.nombre || NOMBRE_RUTA[r.id]?.[vecino ? 0 : 1] || r.id}</h3>
      {r.programa && <p className="nota">{r.programa}</p>}
      <p>{r.motivo}</p>
      <Llamados items={abiertos} verLlamado={T.verLlamado} queEs={T.queEs} />
      {sugerida && hayLlamados && !abiertos.length && <p className="sin-llamado">{T.sinLlamado}</p>}
      {/* El aviso fijo del catálogo no se repite si hoy sí hay un llamado abierto para esta alternativa. */}
      {r.aviso_llamado && !abiertos.length && <p className="nota">{r.aviso_llamado}</p>}
      <details>
        <summary>{T.detalle}</summary>
        {r.aviso_requisitos && !vecino && <p>{r.aviso_requisitos}</p>}
        <ul>{(r.pendientes || []).map(p => <li key={p}>{p}</li>)}</ul>
        {r.modalidades && <><b>{T.modalidades}</b><ul>{r.modalidades.map(m => <li key={m.id}><b>{m.nombre}:</b> {m.condicion}</li>)}</ul></>}
        {r.opcion_constructiva && <p>{r.opcion_constructiva}</p>}
        {r.programas?.length > 0 && <p className="nota">{T.chequeo(r.programas.filter(p => p.status === 'cumple_requisitos_basicos').length, r.programas.length)}</p>}
        <ul>{(r.fuentes || []).map(f => <li key={f.url}><a href={f.url} target="_blank" rel="noopener noreferrer">{f.titulo}<OtraPestana /></a> <small>Consultada: {f.consultada}</small></li>)}</ul>
      </details>
    </article>
  )
}

// Un mismo comparador en el resultado y en la ficha: la evidencia no cambia entre usuarios.
// Con el catálogo ampliado se muestran primero las alternativas `destacadas` (la sugerida y, como máximo, dos más)
// y el resto queda en un desplegable. Un expediente anterior no trae `destacadas`: se ven todas sus rutas,
// con la sugerida primero.
// `situacion={false}` omite la línea de situación donde la pantalla ya muestra las respuestas.
// `vecino` cambia a los textos en «tú»; sin ella se ven los técnicos de la oficina.
// `llamados` son los llamados abiertos hoy por ruta (raíz de la respuesta del chequeo). Si no viene —respuesta o
// expediente antiguo— no se dice nada sobre llamados; si viene y la sugerida no tiene ninguno, se avisa con calma.
export function Rutas({ evaluacion, situacion = true, vecino = false, llamados }) {
  const e = vecino ? paraVecino(evaluacion) : evaluacion, T = vecino ? VECINO : OFICINA
  if (!e) return null
  const peso = r => (e.sugerida === r.id ? -1 : ORDEN_ESTADO[r.estado] ?? 3)
  const todas = e.rutas || []
  const ids = Array.isArray(e.destacadas) ? e.destacadas : null
  const rutas = ids ? ids.map(id => todas.find(r => r.id === id)).filter(Boolean) : [...todas].sort((a, b) => peso(a) - peso(b))
  const otras = ids ? todas.filter(r => !ids.includes(r.id)).sort((a, b) => peso(a) - peso(b)) : []
  // Un expediente antiguo no trae la zona ni el tipo de mejora: se omiten en vez de mostrar «sin dato» por algo
  // que no se preguntó.
  const s = e.situacion || {}
  const datos = preguntasPara(s).filter(p => SITUACION.includes(p.k) && (!['zona', 'tipo_mejora'].includes(p.k) || s[p.k] !== undefined))
  // Con la sugerida arriba y tres caminos más, los tres van en una fila si hay ancho (clase `tres`).
  const resto = rutas.filter(r => r.id !== e.sugerida).length
  const tarjeta = r => <TarjetaRuta key={r.id} r={r} e={e} T={T} vecino={vecino} llamados={llamados} />
  return (
    <div className="comparacion-rutas">
      <p><b>{e.resumen}</b></p>
      {situacion && <p className="nota">{datos.map(p => `${p.c}: ${valTxt(p, s) || T.sinDato}`).join(' · ')}</p>}
      <div className={'opciones-ruta' + (resto === 3 && resto < rutas.length ? ' tres' : '')}>{rutas.map(tarjeta)}</div>
      {otras.length > 0 && <details className="evaluacion otras-rutas"><summary>{T.otras(otras.length)}</summary>
        <div className="opciones-ruta">{otras.map(tarjeta)}</div>
      </details>}
      <p className="aviso">{e.aviso}</p>
    </div>
  )
}

export function Pendientes({ items }) {
  if (!items?.length) return null
  return <details><summary>Qué falta revisar todavía</summary><ul>{items.map(p => <li key={p}>{p}</li>)}</ul></details>
}
