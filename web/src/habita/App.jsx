import { useCallback, useEffect, useRef, useState } from 'react'
import { getJson, postJson } from '../lib/api.js'
import {
  GLOSARIO, HILO, INST, NAV, PREGUNTAS, SALUDO, SIM_INICIAL, SUG, SUG_RESULTADO, VISTAS, plano,
} from './datos.js'
import { Casos, Proyectos, Recibidos, Resumen, Simulador } from './municipio.jsx'
import { Ayuda, AyudaCtx, Guia, Intro, Paso, Respuestas, Resultado } from './vecino.jsx'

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
  const [envio, setEnvio] = useState(null) // null | 'form' | 'enviando'
  const [enviado, setEnviado] = useState(null) // respuesta del servidor: código, comuna y fecha
  const [errorEnvio, setErrorEnvio] = useState('')

  /* ---------- municipio: casos enviados por vecinos ---------- */
  const [recibidos, setRecibidos] = useState(null)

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
  est.current = { ...est.current, vista, fase }

  const pintarPaso = n => {
    if (n !== undefined) setPasoN(n)
    setFase('preguntas'); est.current.fase = 'preguntas'
    setPintado(x => x + 1)
  }
  const ir = id => {
    setVista(id); est.current.vista = id
    history.replaceState(null, '', '#' + id); window.scrollTo(0, 0)
    if (id === 'v-diag' && est.current.fase !== 'resultado') pintarPaso()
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
      ir(VISTAS.includes(h) ? h : 'v-diag')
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

  // Los casos enviados por vecinos se piden cada vez que se abre la bandeja o cambia la comuna.
  const cargarRecibidos = async () => {
    const pedido = est.current.cut
    const r = await getJson('/api/casos?cut=' + pedido)
    if (est.current.cut === pedido) setRecibidos(r)
  }
  // El funcionario cambia el estado o agrega una nota; luego se vuelve a pedir la bandeja.
  const seguirCaso = async (codigo, cambio) => {
    try {
      const r = await postJson('/api/casos/' + encodeURIComponent(codigo), { cut: est.current.cut, ...cambio })
      if (!r.error) await cargarRecibidos()
      return r
    } catch {
      return { error: 'No se pudo guardar. Revisa la conexión e intenta de nuevo.' }
    }
  }
  useEffect(() => {
    if (vista === 'm-casos' && cut) cargarRecibidos()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [vista, cut])

  /* ---------- vecino: diagnóstico ---------- */
  const calcular = async h => {
    setFase('cargando'); est.current.fase = 'cargando'
    const r = await postJson('/api/chequeo', { ...Object.fromEntries(Object.entries(h).filter(([, v]) => v !== null)), cut: est.current.cut })
    setRes({ r, hogar: h }); setEnviado(null); setEnvio(null); setErrorEnvio('')
    setFase('resultado'); est.current.fase = 'resultado'
    setSugeridas(SUG_RESULTADO)
    window.scrollTo(0, 0)
  }
  const responder = valor => {
    const h = { ...hogar, [PREGUNTAS[pasoN].k]: valor }
    setHogar(h)
    const falta = PREGUNTAS.findIndex(p => h[p.k] === undefined)
    if (pasoN < PREGUNTAS.length - 1) pintarPaso(pasoN + 1)
    else if (falta >= 0) pintarPaso(falta)
    else calcular(h)
  }
  // El caso queda guardado en el servidor y aparece en la bandeja de la oficina de la misma comuna.
  const enviar = async contacto => {
    setEnvio('enviando'); setErrorEnvio('')
    try {
      const r = await postJson('/api/casos', { cut: est.current.cut, hogar: res.hogar, contacto, autoriza: true })
      if (r.error) {
        setErrorEnvio('No pudimos enviar tu caso: ' + r.error.replace('datos no válidos: ', '') + '.')
        setEnvio('form')
      } else {
        setEnviado(r); setEnvio(null)
      }
    } catch {
      setErrorEnvio('No pudimos conectar con la oficina. Revisa tu conexión e intenta de nuevo.')
      setEnvio('form')
    }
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
          <div className="marca"><span><span className="logo" aria-label="adjudica.cl">adjudica<span>.cl</span></span><small id="muni">{comuna?.comuna ? 'Municipalidad de ' + comuna.comuna : 'Municipalidad'}</small></span></div>
          <div className="rol" role="group" aria-label="Quién usa el sistema">
            <button type="button" aria-pressed={vista ? rol === 'vecino' : undefined} onClick={() => ir('v-diag')}>Soy vecino</button>
            <button type="button" aria-pressed={vista ? rol === 'muni' : undefined} onClick={() => ir('m-casos')}>Soy funcionario</button>
          </div>
          <label className="nota" htmlFor="cut">Comuna</label>
          <select id="cut" value={cut} onChange={e => cambiarComuna(e.target.value)}>
            {comunas.map(x => <option key={x.cut} value={x.cut}>{x.comuna}</option>)}
          </select>
        </div>
        {/* Con una sola sección (el vecino) no hay pestañas que elegir. */}
        {vista && NAV[rol].length > 1 && (
          <nav id="nav" aria-label="Secciones">
            {NAV[rol].map(([id, t]) => (
              <button type="button" key={id} aria-current={id === vista ? 'page' : undefined} onClick={() => ir(id)}>{t}</button>
            ))}
          </nav>
        )}
      </header>

      <main id="main" tabIndex={-1}>
        {/* ================= VECINO: una sola pestaña, información y recorrido guiado ================= */}
        <section id="v-diag" hidden={oculto('v-diag')}>
          {fase === 'preguntas' && <Intro comuna={comuna?.comuna} />}
          <Guia etapa={fase !== 'resultado' ? 0 : enviado ? 3 : envio ? 2 : 1} />
          <div className="diag" id="diag" hidden={fase !== 'preguntas'}>
            <Paso key={pintado} pasoN={pasoN} hogar={hogar} alResponder={responder} alAtras={() => pintarPaso(pasoN - 1)} />
            <Respuestas pasoN={pasoN} hogar={hogar} alElegir={pintarPaso} />
          </div>
          {fase === 'preguntas' && (
            <p className="gratis" style={{ marginTop: 24 }}><b>Este trámite es gratuito.</b> Nadie puede cobrarte por inscribirte, por postular ni por «asegurar un cupo». Si alguien te pide dinero, avisa a la Oficina de Vivienda. <Ayuda t="cobros" etiqueta="Explícame por qué es gratuito" /></p>
          )}
          {fase === 'resultado' && res && (
            <Resultado r={res.r} hogar={res.hogar} comuna={comuna?.comuna} envio={envio} enviado={enviado} errorEnvio={errorEnvio}
              alCambiar={() => pintarPaso(0)}
              alAbrirEnvio={() => { setEnvio('form'); setErrorEnvio('') }}
              alEnviar={enviar}
              alCancelarEnvio={() => { setEnvio(null); setErrorEnvio('') }}
              alOtra={() => { setHogar({}); setEnviado(null); setEnvio(null); pintarPaso(0) }} />
          )}
        </section>

        {/* ================= MUNICIPIO ================= */}
        <section id="m-resumen" hidden={oculto('m-resumen')}>{comunaLista && <Resumen comuna={comunaLista} />}</section>
        <section id="m-casos" hidden={oculto('m-casos')}>
          <Recibidos datos={recibidos} alActualizar={cargarRecibidos} alSeguir={seguirCaso} />
          {/* Muestra de cómo se vería un catastro completo. Son hogares inventados: va plegado y rotulado. */}
          <details className="demo">
            <summary>Ver un catastro de ejemplo (hogares inventados)</summary>
            <Casos catastro={catastroListo} lista={lista} setLista={setLista} />
          </details>
        </section>
        <section id="m-sim" hidden={oculto('m-sim')}>
          <Simulador comuna={comunaLista} catastro={comunaLista && catastroListo} sim={sim} setSim={setSim} costos={costos} setCostos={setCostos} />
        </section>
        <section id="m-proy" hidden={oculto('m-proy')}>{comunaLista && <Proyectos comuna={comunaLista} />}</section>
      </main>

      <footer>
        <div><span>Oficina de Vivienda · lunes a viernes, 8:30 a 14:00</span><span>OIRS</span><span>Transparencia activa</span><span>Accesibilidad</span></div>
        <span>adjudica.cl es un prototipo de hackathon. No reemplaza la postulación oficial ni la evaluación del SERVIU. Reglas de los programas leídas en ChileAtiende entre el 9 de octubre y el 3 de diciembre de 2026.</span>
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
