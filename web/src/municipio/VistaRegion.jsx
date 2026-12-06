import { dec, fmt, t } from './util.js'

function columnasRegion(meta) {
  return [
    { k: 'comuna', t: 'Comuna', v: c => c.comuna, texto: true },
    { k: 'hogares_censo', t: 'Hogares', v: c => c.hogares_censo, f: fmt },
    { k: 'deficit', t: 'Hogares en déficit', v: c => c.deficit, f: fmt },
    ...meta.indicadores.map(i => ({ k: i.id, t: i.corto + (i.unidad ? ' (%)' : ''), v: c => c.indicadores[i.id], f: v => dec(v), ind: i })),
    { k: 'ds49', t: 'Con perfil DS 49', v: c => c.ds49, f: fmt },
    { k: 'ds27', t: 'Con perfil DS 27', v: c => c.ds27, f: fmt },
    { k: 'urgentes', t: 'Alertas urgentes', v: c => c.urgentes, f: fmt },
  ]
}

export default function VistaRegion({ datos, meta, indice, orden, setOrden, onIrAComuna, visible }) {
  const cols = columnasRegion(meta)
  const col = cols.find(c => c.k === orden.clave) || cols[1]
  const filas = [...indice.comunas].sort((a, b) => {
    const x = col.v(a), y = col.v(b)
    if (x == null) return 1
    if (y == null) return -1
    return (col.texto ? String(x).localeCompare(y, 'es') : x - y) * (orden.desc ? -1 : 1)
  })
  const max = col.texto ? 0 : Math.max(...indice.comunas.map(c => col.v(c) ?? 0))
  const medianaDe = c => {
    if (c.texto) return ''
    if (c.ind) return c.f(meta.medianas[c.k])
    const s = indice.comunas.map(c.v).sort((a, b) => a - b)
    return c.f(Math.round((s[25] + s[26]) / 2))
  }
  const pos = filas.findIndex(c => c.cut === datos.cut) + 1

  return (
    <div className="vista" id="vista-region" hidden={!visible}>
      <div>
        <h1>Las 52 comunas de la Región Metropolitana</h1>
        <p className="sub">
          Pulsa el título de una columna para ordenar; pulsa de nuevo para invertir el orden. El nombre de la comuna abre su panel.
        </p>
      </div>
      <p className="nota" id="reg-estado" role="status" style={{ margin: 0 }}>
        {`Ordenado por «${col.t}», de ${col.texto ? (orden.desc ? 'la Z a la A' : 'la A a la Z') : orden.desc ? 'mayor a menor' : 'menor a mayor'}. ${datos.comuna} está en el lugar ${pos} de ${filas.length}.${col.ind ? ' En este indicador, ' + (col.ind.mejor === 'bajo' ? 'más bajo es mejor.' : 'más alto es mejor.') : ''}`}
      </p>
      <div className="tabla libre" tabIndex={0} role="region" aria-label="Ranking de comunas" style={{ overflowX: 'auto' }}>
        <table id="region-tabla">
          <thead>
            <tr>
              <th scope="col" className="n">N.º</th>
              {cols.map(c => (
                <th scope="col" key={c.k} className={c.texto ? '' : 'n'} aria-sort={c.k === col.k ? (orden.desc ? 'descending' : 'ascending') : undefined}>
                  <button
                    type="button"
                    className="orden"
                    data-k={c.k}
                    title={`Ordenar por ${c.t}`}
                    onClick={() => setOrden({ clave: c.k, desc: orden.clave === c.k ? !orden.desc : c.k !== 'comuna' })}
                  >
                    {t(c.t)}
                    <span aria-hidden="true">{c.k === col.k ? (orden.desc ? '▼' : '▲') : ''}</span>
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <tr className="mediana">
              <td></td>
              {cols.map(c => (
                <td key={c.k} className={c.texto ? '' : 'n'}>{c.texto ? 'Mediana regional' : medianaDe(c)}</td>
              ))}
            </tr>
            {filas.map((c, n) => (
              <tr key={c.cut} className={c.cut === datos.cut ? 'propia' : ''}>
                <td className="n">{n + 1}</td>
                {cols.map(k =>
                  k.texto ? (
                    <td key={k.k}>
                      <button type="button" className="ir" data-cut={c.cut} onClick={() => onIrAComuna(c.cut)}>{t(c.comuna)}</button>
                      {c.cut === datos.cut ? ' (mi comuna)' : ''}
                    </td>
                  ) : (
                    <td
                      key={k.k}
                      className={`n${k.k === col.k ? ' ord' : ''}`}
                      style={k.k === col.k && max ? { '--w': `${(((k.v(c) ?? 0) / max) * 100).toFixed(1)}%` } : undefined}
                    >
                      {k.v(c) == null ? 's/d' : k.f(k.v(c))}
                    </td>
                  ),
                )}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
