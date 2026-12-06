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

// Un mismo comparador en el resultado y en la ficha: la evidencia no cambia entre usuarios.
export function Rutas({ evaluacion, vecino = false }) {
  const e = vecino ? paraVecino(evaluacion) : evaluacion, T = vecino ? VECINO : OFICINA
  if (!e) return null
  return (
    <div className="comparacion-rutas">
      <p><b>{e.resumen}</b></p>
      <p className="nota">{PREGUNTAS.filter(p => ['necesidad', 'sitio_familiar', 'prioridad'].includes(p.k))
        .filter(p => p.k !== 'sitio_familiar' || e.situacion.necesidad === 'independencia')
        .map(p => `${p.c}: ${valTxt(p, e.situacion) || T.sinDato}`).join(' · ')}</p>
      <div className="opciones-ruta">
        {e.rutas.map(r => (
          <article className={`opcion-ruta ${e.sugerida === r.id ? 'sugerida' : ''}`} key={r.id}>
            <span className="sello az">{e.sugerida === r.id ? T.sugerida : T.estados[r.estado]}</span>
            <h3>{r.nombre}</h3>
            <p>{r.motivo}</p>
            <details>
              <summary>{T.detalle}</summary>
              <ul>{r.pendientes.map(p => <li key={p}>{p}</li>)}</ul>
              {r.programas?.length > 0 && <p className="nota">{T.chequeo(r.programas.filter(p => p.status === 'cumple_requisitos_basicos').length, r.programas.length)}</p>}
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
  return <details><summary>Qué falta revisar todavía</summary><ul>{items.map(p => <li key={p}>{p}</li>)}</ul></details>
}
