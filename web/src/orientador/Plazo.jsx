import { fcorta, fmt, ms } from './util.js'

export function Cita({ f }) {
  return (
    <div className="cita">
      <q>{f.quote}</q>
      <span className="ref">
        {f.doc} · {f.article} · versión {f.version} ·{' '}
        <a href={f.url} target="_blank" rel="noopener">ver en la fuente</a>
      </span>
    </div>
  )
}

const lado = x => (x < 11 ? ' izq' : x > 89 ? ' der' : '')

function LineaTiempo({ p }) {
  const ini = ms(p.emision), hoy = ms(p.hoy), ultimo = ms(p.hitos[p.hitos.length - 1].fecha)
  const fin = Math.max(hoy, ultimo) + (p.hitos.length === 1 ? (ultimo - ini) * 0.25 : 0)
  const pos = t => ((t - ini) / (fin - ini)) * 100

  let previo = 0
  const tramos = p.hitos.map((h, i) => {
    const x = pos(ms(h.fecha))
    const clase = i === 0 ? 't-vigencia' : h.condicional || h.clave === 'tope' ? 't-posible' : 't-extra'
    const tramo = { clase, izquierda: previo, ancho: x - previo, regla: h.regla, texto: h.tramo }
    previo = x
    return tramo
  })

  let antes = -99, bajo = false
  const marcas = [
    { fecha: p.emision, etiqueta: p.fecha_base, pasado: false, x: 0 },
    ...p.hitos.map(h => ({ ...h, x: pos(ms(h.fecha)) })),
  ].map(h => {
    bajo = h.x - antes < 19 && !bajo
    antes = h.x
    return { ...h, baja: bajo }
  })

  const xh = pos(hoy)
  return (
    <div className="hoja linea-caja" style={{ marginTop: 14 }}>
      <div className="linea" role="img" aria-label={`Línea de tiempo: ${p.resumen}`}>
        <div className={`hoy${lado(xh)}`} style={{ left: `${xh}%` }}>Hoy<br />{fcorta(p.hoy)}</div>
        <div className="pista">
          {tramos.map((t, i) => (
            <div key={i} className={`tramo ${t.clase}`} style={{ left: `${t.izquierda}%`, width: `${t.ancho}%` }}
              title={t.regla}>{t.texto}</div>
          ))}
          {previo < 99.5 && (
            <div className={`tramo ${hoy > ultimo ? 't-fuera' : ''}`}
              style={{ left: `${previo}%`, width: `${100 - previo}%`, border: 0 }}>
              {hoy > ultimo ? 'Fuera de todo plazo' : ''}
            </div>
          )}
        </div>
        {marcas.map((h, i) => (
          <div key={i} className={`hito${lado(h.x)}${h.baja ? ' baja' : ''}${h.pasado ? ' pasado' : ''}`}
            style={{ left: `${h.x}%` }}>
            <b>{fcorta(h.fecha)}</b><span>{h.etiqueta}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

const MOMENTOS = vencido => ({
  ahora: ['', vencido ? 'Hoy' : 'Al vencer'],
  mas_adelante: ['no', 'Más adelante'],
  ya_paso: ['no', 'Ya pasó'],
})

// Resultado del paso 3: veredicto, línea de tiempo, pasos, opciones y citas de cada plazo.
export default function Plazo({ p, onFicha }) {
  const d = p.dias_restantes, aprox = p.precision === 'mes', vencido = p.estado === 'vencido'
  const titulo = vencido ? `Venció el ${p.vencimiento_texto}` : `Vence el ${p.vencimiento_texto}`
  const momentos = MOMENTOS(vencido)
  return (
    <>
      <div className={`hoja veredicto ${p.estado}`}>
        <div>
          <span className="timbre">{p.estado_texto}</span>
          <h3>{aprox ? p.resumen.split(':')[0].split(',')[0] + '.' : titulo}</h3>
          <p>
            {p.nombre} · {p.fecha_base.toLowerCase()}: <b>{p.emision_texto}</b>.
            {aprox ? ' Solo se indicó el mes: las fechas se cuentan desde el día 1. Revisa el día exacto en el documento.' : ''}
          </p>
        </div>
        <div className="dias">
          <b>{p.incierto ? '?' : (aprox ? '≈' : '') + fmt(Math.abs(d))}</b>
          <span>{p.incierto ? 'falta el día exacto' : d < 0 ? 'días desde que venció' : 'días restantes'}</span>
        </div>
      </div>
      <LineaTiempo p={p} />
      <div className="duo" style={{ marginTop: 14 }}>
        <div className="hoja">
          <h4>Pasos siguientes</h4>
          <ol>{p.pasos.map((x, i) => <li key={i}>{x}</li>)}</ol>
        </div>
        <div className="hoja">
          <h4>{vencido ? 'Qué se puede pedir' : 'Si llega a vencer, qué se puede pedir'}</h4>
          {p.opciones.map((o, i) => {
            const [cls, txt] = momentos[o.momento]
            return (
              <div key={i} className={`opcion ${cls}`}>
                <b>{o.titulo}</b><span className="timbre">{txt}</span><br />
                {o.texto}{' '}
                <span className="ref" style={{ fontFamily: 'var(--mono)', fontSize: 11.5 }}>{o.fuente.article}</span>
              </div>
            )
          })}
        </div>
      </div>
      {p.fuentes.map((f, i) => <Cita key={i} f={f} />)}
      <p className="nota" style={{ marginTop: 12 }}>{p.aviso} {p.nota_umbral}</p>
      <div className="acciones">
        <button type="button" className="btn-ficha" onClick={onFicha}>Imprimir ficha para el vecino</button>
        <span className="nota" style={{ margin: 0 }}>Reglas leídas el {p.reglas_leidas_el} en motor/plazos.json</span>
      </div>
    </>
  )
}
