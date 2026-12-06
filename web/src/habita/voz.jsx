// Dictado por voz (Mistral Voxtral). La persona graba su pregunta, el servidor la transcribe y el texto
// queda en el cuadro del chat para que lo revise y lo envíe ella misma: nada se manda sin que lo vea.
// El teclado sigue siendo la vía principal; este botón solo aparece si el servidor tiene el dictado activo
// y el navegador puede grabar (el micrófono exige localhost o HTTPS).
import { useEffect, useRef, useState } from 'react'
import { getJson, postJson } from '../lib/api.js'

const MAX_SEG = 60
const AVISO = 'Tu voz se envía a un servicio externo (Mistral) solo para convertirla en texto. No se guarda. ¿Usar el micrófono?'
let activo // se pregunta una sola vez qué tiene activo el servidor (dictado, lectura en voz alta)

const comoDataUrl = blob => new Promise((ok, mal) => {
  const lector = new FileReader()
  lector.onload = () => ok(lector.result)
  lector.onerror = () => mal(lector.error)
  lector.readAsDataURL(blob)
})

export function BotonVoz({ alTexto, alError }) {
  const [disponible, setDisponible] = useState(false)
  const [estado, setEstado] = useState('listo') // listo | pidiendo | grabando | transcribiendo
  const [confirma, setConfirma] = useState(false)
  const grabadora = useRef(null), corte = useRef(null), autorizo = useRef(false)

  useEffect(() => {
    let vivo = true
    const puede = Boolean(navigator.mediaDevices?.getUserMedia && window.MediaRecorder)
    activo ||= getJson('/api/comunas').then(r => r || {}).catch(() => ({}))
    activo.then(r => { if (vivo) setDisponible(Boolean(r.voz) && puede) })
    return () => { vivo = false; clearTimeout(corte.current); grabadora.current?.stream.getTracks().forEach(t => t.stop()) }
  }, [])
  if (!disponible) return null

  const detener = () => { clearTimeout(corte.current); if (grabadora.current?.state === 'recording') grabadora.current.stop() }

  const grabar = async () => {
    setEstado('pidiendo')
    let flujo
    try {
      flujo = await navigator.mediaDevices.getUserMedia({ audio: true })
    } catch {
      setEstado('listo')
      return alError('No pudimos usar el micrófono. Revisa el permiso del navegador o escribe tu pregunta.')
    }
    const trozos = [], g = new MediaRecorder(flujo)
    grabadora.current = g
    g.ondataavailable = e => { if (e.data.size) trozos.push(e.data) }
    g.onstop = async () => {
      flujo.getTracks().forEach(t => t.stop())
      setEstado('transcribiendo')
      try {
        const blob = new Blob(trozos, { type: (g.mimeType || 'audio/webm').split(';')[0] })
        const r = await postJson('/api/voz', { audio: await comoDataUrl(blob), autoriza: true })
        if (r?.error) alError(r.error.replace('datos no válidos: ', ''))
        else if (!r?.texto) alError('No te escuché bien. Prueba de nuevo, más cerca del micrófono.')
        else alTexto(r.texto)
      } catch {
        alError('No pudimos transcribir el audio. Escribe tu pregunta.')
      }
      setEstado('listo')
    }
    g.start()
    setEstado('grabando')
    corte.current = setTimeout(detener, MAX_SEG * 1000)
  }

  const pulsar = () => {
    if (estado === 'grabando') return detener()
    if (estado !== 'listo') return
    if (!autorizo.current) return setConfirma(true)
    grabar()
  }

  const etiqueta = { listo: 'Dictar mi pregunta', pidiendo: 'Esperando el permiso del micrófono', grabando: 'Detener la grabación', transcribiendo: 'Convirtiendo tu voz en texto' }[estado]
  return (
    <>
      {confirma && (
        <div className="voz-aviso" role="alertdialog" aria-label="Uso del micrófono">
          <p>{AVISO}</p>
          <button type="button" className="btn" onClick={() => { autorizo.current = true; setConfirma(false); grabar() }}>Sí, usar micrófono</button>
          <button type="button" className="btn gris" onClick={() => setConfirma(false)}>No, prefiero escribir</button>
        </div>
      )}
      <button type="button" className={`voz ${estado}`} aria-label={etiqueta} title={etiqueta} aria-pressed={estado === 'grabando'}
        disabled={estado === 'pidiendo' || estado === 'transcribiendo'} onClick={pulsar}>
        {estado === 'grabando'
          ? <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="7" y="7" width="10" height="10" rx="2" fill="currentColor" /></svg>
          : <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5 11a7 7 0 0 0 14 0" /><path d="M12 18v3" />
            </svg>}
      </button>
    </>
  )
}

