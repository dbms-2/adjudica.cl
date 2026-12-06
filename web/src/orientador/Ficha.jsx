import { useEffect, useLayoutEffect, useRef } from 'react'
import { createPortal } from 'react-dom'
import { ESTADOS, fcorta, flarga, fmt } from './util.js'

const siNo = v => (v ? 'Sí' : 'No')
const CAMPOS_FICHA = [
  ['age', 'Edad', v => v + ' años'], ['family_size', 'Personas en el hogar', v => v],
  ['rsh_percent', 'Tramo del RSH', v => v + ' %'], ['savings_uf', 'Ahorro', v => fmt(v) + ' UF'],
  ['savings_account_months', 'Antigüedad de la libreta', v => v + ' meses'],
  ['monthly_income_uf', 'Ingreso mensual', v => fmt(v) + ' UF'], ['owns_home', 'Dueño de una vivienda', siNo],
  ['has_disability', 'Persona con discapacidad', siNo],
  ['foreigner_without_permanent_residence', 'Extranjero sin residencia definitiva', siNo],
]

// Arma el contenido de la ficha y numera las fuentes en el orden en que se citan.
function armar(A) {
  const fuentes = []
  const nota = (texto, url) => {
    let i = fuentes.findIndex(f => f.url === url && f.texto === texto)
    if (i < 0) i = fuentes.push({ texto, url }) - 1
    return i + 1
  }
  const h = A.hogar
  const hogar = h
    ? CAMPOS_FICHA
      .filter(([k]) => h[k] != null && h[k] !== '' && !(typeof h[k] === 'boolean' && !h[k] && k !== 'owns_home'))
      .map(([k, et, f]) => ({ k, et, valor: String(f(h[k])) }))
    : []
  const filas = (A.programas || []).map(x => ({
    programa: x.program,
    n: nota(`Ficha de ChileAtiende, vigente al ${x.valid_as_of}`, x.source),
    marca: ESTADOS[x.status][1],
    detalle: x.status === 'cumple_requisitos_basicos'
      ? 'Cumple los requisitos básicos revisados.'
      : (x.status === 'falta_dato' ? 'Falta saber: ' : 'Le falta: ') + (x.fails.length ? x.fails : x.missing).join('; ') + '.',
    obs: x.note,
  }))
  const p = A.plazo
  const plazo = p && {
    hitos: p.hitos.map(hi => ({
      ...hi, n: nota(`${p.corto}, ${hi.fuente.article}, versión del ${hi.fuente.version}`, hi.fuente.url),
    })),
    opciones: p.estado !== 'vigente'
      ? p.opciones.filter(o => o.momento === 'ahora').map(o => ({
        ...o,
        n: nota(`${o.fuente.article.startsWith('Art') ? p.corto : 'Ficha de ChileAtiende'}, ${o.fuente.article}, versión del ${o.fuente.version}`, o.fuente.url),
      }))
      : null,
  }
  return { hogar, filas, plazo, fuentes }
}

