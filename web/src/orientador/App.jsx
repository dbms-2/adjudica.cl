import { Fragment, useCallback, useEffect, useRef, useState } from 'react'
import { getJson, postJson } from '../lib/api.js'
import Ficha from './Ficha.jsx'
import Plazo, { Cita } from './Plazo.jsx'
import { BOOLS, EJ, ESTADOS, FORM_VACIO, MESES_ATRAS, MODOS, NUMS, TRAMOS_RSH, fmt, isoLocal } from './util.js'

const HILO = 'h' + Math.random().toString(36).slice(2)

const PREGUNTAS = [
  ['Antes de postular', { margin: '6px 0 12px' }, [
    ['Tengo 34 años, dos hijos y 12 UF ahorradas, ¿a qué subsidio califico?', 'Cuéntalo con tus palabras'],
    ['¿Cuántos proyectos hay en Puente Alto?', 'Proyectos en Puente Alto'],
    ['¿Cuánta plata tengo que tener ahorrada para el DS49?', '¿Cuánto ahorro necesito?'],
    ['Soy extranjera, ¿puedo postular al subsidio DS1?', 'Soy extranjera'],
    ['¿La entidad patrocinante me puede cobrar por el proyecto del DS49?', '¿Me pueden cobrar?'],
  ]],
  ['Después de ganar', { margin: '6px 0 12px' }, [
    ['Gané el DS1 en marzo de 2025, ¿cuándo se me vence?', 'Gané el DS 1 en marzo de 2025'],
    ['Gané el subsidio DS1, ¿cuánto tiempo tengo para usarlo antes de que venza?', '¿Cuándo vence mi subsidio?'],
    ['¿En cuántos años puedo vender la casa del DS49?', '¿Puedo vender la casa?'],
    ['Se me venció el subsidio DS1, ¿puedo pedir prórroga o un nuevo plazo?', 'Se me venció'],
  ]],
  ['Lo que no sabe', { marginTop: 6 }, [['¿Cuánto vale la UF hoy?', '¿Cuánto vale la UF hoy?']]],
]

function Cifra({ valor, texto, pct, mal }) {
  return (
    <div className="cifra">
      <b>{valor}</b><span>{texto}</span>
      {pct != null && <div className={`barra ${mal ? 'mal' : ''}`}><i style={{ width: `${Math.min(100, pct)}%` }} /></div>}
    </div>
  )
}

function Tarjetas({ programas }) {
  return programas.map((p, i) => {
    const [cls, txt] = ESTADOS[p.status]
    const lista = p.fails.length ? p.fails : p.missing
    return (
      <article key={i} className={`tarjeta ${cls}`} style={{ animationDelay: `${i * 60}ms` }}>
        <span className="timbre">{txt}</span>
        <h3>{p.program}</h3>
        {lista.length > 0 && <ul>{lista.map((x, j) => <li key={j}>{x}</li>)}</ul>}
        {p.note && <div className="pie">Ojo: {p.note}</div>}
        <div className="pie">
          <a href={p.source} target="_blank" rel="noopener">Ficha oficial</a> · vigente al {p.valid_as_of}
        </div>
      </article>
    )
  })
}

function Respuesta({ r }) {
  const [cls, txt] = MODOS[r.modo] || ['', '']
  return (
    <div className="respuesta">
      <div className={`modo ${cls}`}>
        {txt}{r.ms != null ? ' · ' + r.ms + ' ms' : ''}{r.motivo ? ' · ' + r.motivo : ''}
      </div>
      <div className="texto">{r.texto || 'Listo.'}</div>
      {r.extra && <p className="nota">{r.extra}</p>}
      {(r.fuentes || []).map((f, i) => <Cita key={i} f={f} />)}
      {r.aviso && <p className="nota" style={{ marginTop: 12 }}>{r.aviso}</p>}
      <div className="traza">recorrido: {(r.traza || []).join(' → ')}</div>
    </div>
  )
}

