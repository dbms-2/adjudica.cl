import { PREGUNTAS, valTxt } from './datos.js'

const ESTADOS = { por_verificar: 'Por verificar', requiere_datos: 'Falta información', no_aplica: 'No corresponde a lo declarado' }

const ORDEN_ESTADO = { por_verificar: 0, requiere_datos: 1, no_aplica: 2 }

// Un mismo comparador en el resultado y en la ficha: la evidencia no cambia entre usuarios.
// La sugerida va primero y destacada; lo que no corresponde o no tiene datos queda atenuado.
// `situacion={false}` omite la línea de situación donde la pantalla ya muestra las respuestas.
export function Rutas({ evaluacion: e, situacion = true }) {
  if (!e) return null
  const peso = r => (e.sugerida === r.id ? -1 : ORDEN_ESTADO[r.estado] ?? 3)
  const rutas = [...e.rutas].sort((a, b) => peso(a) - peso(b))
  return (
    <div className="comparacion-rutas">
      <p><b>{e.resumen}</b></p>
      {situacion && <p className="nota">{PREGUNTAS.filter(p => ['necesidad', 'sitio_familiar', 'prioridad'].includes(p.k))
        .filter(p => p.k !== 'sitio_familiar' || e.situacion.necesidad === 'independencia')
        .map(p => `${p.c}: ${valTxt(p, e.situacion) || 'Sin dato'}`).join(' · ')}</p>}
      <div className="opciones-ruta">
        {rutas.map(r => {
          const sugerida = e.sugerida === r.id
          return (
            <article className={`opcion-ruta ${sugerida ? 'sugerida' : r.estado === 'por_verificar' ? '' : 'atenuada'}`} key={r.id}>
              <span className={`sello ${sugerida || r.estado === 'por_verificar' ? 'az' : ''}`}>{sugerida ? 'Primera opción para revisar' : ESTADOS[r.estado]}</span>
              <h3>{r.nombre}</h3>
              <p>{r.motivo}</p>
              <details>
                <summary>Qué falta verificar y fuentes</summary>
                <ul>{r.pendientes.map(p => <li key={p}>{p}</li>)}</ul>
                {r.programas?.length > 0 && <p className="nota">Chequeo básico: {r.programas.filter(p => p.status === 'cumple_requisitos_basicos').length} de {r.programas.length} programas cumplen lo revisado. Esto no confirma acceso a esta ruta.</p>}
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
  return <details><summary>Verificaciones aún pendientes</summary><ul>{items.map(p => <li key={p}>{p}</li>)}</ul></details>
}
