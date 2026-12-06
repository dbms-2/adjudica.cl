import { createContext, useContext, useEffect, useRef, useState } from 'react'
import { ETAPAS, ETI, GLOSARIO, ORDEN, PREGUNTAS, TERM, valTxt } from './datos.js'

// El «?» junto a cada palabra técnica abre el asistente con la pregunta del glosario.
export const AyudaCtx = createContext(() => {})

export function Ayuda({ t, etiqueta }) {
  const preguntarGlosario = useContext(AyudaCtx)
  return (
    <button className="q" type="button" aria-label={etiqueta || GLOSARIO[t][0]} onClick={() => preguntarGlosario(t)}>?</button>
  )
}

export function Inicio({ ir }) {
  return (
    <>
      <div className="hero">
        <div className="cuerpo">
          <p className="ojo">Oficina de Vivienda</p>
          <h1>Tu camino a la vivienda, explicado en simple.</h1>
          <p className="bajada">Responde siete preguntas y te decimos a qué subsidio puedes postular, qué te falta y cuál es el siguiente paso. Sin letra chica.</p>
          <p className="acciones">
            <button className="btn" onClick={() => ir('v-diag')}>Empezar mi diagnóstico</button>
            <button className="btn sec" onClick={() => ir('v-seg')}>Ya tengo un código de seguimiento ›</button>
          </p>
          <ul className="garantias"><li>Toma unos 5 minutos</li><li>No pedimos RUT ni claves</li><li>Es gratuito</li></ul>
        </div>
        <figure className="muestra" style={{ margin: 0 }}>
          <div className="m-carta"><span className="sello ok">Puedes postular</span><b>Subsidio de arriendo</b><span className="t">Cumples los requisitos básicos.</span></div>
          <div className="m-carta"><span className="sello no">Hoy no cumples</span><b>Subsidio para comprar una vivienda</b><span className="t">Te faltan 10 UF de ahorro.</span></div>
          <div className="m-carta"><span className="t">Tu trámite · etapa 3 de 7</span><div className="m-etapas"><i className="h"></i><i className="h"></i><i className="a"></i><i></i><i></i><i></i><i></i></div></div>
          <figcaption>Así se ve un resultado. Es un ejemplo, no tu caso.</figcaption>
        </figure>
      </div>
      <div className="rejilla pasos3">
        <div className="tarjeta"><div className="n">1</div><h3>Cuéntanos de tu hogar</h3><p>Siete preguntas sobre edad, familia, ahorro y tu tramo del registro social. Una a la vez.</p></div>
        <div className="tarjeta"><div className="n">2</div><h3>Recibe tu ruta</h3><p>Qué puedes postular y qué te falta, con las reglas oficiales de cada programa y el enlace a la fuente.</p></div>
        <div className="tarjeta"><div className="n">3</div><h3>Sigue tu trámite</h3><p>Con un código, sin intermediarios: mira en qué etapa va tu caso y quién lo tiene hoy.</p></div>
      </div>
      <div className="a-mano"><h3>Ten a mano</h3><ul>
        <li><b>Tu tramo del registro social <Ayuda t="rsh" etiqueta="Explícame qué es el tramo del Registro Social de Hogares" /></b>Si no lo sabes, igual puedes avanzar.</li>
        <li><b>Tu ahorro para la vivienda <Ayuda t="uf" etiqueta="Explícame qué es una UF" /></b>Cuántas UF tienes en la cuenta.</li>
        <li><b>Hace cuánto abriste la cuenta <Ayuda t="cuenta" etiqueta="Explícame qué es la antigüedad de la cuenta" /></b>En meses, aproximado.</li></ul></div>
      <p className="gratis" style={{ marginTop: 16 }}><b>Este trámite es gratuito.</b> Nadie puede cobrarte por inscribirte, por postular ni por «asegurar un cupo». Si alguien te pide dinero, avisa a la Oficina de Vivienda. <Ayuda t="cobros" etiqueta="Explícame por qué es gratuito" /></p>
    </>
  )
}

/* ---------- diagnóstico ---------- */

