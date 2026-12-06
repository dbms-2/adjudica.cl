import { paraVecino, PREGUNTAS, valTxt } from './datos.js'

// Las etiquetas también van dos veces: precisas para la oficina, en «tú» para la familia.
const OFICINA = {
  estados: { por_verificar: 'Por verificar', requiere_datos: 'Falta información', no_aplica: 'No corresponde a lo declarado' },
  sugerida: 'Primera opción para revisar', detalle: 'Qué falta verificar y fuentes', sinDato: 'Sin dato',
  chequeo: (si, total) => `Chequeo básico: ${si} de ${total} programas cumplen lo revisado. Esto no confirma acceso a esta ruta.`,
}
const VECINO = {
  estados: { por_verificar: 'La oficina debe revisarlo contigo', requiere_datos: 'Nos falta un dato', no_aplica: 'No va con lo que nos contaste' },
  sugerida: 'Te sugerimos partir por aquí', detalle: 'Qué falta revisar y dónde leer más', sinDato: 'No lo sabemos todavía',
  chequeo: (si, total) => `Con lo que nos contaste, cumples los requisitos básicos de ${si} de los ${total} subsidios de este camino. Eso no asegura que lo obtengas: la oficina tiene que revisarlo.`,
}

const ORDEN_ESTADO = { por_verificar: 0, requiere_datos: 1, no_aplica: 2 }

// Un mismo comparador en el resultado y en la ficha: la evidencia no cambia entre usuarios.
// La sugerida va primero y destacada; lo que no corresponde o no tiene datos queda atenuado.
// `situacion={false}` omite la línea de situación donde la pantalla ya muestra las respuestas.
// `vecino` cambia a los textos en «tú»; sin ella se ven los técnicos de la oficina.
export function Rutas({ evaluacion, situacion = true, vecino = false }) {
  const e = vecino ? paraVecino(evaluacion) : evaluacion, T = vecino ? VECINO : OFICINA
  if (!e) return null
  const peso = r => (e.sugerida === r.id ? -1 : ORDEN_ESTADO[r.estado] ?? 3)
  const rutas = [...e.rutas].sort((a, b) => peso(a) - peso(b))
  return (
    <div className="comparacion-rutas">
      <p><b>{e.resumen}</b></p>
      {situacion && <p className="nota">{PREGUNTAS.filter(p => ['necesidad', 'sitio_familiar', 'prioridad'].includes(p.k))
        .filter(p => p.k !== 'sitio_familiar' || e.situacion.necesidad === 'independencia')
        .map(p => `${p.c}: ${valTxt(p, e.situacion) || T.sinDato}`).join(' · ')}</p>}
      <div className="opciones-ruta">
        {rutas.map(r => {
          const sugerida = e.sugerida === r.id
          return (
            <article className={`opcion-ruta ${sugerida ? 'sugerida' : r.estado === 'por_verificar' ? '' : 'atenuada'}`} key={r.id}>
              <span className={`sello ${sugerida || r.estado === 'por_verificar' ? 'az' : ''}`}>{sugerida ? T.sugerida : T.estados[r.estado]}</span>
              <h3>{r.nombre}</h3>
              <p>{r.motivo}</p>
              <details>
                <summary>{T.detalle}</summary>
                <ul>{r.pendientes.map(p => <li key={p}>{p}</li>)}</ul>
                {r.programas?.length > 0 && <p className="nota">{T.chequeo(r.programas.filter(p => p.status === 'cumple_requisitos_basicos').length, r.programas.length)}</p>}
                <ul>{r.fuentes.map(f => <li key={f.url}><a href={f.url} target="_blank" rel="noopener noreferrer">{f.titulo}</a> <small>Consultada: {f.consultada}</small></li>)}</ul>
              </details>
            </article>
          )
        })}
      </div>
      <p className="aviso">{e.aviso}</p>
    </div>
  )
}

export function Pendientes({ items }) {
  if (!items?.length) return null
  return <details><summary>Qué falta revisar todavía</summary><ul>{items.map(p => <li key={p}>{p}</li>)}</ul></details>
}
