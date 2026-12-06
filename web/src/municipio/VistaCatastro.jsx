import { useEffect, useMemo, useRef, useState } from 'react'
import L from 'leaflet'
import { COLOR_LISTA, SIN, clases, dec, esc, fmt, rango, t } from './util.js'

const TOPE = 300

/* Catastro de hogares (datos sintéticos). `cat` puede venir vacío mientras se clasifica. */
export default function VistaCatastro({ datos, cat, catLista, setCatLista, catUV, setCatUV, visible }) {
  const [fondo, setFondo] = useState('allegados')
  const [rotCopiar, setRotCopiar] = useState('Copiar lista para planilla')
  const mapaDiv = useRef(null)
  const mapa = useRef(null)
  const encuadrar = useRef(true) // cambiar solo el color de fondo no mueve el mapa
  const c = cat && cat.cut === datos.cut ? cat : null
  const lista = c ? c.listas.find(l => l.id === catLista) : null

  const enLista = useMemo(() => {
    const n = {}
    if (c) c.hogares.forEach(h => { if (h.lista === catLista) n[h.uv] = (n[h.uv] || 0) + 1 })
    return n
  }, [c, catLista])
  const valor = uv => (fondo === 'lista' ? enLista[uv] || 0 : Math.round(c?.unidades[uv]?.[fondo] ?? 0))
  const k = useMemo(
    () => (c ? clases(datos.unidades.features.map(f => valor(f.properties.uv))) : null),
    [c, datos, fondo, enLista],
  )
  const hs = useMemo(
    () =>
      c
        ? c.hogares
            .filter(h => h.lista === catLista && (!catUV || h.uv === catUV))
            .sort((a, b) => (a.dias ?? 1e9) - (b.dias ?? 1e9) || a.id.localeCompare(b.id))
        : [],
    [c, catLista, catUV],
  )

  useEffect(() => {
    const mp = L.map(mapaDiv.current, { scrollWheelZoom: false, preferCanvas: true })
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', { attribution: '© OpenStreetMap', opacity: 0.5 }).addTo(mp)
    mapa.current = mp
    return () => {
      mp.remove()
      mapa.current = null
    }
  }, [])

  useEffect(() => {
    const mp = mapa.current
    if (!mp || !c || !lista || !visible) return
    mp.invalidateSize()
    const capas = {}
    const capaCat = L.geoJSON(datos.unidades, {
      style: f => ({
        fillColor: k.color(valor(f.properties.uv)),
        fillOpacity: 0.78,
        color: f.properties.uv === catUV ? '#b8472a' : '#1d2b24',
        weight: f.properties.uv === catUV ? 4 : 1,
      }),
      onEachFeature: (f, l) => {
        capas[f.properties.uv] = l
        const u = c.unidades[f.properties.uv] || {}
        l.bindTooltip(
          `<b>${esc(f.properties.nombre)}</b><br>${fmt(u.allegados)} hogares allegados (${u.allegados_pct == null ? 's/d' : dec(u.allegados_pct) + ' %'} de su necesidad)<br>${fmt(enLista[f.properties.uv] || 0)} hogares del catastro en esta lista`,
        )
        l.on('click', () => setCatUV(prev => (prev === f.properties.uv ? null : f.properties.uv)))
      },
    }).addTo(mp)
    const capaPuntos = L.layerGroup(
      hs.map(h =>
        L.circleMarker([h.lat, h.lon], { radius: 5, color: '#ffffff', weight: 1.5, fillColor: COLOR_LISTA[h.lista], fillOpacity: 0.95 }).bindTooltip(
          `<b>${h.id}</b> · ${esc(h.rec_nombre)}<br>${esc(h.detalle)}`,
        ),
      ),
    ).addTo(mp)
    mp.invalidateSize()
    let espera
    if (encuadrar.current) {
      const enc = () => {
        mp.invalidateSize()
        mp.fitBounds((catUV && capas[catUV] ? capas[catUV] : capaCat).getBounds(), { padding: [14, 14] })
      }
      enc()
      espera = setTimeout(enc, 200)
    }
    encuadrar.current = true
    return () => {
      clearTimeout(espera)
      capaCat.remove()
      capaPuntos.remove()
    }
  }, [c, datos, catLista, catUV, fondo, visible])

  function copiar() {
    const filas = [['Hogar', 'Unidad vecinal', 'Necesidad', 'Tramo', 'Personas', 'Ahorro UF', 'Programa', 'Situación', 'Qué hacer']].concat(
      hs.map(h => [h.id, c.unidades[h.uv]?.nombre || h.uv, c.necesidades[h.nec], h.tramo, h.n, String(h.ahorro).replace('.', ','), h.rec_nombre, h.detalle, h.accion]),
    )
    navigator.clipboard.writeText(filas.map(f => f.join('\t')).join('\n')).then(() => {
      setRotCopiar(`Copiados ${fmt(hs.length)} hogares`)
      setTimeout(() => setRotCopiar('Copiar lista para planilla'), 2500)
    })
  }

  const rot = lista
    ? {
        allegados: 'Hogares allegados por unidad vecinal (Censo 2024)',
        allegados_pct: 'Allegados como % de la necesidad habitacional de la unidad vecinal',
        hacinadas: 'Viviendas hacinadas por unidad vecinal (Censo 2024)',
        lista: `Hogares del catastro en «${lista.titulo}»`,
      }[fondo]
    : ''
  const pct = fondo === 'allegados_pct'
  const barrios = c ? Object.entries(c.unidades).sort((a, b) => b[1].allegados - a[1].allegados) : []

  return (
    <div className="vista" id="vista-catastro" hidden={!visible}>
      <div>
        <h1 id="cat-titulo">{c ? 'Catastro de hogares de ' + c.comuna : ''}</h1>
        <p className="sub" id="cat-sub">
          {c ? `${fmt(c.hogares.length)} hogares de ejemplo, de unos ${fmt(c.hogares_con_necesidad)} hogares con necesidad habitacional en la comuna.` : ''}
        </p>
      </div>
      <div className="sintetico" id="cat-aviso">
        {c && (
          <>
            <b>Datos de ejemplo.</b> {t(c.aviso.replace('Datos de ejemplo: n', 'N'))}
          </>
        )}
      </div>
      <section aria-labelledby="h-listas">
        <h2 id="h-listas">Listas de trabajo</h2>
        <p className="nota" style={{ margin: '0 0 8px' }}>
          Cada hogar cae en una sola lista, según el programa que le corresponde, las reglas de requisitos y los plazos. Pulsa una lista
          para verla en el mapa y en la tabla.
        </p>
        <div className="listas" id="cat-listas">
          {c &&
            c.listas.map(l => (
              <button
                type="button"
                key={l.id}
                data-l={l.id}
                style={{ '--c': COLOR_LISTA[l.id] }}
                aria-pressed={l.id === catLista}
                onClick={() => setCatLista(l.id)}
              >
                <b>{fmt(l.hogares)}</b>
                <span>{t(l.titulo)}</span>
                <em>{t(l.texto)}</em>
              </button>
            ))}
        </div>
      </section>
      <div className="dos">
        <section aria-labelledby="h-barrios">
          <h2 id="h-barrios">Sectores con más allegamiento</h2>
          <p className="nota" style={{ margin: '0 0 8px' }}>
            Hogares allegados y núcleos allegados hacinados por unidad vecinal. Esta cifra es real (Censo 2024, MINVU), no del catastro de
            ejemplo.
          </p>
          <div className="tabla" tabIndex={0} role="region" aria-labelledby="h-barrios" style={{ maxHeight: 560 }}>
            <table>
              <thead>
                <tr>
                  <th scope="col">Unidad vecinal</th>
                  <th scope="col" className="n">Hogares allegados</th>
                  <th scope="col" className="n">% de su necesidad</th>
                  <th scope="col" className="n">En esta lista</th>
                </tr>
              </thead>
              <tbody id="cat-barrios">
                {barrios.map(([uv, u]) => (
                  <tr key={uv} data-uv={uv} className={uv === catUV ? 'activa' : ''}>
                    <td>
                      <button type="button" className="fila" aria-pressed={uv === catUV} onClick={() => setCatUV(catUV === uv ? null : uv)}>
                        {t(u.nombre)}
                      </button>
                    </td>
                    <td className="n">{fmt(u.allegados)}</td>
                    <td className="n">{u.allegados_pct == null ? 's/d' : dec(u.allegados_pct) + ' %'}</td>
                    <td className="n">{fmt(enLista[uv] || 0)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
        <section aria-labelledby="h-catmapa">
          <h2 id="h-catmapa">Mapa del catastro</h2>
          <div className="cat-filtros">
            <label htmlFor="cat-fondo" className="nota">El color de cada sector muestra</label>
            <select
              id="cat-fondo"
              value={fondo}
              onChange={e => {
                encuadrar.current = false
                setFondo(e.target.value)
              }}
            >
              <option value="allegados">Hogares allegados (real)</option>
              <option value="allegados_pct">Allegados como % de la necesidad (real)</option>
              <option value="hacinadas">Viviendas hacinadas (real)</option>
              <option value="lista">Hogares del catastro en la lista elegida</option>
            </select>
            <button type="button" className="ghost" id="cat-todos" hidden={!catUV} onClick={() => setCatUV(null)}>
              Ver toda la comuna
            </button>
          </div>
          <div
            id="mapa-cat"
            ref={mapaDiv}
            role="img"
            aria-label="Mapa de la comuna con las unidades vecinales coloreadas y un punto por cada hogar del catastro de ejemplo. La misma información está en las tablas."
          ></div>
          <div className="leyenda" id="cat-leyenda">
            {c && lista && (
              <>
                <b>{t(rot)}</b>
                <ul>
                  {k.hayCero && (
                    <li>
                      <i style={{ background: SIN }}></i>ninguno
                    </li>
                  )}
                  {k.tramos.map((tr, n) => (
                    <li key={n}>
                      <i style={{ background: tr.color }}></i>
                      {rango(tr)}
                      {pct ? ' %' : ''}
                    </li>
                  ))}
                </ul>
                <span className="nota">
                  <span className="punto" style={{ background: COLOR_LISTA[catLista] }}></span>Cada punto es un hogar de ejemplo de la
                  lista «{t(lista.titulo)}», ubicado al azar dentro de su unidad vecinal. Pulsa un sector para ver solo sus hogares.
                </span>
              </>
            )}
          </div>
        </section>
      </div>
      <section aria-labelledby="h-hogares">
        <div className="barra-tabla">
          <h2 id="h-hogares">
            {c && lista ? `${lista.titulo}: ${fmt(hs.length)} hogares` + (catUV ? ` en ${c.unidades[catUV].nombre}` : '') : 'Hogares'}
          </h2>
          <button className="ghost no-imprimir" id="cat-copiar" type="button" onClick={c ? copiar : undefined}>{rotCopiar}</button>
        </div>
        <p className="nota" id="cat-estado" role="status" style={{ margin: '0 0 6px' }}>
          {c && lista
            ? lista.texto + (hs.length > TOPE ? ` Se muestran los primeros ${TOPE}; la copia para planilla los incluye todos.` : '')
            : ''}
        </p>
        <div
          className="tabla libre"
          tabIndex={0}
          role="region"
          aria-labelledby="h-hogares"
          style={{ overflowX: 'auto', maxHeight: 520, overflowY: 'auto' }}
        >
          <table>
            <thead>
              <tr>
                <th scope="col">Hogar</th>
                <th scope="col">Unidad vecinal</th>
                <th scope="col">Necesidad</th>
                <th scope="col" className="n">Tramo</th>
                <th scope="col" className="n">Personas</th>
                <th scope="col" className="n">Ahorro (UF)</th>
                <th scope="col">Programa</th>
                <th scope="col">Situación</th>
                <th scope="col">Qué hacer</th>
              </tr>
            </thead>
            <tbody id="cat-filas">
              {c &&
                (hs.length ? (
                  hs.slice(0, TOPE).map(h => (
                    <tr key={h.id}>
                      <td style={{ fontFamily: 'var(--mono)', fontSize: '12.5px' }}>{h.id}</td>
                      <td>{t(c.unidades[h.uv]?.nombre || h.uv)}</td>
                      <td>{t(c.necesidades[h.nec].split(' (')[0])}</td>
                      <td className="n" style={{ whiteSpace: 'nowrap' }}>{h.tramo} %</td>
                      <td className="n">{h.n}</td>
                      <td className="n">{dec(h.ahorro)}</td>
                      <td>
                        {t(h.rec_nombre)}
                        {h.arriendo ? (
                          <>
                            <br />
                            <span className="nota">También calza con arriendo (DS 52)</span>
                          </>
                        ) : null}
                      </td>
                      <td>{t(h.detalle)}</td>
                      <td>{t(h.accion)}</td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={9}>No hay hogares en esta lista{catUV ? ' para este sector' : ''}.</td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </section>
      <div className="aviso">
        <b>Qué es real y qué es inventado.</b>
        <ul id="cat-supuestos">{c && c.supuestos.map((s, n) => <li key={n}>{t(s)}</li>)}</ul>
      </div>
    </div>
  )
}