// Una pregunta a la vez. Se monta de nuevo cada vez que se «pinta» un paso (key en el padre),
// así el campo numérico parte con el valor guardado y recibe el foco.
export function Paso({ pasoN, hogar, alResponder, alAtras }) {
  const p = PREGUNTAS[pasoN], v = hogar[p.k], ult = pasoN === PREGUNTAS.length - 1
  const [valor, setValor] = useState(v == null ? '' : String(v))
  const campo = useRef(null)
  useEffect(() => { campo.current?.focus() }, [])

  const mover = d => { setValor(String(Math.max(0, (Number(valor) || 0) + d))); campo.current.focus() }
  const siguiente = () => {
    if (!p.op) {
      if (valor === '' || Number(valor) < 0) return campo.current.focus()
      alResponder(Number(valor))
    } else if (v !== undefined) alResponder(v)
  }

  return (
    <div className="paso" id="paso">
      <div className="progreso" role="img" aria-label={`Pregunta ${pasoN + 1} de ${PREGUNTAS.length}`}>
        {PREGUNTAS.map((_, i) => <i key={i} className={i < pasoN ? 'h' : i === pasoN ? 'a' : ''}></i>)}
      </div>
      <div className="cuerpo">
        <p className="nota" style={{ margin: '0 0 10px' }}>Pregunta {pasoN + 1} de {PREGUNTAS.length}</p>
        <label htmlFor="campo">{p.t}{p.g && <Ayuda t={p.g} />}</label>
        <p className="ayuda">{p.a}</p>
        {p.op ? (
          <div className={`opciones ${p.corta ? 'corta' : ''}`}>
            {p.op.map(([val, txt]) => (
              <button type="button" key={String(val)} aria-pressed={String(v) === String(val)} onClick={() => alResponder(val)}>{txt}</button>
            ))}
            {p.ns && <button type="button" className="ns" aria-pressed={v === null} onClick={() => alResponder(null)}>No lo sé todavía</button>}
          </div>
        ) : (
          <div className="campo">
            <button type="button" id="menos" aria-label="Restar uno" onClick={() => mover(-1)}>−</button>
            <input type="number" id="campo" ref={campo} min="0" inputMode="decimal" placeholder="0" value={valor}
              onChange={e => setValor(e.target.value)} onKeyDown={e => { if (e.key === 'Enter') siguiente() }} />
            <span className="u">{p.u}</span>
            <button type="button" id="mas" aria-label="Sumar uno" onClick={() => mover(1)}>+</button>
          </div>
        )}
        <div className="pie-paso">
          <button className="btn gris" type="button" id="atras" hidden={!pasoN} onClick={alAtras}>Atrás</button>
          <span></span>
          <button className="btn" type="button" id="sig" hidden={Boolean(p.op) && v === undefined} onClick={siguiente}>{ult ? 'Ver mi resultado' : 'Continuar'}</button>
        </div>
      </div>
    </div>
  )
}

export function Respuestas({ pasoN, hogar, alElegir }) {
  return (
    <aside className="resp" aria-label="Tus respuestas">
      <h3>Tus respuestas</h3>
      <ol id="respuestas">
        {PREGUNTAS.map((p, i) => (
          <li key={p.k}>
            <button type="button" disabled={hogar[p.k] === undefined && i !== pasoN} aria-current={i === pasoN ? 'step' : undefined} onClick={() => alElegir(i)}>
              <span>{p.c}</span><b>{valTxt(p, hogar) || '—'}</b>
            </button>
          </li>
        ))}
      </ol>
      <p className="nota">Puedes volver a cualquiera y cambiarla. No pedimos tu RUT ni tu nombre.</p>
    </aside>
  )
}

const PASOS_SI = ['Envía tu caso a la Oficina de Vivienda: te orientan sin costo.', 'Revisa en la ficha oficial de cada programa si la postulación está abierta.', 'Guarda tu código para seguir el trámite.']
const PASOS_DUDA = ['Consigue el dato que falta: tu tramo se ve gratis en registrosocial.gob.cl o en la municipalidad.', 'Vuelve y cambia esa respuesta: el resto queda guardado mientras no cierres la página.', 'Si prefieres, envía tu caso y la Oficina de Vivienda te ayuda a obtenerlo.']
const PASOS_NO = ['Mira qué le falta a cada programa: es tu lista de tareas.', 'Envía tu caso: la Oficina de Vivienda te orienta sin costo sobre cómo completarlo.', 'Vuelve a hacer el diagnóstico cuando algo cambie.']

