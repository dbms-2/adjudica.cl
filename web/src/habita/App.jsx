import { useCallback, useEffect, useRef, useState } from 'react'
import { getJson, postJson } from '../lib/api.js'
import {
  CASOS_EJEMPLO, CODIGO_EJEMPLO, GLOSARIO, HILO, INST, NAV, PREGUNTAS, SALUDO, SIM_INICIAL, SUG, SUG_RESULTADO, VISTAS, plano,
} from './datos.js'
import { Casos, Proyectos, Resumen, Simulador } from './municipio.jsx'
import { AyudaCtx, Inicio, Paso, Respuestas, Resultado, Seguimiento } from './vecino.jsx'

export default function App() {
  /* ---------- navegación y comuna ---------- */
  const [vista, setVista] = useState(null) // null hasta que cargan las comunas: no se muestra ninguna sección
  const [comunas, setComunas] = useState([])
  const [cut, setCut] = useState('')
  const [comuna, setComuna] = useState(null)
  const [catastro, setCatastro] = useState(null)
  const [lista, setLista] = useState(null)
  const rol = vista && vista[0] === 'm' ? 'muni' : 'vecino'

  /* ---------- vecino ---------- */
  const [hogar, setHogar] = useState({})
  const [pasoN, setPasoN] = useState(0)
  const [fase, setFase] = useState('preguntas') // preguntas | cargando | resultado
  const [pintado, setPintado] = useState(0) // cada «pintar paso» vuelve a montar la pregunta
  const [res, setRes] = useState(null)
  const [enviado, setEnviado] = useState(null)
  const [casos, setCasos] = useState(CASOS_EJEMPLO)
  const [codigo, setCodigo] = useState('')
  const [buscado, setBuscado] = useState(null)

  /* ---------- municipio: simulador ---------- */
  const [sim, setSim] = useState(SIM_INICIAL)
  const [costos, setCostos] = useState(() => Object.fromEntries(INST.map(i => [i.id, i.uf])))

  /* ---------- asistente y accesibilidad ---------- */
  const [abierto, setAbierto] = useState(false)
  const [foco, setFoco] = useState(0)
  const [mensajes, setMensajes] = useState([])
  const [sugeridas, setSugeridas] = useState(null) // null: las sugerencias por defecto de la vista
  const [pregunta, setPregunta] = useState('')
  const [contraste, setContraste] = useState(false)
  const zoom = useRef(1), nMsj = useRef(0), refHilo = useRef(null), refPregunta = useRef(null)

  // Valores vigentes para las funciones asíncronas y los manejadores que se llaman en cadena.
  const est = useRef({})
  est.current = { ...est.current, vista, fase, codigo }

  const pintarPaso = n => {
    if (n !== undefined) setPasoN(n)
    setFase('preguntas'); est.current.fase = 'preguntas'
    setPintado(x => x + 1)
  }
  const pintarSeg = (valor = est.current.codigo) => {
    const cod = valor.trim().toUpperCase() || CODIGO_EJEMPLO
    setCodigo(cod); setBuscado(cod)
  }
  const ir = (id, codigoSeg) => {
    setVista(id); est.current.vista = id
    history.replaceState(null, '', '#' + id); window.scrollTo(0, 0)
    if (id === 'v-diag' && est.current.fase !== 'resultado') pintarPaso()
    if (id === 'v-seg') pintarSeg(codigoSeg)
    setSugeridas(null)
  }

  const cargarComuna = async nuevo => {
    est.current.cut = nuevo; setCut(nuevo)
    const c = await getJson('/api/municipio?cut=' + nuevo)
    if (est.current.cut !== nuevo) return false
    setComuna(c); setCatastro(null); setLista(null)
    return true
  }
  const cambiarComuna = async nuevo => { if (await cargarComuna(nuevo)) ir(est.current.vista) }

  /* ---------- inicio ---------- */
  useEffect(() => {
    (async () => {
      const c = await getJson('/api/comunas')
      setComunas(c.comunas)
      await cargarComuna(new URLSearchParams(location.search).get('cut') || '13127')
      const h = location.hash.slice(1)
      ir(VISTAS.includes(h) ? h : 'v-inicio')
    })()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  // El catastro se pide la primera vez que se abre la bandeja o el simulador de cada comuna.
  useEffect(() => {
    if (!comuna || catastro || (vista !== 'm-casos' && vista !== 'm-sim')) return
    let vivo = true
    getJson('/api/catastro?cut=' + cut).then(c => { if (vivo) setCatastro(c) })
    return () => { vivo = false }
  }, [vista, comuna, catastro, cut])

  /* ---------- vecino: diagnóstico ---------- */
  const calcular = async h => {
    setFase('cargando'); est.current.fase = 'cargando'
    const r = await postJson('/api/chequeo', { ...Object.fromEntries(Object.entries(h).filter(([, v]) => v !== null)), cut: est.current.cut })
    setRes({ r, hogar: h }); setEnviado(null)
    setFase('resultado'); est.current.fase = 'resultado'
    setSugeridas(SUG_RESULTADO)
  }
  const responder = valor => {
    const h = { ...hogar, [PREGUNTAS[pasoN].k]: valor }
    setHogar(h)
    const falta = PREGUNTAS.findIndex(p => h[p.k] === undefined)
    if (pasoN < PREGUNTAS.length - 1) pintarPaso(pasoN + 1)
    else if (falta >= 0) pintarPaso(falta)
    else calcular(h)
  }
  const enviar = () => {
    const c = 'HAB-' + cut.slice(-3) + '-' + Math.floor(1000 + Math.random() * 9000)
    setCasos(cs => ({ ...cs, [c]: { n: 'Tu caso (simulado)', e: 0, dias: 0, quien: 'Oficina de Vivienda', ep: 'Sin entidad: postulación individual' } }))
    setEnviado(c)
  }

  /* ---------- asistente ---------- */
  const decir = msj => { const id = ++nMsj.current; setMensajes(m => [...m, { id, ...msj }]); return id }
  const abrir = () => {
    setAbierto(true)
    setMensajes(m => (m.length ? m : [{ id: ++nMsj.current, quien: 'el', texto: SALUDO }]))
    setFoco(x => x + 1)
  }
  const oficial = async q => {
    const id = decir({ quien: 'el', texto: 'Buscando en los textos oficiales…' })
    const cambiar = msj => setMensajes(m => m.map(x => (x.id === id ? { id, quien: 'el', ...msj } : x)))
    try {
      const r = await postJson('/api/chat', { q, hilo: HILO, cut: est.current.cut })
      cambiar({ texto: r.texto || 'No encontré una respuesta en los documentos cargados.', fuentes: (r.fuentes || []).slice(0, 2) })
    } catch {
      cambiar({ texto: 'No pude conectarme con el servidor. Intenta de nuevo.' })
    }
  }
  const preguntar = texto => {
    const q = texto.trim()
    if (!q) return
    decir({ quien: 'yo', texto: q }); setPregunta('')
    const g = Object.values(GLOSARIO).find(([t]) => plano(t) === plano(q))
    if (g) decir({ quien: 'el', texto: g[1], oficial: q })
    else oficial(q)
  }
  const abrirYPreguntar = q => { abrir(); preguntar(q) }
  const preguntarGlosario = useCallback(t => abrirYPreguntar(GLOSARIO[t][0]), []) // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => { if (refHilo.current) refHilo.current.scrollTop = 1e6 }, [mensajes])
  useEffect(() => { if (foco) refPregunta.current?.focus() }, [foco])

  /* ---------- accesibilidad: tamaño de texto y contraste ---------- */
  const escalar = d => { zoom.current = Math.min(1.3, Math.max(0.9, zoom.current + d)); document.body.style.zoom = zoom.current }
  const alternarContraste = () => setContraste(document.body.classList.toggle('contraste'))

  const catastroListo = catastro?.listas ? catastro : null
  const comunaLista = comuna?.resumen ? comuna : null
  const oculto = id => vista !== id

  return (
    <AyudaCtx.Provider value={preguntarGlosario}>
      <div className="franja">
        <span><b>Prototipo de interfaces.</b> Las cifras de la comuna son reales; los casos y hogares son de ejemplo.</span>
        <span className="acc">
          <span>Transparencia activa</span><span>Solicitud de información</span><span>Ley de Lobby</span>
          <button type="button" id="a-menos" aria-label="Reducir el tamaño del texto" onClick={() => escalar(-0.1)}>A−</button>
          <button type="button" id="a-mas" aria-label="Aumentar el tamaño del texto" onClick={() => escalar(0.1)}>A+</button>
          <button type="button" id="a-con" aria-pressed={contraste} onClick={alternarContraste}>Alto contraste</button>
        </span>
      </div>
      <header>
        <div className="barra">
          <div className="marca"><span className="escudo" aria-hidden="true">H</span><span>HABITA+<small id="muni">{comuna?.comuna ? 'Municipalidad de ' + comuna.comuna : 'Municipalidad'}</small></span></div>
          <div className="rol" role="group" aria-label="Quién usa el sistema">
            <button type="button" aria-pressed={vista ? rol === 'vecino' : undefined} onClick={() => ir('v-inicio')}>Soy vecino</button>
            <button type="button" aria-pressed={vista ? rol === 'muni' : undefined} onClick={() => ir('m-resumen')}>Soy funcionario</button>
          </div>
          <label className="nota" htmlFor="cut">Comuna</label>
          <select id="cut" value={cut} onChange={e => cambiarComuna(e.target.value)}>
            {comunas.map(x => <option key={x.cut} value={x.cut}>{x.comuna}</option>)}
          </select>
        </div>
        <nav id="nav" aria-label="Secciones">
          {vista && NAV[rol].map(([id, t]) => (
            <button type="button" key={id} aria-current={id === vista ? 'page' : undefined} onClick={() => ir(id)}>{t}</button>
          ))}
        </nav>
      </header>

      <main id="main" tabIndex={-1}>
        {/* ================= VECINO ================= */}
        <section id="v-inicio" hidden={oculto('v-inicio')}><Inicio ir={ir} /></section>

        <section id="v-diag" hidden={oculto('v-diag')}>
          <div className="diag" id="diag" hidden={fase !== 'preguntas'}>
            <Paso key={pintado} pasoN={pasoN} hogar={hogar} alResponder={responder} alAtras={() => pintarPaso(pasoN - 1)} />
            <Respuestas pasoN={pasoN} hogar={hogar} alElegir={pintarPaso} />
          </div>
          {fase === 'resultado' && res && (
            <Resultado r={res.r} hogar={res.hogar} enviado={enviado}
              alCambiar={() => pintarPaso(0)}
              alEnviar={enviar}
              alOtra={() => { setHogar({}); pintarPaso(0) }}
              alVerSeguimiento={() => ir('v-seg', enviado)} />
          )}
        </section>

        <section id="v-seg" hidden={oculto('v-seg')}>
          <Seguimiento codigo={codigo} setCodigo={setCodigo} buscado={buscado} casos={casos} alBuscar={pintarSeg} alPreguntar={abrirYPreguntar} />
        </section>

        {/* ================= MUNICIPIO ================= */}
        <section id="m-resumen" hidden={oculto('m-resumen')}>{comunaLista && <Resumen comuna={comunaLista} />}</section>
        <section id="m-casos" hidden={oculto('m-casos')}><Casos catastro={catastroListo} lista={lista} setLista={setLista} /></section>
        <section id="m-sim" hidden={oculto('m-sim')}>
          <Simulador comuna={comunaLista} catastro={comunaLista && catastroListo} sim={sim} setSim={setSim} costos={costos} setCostos={setCostos} />
        </section>
        <section id="m-proy" hidden={oculto('m-proy')}>{comunaLista && <Proyectos comuna={comunaLista} />}</section>
      </main>

      <footer>
        <div><span>Oficina de Vivienda · lunes a viernes, 8:30 a 14:00</span><span>OIRS</span><span>Transparencia activa</span><span>Accesibilidad</span></div>
        <span>HABITA+ es un prototipo de hackathon. No reemplaza la postulación oficial ni la evaluación del SERVIU. Reglas de los programas leídas en ChileAtiende entre el 9 de octubre y el 3 de diciembre de 2026.</span>
      </footer>

      <button className="btn" id="abrir" type="button" hidden={abierto} onClick={abrir}>¿No entendiste algo? Pregunta</button>
      <aside id="asistente" hidden={!abierto} aria-label="Asistente">
        <header><b>Asistente de la Oficina de Vivienda</b><button id="cerrar" type="button" aria-label="Cerrar" onClick={() => setAbierto(false)}>✕</button></header>
        <div id="hilo" aria-live="polite" ref={refHilo}>
          {mensajes.map(m => (
            <div className={'msj ' + m.quien} key={m.id}>
              {m.texto}
              {m.oficial && (
                <cite>Explicación en simple de la Oficina de Vivienda. <a href="#" onClick={e => { e.preventDefault(); oficial(m.oficial) }}>Ver el texto oficial</a></cite>
              )}
              {m.fuentes?.map((f, i) => (
                <cite key={i}>«{(f.quote || '').slice(0, 220)}{(f.quote || '').length > 220 ? '…' : ''}»<br />{f.doc}, {f.article || ''} · <a href={f.url} target="_blank" rel="noopener">ver fuente</a></cite>
              ))}
            </div>
          ))}
        </div>
        <div className="sugeridas" id="sugeridas">
          {vista && (sugeridas || SUG[vista[0]]).map(s => <button type="button" key={s} onClick={() => preguntar(s)}>{s}</button>)}
        </div>
        <form id="f" onSubmit={e => { e.preventDefault(); preguntar(pregunta) }}>
          <input id="pregunta" ref={refPregunta} placeholder="Escribe tu duda con tus palabras" autoComplete="off" aria-label="Tu pregunta" value={pregunta} onChange={e => setPregunta(e.target.value)} />
          <button className="btn" style={{ padding: '10px 18px' }}>Enviar</button>
        </form>
      </aside>
    </AyudaCtx.Provider>
  )
}
