import { useRef } from 'react'
import { fmt, peor, t, valorInd } from './util.js'

const ESTILO_TH = {
  position: 'static',
  textTransform: 'none',
  letterSpacing: 0,
  fontFamily: 'var(--sans)',
  fontSize: 14,
  color: 'var(--tinta)',
  borderBottom: '1px solid var(--linea)',
}

// celdas: [[texto, esPeorQueLaMediana], …], una por comuna (la primera es la propia)
const Fila = ({ nombre, celdas, mediana }) => (
  <tr>
    <th scope="row" style={ESTILO_TH}>{nombre}</th>
    {celdas.map((x, n) => (
      <td key={n} className={`n${n ? '' : ' propia'}${x[1] ? ' peor' : ''}`} title={x[1] ? 'Peor que la mediana regional' : undefined}>
        {x[0]}
        {x[1] ? <span style={{ position: 'absolute', left: -999 }}> (peor que la mediana)</span> : null}
      </td>
    ))}
    <td className="n">{mediana}</td>
  </tr>
)

export default function VistaComparar({ datos, meta, indice, porCut, comparadas, setComparadas, visible }) {
  const agregar = useRef(null)
  const propia = porCut[datos.cut]
  const otras = comparadas.map(c => porCut[c])
  const todas = [propia, ...otras]
  const lleno = comparadas.length >= 3
  const med = k => {
    const s = indice.comunas.map(c => c[k]).sort((a, b) => a - b), n = s.length
    return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2
  }

  return (
    <div className="vista" id="vista-comparar" hidden={!visible}>
      <div>
        <h1 id="cmp-titulo">{`${datos.comuna} frente a otras comunas`}</h1>
        <p className="sub">
          Elige hasta 3 comunas. Por defecto aparecen las 3 más parecidas en número de hogares y en porcentaje de déficit habitacional.
        </p>
      </div>
      <div className="selector">
        <span id="cmp-chips" className="selector">
          <span className="chip propia">{t(propia.comuna)}</span>
          {otras.map(c => (
            <span className="chip" key={c.cut}>
              {t(c.comuna)}
              <button
                type="button"
                data-q={c.cut}
                aria-label={`Quitar ${c.comuna} de la comparación`}
                onClick={() => {
                  setComparadas(comparadas.filter(x => x !== c.cut))
                  agregar.current.focus()
                }}
              >
                Quitar
              </button>
            </span>
          ))}
        </span>
        <label htmlFor="cmp-add" className="nota">Agregar comuna</label>
        <select
          id="cmp-add"
          ref={agregar}
          value=""
          disabled={lleno}
          onChange={e => {
            const c = e.target.value
            if (c && comparadas.length < 3) {
              setComparadas([...comparadas, c])
              agregar.current.focus()
            }
          }}
        >
          <option value="">{lleno ? 'Quita una para agregar otra' : 'Elegir comuna…'}</option>
          {indice.comunas
            .filter(c => c.cut !== datos.cut && !comparadas.includes(c.cut))
            .map(c => (
              <option key={c.cut} value={c.cut}>{t(c.comuna)}</option>
            ))}
        </select>
        <button type="button" className="ghost" id="cmp-reset" onClick={() => setComparadas([...datos.parecidas])}>
          Volver a las más parecidas
        </button>
      </div>
      <p className="nota" id="cmp-estado" role="status" style={{ margin: 0 }}>
        {`Comparando ${propia.comuna} con ${otras.length ? otras.map(c => c.comuna).join(', ') : 'ninguna comuna'}${comparadas.join() === datos.parecidas.join() ? ' (las más parecidas)' : ''}.`}
      </p>
      <section aria-labelledby="h-graf">
        <h2 id="h-graf">Indicadores clave</h2>
        <div className="graficos" id="cmp-graficos">
          {meta.indicadores
            .filter(i => i.clave)
            .map(ind => {
              const mediana = meta.medianas[ind.id]
              const tope = Math.max(mediana, ...todas.map(c => c.indicadores[ind.id] ?? 0)) * 1.05 || 1
              return (
                <div className="graf" key={ind.id}>
                  <h3>
                    {t(ind.corto)}
                    <small>{ind.mejor === 'bajo' ? 'más bajo es mejor' : 'más alto es mejor'}</small>
                  </h3>
                  {todas.map((c, n) => {
                    const v = c.indicadores[ind.id]
                    return (
                      <div className={`b${n ? '' : ' propia'}`} key={c.cut}>
                        <span className="bn">{t(c.comuna)}</span>
                        <span className="bt">
                          <i style={{ width: `${v == null ? 0 : ((v / tope) * 100).toFixed(1)}%` }}></i>
                          <u style={{ left: `${((mediana / tope) * 100).toFixed(1)}%` }}></u>
                        </span>
                        <span className="bv">{valorInd(ind, v)}</span>
                      </div>
                    )
                  })}
                  <p className="pie">mediana regional: {valorInd(ind, mediana)}</p>
                  <p className="nota" style={{ margin: '4px 0 0' }}>{t(ind.nombre)}. {t(ind.fuente)}.</p>
                </div>
              )
            })}
        </div>
      </section>
      <section aria-labelledby="h-cmp">
        <h2 id="h-cmp">Todos los indicadores</h2>
        <div className="tabla libre" tabIndex={0} role="region" aria-labelledby="h-cmp" style={{ overflowX: 'auto' }}>
          <table id="cmp-tabla">
            <thead>
              <tr>
                <th scope="col">Indicador</th>
                {todas.map((c, n) => (
                  <th scope="col" className={`n${n ? '' : ' propia'}`} key={c.cut}>{t(c.comuna)}</th>
                ))}
                <th scope="col" className="n">Mediana regional</th>
              </tr>
            </thead>
            <tbody>
              <Fila nombre="Hogares (Censo 2024)" celdas={todas.map(c => [fmt(c.hogares_censo)])} mediana={fmt(Math.round(med('hogares_censo')))} />
              <Fila nombre="Número de hogares en déficit habitacional" celdas={todas.map(c => [fmt(c.deficit)])} mediana={fmt(Math.round(med('deficit')))} />
              {meta.indicadores.map(ind => (
                <Fila
                  key={ind.id}
                  nombre={
                    <>
                      {t(ind.nombre)} <span className="nota">({ind.mejor === 'bajo' ? 'mejor bajo' : 'mejor alto'})</span>
                    </>
                  }
                  celdas={todas.map(c => [valorInd(ind, c.indicadores[ind.id]), peor(ind, c.indicadores[ind.id], meta.medianas[ind.id])])}
                  mediana={valorInd(ind, meta.medianas[ind.id])}
                />
              ))}
              {meta.programas.map(p => (
                <Fila
                  key={p.id}
                  nombre={`Hogares con perfil: ${t(p.corto || p.nombre)}`}
                  celdas={todas.map(c => [fmt(c[p.id])])}
                  mediana={fmt(Math.round(med(p.id)))}
                />
              ))}
              <Fila nombre="Alertas urgentes del diagnóstico" celdas={todas.map(c => [fmt(c.urgentes)])} mediana={fmt(med('urgentes'))} />
            </tbody>
          </table>
        </div>
        <p className="nota">
          Una línea roja bajo la cifra marca los valores peores que la mediana de las 52 comunas de la región. Los hogares con perfil son
          demanda potencial estimada, no hogares que califican.
        </p>
      </section>
    </div>
  )
}