export function Resultado({ r, hogar, enviado, alCambiar, alEnviar, alOtra, alVerSeguimiento }) {
  const refEnviado = useRef(null)
  useEffect(() => {
    if (enviado) refEnviado.current?.scrollIntoView({ block: 'center', behavior: 'smooth' })
  }, [enviado])

  const ps = [...(r.programas || [])].sort((a, b) => ORDEN[a.status] - ORDEN[b.status])
  const si = ps.filter(p => p.status === 'cumple_requisitos_basicos'), duda = ps.filter(p => p.status === 'falta_dato')

  return (
    <div id="resultado">
      <div className="seccion cuerpo">
        <p className="ojo">Tu resultado</p>
        <h2 id="res-titulo">
          {si.length
            ? <>Puedes postular a {si.length} {si.length === 1 ? 'programa' : 'programas'}.<Ayuda t="cumple" /></>
            : duda.length ? 'Nos falta un dato para darte una respuesta.' : 'Hoy no cumples los requisitos, pero hay un camino.'}
        </h2>
        <p className="sub" id="res-sub">
          {si.length ? 'Estos son los que calzan con lo que nos contaste, y lo que le falta a los demás.'
            : duda.length ? 'Con ese dato podemos decirte si cumples. Abajo te mostramos cuál es y dónde conseguirlo.'
              : 'Mira qué le falta a cada programa: muchas veces es solo ahorro o antigüedad de la cuenta.'}
        </p>
        <div className="recap" id="res-recap">
          {PREGUNTAS.map(p => <span key={p.k}>{p.c}: <b>{valTxt(p, hogar)}</b></span>)}
          <button type="button" id="cambiar" onClick={alCambiar}>Cambiar una respuesta</button>
        </div>
        <div className="rejilla" id="rutas" style={{ gridTemplateColumns: 'repeat(auto-fit,minmax(320px,1fr))' }}>
          {ps.map(p => {
            const [t, c] = ETI[p.status]
            return (
              <div className={`ruta ${c}`} key={p.program + p.status}>
                <span><span className={`sello ${c}`}>{t}</span></span>
                <h3>{p.program}<Ayuda t={TERM(p.program)} /></h3>
                {p.fails.length
                  ? <ul className="falta">{p.fails.map((f, i) => <li key={i}>{f}</li>)}</ul>
                  : p.status === 'falta_dato'
                    ? <ul className="falta">{p.missing.map((f, i) => <li key={i}>Falta saber: {f}</li>)}</ul>
                    : <p className="bien">Cumples los requisitos básicos.</p>}
                {p.note && <p className="nota" style={{ margin: 0 }}>{p.note}</p>}
                <a href={p.source} target="_blank" rel="noopener">Ver la ficha oficial (leída el {p.valid_as_of})</a>
              </div>
            )
          })}
        </div>
        <p className="aviso" style={{ marginTop: 16 }} id="res-aviso">{r.resumen?.aviso}</p>
        <div className="ahora-que" id="ahora-que">
          <div><h3>Qué hacer ahora</h3><ol id="res-pasos">{(si.length ? PASOS_SI : duda.length ? PASOS_DUDA : PASOS_NO).map(x => <li key={x}>{x}</li>)}</ol></div>
          <div>
            <button className="btn" id="enviar" hidden={Boolean(enviado)} onClick={alEnviar}>Enviar mi caso a la Oficina de Vivienda</button>
            <button className="btn sec" id="otra" onClick={alOtra}>Responder de nuevo</button>
          </div>
        </div>
        <div className="codigo" id="enviado" ref={refEnviado} hidden={!enviado}>
          {enviado && <>
            <div><span className="sello ok">Enviado (simulado)</span><strong>{enviado}</strong><p>Este sería tu código de seguimiento. En el producto real el caso llegaría a la bandeja de la Oficina de Vivienda.</p></div>
            <button className="btn" type="button" id="ver-seg" onClick={alVerSeguimiento}>Ver mi seguimiento</button>
          </>}
        </div>
      </div>
    </div>
  )
}

