import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react'
import { getJson, postJson } from '../lib/api.js'
import {
  CLAVE_AVANCE, CUENTA_DEMO, GLOSARIO, guardarAvance, HILO, INST, NAV, NOMBRE_COMUNA, preguntasPara, restaurarAvance, separarRespuestas, SIM_INICIAL, SUG, SUG_RESULTADO, VISTAS, plano,
} from './datos.js'
import { Robot, SALUDO_MUNI, SALUDO_VECINO, consejosAdi, recomendarMuni, recomendarVecino } from './adi.jsx'
import { Ayuda, AyudaCtx, Consulta, Guia, Intro, Paso, Respuestas, Resultado } from './vecino.jsx'
import { BotonVoz, Escuchar } from './voz.jsx'
import { medir } from './medir.js'
import { atraparFoco } from './foco.js'
import { OtraPestana } from './rutas.jsx'

// El panel del funcionario se descarga solo cuando alguien entra a él: el vecino no baja ese código.
// municipio.jsx reexporta la bandeja (bandeja.jsx), así que el expediente y la mesa de trabajo van en el mismo trozo.
const deMunicipio = nombre => lazy(() => import('./municipio.jsx').then(m => ({ default: m[nombre] })))
const Login = deMunicipio('Login'), Proyectos = deMunicipio('Proyectos')
const Recibidos = deMunicipio('Recibidos'), Resumen = deMunicipio('Resumen'), Simulador = deMunicipio('Simulador')
const Metricas = lazy(() => import('./metricas.jsx').then(m => ({ default: m.Metricas })))