export default function App() {
  const [info, setInfo] = useState(null)            // respuesta de /api/comunas
  const [form, setForm] = useState(FORM_VACIO)
  const formRef = useRef(FORM_VACIO)                // valor al día para las funciones asíncronas
  const [chequeo, setChequeo] = useState(null)      // {programas, resumen, hogar}: lo último calculado, va a la ficha
  const [errorChequeo, setErrorChequeo] = useState('')
  const [vuelta, setVuelta] = useState(0)           // remonta las tarjetas para repetir su animación de entrada
  const [comuna, setComuna] = useState(null)        // respuesta de /api/comuna con datos
  const [base, setBase] = useState(null)            // oficinas para la ficha aunque no se elija comuna
  const [planes, setPlanes] = useState([])
  const [plPrograma, setPlPrograma] = useState('')
  const [plFecha, setPlFecha] = useState('')
  const [plazo, setPlazo] = useState(null)
  const [errorPlazo, setErrorPlazo] = useState('')
  const [q, setQ] = useState('')
  const [respuesta, setRespuesta] = useState(null)  // null | 'pensando' | respuesta de /api/chat
  const [fichaAbierta, setFichaAbierta] = useState(false)
  const qRef = useRef(null)

  const ponerForm = cambios => {
    formRef.current = { ...formRef.current, ...cambios }
    setForm(formRef.current)
  }

  const pintarProgramas = (r, hogar) => {
    setChequeo({ programas: r.programas, resumen: r.resumen, hogar })
    setErrorChequeo('')
    setVuelta(v => v + 1)
  }
  const pintarComuna = c => { if (c && c.datos) setComuna(c) }
  const pintarPlazo = p => { setPlazo(p); setErrorPlazo('') }

  const cargarEjemplo = nombre => {
    const e = EJ[nombre], f = {}
    ;[...NUMS, 'cut'].forEach(k => { f[k] = String(e[k] ?? '') })
    BOOLS.forEach(k => { f[k] = false })
    ponerForm(f)
  }

  async function revisar() {
    const f = formRef.current, datos = { cut: f.cut }
    NUMS.forEach(k => { if (f[k] !== '') datos[k] = Number(f[k]) })
    if (datos.family_size != null) datos.owns_home = f.owns_home
    BOOLS.slice(1).forEach(k => { datos[k] = f[k] })
    const r = await postJson('/api/chequeo', datos)
    if (r.error) { setErrorChequeo(r.error); return }
    pintarProgramas(r, datos)
    pintarComuna(r.comuna)
  }

  async function cambiarComuna(cut) {
    ponerForm({ cut })
    pintarComuna(await getJson('/api/comuna?cut=' + cut))
  }

  async function calcularPlazo(programa, fecha) {
    setPlPrograma(programa)
    if (/^\d{4}-\d{2}-\d{2}$/.test(fecha)) setPlFecha(fecha)
    const r = await postJson('/api/plazo', { programa, fecha })
    if (r.error) { setErrorPlazo(r.error.replace('datos no válidos: ', '')); return }
    pintarPlazo(r)
  }

  function ejemploPlazo(prog, caso) {
    const [meses, dias] = MESES_ATRAS[caso], d = new Date()
    d.setDate(1); d.setMonth(d.getMonth() - meses); d.setDate(Math.min(new Date().getDate(), 28) - dias)
    calcularPlazo(prog, isoLocal(d))
  }

  async function preguntar(texto) {
    if (!texto.trim()) return
    setRespuesta('pensando')
    const r = await postJson('/api/chat', { q: texto, hilo: HILO, cut: formRef.current.cut })
    let extra = '', limpiar = false
    if (r.modo === 'elegibilidad') {
      pintarProgramas(r, r.hogar)
      const f = {}
      Object.entries(r.hogar || {}).forEach(([k, v]) => {
        if (BOOLS.includes(k)) f[k] = !!v
        else if (k === 'rsh_percent') f[k] = TRAMOS_RSH.includes(String(v)) ? String(v) : ''
        else if (k in FORM_VACIO) f[k] = String(v ?? '')
      })
      ponerForm(f)
      extra = `Mira el resultado arriba, en el paso 1. ${r.texto ? 'Respóndeme aquí mismo.' : ''}`
      limpiar = true
    }
    if (r.modo === 'seguimiento' && r.plazo) {
      pintarPlazo(r.plazo)
      setPlPrograma(r.plazo.programa)
      if (r.plazo.precision === 'dia') setPlFecha(r.plazo.emision)
      extra = 'Mira la línea de tiempo arriba, en el paso 3.'
      limpiar = true
    }
    if (r.modo === 'seguimiento' && !r.plazo) limpiar = true
    if (r.modo === 'comuna') {
      pintarComuna(r.comuna)
      ponerForm({ cut: r.comuna.datos.cut })
      extra = 'Mira el detalle arriba, en el paso 2.'
    }
    if (limpiar) { setQ(''); qRef.current?.focus() }
    setRespuesta({ ...r, extra })
  }
  const preguntarEjemplo = texto => { setQ(texto); preguntar(texto) }

  // Carga inicial. ?ej=maria&plazo=ds01:2025-03-10&ficha=1&q=... deja la demo armada al abrir
  useEffect(() => {
    const catalogo = getJson('/api/plazos').then(d => {
      setPlanes(d.programas)
      setPlPrograma(actual => actual || d.programas[0]?.clave || '')
    })
    getJson('/api/comuna?cut=13101').then(c => { if (c.oficinas) setBase(c) })
    getJson('/api/comunas').then(async d => {
      setInfo(d)
      const u = new URLSearchParams(location.search)
      if (EJ[u.get('ej')]) { cargarEjemplo(u.get('ej')); await revisar() }
      if (u.get('plazo')) { await catalogo; const [prog, fecha] = u.get('plazo').split(':'); await calcularPlazo(prog, fecha) }
      if (u.get('q')) preguntarEjemplo(u.get('q'))
      if (u.get('ficha')) setFichaAbierta(true)
    })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const abrirFicha = () => setFichaAbierta(true)
  const cerrarFicha = useCallback(() => setFichaAbierta(false), [])
  const sinFicha = !(chequeo || plazo)
  const d = comuna?.datos
  const etiquetaFecha = planes.find(p => p.clave === plPrograma)?.fecha_base || 'Fecha de emisión del certificado'
  const atencion = {
    hogar: chequeo?.hogar, programas: chequeo?.programas, resumen: chequeo?.resumen, plazo,
    comuna: d?.comuna, oficinas: comuna?.oficinas || base?.oficinas || [], fuenteTerritorio: (comuna || base)?.fuente || '',
  }
  const campo = k => ({ id: k, value: form[k], onChange: ev => ponerForm({ [k]: ev.target.value }) })
  const casilla = k => ({ id: k, type: 'checkbox', checked: form[k], onChange: ev => ponerForm({ [k]: ev.target.checked }) })

  return (
    <>
      <header>
        <div>
          <div className="sello">Prototipo · Región Metropolitana · datos a octubre de 2026</div>
          <h1>Del subsidio <em>a la llave</em></h1>
          <p className="bajada">Dinos cuatro cosas de tu hogar y te mostramos a qué subsidio puedes postular, qué te falta, cómo le va a la gente de tu comuna y qué dice la norma, con su cita.</p>
        </div>
        <div className="estado" id="estado">
          {info ? (
            <>
              <b>{fmt(info.fragmentos)}</b> fragmentos oficiales<br />
              {info.comunas.length} comunas · modelo: <b>{info.modelo ? 'activo, citas verificadas' : 'sin llave, muestra fragmentos'}</b>
            </>
          ) : 'cargando…'}
        </div>
      </header>

      <main>
        <section className="paso">
          <div>
            <div className="num">1 · Tu hogar</div>
            <h2>¿A qué puedo postular?</h2>
            <p className="nota">El cálculo lo hacen reglas escritas a partir de las fichas oficiales, no un modelo de lenguaje.</p>
            <form className="hoja" id="form" onSubmit={ev => { ev.preventDefault(); revisar() }}>
              <div className="ejemplos">
                {[['maria', 'María, 34, dos hijos'], ['rosa', 'Rosa, 68, pensionada'], ['diego', 'Diego, 29, solo']].map(([k, t]) => (
                  <button key={k} type="button" className="ghost" onClick={() => { cargarEjemplo(k); revisar() }}>{t}</button>
                ))}
              </div>
              <div className="dos">
                <div><label htmlFor="age">Edad</label><input {...campo('age')} type="number" min="15" max="110" /></div>
                <div><label htmlFor="family_size">Personas en el hogar</label><input {...campo('family_size')} type="number" min="1" max="20" /></div>
              </div>
              <label htmlFor="rsh_percent">Tramo del Registro Social de Hogares</label>
              <select {...campo('rsh_percent')}>
                <option value="">No lo sé</option>
                {TRAMOS_RSH.map(t => <option key={t}>{t}</option>)}
              </select>
              <div className="dos">
                <div><label htmlFor="savings_uf">Ahorro <small>(UF)</small></label><input {...campo('savings_uf')} type="number" min="0" step="0.5" /></div>
                <div><label htmlFor="savings_account_months">Meses de la libreta</label><input {...campo('savings_account_months')} type="number" min="0" /></div>
              </div>
              <label htmlFor="monthly_income_uf">Ingreso mensual del hogar <small>(UF, aproximado)</small></label>
              <input {...campo('monthly_income_uf')} type="number" min="0" step="0.5" />
              <label htmlFor="cut">Comuna</label>
              <select id="cut" value={form.cut} onChange={ev => cambiarComuna(ev.target.value)}>
                <option value="">Elegir…</option>
                {(info?.comunas || []).map(c => <option key={c.cut} value={c.cut}>{c.comuna}</option>)}
              </select>
              <div className="checks">
                <label><input {...casilla('owns_home')} /> Quien postula, o alguien que postula con él, es dueño de una vivienda</label>
                <label><input {...casilla('has_disability')} /> Persona con discapacidad</label>
                <label><input {...casilla('foreigner_without_permanent_residence')} /> Extranjero sin residencia definitiva</label>
              </div>
              <button style={{ width: '100%', marginTop: 16 }}>Revisar requisitos</button>
              <button type="button" className="ghost btn-ficha" style={{ width: '100%', marginTop: 8 }} disabled={sinFicha} onClick={abrirFicha}>Imprimir ficha para el vecino</button>
              <div className="sin-rut">No pedimos RUT, ClaveÚnica ni dirección. Nada se guarda.</div>
            </form>
          </div>
          <div>
            <div id="resumen">
              {chequeo && (
                <div className="aviso">
                  <b>Cumples los requisitos básicos de {chequeo.resumen.cumple} de {chequeo.resumen.total} programas.</b> {chequeo.resumen.aviso}
                </div>
              )}
            </div>
            <div className="tarjetas" id="tarjetas" key={vuelta}>
              {errorChequeo ? <div className="vacio">{errorChequeo}</div>
                : chequeo ? <Tarjetas programas={chequeo.programas} />
                  : <div className="vacio">Completa los datos o elige un ejemplo. Verás cada programa con lo que cumples, lo que te falta y la ficha oficial de donde sale.</div>}
            </div>
          </div>
        </section>

        <section className="paso">
          <div>
            <div className="num">2 · Tu comuna</div>
            <h2 id="titulo-comuna">{d ? `¿Cómo le va a la gente en ${d.comuna}?` : '¿Cómo le va a la gente acá?'}</h2>
            <p className="nota">Ganar el subsidio no es el final: muchos no logran usarlo. Estas son las cifras del MINVU para la comuna.</p>
            <div className="hoja" id="oficinas" style={{ fontSize: 14 }}>
              <b>Oficinas del SERVIU Metropolitano</b>
              <div id="lista-oficinas" className="nota" style={{ margin: '8px 0 0' }}>
                {(comuna?.oficinas || []).map((o, i) => (
                  <div key={i} style={{ marginBottom: 8 }}>
                    <b>{o.comuna || o.tipo}</b> · {o.direccion}<br />{o.horario} · tel. {o.telefono}
                  </div>
                ))}
              </div>
            </div>
          </div>
          <div>
            <div id="cifras">
              {d ? (
                <div className="cifras">
                  <Cifra valor={fmt(d.ds1_seleccion_pct) + ' %'} pct={d.ds1_seleccion_pct}
                    texto={`de quienes postularon al DS 1 fueron seleccionados (2021 a 2025; ${fmt(d.ds1_seleccionados)} de ${fmt(d.ds1_postulantes)})`} />
                  <Cifra valor={fmt(d.ds1_pago_pct) + ' %'} pct={d.ds1_pago_pct}
                    texto="de quienes ganaron el DS 1 llegaron a usarlo (cohortes 2015 a 2020)" />
                  <Cifra valor={fmt(d.ds52_uso_pct) + ' %'} pct={d.ds52_uso_pct} mal={d.ds52_uso_pct < 50}
                    texto="de quienes ganaron el subsidio de arriendo llegaron a usarlo (2019 a 2023)" />
                  <Cifra valor={fmt(d.sin_usar)} texto="subsidios ganados y no usados, estimados" />
                  <Cifra valor={fmt(d.deficit)} texto={`hogares en déficit habitacional (${fmt(d.deficit_pct)} % de la comuna)`} />
                </div>
              ) : <div className="vacio">Elige una comuna en el paso 1.</div>}
            </div>
            <div id="proyectos">
              {comuna && (comuna.proyectos.length ? (
                <>
                  <div className="nota"><b>{comuna.proyectos.length} proyectos con subsidio en la comuna</b> ({comuna.fuente})</div>
                  <div className="tabla">
                    <table>
                      <thead><tr><th>Proyecto</th><th>Programa</th><th>Año</th><th>Estado de la obra</th><th>Viviendas</th></tr></thead>
                      <tbody>
                        {comuna.proyectos.map((p, i) => (
                          <tr key={i}><td>{p.nombre}</td><td>{p.programa}</td><td>{p.anio || ''}</td><td>{p.estado}</td><td className="n">{fmt(p.viviendas)}</td></tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </>
              ) : <div className="vacio">El geoportal del MINVU no registra proyectos DS 19 ni DS 49 en esta comuna.</div>)}
            </div>
          </div>
        </section>

        <section className="paso" id="ganado">
          <div>
            <div className="num">3 · Ya gané el subsidio</div>
            <h2>¿Cuándo se me vence?</h2>
            <p className="nota">Con el programa y la fecha del certificado se calcula el vencimiento, qué se puede pedir y hasta cuándo. Los plazos son reglas guardadas como datos, cada una con su artículo.</p>
            <form className="hoja" id="fplazo" onSubmit={ev => { ev.preventDefault(); calcularPlazo(plPrograma, plFecha) }}>
              <div className="ejemplos">
                {[['ds01', 'por_vencer', 'DS 1, por vencer'], ['ds01', 'vencido', 'DS 1, vencido'], ['ds49', 'vigente', 'DS 49, vigente']].map(([prog, caso, t]) => (
                  <button key={t} type="button" className="ghost" onClick={() => ejemploPlazo(prog, caso)}>{t}</button>
                ))}
              </div>
              <label htmlFor="pl-programa">Subsidio ganado</label>
              <select id="pl-programa" value={plPrograma} onChange={ev => setPlPrograma(ev.target.value)}>
                {planes.map(p => <option key={p.clave} value={p.clave}>{p.nombre}</option>)}
              </select>
              <label htmlFor="pl-fecha" id="pl-etiqueta">{etiquetaFecha}</label>
              <input id="pl-fecha" type="date" required max={isoLocal(new Date())} value={plFecha} onChange={ev => setPlFecha(ev.target.value)} />
              <button style={{ width: '100%', marginTop: 16 }}>Calcular vencimiento</button>
              <div className="sin-rut" id="pl-nota">Solo se usa la fecha: no se pide el número del certificado.</div>
            </form>
          </div>
          <div id="plazo">
            {errorPlazo ? <div className="vacio">{errorPlazo}</div>
              : plazo ? <Plazo p={plazo} onFicha={abrirFicha} />
                : <div className="vacio">Elige el subsidio y la fecha que aparece en el certificado, o prueba un ejemplo. Verás la línea de tiempo con cada plazo y el artículo que lo fija.</div>}
          </div>
        </section>

        <section className="paso">
          <div>
            <div className="num">4 · Tus dudas</div>
            <h2>¿Qué dice la norma?</h2>
            <p className="nota">Busca en los decretos y fichas oficiales. Cada respuesta trae la cita textual y el enlace; si no hay respaldo, lo dice.</p>
            <div className="hoja">
              {PREGUNTAS.map(([titulo, estilo, lista]) => (
                <Fragment key={titulo}>
                  <b style={{ fontSize: 13 }}>{titulo}</b>
                  <div className="ejemplos" style={estilo}>
                    {lista.map(([texto, corto]) => (
                      <button key={corto} className="ghost" onClick={() => preguntarEjemplo(texto)}>{corto}</button>
                    ))}
                  </div>
                </Fragment>
              ))}
            </div>
          </div>
          <div>
            <form className="pregunta" id="fq" onSubmit={ev => { ev.preventDefault(); preguntar(q) }}>
              <input id="q" ref={qRef} value={q} onChange={ev => setQ(ev.target.value)} placeholder="Ej.: Tengo 34 años, dos hijos y 12 UF ahorradas, ¿a qué califico?" autoComplete="off" />
              <button>Preguntar</button>
            </form>
            <div id="respuesta">
              {respuesta === 'pensando' ? <div className="vacio" style={{ marginTop: 16 }}>Pensando…</div>
                : respuesta ? <Respuesta r={respuesta} />
                  : <div className="vacio" style={{ marginTop: 16 }}>Prueba con una de las preguntas de la izquierda.</div>}
            </div>
          </div>
        </section>
      </main>
      <Ficha abierta={fichaAbierta} atencion={atencion} onCerrar={cerrarFicha} />
      <footer>Orientación basada en documentos oficiales (decretos en la Biblioteca del Congreso, fichas de ChileAtiende, estadísticas del MINVU). No reemplaza la postulación ni la evaluación del SERVIU.</footer>
    </>
  )
}