function Hoja({ A }) {
  const cuerpo = useRef(null)
  const { hogar, filas, plazo, fuentes } = armar(A)
  const p = A.plazo, oficinas = A.oficinas || []

  // Debe caber en una hoja: si el contenido pasa del alto útil de una A4 (275 mm), se reduce hasta que quepa
  useLayoutEffect(() => {
    const el = cuerpo.current, util = (275 * 96) / 25.4 * 0.97
    el.style.zoom = ''
    if (window.innerWidth >= 860) for (let z = 1; z > 0.72 && el.getBoundingClientRect().height > util; z -= 0.02) el.style.zoom = z
  })

  return (
    <div id="ficha-cuerpo" ref={cuerpo}>
      <header>
        <div>
          <div className="sello">Orientación en ventanilla · subsidios de vivienda</div>
          <h1>Ficha de orientación</h1>
        </div>
        <div className="meta">
          Emitida el {flarga(new Date())}
          {A.comuna && <><br />Comuna: {A.comuna}</>}
          <br />Sin nombre ni RUT: no identifica a la persona
        </div>
      </header>
      {hogar.length > 0 && (
        <section>
          <h4>Datos del hogar, tal como se declararon</h4>
          <div className="kv">{hogar.map(c => <div key={c.k}><span>{c.et}</span>{c.valor}</div>)}</div>
        </section>
      )}
      {filas.length > 0 && (
        <section>
          <h4>Resultado por programa</h4>
          <table>
            <thead><tr><th>Programa</th><th>Resultado</th><th>Qué falta u observación</th></tr></thead>
            <tbody>
              {filas.map((x, i) => (
                <tr key={i}>
                  <td>{x.programa} <sup>{x.n}</sup></td>
                  <td className="marca">{x.marca}</td>
                  <td>{x.detalle}{x.obs && <> <i>{x.obs}</i></>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}
      {p && (
        <section>
          <h4>Subsidio ya ganado: plazos</h4>
          <div className="plazo-f">
            <div>
              <div className="grande">{p.resumen.split('. Solo se indicó')[0].replace(/\.$/, '')}.</div>
              <div>
                {p.nombre}. {p.fecha_base}: {p.emision_texto}
                {p.precision === 'mes' ? ' (solo se indicó el mes; fechas contadas desde el día 1)' : ''}. Estado
                al {p.hoy_texto}: <b>{p.estado_texto.toLowerCase()}</b>.
              </div>
              <ul className="fechas" style={{ marginTop: 4 }}>
                <li><b>{fcorta(p.emision)}</b> {p.fecha_base}</li>
                {plazo.hitos.map((hi, i) => (
                  <li key={i}>
                    <b>{fcorta(hi.fecha)}</b>
                    <span>{hi.etiqueta}{hi.condicional ? ' (condicional)' : ''} <sup>{hi.n}</sup></span>
                  </li>
                ))}
              </ul>
            </div>
            <div>
              <b>Pasos siguientes</b>
              <ol>{p.pasos.map((x, i) => <li key={i}>{x}</li>)}</ol>
              {plazo.opciones && (
                <>
                  <b>{p.estado === 'vencido' ? 'Qué se puede pedir hoy' : 'Si llega a vencer, qué se puede pedir'}</b>
                  <ul>{plazo.opciones.map((o, i) => <li key={i}>{o.texto} <sup>{o.n}</sup></li>)}</ul>
                </>
              )}
            </div>
          </div>
        </section>
      )}
      {oficinas.length > 0 && (
        <section>
          <h4>Dónde seguir el trámite: oficinas del SERVIU Metropolitano</h4>
          <div className="ofi">
            {oficinas.map((o, i) => (
              <div key={i}>
                <b>{o.comuna || o.tipo}</b>{o.tipo === 'Serviu Regional' ? ' (sede regional)' : ''}<br />
                {o.direccion}<br />{o.horario}<br />Tel. {o.telefono}
              </div>
            ))}
          </div>
        </section>
      )}
      <section>
        <h4>Fuentes</h4>
        <ol className="fuentes">
          {fuentes.map((f, i) => <li key={i}>{f.texto} <i>{f.url}</i></li>)}
          {oficinas.length > 0 && <li value={fuentes.length + 1}>Oficinas: {A.fuenteTerritorio}</li>}
        </ol>
      </section>
      <div className="legal">
        <b>Esto es una orientación, no una resolución.</b> Se calculó con los datos declarados en la atención y con
        los textos oficiales citados, en las versiones indicadas. No reemplaza la postulación ni la evaluación del
        SERVIU, que es quien decide. Cumplir los requisitos básicos no asegura el subsidio.
      </div>
    </div>
  )
}

// Ficha para entregar al vecino (una hoja, sin datos que identifiquen a la persona).
// Va en un portal directo al <body>: la hoja de estilos de impresión oculta a los demás hijos del body.
export default function Ficha({ abierta, atencion, onCerrar }) {
  const fondo = useRef(null)

  useEffect(() => {
    document.body.classList.toggle('con-ficha', abierta)
    if (abierta) fondo.current.scrollTop = 0
    return () => document.body.classList.remove('con-ficha')
  }, [abierta])

  useEffect(() => {
    const tecla = ev => { if (ev.key === 'Escape') onCerrar() }
    document.addEventListener('keydown', tecla)
    return () => document.removeEventListener('keydown', tecla)
  }, [onCerrar])

  return createPortal(
    <div id="ficha" ref={fondo} className={abierta ? 'abierta' : ''} role="dialog"
      aria-label="Ficha para entregar al vecino" onClick={ev => { if (ev.target === fondo.current) onCerrar() }}>
      <div className="barra-ficha">
        <span>Vista previa de la ficha (una hoja)</span>
        <button id="ficha-imprimir" onClick={() => window.print()}>Imprimir</button>
        <button className="ghost" id="ficha-cerrar" onClick={onCerrar}>Cerrar</button>
      </div>
      <article className="ficha" id="ficha-hoja">{abierta && <Hoja A={atencion} />}</article>
    </div>,
    document.body,
  )
}
