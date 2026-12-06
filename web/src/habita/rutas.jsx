import { preguntasPara, valTxt } from './datos.js'

const ESTADOS = { por_verificar: 'Por verificar', requiere_datos: 'Falta información', no_aplica: 'Para otra necesidad' }

function TarjetaRuta({ r, sugerida }) {
  return <article className={`opcion-ruta ${sugerida === r.id ? 'sugerida' : ''}`}>
    <span className="sello az">{sugerida === r.id ? 'Primera opción para revisar' : ESTADOS[r.estado]}</span>
    <h3>{r.nombre}</h3>
    {r.programa && <p className="nota">{r.programa}</p>}
    <p>{r.motivo}</p>
    {r.aviso_llamado && <p className="nota">{r.aviso_llamado}</p>}
    <details>
      <summary>Qué falta verificar y fuentes</summary>
      {r.aviso_requisitos && <p>{r.aviso_requisitos}</p>}
      <ul>{r.pendientes.map(p => <li key={p}>{p}</li>)}</ul>
      {r.modalidades && <><b>Modalidades que puede evaluar la oficina</b><ul>{r.modalidades.map(m => <li key={m.id}><b>{m.nombre}:</b> {m.condicion}</li>)}</ul></>}
      {r.opcion_constructiva && <p>{r.opcion_constructiva}</p>}
      {r.programas?.length > 0 && <p className="nota">Chequeo básico: {r.programas.filter(p => p.status === 'cumple_requisitos_basicos').length} de {r.programas.length} programas cumplen lo revisado. Esto no confirma acceso a esta ruta.</p>}
      <ul>{r.fuentes.map(f => <li key={f.url}><a href={f.url} target="_blank" rel="noopener noreferrer">{f.titulo}</a> <small>Consultada: {f.consultada}</small></li>)}</ul>
    </details>
  </article>
}

// El expediente y la familia muestran la misma evidencia. Como máximo tres tarjetas iniciales.
export function Rutas({ evaluacion: e }) {
  if (!e) return null
  const ids = e.destacadas ?? e.rutas.map(r => r.id)
  const destacadas = ids.map(id => e.rutas.find(r => r.id === id)).filter(Boolean)
  const otras = e.rutas.filter(r => !ids.includes(r.id))
  return <div className="comparacion-rutas">
    <p><b>{e.resumen}</b></p>
    <p className="nota">{preguntasPara(e.situacion).filter(p => ['necesidad', 'tipo_mejora', 'sitio_familiar', 'prioridad'].includes(p.k))
      .map(p => `${p.c}: ${valTxt(p, e.situacion) || 'Sin dato'}`).join(' · ')}</p>
    <div className="opciones-ruta">{destacadas.map(r => <TarjetaRuta key={r.id} r={r} sugerida={e.sugerida} />)}</div>
    {otras.length > 0 && <details className="evaluacion"><summary>Ver otras alternativas y cuándo corresponden ({otras.length})</summary>
      <div className="opciones-ruta">{otras.map(r => <TarjetaRuta key={r.id} r={r} sugerida={e.sugerida} />)}</div>
    </details>}
    <p className="aviso">{e.aviso}</p>
  </div>
}

export function Pendientes({ items }) {
  if (!items?.length) return null
  return <details><summary>Verificaciones aún pendientes</summary><ul>{items.map(p => <li key={p}>{p}</li>)}</ul></details>
}