// Lectura en voz alta (ElevenLabs): un botón «Escuchar» solo en las respuestas con contenido que el servidor
// firmó (`firma`); /api/habla no lee nada sin esa firma. Los mensajes armados en el navegador (saludo,
// «déjame revisar…», errores) no la tienen y no llevan botón. Solo suena si la persona lo pide. Uno a la vez.
let sonando = null // { audio, soltar } del mensaje que se está oyendo
let masLento = false // «Más lento» vale para todas las lecturas siguientes
const RITMO_LENTO = 0.85
const ritmo = audio => { audio.preservesPitch = true; audio.playbackRate = masLento ? RITMO_LENTO : 1 }

export function Escuchar({ texto, firma }) {
  const [disponible, setDisponible] = useState(false)
  const [estado, setEstado] = useState('listo') // listo | cargando | sonando | error
  const [lento, setLento] = useState(masLento)
  const url = useRef(null), vivo = useRef(true)

  useEffect(() => {
    vivo.current = true
    activo ||= getJson('/api/comunas').then(r => r || {}).catch(() => ({}))
    activo.then(r => { if (vivo.current) setDisponible(Boolean(r.habla)) })
    return () => { vivo.current = false; if (url.current) URL.revokeObjectURL(url.current) }
  }, [])
  if (!disponible || !texto || !firma) return null

  const parar = () => { sonando?.audio.pause(); sonando?.soltar(); sonando = null }
  const pulsar = async () => {
    if (estado === 'sonando') return parar()
    if (estado === 'cargando') return
    parar()
    try {
      if (!url.current) {
        setEstado('cargando')
        const r = await fetch('/api/habla', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ texto, firma }) })
        if (!r.ok) throw new Error('sin audio') // también si el servidor se reinició y la firma ya no vale
        url.current = URL.createObjectURL(await r.blob())
      }
      const audio = new Audio(url.current)
      ritmo(audio)
      const soltar = () => { if (vivo.current) setEstado('listo') }
      audio.onended = () => { sonando = null; soltar() }
      sonando = { audio, soltar }
      await audio.play()
      if (vivo.current) { setLento(masLento); setEstado('sonando') }
    } catch {
      sonando = null
      if (vivo.current) setEstado('error')
    }
  }
  const cambiarRitmo = () => { masLento = !masLento; setLento(masLento); if (sonando) ritmo(sonando.audio) }
  const etiqueta = { listo: 'Escuchar', cargando: 'Preparando el audio…', sonando: 'Detener', error: 'No se pudo leer en voz alta' }[estado]
  return (
    <span className="lectura">
      <button type="button" className={`escuchar ${estado}`} onClick={pulsar} disabled={estado === 'cargando'} aria-pressed={estado === 'sonando'}>
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          {estado === 'sonando' ? <rect x="7" y="7" width="10" height="10" rx="2" fill="currentColor" stroke="none" />
            : <><path d="M4 9v6h4l5 4V5L8 9H4z" /><path d="M17 9a4 4 0 0 1 0 6" /></>}
        </svg>
        {etiqueta}
      </button>
      {estado === 'sonando' && (
        <button type="button" className="escuchar ritmo" onClick={cambiarRitmo} aria-pressed={lento}>Más lento</button>
      )}
    </span>
  )
}
