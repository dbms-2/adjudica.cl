import SvgMapa from './SvgMapa.jsx'
import { GRAV, clases, dec, fmt, pc, rango, sinPunto, t } from './util.js'

/* Informe para imprimir: dos páginas, con el mapa como contorno en SVG. */
export default function VistaInforme({ datos, meta, visible }) {
  return (
    <div className="vista" id="vista-informe" hidden={!visible}>
      <div className="barra-informe no-imprimir">
        <button type="button" id="imprimir" onClick={() => window.print()}>Imprimir o guardar como PDF</button>
        <span className="nota">
          Dos páginas en tamaño carta o A4. El mapa va como imagen del contorno de las unidades vecinales, sin calles.
        </span>
      </div>
      <article className="pliego" id="pliego">{visible && <Pliego datos={datos} meta={meta} />}</article>
    </div>
  )
}

function Pliego({ datos, meta }) {
  const r = datos.resumen, i = datos.indicadores, m = datos.medianas, d = datos.demanda, k = datos.control
  const fs = datos.unidades.features
  const hoy = new Date().toLocaleDateString('es-CL', { day: 'numeric', month: 'long', year: 'numeric' })
  const urg = datos.hallazgos.filter(h => h.gravedad === 'alta').length
  const ate = datos.hallazgos.filter(h => h.gravedad === 'media').length
  const principal = datos.hallazgos.find(h => h.id === 'T1')?.programa || 'ds49'
  const pp = meta.programas.find(p => p.id === principal)
  const kk = clases(fs.map(f => f.properties[principal]))
  const top = p => [...fs].sort((a, b) => b.properties[p] - a.properties[p]).slice(0, 10)
  const numUV = n => n.replace(/^Unidad vecinal /, 'UV ')

  return (
    <>
      <div className="cab">
        <div>
          <small>Informe de vivienda para la jefatura · prototipo</small>
          <h1>{t(datos.comuna)}</h1>
        </div>
        <div className="fecha">
          Emitido el {hoy}
          <br />
          Datos calculados el {t(meta.calculado.split('-').reverse().join('-'))}
          <br />
          Panel municipal de vivienda
        </div>
      </div>
      <h2>Resumen</h2>
      <p>
        {t(datos.comuna)} tiene {fmt(r.hogares_censo)} hogares (Censo 2024) en {r.unidades_vecinales} unidades vecinales. De ellos,{' '}
        <b>
          {fmt(r.deficit)} están en déficit habitacional ({pc(i.deficit_pct)})
        </b>
        ; la mediana de las 52 comunas de la región es {pc(m.deficit_pct)}. El {pc(i.hacinamiento_pct)} de los hogares del Registro
        Social de Hogares vive hacinado (mediana {pc(m.hacinamiento_pct)}).{' '}
        {r.campamentos
          ? `Hay ${fmt(r.campamentos)} ${r.campamentos === 1 ? 'campamento' : 'campamentos'} con ${fmt(r.hogares_campamentos)} hogares.`
          : 'No se registran campamentos.'}{' '}
        El diagnóstico automático entrega{' '}
        <b>
          {urg} {urg === 1 ? 'alerta urgente' : 'alertas urgentes'}
        </b>{' '}
        y {ate} de atención.
      </p>
      <table>
        <thead>
          <tr>
            <th>Programa</th>
            <th className="n">Hogares con perfil en la comuna</th>
            <th className="n">Tramo máximo del registro social</th>
            <th className="n">Cupos 2026 en el país</th>
          </tr>
        </thead>
        <tbody>
          {meta.programas.map(p => (
            <tr key={p.id}>
              <td style={{ whiteSpace: 'nowrap' }}>
                {t(p.nombre)}
                {p.alternativa ? ' (alternativa, no se suma)' : ''}
              </td>
              <td className="n">{fmt(d[p.id])}</td>
              <td className="n">{p.tramo_max} %</td>
              <td className="n">{p.cupos_2026_pais ? fmt(p.cupos_2026_pais) : 's/d'}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="chico">
        Hogares con perfil es demanda potencial estimada para enfocar la difusión, no un conteo de hogares que califican. Cupos: Circular
        N° 5 de 2026 del MINVU{' '}
        {meta.cupos_ds1_2026_pais ? `(el DS 1 suma ${fmt(meta.cupos_ds1_2026_pais)} cupos entre sus tres tramos)` : ''}.
      </p>
      <h2>Hallazgos y acción recomendada</h2>
      <div className="h-grid">
        {datos.hallazgos.length ? (
          datos.hallazgos.map(h => (
            <div className={`h ${h.gravedad}`} key={h.id}>
              <h3>
                {GRAV[h.gravedad].toUpperCase()} · {t(h.titulo)}
              </h3>
              <p>{t(h.texto)}</p>
              <p>
                <b>Acción: {t(h.accion)}</b>
              </p>
              <p className="regla">
                Regla {t(h.id)}: {t(h.regla)}. Fuente: {sinPunto(h.fuente)}.
              </p>
            </div>
          ))
        ) : (
          <p>Ninguna regla de diagnóstico se activó.</p>
        )}
      </div>
      <div>
        <h2>Las 10 unidades vecinales prioritarias por programa</h2>
        <div className="t-grid">
          {meta.programas.map(p => (
            <div key={p.id}>
              <h3>{t(p.corto || p.nombre)}</h3>
              <table>
                <thead>
                  <tr>
                    <th>N.º</th>
                    <th>Unidad vecinal</th>
                    <th className="n">Hogares con perfil</th>
                  </tr>
                </thead>
                <tbody>
                  {top(p.id).map((f, n) => (
                    <tr key={f.properties.uv}>
                      <td>{n + 1}</td>
                      <td>{t(numUV(f.properties.nombre))}</td>
                      <td className="n">{fmt(f.properties[p.id])}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ))}
        </div>
        <h2>Mapa, supuestos y fuentes</h2>
        <div className="m-grid">
          <div>
            <SvgMapa fs={fs} p={principal} etiquetas={10} />
            <p className="chico">
              <b>{t(pp.corto || pp.nombre)}: hogares con perfil por unidad vecinal.</b> Los números marcan las 10 primeras de la tabla de
              ese programa. {kk.hayCero ? 'Blanco: ninguno. ' : ''}Tonos, de claro a oscuro: {kk.tramos.map(rango).join('; ')}.
            </p>
            <p className="chico">
              {kk.tramos.map((tr, n) => (
                <span key={n}>
                  <span style={{ display: 'inline-block', width: 18, height: 9, border: '1px solid #111', background: tr.color }}></span>{' '}
                </span>
              ))}
              Mapa sin calles: solo el contorno de las unidades vecinales.
            </p>
          </div>
          <div className="chico">
            <b>Supuestos del cálculo</b>
            <ol>
              {meta.supuestos.map((s, n) => (
                <li key={n}>{t(s)}</li>
              ))}
            </ol>
            <p>
              En {t(datos.comuna)} el déficit por manzana suma {fmt(k.deficit_por_manzana)} hogares frente a {fmt(k.deficit_oficial)} de
              la cifra comunal oficial ({dec(k.diferencia_pct)} %).
            </p>
            <b>Fuentes y fecha de los datos</b>
            <ul>
              {meta.fuentes_detalle.map((f, n) => (
                <li key={n}>
                  {t(f.nombre)}. {t(f.organismo)}, {t(f.fecha)}.
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </>
  )
}
