import { PREGUNTAS, valTxt } from './datos.js'

const ESTADOS = { por_verificar: 'Por verificar', requiere_datos: 'Falta información', no_aplica: 'No corresponde a lo declarado' }

// Un mismo comparador en el resultado y en la ficha: la evidencia no cambia entre usuarios.
export function Rutas({ evaluacion: e }) {
  if (!e) return null
  return (
    <div className="comparacion-rutas">
      <p><b>{e.resumen}</b></p>
      <p className="nota">{PREGUNTAS.filter(p => ['necesidad', 'sitio_familiar', 'prioridad'].includes(p.k))
        .filter(p => p.k !== 'sitio_familiar' || e.situacion.necesidad === 'independencia')
        .map(p => `${p.c}: ${valTxt(p, e.situacion) || 'Sin dato'}`).join(' · ')}</p>
      <div className="opciones-ruta">
        {e.rutas.map(r => (
          <article className={`opcion-ruta ${e.sugerida === r.id ? 'sugerida' : ''}`} key={r.id}>
            <span className="sello az">{e.sugerida === r.id ? 'Primera opción para revisar' : ESTADOS[r.estado]}</span>
            <h3>{r.nombre}</h3>
            <p>{r.motivo}</p>
            <details>
              <summary>Qué falta verificar y fuentes</summary>
              <ul>{r.pendientes.map(p => <li key={p}>{p}</li>)}</ul>
              {r.programas?.length > 0 && <p className="nota">Chequeo básico: {r.programas.filter(p => p.status === 'cumple_requisitos_basicos').length} de {r.programas.length} programas cumplen lo revisado. Esto no confirma acceso a esta ruta.</p>}
              <ul>{r.fuentes.map(f => <li key={f.url}><a href={f.url} target="_blank" rel="noopener noreferrer">{f.titulo}</a> <small>Consultada: {f.consultada}</small></li>)}</ul>
            </details>
          </article>
        ))}
      </div>
      <p className="aviso">{e.aviso}</p>
    </div>
  )
}

export function Pendientes({ items }) {
  if (!items?.length) return null
  return <details><summary>Verificaciones aún pendientes</summary><ul>{items.map(p => <li key={p}>{p}</li>)}</ul></details>
}