export default function App() {
  /* ---------- navegación y comuna ---------- */
  const [vista, setVista] = useState(null) // null hasta que cargan las comunas: no se muestra ninguna sección
  const [comunas, setComunas] = useState([])
  const [conClave, setConClave] = useState(false) // el servidor exige clave al funcionario: tiene OFICINA_CLAVE
  const [cut, setCut] = useState('')
  const [comuna, setComuna] = useState(null)
  const [catastro, setCatastro] = useState(null)
  const [lista, setLista] = useState(null)
  const rol = vista && vista[0] === 'm' ? 'muni' : 'vecino'
  // Sesión simulada del funcionario: dura mientras la pestaña esté abierta.
  const [sesion, setSesion] = useState(() => { try { return JSON.parse(sessionStorage.getItem('adjudica-sesion')) } catch { return null } })
  const enMuni = rol === 'muni' && Boolean(sesion) && vista !== 'm-login'

  /* ---------- vecino ---------- */
  // Lo que el vecino ya respondió en esta pestaña (sessionStorage): al recargar la página no se pierde.
  const [avance] = useState(() => { try { return restaurarAvance(sessionStorage.getItem(CLAVE_AVANCE)) } catch { return null } })
  const [hogar, setHogar] = useState(avance?.hogar || {})
  const [pasoN, setPasoN] = useState(avance?.pasoN || 0)
  const [fase, setFase] = useState('preguntas') // preguntas | cargando | resultado
  const [pintado, setPintado] = useState(0) // cada «pintar paso» vuelve a montar la pregunta
  const [res, setRes] = useState(null)
  const [envio, setEnvio] = useState(null) // null | 'form' | 'enviando'
  const [enviado, setEnviado] = useState(null) // respuesta del servidor: código, comuna y fecha
  const [errorEnvio, setErrorEnvio] = useState('')
  const [errorDiagnostico, setErrorDiagnostico] = useState('')
  // Aviso de control: { tipo: 'borrado', previo } permite deshacer; 'recuperado' y 'restaurado' solo informan.
  const [control, setControl] = useState(null)
  const refControl = useRef(null)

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
  const [aviso, setAviso] = useState(false) // Adi tiene una recomendación nueva sin leer
  const [consejo, setConsejo] = useState(null) // { texto, sale }: frase que Adi dice de vez en cuando
  const consejosDichos = useRef(new Set()), avisoDicho = useRef(false)
  // Panel de Adi: quién lo abrió (para devolverle el foco al cerrar) y si la persona pidió no ver más globos.
  const refPanel = useRef(null), abridor = useRef(null), volverFoco = useRef(false), callado = useRef(false), globoY = useRef(0)
  const zoom = useRef(1), nMsj = useRef(0), refHilo = useRef(null), refPregunta = useRef(null), dichos = useRef(new Set())

  // Valores vigentes para las funciones asíncronas y los manejadores que se llaman en cadena.
  const est = useRef({})
  est.current = { ...est.current, vista, fase, recibidos, comuna, sesion, aviso, cutVecino: hogar.cut }

  const pintarPaso = n => {
    if (n !== undefined) setPasoN(n)
    setFase('preguntas'); est.current.fase = 'preguntas'
    setPintado(x => x + 1)
    setControl(c => (c?.tipo === 'borrado' ? c : null)) // la opción de deshacer sigue hasta el próximo resultado
  }
  const ir = id => {
    // Las pantallas del funcionario piden iniciar sesión primero.
    if (id[0] === 'm' && id !== 'm-login' && !est.current.sesion) id = 'm-login'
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

  /* ---------- ingreso del funcionario: lo valida el servidor y la comuna viene con la cuenta ---------- */
  const entrar = async (usuario, clave) => {
    // El servidor reconoce la cuenta (una por comuna), comprueba la clave si la exige y entrega el token de la
    // sesión; la bandeja no responde sin él. Un 401 (cuenta o clave) o un 429 (muchos intentos) traen su mensaje.
    let s
    try { s = await postJson('/api/oficina/sesion', conClave ? { usuario, clave } : { usuario }) } catch { return 'No se pudo ingresar. Revisa la conexión e intenta de nuevo.' }
    if (!s?.token) return s?.error || (conClave ? 'Usuario o clave incorrectos.' : 'No se pudo ingresar con esa cuenta.')
    sessionStorage.setItem('adjudica-sesion', JSON.stringify(s))
    setSesion(s); est.current.sesion = s
    setRecibidos(null); setMensajes([]); dichos.current = new Set()
    await cargarComuna(s.cut)
    ir('m-casos')
    return null
  }
  const salir = () => {
    postJson('/api/oficina/salir', {}).catch(() => {}) // el servidor olvida el token
    sessionStorage.removeItem('adjudica-sesion')
    setSesion(null); est.current.sesion = null
    setAbierto(false); setAviso(false); setMensajes([]); dichos.current = new Set()
    ir('v-diag')
  }

  /* ---------- inicio ---------- */
  useEffect(() => {
    (async () => {
      const c = await getJson('/api/comunas')
      const lista = [...c.comunas].sort((a, b) => a.comuna.localeCompare(b.comuna, 'es'))
      lista.forEach(x => { NOMBRE_COMUNA[x.cut] = x.comuna })
      setComunas(lista); setConClave(Boolean(c.oficina_con_clave))
      await cargarComuna(est.current.sesion?.cut || CUENTA_DEMO.cut)
      const h = location.hash.slice(1)
      ir(VISTAS.includes(h) ? h : 'v-diag')
      if (est.current.vista === 'v-diag') medir('inicio')
      // Si había un avance guardado, se retoma donde quedó; el resultado se vuelve a calcular.
      if (avance) {
        if (avance.hogar.cut !== undefined && !lista.some(x => x.cut === avance.hogar.cut)) {
          const { cut: _, ...resto } = avance.hogar
          setHogar(resto); pintarPaso(0)
        } else if (avance.enResultado) return calcular(avance.hogar, avance.enviado, true)
        setControl({ tipo: 'restaurado' })
      }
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
    let r
    try {
      r = await getJson('/api/casos?cut=' + pedido)
      if (!Array.isArray(r?.casos)) throw new Error('respuesta sin casos')
    } catch {
      // Sin conexión o con una respuesta rara, la bandeja avisa y conserva lo que ya mostraba.
      if (est.current.cut === pedido) setRecibidos(x => ({ casos: x?.casos || [], error: 'No se pudo cargar la bandeja. Revisa la conexión e intenta de nuevo.' }))
      return
    }
    if (est.current.cut === pedido) setRecibidos(r)
  }
  // El funcionario cambia el estado del contacto o agrega una nota; luego se vuelve a pedir la bandeja.
  const seguirCaso = async (codigo, cambio) => {
    try {
      const r = await postJson('/api/casos/' + encodeURIComponent(codigo), { cut: est.current.cut, ...cambio })
      if (!r.error) await cargarRecibidos()
      return r
    } catch {
      return { error: 'No se pudo guardar. Revisa la conexión e intenta de nuevo.' }
    }
  }
  // La familia consulta su caso con el código y los 4 últimos dígitos del teléfono.
  const consultarCaso = async (codigo, telefono4) => {
    try {
      return await postJson('/api/casos/' + encodeURIComponent(codigo) + '/consulta', { telefono4 })
    } catch {
      return { error: 'No se pudo consultar. Revisa la conexión e intenta de nuevo.' }
    }
  }
  // El funcionario actualiza las alternativas de un expediente antiguo o registra una gestión (antecedentes
  // revisados y siguiente paso, que puede dejar la orientación); la familia la ve con su código.
  const actualizarEvaluacion = async (codigo, datos) => {
    try {
      const r = await postJson('/api/casos/' + encodeURIComponent(codigo) + '/evaluacion', { cut: est.current.cut, ...datos })
      if (!r.error) await cargarRecibidos()
      return r
    } catch {
      return { error: 'No se pudieron actualizar las alternativas. Intenta de nuevo.' }
    }
  }
  const gestionarCaso = async (codigo, gestion) => {
    try {
      const r = await postJson('/api/casos/' + encodeURIComponent(codigo) + '/gestion', { cut: est.current.cut, ...gestion })
      if (!r.error) await cargarRecibidos()
      return r
    } catch {
      return { error: 'No se pudo guardar la gestión. Revisa la conexión e intenta de nuevo.' }
    }
  }
  useEffect(() => {
    if (['m-casos','m-resumen'].includes(vista) && cut) cargarRecibidos()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [vista, cut])

  /* ---------- vecino: diagnóstico ---------- */
  const calcular = async (h, yaEnviado = null, restaurado = false) => {
    setFase('cargando'); est.current.fase = 'cargando'
    setErrorDiagnostico('')
    const { cut, hogar: requisitos, situacion } = separarRespuestas(h)
    let r
    try {
      r = await postJson('/api/chequeo', { ...requisitos, cut, situacion })
      if (r.error) throw new Error(r.error)
    } catch {
      setErrorDiagnostico('No pudimos calcular tu orientación. Tus respuestas siguen aquí; intenta continuar otra vez.')
      pintarPaso()
      return
    }
    setRes({ r, hogar: h }); setEnviado(yaEnviado); setEnvio(null); setErrorEnvio('')
    setFase('resultado'); est.current.fase = 'resultado'
    medir('resultado_visto')
    setControl(restaurado ? { tipo: 'restaurado' } : null)
    setSugeridas(SUG_RESULTADO)
    // Adi deja su recomendación en la conversación y avisa con una burbuja junto a su botón.
    setMensajes(m => [...(m.length ? m : [{ id: ++nMsj.current, quien: 'el', texto: SALUDO_VECINO }]),
      { id: ++nMsj.current, quien: 'el', texto: recomendarVecino(r), recomienda: true,
        firma: r.lectura?.texto === recomendarVecino(r) ? r.lectura.firma : '' }])
    setAviso(true)
    window.scrollTo(0, 0)
  }
  const responder = valor => {
    const k = preguntasPara(hogar)[pasoN].k
    const h = { ...hogar, [k]: valor }
    medir('pregunta_respondida', { pregunta: k, ns: valor === null ? 'si' : 'no' })
    if (k === 'necesidad' && valor !== 'independencia') delete h.sitio_familiar
    if (k === 'necesidad' && valor !== 'mejorar') delete h.tipo_mejora
    setHogar(h)
    const preguntas = preguntasPara(h)
    const falta = preguntas.findIndex(p => h[p.k] === undefined)
    if (pasoN < preguntas.length - 1) pintarPaso(pasoN + 1)
    else if (falta >= 0) pintarPaso(falta)
    else calcular(h)
  }
  // El avance se guarda en cada cambio. Mientras se calcula no se toca: si falla, se vuelve a las preguntas.
  useEffect(() => {
    if (!vista || fase === 'cargando') return
    try { sessionStorage.setItem(CLAVE_AVANCE, guardarAvance({ hogar, pasoN, enResultado: fase === 'resultado', enviado })) } catch { /* sin almacenamiento: se sigue sin guardar */ }
  }, [vista, hogar, pasoN, fase, enviado])

  // «Responder de nuevo» borra de inmediato, pero deja a mano lo borrado para poder deshacer.
  const borrarRespuestas = () => {
    const previo = { hogar, pasoN, fase: est.current.fase, res, enviado }
    setHogar({}); setEnviado(null); setEnvio(null); setErrorEnvio(''); setErrorDiagnostico('')
    pintarPaso(0)
    setControl({ tipo: 'borrado', previo })
  }
  const deshacerBorrado = () => {
    const p = control?.previo
    if (!p) return
    setHogar(p.hogar); setEnviado(p.enviado); setRes(p.res)
    if (p.fase === 'resultado' && p.res) {
      setPasoN(p.pasoN); setFase('resultado'); est.current.fase = 'resultado'
      setSugeridas(SUG_RESULTADO)
    } else pintarPaso(p.pasoN)
    setControl({ tipo: 'recuperado' })
  }
  // El aviso queda a la vista; al deshacer, el foco pasa al aviso porque el botón desaparece.
  useEffect(() => {
    if (control?.tipo === 'borrado') refControl.current?.scrollIntoView({ block: 'center' })
    if (control?.tipo === 'recuperado') {
      if (est.current.fase === 'resultado') refControl.current?.focus({ preventScroll: true })
      refControl.current?.scrollIntoView({ block: 'center' })
    }
  }, [control])

  // El caso queda guardado en el servidor y aparece en la bandeja de la oficina de la misma comuna.
  const enviar = async contacto => {
    setEnvio('enviando'); setErrorEnvio('')
    try {
      // El caso va a la oficina de la comuna que respondió la familia.
      const r = await postJson('/api/casos', { ...separarRespuestas(res.hogar), contacto, autoriza: true })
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
    const activo = document.activeElement
    if (activo && activo !== document.body && !refPanel.current?.contains(activo)) abridor.current = activo
    setAbierto(true); setAviso(false)
    const { vista: v, recibidos: rec, comuna: com } = est.current
    const muni = v?.[0] === 'm'
    const extra = muni ? recomendarMuni({ vista: v, recibidos: rec, comuna: com }) : null
    const nueva = Boolean(extra) && !dichos.current.has(v + extra)
    if (nueva) dichos.current.add(v + extra)
    setMensajes(m => {
      const base = m.length ? m : [{ id: ++nMsj.current, quien: 'el', texto: muni ? SALUDO_MUNI : SALUDO_VECINO }]
      return nueva ? [...base, { id: ++nMsj.current, quien: 'el', texto: extra, recomienda: true }] : base
    })
    setFoco(x => x + 1)
  }
  // Cerrar devuelve el foco a quien abrió el panel, solo si el foco estaba dentro (no se lo quita a la página).
  const cerrar = () => {
    const activo = document.activeElement
    volverFoco.current = !activo || activo === document.body || Boolean(refPanel.current?.contains(activo))
    setAbierto(false)
  }
  useEffect(() => {
    // La clase deja que el CSS corra el contenido para que el panel no tape la acción principal.
    document.body.classList.toggle('adi-abierto', abierto)
    if (abierto) {
      // En teléfono el chat tapa la página: ahí Tab da la vuelta dentro del panel.
      const tecla = e => {
        if (e.key === 'Escape' && !e.defaultPrevented) cerrar()
        else if (window.matchMedia?.('(max-width:520px)').matches) atraparFoco(refPanel.current, e)
      }
      document.addEventListener('keydown', tecla)
      return () => document.removeEventListener('keydown', tecla)
    }
    if (!volverFoco.current) return
    volverFoco.current = false
    const a = abridor.current, r = a?.isConnected ? a.getBoundingClientRect() : null
    const visible = r && r.width > 0 && r.bottom > 0 && r.top < window.innerHeight
    ;(visible ? a : document.getElementById('abrir'))?.focus()
  }, [abierto]) // eslint-disable-line react-hooks/exhaustive-deps
  // La persona puede callar los globos: no vuelven, salvo que haya una recomendación nueva.
  const callar = () => { callado.current = true; setConsejo(null) }
  // En la bandeja, si hay casos sin contactar, Adi avisa que tiene por dónde partir.
  useEffect(() => {
    if (vista === 'm-casos' && !abierto && recibidos?.casos?.some(c => (c.estado || 'recibido') === 'recibido')) setAviso(true)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [vista, recibidos])
  const oficial = async q => {
    const id = decir({ quien: 'el', texto: 'Déjame revisar los textos oficiales…', pensando: true })
    const cambiar = msj => setMensajes(m => m.map(x => (x.id === id ? { id, quien: 'el', ...msj } : x)))
    try {
      const { vista: v, cutVecino, cut: cutMuni } = est.current
      const r = await postJson('/api/chat', { q, hilo: HILO, cut: (v?.[0] === 'v' && cutVecino) || cutMuni })
      // firma: solo las respuestas con contenido que el servidor firmó llevan «Escuchar»
      cambiar({ texto: r.texto || 'No encontré una respuesta en los documentos cargados.', fuentes: (r.fuentes || []).slice(0, 2), firma: r.texto && r.firma_habla })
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
  const preguntarGlosario = useCallback(t => { medir('glosario_abierto', { termino: t }); abrirYPreguntar(GLOSARIO[t][0]) }, []) // eslint-disable-line react-hooks/exhaustive-deps

  // Adi habla por momentos: un globo con una frase distinta cada vez, que aparece, dura unos
  // segundos y se va. Si tiene una recomendación nueva, esa es la primera frase que dice.
  useEffect(() => {
    setConsejo(null)
    if (abierto || !vista || vista === 'm-login') return
    const relojes = []
    const despues = (f, ms) => relojes.push(setTimeout(f, ms))
    const hablar = () => {
      const lista = consejosAdi(est.current)
      let texto
      if (est.current.aviso && !avisoDicho.current) { texto = lista[0]; avisoDicho.current = true }
      else {
        // Cada frase se dice una sola vez; cuando se acaban, o si la persona calló los globos, Adi no insiste.
        const otras = lista.filter(x => !consejosDichos.current.has(x))
        if (callado.current || !otras.length) return
        texto = otras[Math.floor(Math.random() * otras.length)]
      }
      consejosDichos.current.add(texto)
      globoY.current = window.scrollY
      // Primero «escribe» (tres puntos) y después muestra la frase.
      setConsejo({ texto, sale: false, escribiendo: true })
      despues(() => setConsejo(c => c && { ...c, escribiendo: false }), 900)
      despues(() => setConsejo(c => c && { ...c, sale: true }), 6000)
      despues(() => setConsejo(null), 6400)
      despues(hablar, 14000 + Math.random() * 8000)
    }
    if (!aviso) avisoDicho.current = false
    despues(hablar, aviso && !avisoDicho.current ? 1200 : 3500)
    // El globo flota sobre la página: se quita si la persona se desplaza a leer, o con Escape.
    const alDesplazar = () => { if (Math.abs(window.scrollY - globoY.current) > 80) setConsejo(null) }
    const tecla = e => { if (e.key === 'Escape') setConsejo(c => { if (c) callado.current = true; return null }) }
    window.addEventListener('scroll', alDesplazar, { passive: true })
    document.addEventListener('keydown', tecla)
    return () => {
      relojes.forEach(clearTimeout)
      window.removeEventListener('scroll', alDesplazar)
      document.removeEventListener('keydown', tecla)
    }
  }, [abierto, vista, aviso])

  useEffect(() => { if (refHilo.current) refHilo.current.scrollTop = 1e6 }, [mensajes])
  useEffect(() => { if (foco) refPregunta.current?.focus() }, [foco])

  /* ---------- accesibilidad: tamaño de texto y contraste ---------- */
  const escalar = d => { zoom.current = Math.min(1.3, Math.max(0.9, zoom.current + d)); document.body.style.zoom = zoom.current; document.body.style.setProperty('--zoom', zoom.current) }
  const alternarContraste = () => setContraste(document.body.classList.toggle('contraste'))

  const catastroListo = catastro?.listas ? catastro : null
  const comunaLista = comuna?.resumen ? comuna : null
  const oculto = id => vista !== id

  return (
    <AyudaCtx.Provider value={preguntarGlosario}>
      {/* No cambia el «#» de la dirección (lo usa la navegación): solo lleva el foco al contenido. */}
      <a className="saltar" href="#main" onClick={e => { e.preventDefault(); document.getElementById('main')?.focus() }}>Saltar al contenido</a>
      <div className="franja">
        <span>Las cifras de la comuna son reales; los casos y hogares son de ejemplo.</span>
        <span className="acc">
          <span>Transparencia activa</span><span>Solicitud de información</span><span>Ley de Lobby</span>
          <button type="button" id="a-menos" aria-label="Reducir el tamaño del texto" onClick={() => escalar(-0.1)}>A−</button>
          <button type="button" id="a-mas" aria-label="Aumentar el tamaño del texto" onClick={() => escalar(0.1)}>A+</button>
          <button type="button" id="a-con" aria-pressed={contraste} onClick={alternarContraste}>Alto contraste</button>
        </span>
      </div>
      <header>
        <div className="barra">
          <div className="marca"><span className="logo" aria-label="adjudica.cl">adjudica<span>.cl</span></span></div>
          {enMuni ? (
            <>
              <span className="muni-nombre">Municipalidad de {sesion.comuna}<small>{sesion.cargo}</small></span>
              <span className="usuario">
                <span className="avatar" aria-hidden="true">{sesion.iniciales}</span>
                <span className="u-nombre">{sesion.nombre}<small>{sesion.usuario}</small></span>
                <button type="button" className="btn gris salir" onClick={salir}>Cerrar sesión</button>
              </span>
            </>
          ) : vista && vista !== 'm-login' && (
            <span className="acc-vecino">
              <button type="button" className="btn gris" aria-current={vista === 'v-caso' ? 'page' : undefined} onClick={() => ir('v-caso')}>Revisar mi caso</button>
              <button type="button" className="btn gris" onClick={() => ir('m-casos')}>Soy funcionario</button>
            </span>
          )}
        </div>
        {/* El vecino tiene una sola sección: no hay pestañas que elegir. */}
        {enMuni && (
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
          {fase === 'preguntas' && <Intro comuna={NOMBRE_COMUNA[hogar.cut]} />}
          <Guia etapa={fase !== 'resultado' ? 0 : enviado ? 3 : envio ? 2 : 1} />
          {errorDiagnostico && <p className="error" role="alert">{errorDiagnostico}</p>}
          {/* Siempre presente para que el lector de pantalla anuncie el aviso cuando aparece. */}
          <div className="control-aviso" id="control-aviso" role="status" tabIndex={-1} ref={refControl}>
            {fase === 'cargando' && <p className="nota">Calculando tu resultado…</p>}
            {control && fase !== 'cargando' && (
              <div className="control-caja">
                {control.tipo === 'borrado' && (
                  <>
                    <p><b>Borramos tus respuestas</b> para que empieces de nuevo. Si fue sin querer, puedes recuperarlas.</p>
                    <button type="button" className="btn gris" id="deshacer" onClick={deshacerBorrado}>Recuperar mis respuestas</button>
                  </>
                )}
                {control.tipo === 'recuperado' && <p><b>Listo: recuperamos tus respuestas.</b> Están tal como las dejaste.</p>}
                {control.tipo === 'restaurado' && (
                  <>
                    <p><b>Guardamos tus respuestas.</b> Sigues donde quedaste; se borran al cerrar esta pestaña.</p>
                    {fase === 'preguntas' && <button type="button" className="btn gris" id="empezar" onClick={borrarRespuestas}>Empezar de nuevo</button>}
                  </>
                )}
              </div>
            )}
          </div>
          <div className="diag" id="diag" hidden={fase !== 'preguntas'}>
            <Paso key={pintado} pasoN={pasoN} hogar={hogar} comunas={comunas} alResponder={responder} alAtras={() => pintarPaso(pasoN - 1)} />
            <Respuestas pasoN={pasoN} hogar={hogar} alElegir={pintarPaso} />
          </div>
          {fase === 'preguntas' && (
            <p className="gratis" style={{ marginTop: 24 }}><b>Este trámite es gratuito.</b> Nadie puede cobrarte por inscribirte, por postular ni por «asegurar un cupo». Si alguien te pide dinero, avisa a la Oficina de Vivienda. <Ayuda t="cobros" etiqueta="Explícame por qué es gratuito" /></p>
          )}
          {fase === 'resultado' && res && (
            <Resultado r={res.r} hogar={res.hogar} comuna={NOMBRE_COMUNA[res.hogar.cut]} envio={envio} enviado={enviado} errorEnvio={errorEnvio}
              alCambiar={() => pintarPaso(0)}
              alAbrirEnvio={() => { medir('envio_abierto'); setEnvio('form'); setErrorEnvio('') }}
              alEnviar={enviar}
              alCancelarEnvio={() => { setEnvio(null); setErrorEnvio('') }}
              alOtra={borrarRespuestas} />
          )}
        </section>

        {/* La familia vuelve con su código y ve la orientación que dejó la oficina. */}
        <section id="v-caso" hidden={oculto('v-caso')}>
          <div className="caso-vecino">
            <button type="button" className="volver" onClick={() => ir('v-diag')}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M14 4 9 12l5 8" /></svg>
              Volver a mi diagnóstico
            </button>
            <p className="ojo">Revisar mi caso</p>
            <h1>¿En qué va mi caso?</h1>
            <p className="bajada">Escribe el código que te dimos al enviar tu caso y los 4 últimos dígitos de tu teléfono. Verás si la Oficina de Vivienda ya lo revisó y cuál es tu siguiente paso.</p>
            {vista === 'v-caso' && <Consulta fija codigoInicial={enviado?.codigo || ''} alConsultar={consultarCaso} />}
          </div>
        </section>

        {/* ================= MUNICIPIO ================= */}
        <Suspense fallback={<p className="nota" role="status">Cargando…</p>}>
        {rol === 'muni' && <>
        <section id="m-login" hidden={oculto('m-login')}>
          {vista === 'm-login' && <Login comunas={comunas} conClave={conClave} alEntrar={entrar} alVolver={() => ir('v-diag')} />}
        </section>
        <section id="m-resumen" hidden={oculto('m-resumen')}>{comunaLista && <Resumen comuna={comunaLista} casos={recibidos?.casos || []} />}</section>
        <section id="m-casos" hidden={oculto('m-casos')}>
          <Recibidos datos={recibidos} responsable={sesion?.nombre} alActualizar={cargarRecibidos} alGestionar={gestionarCaso} alActualizarEvaluacion={actualizarEvaluacion} alSeguir={seguirCaso} />
        </section>
        <section id="m-sim" hidden={oculto('m-sim')}>
          <Simulador comuna={comunaLista} catastro={comunaLista && catastroListo} sim={sim} setSim={setSim} costos={costos} setCostos={setCostos} />
        </section>
        <section id="m-metricas" hidden={oculto('m-metricas')}><Metricas activo={enMuni && vista === 'm-metricas'} /></section>
        <section id="m-proy" hidden={oculto('m-proy')}>{comunaLista && <Proyectos comuna={comunaLista} />}</section>
        </>}
        </Suspense>
      </main>

      <footer>
        <div><span>Oficina de Vivienda · lunes a viernes, 8:30 a 14:00</span><span>OIRS</span><span>Transparencia activa</span><span>Accesibilidad</span></div>
        <span>adjudica.cl es un prototipo de hackathon. No reemplaza la postulación oficial ni la evaluación del SERVIU. Reglas de los programas leídas en ChileAtiende entre el 9 de octubre y el 3 de diciembre de 2026.</span>
      </footer>

      {/* Adi: solo su cara en un círculo; los globos salen de su lado y llevan al chat. */}
      <div className="abrir-adi" hidden={abierto || !vista || vista === 'm-login'}>
        {consejo && (
          <button type="button" className={'burbuja' + (consejo.sale ? ' sale' : '')} key={consejo.texto} onClick={abrir} aria-label={consejo.texto}>
            {consejo.escribiendo ? <span className="escribiendo" aria-hidden="true"><i /><i /><i /></span> : <span className="frase">{consejo.texto}</span>}
          </button>
        )}
        {consejo && !consejo.sale && (
          <button type="button" className="calla" aria-label="Ocultar los consejos de Adi" onClick={() => { callar(); document.getElementById('abrir')?.focus() }}>✕</button>
        )}
        <button className={consejo && !consejo.sale ? 'habla' : ''} id="abrir" type="button" onClick={abrir}
          aria-label={'Abrir el chat con Adi, tu guía de vivienda' + (aviso ? ' (hay una recomendación nueva)' : '')}>
          <Robot />
        </button>
      </div>
      <aside id="asistente" ref={refPanel} hidden={!abierto} aria-label="Adi, asistente de vivienda">
        <button id="cerrar" type="button" aria-label="Cerrar el chat" title="Cerrar (tecla Esc)" onClick={cerrar}>✕</button>
        <div className="adi-tarjeta">
          <div className="adi-cab">
            <span className="cara"><Robot pensando={mensajes.some(m => m.pensando)} /></span>
            <span><b>Adi</b><small>{mensajes.some(m => m.pensando) ? 'Buscando tu respuesta, espera un momento…' : 'Tu guía de vivienda · no pide RUT ni claves'}</small></span>
          </div>
          <div id="hilo" aria-live="polite" ref={refHilo}>
            {mensajes.map(m => (
              <div className={'fila ' + m.quien} key={m.id}>
                <div className={'msj ' + m.quien + (m.recomienda ? ' recomienda' : '')}>
                  {m.recomienda && <b className="etq">Recomendación de Adi</b>}
                  {m.texto}
                  {m.quien === 'el' && m.firma && <Escuchar texto={m.texto} firma={m.firma} />}
                  {m.oficial && (
                    <cite>Explicación en simple de la Oficina de Vivienda. <button type="button" className="enlace" onClick={() => oficial(m.oficial)}>Ver el texto oficial</button></cite>
                  )}
                  {m.fuentes?.map((f, i) => (
                    <cite key={i}>«{(f.quote || '').slice(0, 220)}{(f.quote || '').length > 220 ? '…' : ''}»<br />{f.doc}, {f.article || ''} · <a href={f.url} target="_blank" rel="noopener">ver fuente<OtraPestana /></a></cite>
                  ))}
                </div>
              </div>
            ))}
          </div>
          <div className="sugeridas" id="sugeridas">
            {vista && (sugeridas || SUG[vista[0]]).map(s => <button type="button" key={s} onClick={() => preguntar(s)}>{s}</button>)}
          </div>
          <form id="f" onSubmit={e => { e.preventDefault(); preguntar(pregunta); refPregunta.current?.focus() }}>
            <input id="pregunta" ref={refPregunta} placeholder="Escribe tu duda…" autoComplete="off" aria-label="Tu pregunta" value={pregunta} onChange={e => setPregunta(e.target.value)} />
            <BotonVoz alTexto={t => { setPregunta(t); refPregunta.current?.focus() }} alError={t => decir({ quien: 'el', texto: t })} />
            <button className="enviar" aria-label="Enviar pregunta" disabled={!pregunta.trim()}>
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <path d="M12 19V5" /><path d="m6 11 6-6 6 6" />
              </svg>
            </button>
          </form>
        </div>
      </aside>
    </AyudaCtx.Provider>
  )
}