/* ---------- seguimiento (casos de ejemplo) ---------- */

export function Seguimiento({ codigo, setCodigo, buscado, casos, alBuscar, alPreguntar }) {
  const c = buscado ? casos[buscado] : null, N = ETAPAS.length
  return (
    <div className="seccion">
      <p className="ojo">Seguimiento</p><h2>¿En qué va mi trámite?</h2>
      <p className="sub">Escribe el código que te entregó la Oficina de Vivienda. El código no contiene tu RUT ni tu nombre.</p>
      <form className="buscar" id="seg-form" onSubmit={e => { e.preventDefault(); alBuscar() }}>
        <input id="codigo" placeholder="Por ejemplo, HAB-127-4182" autoComplete="off" aria-label="Código de seguimiento" value={codigo} onChange={e => setCodigo(e.target.value)} />
        <button className="btn">Buscar</button>
      </form>
      <div className="ejemplos" id="seg-ejemplos">
        {buscado && <>Códigos de ejemplo: {Object.keys(casos).map(k => (
          <button type="button" key={k} aria-pressed={k === buscado} onClick={() => alBuscar(k)}>{k}</button>
        ))}</>}
      </div>
      <div className="dos" id="seg-cuerpo">
        {buscado && !c && (
          <div className="tarjeta" style={{ gridColumn: '1/-1' }}><h3>No encontramos el código {buscado}</h3><p>Revisa que esté escrito igual que en tu comprobante, con los guiones. Si sigue sin aparecer, la Oficina de Vivienda puede buscarlo contigo.</p></div>
        )}
        {c && <>
          <div className="tarjeta cuerpo" key={buscado}>
            <span className="sello az">{buscado} · ejemplo</span><h3 style={{ marginTop: 12 }}>{c.n}</h3>
            <div className="estado"><b>Etapa {c.e + 1} de {N}</b><span className="nota">{c.dias ? `hace ${c.dias} días en esta etapa` : 'recibido hoy'}</span></div>
            <div className="m-etapas g" role="img" aria-label={`Etapa ${c.e + 1} de ${N}`}>
              {ETAPAS.map((_, i) => <i key={i} className={i < c.e ? 'h' : i === c.e ? 'a' : ''}></i>)}
            </div>
            <p style={{ marginTop: 14 }}>Hoy tu caso está en manos de <b style={{ color: 'var(--tinta)' }}>{c.quien}</b>.{c.dias > 90 ? ' Lleva más tiempo de lo habitual: la Oficina de Vivienda ya fue avisada.' : ''}</p>
            <ol className="linea">
              {ETAPAS.map(([t, x], i) => (
                <li key={t} className={i < c.e ? 'hecho' : i === c.e ? 'ahora' : ''}>
                  <i></i><b>{t}</b><span>{i < c.e ? 'Listo' : i === c.e ? 'En curso' : 'Pendiente'}</span>{i === c.e && <em>{x}</em>}
                </li>
              ))}
            </ol>
          </div>
          <div style={{ display: 'grid', gap: 16, alignContent: 'start' }}>
            <div className="tarjeta"><div className="n">Quién te acompaña</div><h3>{c.ep}<Ayuda t="ep" /></h3><p>{/^Sin entidad/.test(c.ep) ? 'Postulas por tu cuenta: la Oficina de Vivienda te orienta directamente.' : 'Es la única organización autorizada para representarte en este trámite.'}</p></div>
            <p className="gratis" style={{ margin: 0 }}><b>Recuerda: es gratuito.</b> Nadie puede cobrarte por avanzar tu caso.<Ayuda t="cobros" /></p>
            <div className="tarjeta"><div className="n">¿Dudas con esta etapa?</div><p>Pregúntale al asistente qué significa cada paso y quién interviene.</p><p style={{ marginTop: 12 }}><button className="btn gris" type="button" id="seg-pregunta" onClick={() => alPreguntar('¿Qué es el SERVIU?')}>Preguntar</button></p></div>
          </div>
        </>}
      </div>
    </div>
  )
}
