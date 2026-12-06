import { useEffect, useMemo, useRef, useState } from 'react'
import L from 'leaflet'
import { GRAV, SIN, clases, dec, esc, fmt, pc, plano, rango, sinPunto, t } from './util.js'

const Cifra = ({ v, texto, extra }) => (
  <div className="cifra">
    <b>{v}</b>
    <span>{texto}</span>
    {extra ? <em>{extra}</em> : null}
  </div>
)

export default function VistaComuna({ datos, meta, prog, onPrograma, uvSel, setUvSel, buscar, setBuscar, visible }) {
  const r = datos.resumen, i = datos.indicadores, m = datos.medianas, d = datos.demanda, k = datos.control
  const fs = datos.unidades.features
  const p = meta.programas.find(x => x.id === prog)

  const mapaDiv = useRef(null)
  const mapa = useRef(null)
  const capa = useRef(null)
  const capasUV = useRef({})
  const encuadrado = useRef(null) // datos de la comuna que ya se encuadró en el mapa
  const irAFila = useRef(false)
  const uvSelRef = useRef(uvSel)
  uvSelRef.current = uvSel
  const [rotExportar, setRotExportar] = useState('Copiar tabla para planilla')

  const kc = useMemo(() => clases(fs.map(f => f.properties[prog])), [fs, prog])
  const total = useMemo(() => fs.reduce((a, f) => a + f.properties[prog], 0), [fs, prog])
  const ordenadas = useMemo(
    () =>
      [...fs].sort(
        (a, b) =>
          b.properties[prog] - a.properties[prog] ||
          a.properties.nombre.localeCompare(b.properties.nombre, 'es', { numeric: true }),
      ),
    [fs, prog],
  )

  function seleccionar(uv, desde) {
    const nuevo = uvSelRef.current === uv && desde !== 'buscar' ? null : uv
    setUvSel(nuevo)
    if (nuevo && desde !== 'mapa' && capasUV.current[nuevo] && mapa.current)
      mapa.current.fitBounds(capasUV.current[nuevo].getBounds(), { padding: [60, 60], maxZoom: 15 })
    if (nuevo && desde === 'mapa') irAFila.current = true
  }
  const seleccionarRef = useRef(seleccionar)
  seleccionarRef.current = seleccionar

  // El mapa de Leaflet se crea una vez y se maneja a mano.
  useEffect(() => {
    const mp = L.map(mapaDiv.current, { scrollWheelZoom: false })
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© OpenStreetMap', opacity: 0.55 }).addTo(mp)
    mapa.current = mp
    return () => {
      mp.remove()
      mapa.current = null
    }
  }, [])

  // Capa de unidades vecinales: se repinta al cambiar de comuna o de programa.
  useEffect(() => {
    const mp = mapa.current
    if (!mp) return
    const kk = clases(datos.unidades.features.map(f => f.properties[prog]))
    const porUV = {}
    const c = L.geoJSON(datos.unidades, {
      style: f => ({ fillColor: kk.color(f.properties[prog]), fillOpacity: 0.85, color: '#1d2b24', weight: 1 }),
      onEachFeature: (f, l) => {
        porUV[f.properties.uv] = l
        l.bindTooltip(`<b>${esc(f.properties.nombre)}</b><br>${fmt(f.properties[prog])} hogares con perfil`)
        l.on('click', () => seleccionarRef.current(f.properties.uv, 'mapa'))
      },
    }).addTo(mp)
    capa.current = c
    capasUV.current = porUV
    if (encuadrado.current !== datos) {
      encuadrado.current = datos
      mp.invalidateSize()
      mp.fitBounds(c.getBounds(), { padding: [10, 10] })
    }
    return () => {
      c.remove()
      if (capa.current === c) { capa.current = null; capasUV.current = {} }
    }
  }, [datos, prog])

  // Unidad vecinal elegida: borde destacado en el mapa y fila a la vista.
  useEffect(() => {
    Object.entries(capasUV.current).forEach(([u, l]) => {
      l.setStyle(u === uvSel ? { weight: 4, color: '#b8472a' } : { weight: 1, color: '#1d2b24' })
      if (u === uvSel) l.bringToFront()
    })
    if (irAFila.current) {
      irAFila.current = false
      document.querySelector('#filas tr.activa')?.scrollIntoView({ block: 'nearest' })
    }
  }, [uvSel, datos, prog])

  // Al volver a esta vista el mapa recalcula su tamaño y se encuadra.
  useEffect(() => {
    if (!visible || !mapa.current) return
    mapa.current.invalidateSize()
    if (capa.current) mapa.current.fitBounds(capa.current.getBounds(), { padding: [10, 10] })
  }, [visible])

  const q = plano(buscar.trim())
  const coincide = f => {
    const b = plano(f.properties.nombre)
    return !q || b.includes(q) || b.replace('unidad vecinal ', '') === q
  }
  const nCoinciden = ordenadas.filter(coincide).length
  const buscarEstado = !q
    ? ''
    : nCoinciden
      ? `${nCoinciden} de ${ordenadas.length} unidades vecinales coinciden con «${buscar.trim()}». Pulsa Intro para ir a la primera.`
      : `Ninguna unidad vecinal coincide con «${buscar.trim()}». Prueba con el número solo.`

  function alTeclear(e) {
    if (e.key !== 'Enter') return
    const primera = ordenadas.find(coincide)
    if (primera && buscar.trim()) seleccionar(primera.properties.uv, 'buscar')
  }

  async function exportar() {
    const filas = [['Unidad vecinal', 'Hogares RSH', ...meta.programas.map(x => x.nombre)]].concat(
      ordenadas.map(f => [f.properties.nombre, f.properties.hog_rsh, ...meta.programas.map(x => f.properties[x.id])]),
    )
    try {
      await navigator.clipboard.writeText(filas.map(f => f.join('\t')).join('\n'))
      setRotExportar('Copiada: pégala en la planilla')
    } catch {
      setRotExportar('No se pudo copiar')
    }
    setTimeout(() => setRotExportar('Copiar tabla para planilla'), 2500)
  }

  const elegida = fs.find(x => x.properties.uv === uvSel)

  return (
    <div className="vista" id="vista-comuna" hidden={!visible}>
      <div>
        <h1 id="titulo">{datos.comuna}</h1>
        <p className="sub" id="fuente">{`${r.unidades_vecinales} unidades vecinales · ${fmt(r.hogares_censo)} hogares · ${meta.fuentes}`}</p>
      </div>
      <div className="cifras" id="cifras">
        <Cifra v={fmt(r.deficit)} texto="hogares en déficit habitacional" extra={`${pc(i.deficit_pct)} · mediana regional ${pc(m.deficit_pct)}`} />
        <Cifra v={fmt(d.ds49)} texto="hogares con perfil para vivienda vulnerable (DS 49)" extra={`recibe ${dec(i.ds49_por_1000)} por 1.000 al año · mediana ${dec(m.ds49_por_1000)}`} />
        <Cifra v={fmt(d.ds27)} texto="hogares con perfil para ampliar su vivienda (DS 27)" extra="hacinados, vivienda ampliable, hasta el tramo 60 %" />
        <Cifra v={pc(i.ds1_seleccion_pct)} texto="de los postulantes al DS 1 fue seleccionado" extra={`mediana regional ${pc(m.ds1_seleccion_pct)}`} />
        <Cifra v={pc(i.ds52_uso_pct)} texto="de quienes ganaron arriendo llegó a usarlo" extra={`mediana regional ${pc(m.ds52_uso_pct)}`} />
        <Cifra v={fmt(r.sin_usar)} texto="subsidios ganados y no usados, estimados" extra="" />
      </div>
      <div className="dos">
        <section aria-labelledby="h-hall">
          <h2 id="h-hall">Qué mirar primero</h2>
          <div id="hallazgos">
            {datos.hallazgos.length ? (
              datos.hallazgos.map(h => (
                <article className={`hallazgo ${h.gravedad}`} key={h.id}>
                  <span className="timbre">{GRAV[h.gravedad]}</span>
                  <h3>{t(h.titulo)}</h3>
                  <p>{t(h.texto)}</p>
                  <p className="accion">{t(h.accion)}</p>
                  <details>
                    <summary>De dónde sale</summary>Regla {t(h.id)}: {t(h.regla)}. Fuente: {sinPunto(h.fuente)}.
                  </details>
                </article>
              ))
            ) : (
              <p className="nota">Ninguna regla de diagnóstico se activó para esta comuna.</p>
            )}
          </div>
        </section>
        <section aria-labelledby="h-mapa">
          <h2 id="h-mapa">Dónde está la demanda potencial</h2>
          <div className="pestanas" id="pestanas" role="group" aria-label="Programa que se muestra en el mapa y en la tabla">
            {meta.programas.map(x => (
              <button type="button" key={x.id} data-p={x.id} aria-pressed={x.id === prog} onClick={() => onPrograma(x.id)}>
                {t(x.corto || x.nombre)}
              </button>
            ))}
          </div>
          <p className="nota" id="prog-desc" style={{ margin: '0 0 8px' }}>
            <b>{t(p.nombre)}.</b> Cuenta: {p.necesidades.map(n => t(meta.necesidades[n].toLowerCase())).join('; ')}. Hasta el tramo{' '}
            {p.tramo_max} % del Registro Social de Hogares. {p.nota ? t(p.nota) + ' ' : ''}
            <details style={{ display: 'inline' }}>
              <summary style={{ display: 'inline', cursor: 'pointer', textDecoration: 'underline' }}>Fuente del requisito</summary>{' '}
              {t(p.fuente)}
            </details>
          </p>
          <div
            id="mapa"
            ref={mapaDiv}
            role="img"
            aria-label="Mapa de unidades vecinales según demanda potencial. La misma información está en la tabla que sigue."
          ></div>
          <div className="leyenda" id="leyenda">
            <b>Hogares con perfil por unidad vecinal · {t(p.corto || p.nombre)}</b>
            <ul>
              {kc.hayCero && (
                <li>
                  <i style={{ background: SIN }}></i>ninguno
                </li>
              )}
              {kc.tramos.map((tr, n) => (
                <li key={n}>
                  <i style={{ background: tr.color }}></i>
                  {rango(tr)}
                </li>
              ))}
            </ul>
            <span className="nota">
              Más oscuro es más hogares. Cada tono agrupa una quinta parte de las unidades vecinales de la comuna. Pulsa una unidad
              en el mapa o en la tabla para ver su detalle.
            </span>
          </div>
          <div className="ficha-uv" id="ficha-uv" hidden={!elegida} aria-live="polite">
            {elegida && (
              <>
                <b>{t(elegida.properties.nombre)}</b> · {fmt(elegida.properties.hog_rsh)} hogares en el Registro Social de Hogares.
                Hogares con perfil por programa:
                <ul>
                  {meta.programas.map(x => (
                    <li key={x.id}>
                      <span>{t(x.corto || x.nombre)}</span>
                      <b>{fmt(elegida.properties[x.id])}</b>
                    </li>
                  ))}
                </ul>
              </>
            )}
          </div>
          <div className="barra-tabla">
            <h2 id="h-tabla">Unidades vecinales, de mayor a menor</h2>
            <label htmlFor="buscar" className="nota">Buscar</label>
            <input
              type="search"
              id="buscar"
              placeholder="Número o nombre, por ejemplo 23"
              autoComplete="off"
              value={buscar}
              onChange={e => setBuscar(e.target.value)}
              onKeyDown={alTeclear}
            />
            <button className="ghost no-imprimir" id="exportar" type="button" onClick={exportar}>{rotExportar}</button>
          </div>
          <p className="nota" id="buscar-estado" role="status" style={{ margin: '0 0 6px' }}>{buscarEstado}</p>
          <div className="tabla" tabIndex={0} role="region" aria-labelledby="h-tabla">
            <table>
              <thead>
                <tr>
                  <th scope="col">Unidad vecinal</th>
                  <th scope="col" className="n">Hogares en el registro social</th>
                  <th scope="col" className="n">Hogares con perfil</th>
                  <th scope="col" className="n">% de la comuna</th>
                </tr>
              </thead>
              <tbody id="filas">
                {ordenadas.map(f => {
                  const u = f.properties, activa = u.uv === uvSel
                  return (
                    <tr key={u.uv} data-uv={u.uv} className={activa ? 'activa' : undefined} hidden={!coincide(f)}>
                      <td>
                        <button type="button" className="fila" aria-pressed={activa} onClick={() => seleccionar(u.uv, 'tabla')}>
                          {t(u.nombre)}
                        </button>
                      </td>
                      <td className="n">{fmt(u.hog_rsh)}</td>
                      <td className="n">{fmt(u[prog])}</td>
                      <td className="n">{total ? dec((u[prog] / total) * 100) : '0'} %</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        </section>
      </div>
      <div className="aviso">
        <b>Cómo leer estas cifras.</b> La demanda potencial estima cuántos hogares tienen un perfil que calza con cada programa. Sirve
        para decidir dónde enfocar la difusión; no es un conteo de hogares que califican.{' '}
        <span id="control">
          {k.diferencia_pct == null
            ? ''
            : `En ${datos.comuna}, el déficit publicado por manzana suma ${fmt(k.deficit_por_manzana)} hogares, un ${dec(Math.abs(k.diferencia_pct))} % ${k.diferencia_pct <= 0 ? 'menos' : 'más'} que la cifra comunal oficial (${fmt(k.deficit_oficial)}); la demanda por unidad vecinal parte de la cifra por manzana.`}
        </span>
        <ul id="supuestos">
          {meta.supuestos.map((s, n) => (
            <li key={n}>{t(s)}</li>
          ))}
        </ul>
      </div>
    </div>
  )
}
