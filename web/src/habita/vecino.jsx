import { createContext, useContext, useEffect, useRef, useState } from 'react'
import { ETAPAS_GUIA, ETI, GLOSARIO, ORDEN, preguntasPara, TERM, valTxt } from './datos.js'
import { LeerDocumento } from './documento.jsx'
import { Rutas, Pendientes } from './rutas.jsx'

// El «?» junto a cada palabra técnica abre el asistente con la pregunta del glosario.
export const AyudaCtx = createContext(() => {})

export function Ayuda({ t, etiqueta }) {
  const preguntarGlosario = useContext(AyudaCtx)
  return (
    <button className="q" type="button" aria-label={etiqueta || GLOSARIO[t][0]} onClick={() => preguntarGlosario(t)}>?</button>
  )
}

/* ---------- una sola pestaña: información arriba, recorrido guiado abajo ---------- */

export function Intro({ comuna }) {
  return (
    <div className="intro">
      <div>
        <p className="ojo">Oficina de Vivienda{comuna ? ` · ${comuna}` : ''}</p>
        <h1>Tu camino a la vivienda, explicado en simple.</h1>
        <p className="bajada">Cuéntanos qué necesitas y responde unas preguntas sobre tu hogar, una a la vez. Te mostramos qué caminos revisar y qué falta comprobar. Si quieres, envías tu caso a la Oficina de Vivienda.</p>
        <ul className="garantias"><li>Toma unos 5 minutos</li><li>No pedimos RUT ni claves</li><li>Es gratuito</li></ul>
      </div>
      <div className="a-mano">
        <h3>Antes de empezar, ten a mano</h3>
        <ul>
          <li><b>Tu tramo del registro social <Ayuda t="rsh" etiqueta="Explícame qué es el tramo del Registro Social de Hogares" /></b>Si no lo sabes, igual puedes avanzar.</li>
          <li><b>Tu ahorro para la vivienda <Ayuda t="uf" etiqueta="Explícame qué es una UF" /></b>Cuántas UF tienes en la cuenta.</li>
          <li><b>Hace cuánto abriste la cuenta <Ayuda t="cuenta" etiqueta="Explícame qué es la antigüedad de la cuenta" /></b>En meses, aproximado.</li>
        </ul>
      </div>
    </div>
  )
}

// La familia vuelve con su código y los 4 últimos dígitos del teléfono: ve el estado de su caso,
// el diagnóstico preliminar y, si la oficina ya lo revisó, la orientación aprobada y el siguiente paso.
export function Consulta({ alConsultar, fija = false, codigoInicial = '' }) {
  const [abierta, setAbierta] = useState(fija)
  const [codigo, setCodigo] = useState(codigoInicial)
  const [tel4, setTel4] = useState('')
  const [buscando, setBuscando] = useState(false)
  const [error, setError] = useState('')
  const [caso, setCaso] = useState(null)
  const consultar = async ev => {
    ev.preventDefault()
    setBuscando(true); setError('')
    const r = await alConsultar(codigo.trim(), tel4.trim())
    setBuscando(false)
    if (r?.error) { setCaso(null); setError(r.error.replace('datos no válidos: ', '')) } else setCaso(r)
  }
  const o = caso?.orientacion
  return (
    <section className={'consulta' + (fija ? ' fija' : '')} aria-label="Revisar mi caso">
      {!fija && (
        <button type="button" className="consulta-abrir" aria-expanded={abierta} onClick={() => setAbierta(!abierta)}>
          <b>¿Ya enviaste tu caso?</b> Revisa aquí la orientación de la Oficina de Vivienda
        </button>
      )}
      {abierta && (
        <div className="consulta-cuerpo">
          <form onSubmit={consultar} className="consulta-form">
            <label>Código de tu caso<input type="text" value={codigo} onChange={ev => setCodigo(ev.target.value.toUpperCase())} placeholder="Ej.: HAB-127-4821" maxLength={20} required /></label>
            <label>4 últimos dígitos de tu teléfono<input type="text" inputMode="numeric" value={tel4} onChange={ev => setTel4(ev.target.value.replace(/\D/g, '').slice(0, 4))} placeholder="0000" required /></label>
            <button className="btn" disabled={buscando || !codigo.trim() || tel4.length !== 4}>{buscando ? 'Buscando…' : 'Ver mi caso'}</button>
          </form>
          {error && <p className="error" role="alert">{error}</p>}
          {caso && (
            <div className="mi-caso" aria-live="polite">
              <p className="nota">Caso <b>{caso.codigo}</b> · {caso.comuna} · <span className="sello az">{caso.estado}</span></p>
              {caso.gestion && <div className="paso-familia">
                <span className="sello az">{caso.gestion.etiqueta}</span>
                <h3>Tu siguiente paso</h3><p>{caso.gestion.siguiente_paso}</p>
                {caso.gestion.motivo && <p>{caso.gestion.motivo}</p>}
                <p className="nota">A cargo de: {caso.gestion.asignado_a || 'Oficina de Vivienda'}. Es un registro de la oficina; no confirma una gestión realizada por otro organismo.</p>
              </div>}
              {o ? (
                <div className="oficial">
                  <span className="sello ok">{caso.orientacion_desactualizada ? 'Orientación anterior · pendiente de nueva revisión' : 'Orientación revisada por la Oficina de Vivienda'}</span>
                  {caso.orientacion_desactualizada && <p className="aviso">La oficina está revisando tu caso. La orientación anterior queda como antecedente; sigue el paso actual indicado arriba.</p>}
                  {o.ruta && <h3>{o.ruta}</h3>}
                  <p>{o.motivo}</p>
                  <p className="sig-paso"><b>{caso.orientacion_desactualizada ? 'Paso registrado anteriormente:' : 'Tu siguiente paso:'}</b> {o.siguiente_paso}</p>
                  <Pendientes items={o.pendientes} />
                  <p className="nota">Revisado el {new Date(o.fecha).toLocaleDateString('es-CL')}. Catálogo: {o.version_rutas || 'versión anterior'}. Chequeo separado de compra y arriendo: {o.version_reglas}.</p>
                  {o.fuentes?.length > 0 && <details><summary>Fuentes de esta orientación</summary><ul>{o.fuentes.map(f => <li key={f.url}><a href={f.url} target="_blank" rel="noopener noreferrer">{f.titulo}</a> · Consultada: {f.consultada}</li>)}</ul></details>}
                </div>
              ) : (
                <p className="espera">{caso.gestion ? 'Tu caso está en gestión. La orientación habitacional aún está pendiente.' : 'La oficina todavía no revisa tu caso. Mientras, esto es lo que dice el diagnóstico preliminar:'}</p>
              )}
              <details open={!o}>
                <summary>Alternativas según tu necesidad</summary>

                <Rutas evaluacion={caso.preliminar?.evaluacion} />
              </details>
              <p className="aviso">{caso.aviso}</p>
            </div>
          )}
        </div>
      )}
    </section>
  )
}

// Las tres etapas del recorrido; `etapa` es la actual (0, 1 o 2) y 3 significa que terminó.
export function Guia({ etapa }) {
  return (
    <ol className="guia" aria-label="Etapas del diagnóstico">
      {ETAPAS_GUIA.map(([t, x], i) => (
        <li key={t} className={i < etapa ? 'hecho' : i === etapa ? 'ahora' : ''} aria-current={i === etapa ? 'step' : undefined}>
          <span className="n" aria-hidden="true">{i < etapa ? '✓' : i + 1}</span><b>{t}</b><small>{x}</small>
        </li>
      ))}
    </ol>
  )
}

/* ---------- diagnóstico ---------- */

// Una pregunta a la vez. Se monta de nuevo cada vez que se «pinta» un paso (key en el padre),
// así el campo numérico parte con el valor guardado y recibe el foco.
export function Paso({ pasoN, hogar, comunas = [], alResponder, alAtras }) {
  const preguntas = preguntasPara(hogar)
  const p = preguntas[pasoN], v = hogar[p.k], ult = pasoN === preguntas.length - 1
  const [valor, setValor] = useState(v == null ? '' : String(v))
  const campo = useRef(null)
  // En la primera pregunta no saltamos: así el vecino ve primero la explicación de arriba.
  useEffect(() => { campo.current?.focus({ preventScroll: pasoN === 0 }) }, [])

  const mover = d => { setValor(String(Math.max(0, (Number(valor) || 0) + d))); campo.current.focus() }
  const siguiente = () => {
    if (p.tipo === 'comuna') {
      if (!valor) return campo.current.focus()
      alResponder(valor)
    } else if (!p.op) {
      if (valor === '' || Number(valor) < 0) return campo.current.focus()
      alResponder(Number(valor))
    } else if (v !== undefined) alResponder(v)
  }

  return (
    <div className="paso" id="paso">
      <div className="progreso" role="img" aria-label={`Pregunta ${pasoN + 1} de ${preguntas.length}`}>
        {preguntas.map((_, i) => <i key={i} className={i < pasoN ? 'h' : i === pasoN ? 'a' : ''}></i>)}
      </div>
      <div className="cuerpo">
        <p className="nota" style={{ margin: '0 0 10px' }}>Pregunta {pasoN + 1} de {preguntas.length}</p>
        <label htmlFor="campo">{p.t}{p.g && <Ayuda t={p.g} />}</label>
        <p className="ayuda">{p.a}</p>
        <LeerDocumento campo={p.k} alUsar={alResponder} />
        {p.tipo === 'comuna' ? (
          <select id="campo" ref={campo} className="elige-comuna" value={valor} onChange={e => setValor(e.target.value)}
            onKeyDown={e => { if (e.key === 'Enter') siguiente() }}>
            <option value="">Elige tu comuna</option>
            {comunas.map(x => <option key={x.cut} value={x.cut}>{x.comuna}</option>)}
          </select>
        ) : p.op ? (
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
        {p.por && <p className="por"><b>Por qué te lo preguntamos.</b> {p.por}</p>}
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
        {preguntasPara(hogar).map((p, i) => (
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

/* ---------- resultado y envío a la oficina ---------- */

const PASOS_SI = ['Envía tu caso a la Oficina de Vivienda: te llaman y te orientan sin costo.', 'Revisa en la ficha oficial de cada programa si la postulación está abierta.', 'Si envías tu caso, guarda el código que te damos: te sirve si llamas o vas a la oficina.']
const PASOS_DUDA = ['Consigue el dato que falta: tu tramo se ve gratis en registrosocial.gob.cl o en la municipalidad.', 'Vuelve y cambia esa respuesta: el resto queda guardado mientras no cierres la página.', 'Si prefieres, envía tu caso y la Oficina de Vivienda te ayuda a obtenerlo.']
const PASOS_NO = ['Mira qué le falta a cada programa: es tu lista de tareas.', 'Envía tu caso: la Oficina de Vivienda te orienta sin costo sobre cómo completarlo.', 'Vuelve a hacer el diagnóstico cuando algo cambie.']

const soloDigitos = s => s.replace(/[\s\-().]/g, '')

// Formulario de contacto: lo mínimo para que la oficina pueda llamar, con autorización explícita y sin RUT.
export function Envio({ comuna, enviando, error, alEnviar, alCancelar }) {
  const [nombre, setNombre] = useState('')
  const [telefono, setTelefono] = useState('')
  const [correo, setCorreo] = useState('')
  const [autoriza, setAutoriza] = useState(false)
  const [errores, setErrores] = useState({})
  const primero = useRef(null)
  useEffect(() => { primero.current?.focus() }, [])

  const enviar = e => {
    e.preventDefault()
    const err = {}
    if (!nombre.trim()) err.nombre = 'Escribe cómo te llamamos.'
    if (!/^\+?\d{8,12}$/.test(soloDigitos(telefono))) err.telefono = 'Escribe un teléfono de 8 a 12 dígitos, por ejemplo +56 9 1234 5678.'
    if (correo.trim() && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(correo.trim())) err.correo = 'Revisa el correo o déjalo en blanco.'
    if (!autoriza) err.autoriza = 'Sin tu autorización la oficina no puede contactarte.'
    setErrores(err)
    if (!Object.keys(err).length) alEnviar({ nombre: nombre.trim(), telefono: soloDigitos(telefono), correo: correo.trim() })
  }
  const limpiar = k => setErrores(x => ({ ...x, [k]: undefined }))

  return (
    <form className="envio cuerpo" id="envio" onSubmit={enviar} noValidate>
      <div>
        <h3>Envía tu caso a la Oficina de Vivienda{comuna ? ` de ${comuna}` : ''}</h3>
        <p className="sub">Se envían tus respuestas y tu resultado, más cómo contactarte. Una persona de la oficina revisa tu caso y te llama. No pedimos RUT ni claves.</p>
      </div>
      <label>¿Cómo te llamamos?
        <input type="text" ref={primero} autoComplete="given-name" maxLength={60} value={nombre} onChange={e => { setNombre(e.target.value); limpiar('nombre') }} aria-invalid={Boolean(errores.nombre)} />
        <span className="nota">Basta tu nombre de pila.</span>
        {errores.nombre && <span className="error">{errores.nombre}</span>}
      </label>
      <label>Teléfono
        <input type="tel" inputMode="tel" autoComplete="tel" placeholder="+56 9 1234 5678" value={telefono} onChange={e => { setTelefono(e.target.value); limpiar('telefono') }} aria-invalid={Boolean(errores.telefono)} />
        {errores.telefono && <span className="error">{errores.telefono}</span>}
      </label>
      <label>Correo <span className="nota">(opcional)</span>
        <input type="email" autoComplete="email" value={correo} onChange={e => { setCorreo(e.target.value); limpiar('correo') }} aria-invalid={Boolean(errores.correo)} />
        {errores.correo && <span className="error">{errores.correo}</span>}
      </label>
      <label className="check">
        <input type="checkbox" checked={autoriza} onChange={e => { setAutoriza(e.target.checked); limpiar('autoriza') }} />
        <span>Autorizo a la Oficina de Vivienda a contactarme por este caso. Mis datos se usan solo para esto.
          {errores.autoriza && <span className="error">{errores.autoriza}</span>}</span>
      </label>
      {error && <p className="error" role="alert">{error}</p>}
      <div className="botones">
        <button className="btn" disabled={enviando}>{enviando ? 'Enviando…' : 'Enviar mi caso'}</button>
        <button className="btn sec" type="button" onClick={alCancelar}>Cancelar</button>
      </div>
    </form>
  )
}

export function Resultado({ r, hogar, comuna, envio, enviado, errorEnvio, alCambiar, alAbrirEnvio, alEnviar, alCancelarEnvio, alOtra }) {
  const refEnviado = useRef(null)
  useEffect(() => {
    if (enviado) refEnviado.current?.scrollIntoView({ block: 'center', behavior: 'smooth' })
  }, [enviado])

  const ps = [...(r.programas || [])].sort((a, b) => ORDEN[a.status] - ORDEN[b.status])
  const sugerida = r.evaluacion?.rutas.find(x => x.id === r.evaluacion.sugerida)
  const pasos = r.evaluacion ? [sugerida?.siguiente_paso || 'Precisar con la oficina qué necesita resolver tu familia.', 'Envía tu caso para que la oficina revise las alternativas y sus condiciones.', 'Guarda tu código para consultar la orientación y el siguiente paso.'] : null
  const si = ps.filter(p => p.status === 'cumple_requisitos_basicos'), duda = ps.filter(p => p.status === 'falta_dato')

  return (
    <div id="resultado">
      <div className="seccion cuerpo">
        <p className="ojo">Tu resultado</p>
        <h2 id="res-titulo">
          Caminos para revisar con tu oficina
        </h2>
        <p className="sub" id="res-sub">
          Tu necesidad y tus preferencias orientan esta comparación. Una persona de la oficina revisará contigo los requisitos y lo que falta comprobar.
        </p>
        <div className="recap" id="res-recap">
          {preguntasPara(hogar).map(p => <span key={p.k}>{p.c}: <b>{valTxt(p, hogar)}</b></span>)}
          <button type="button" id="cambiar" onClick={alCambiar}>Cambiar una respuesta</button>
        </div>
        <Rutas evaluacion={r.evaluacion} />
        <details>
        <summary>Chequeo adicional de compra y arriendo: {si.length} de {ps.length} programas cumplen lo revisado</summary>
        <p className="nota">Este chequeo no evalúa los requisitos de reparación, ampliación, accesibilidad ni construcción en sitio familiar.</p>
        <div className="rejilla" id="rutas" style={{ gridTemplateColumns: 'repeat(auto-fit,minmax(min(100%,320px),1fr))' }}>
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
        </details>
        <div className="ahora-que" id="ahora-que">
          <div><h3>Qué hacer ahora</h3><ol id="res-pasos">{(pasos || (si.length ? PASOS_SI : duda.length ? PASOS_DUDA : PASOS_NO)).map(x => <li key={x}>{x}</li>)}</ol></div>
          <div>
            <button className="btn" id="enviar" hidden={Boolean(enviado) || Boolean(envio)} onClick={alAbrirEnvio}>Enviar mi caso a la Oficina de Vivienda</button>
            <button className="btn sec" id="otra" onClick={alOtra}>Responder de nuevo</button>
          </div>
        </div>
        {envio && !enviado && (
          <Envio comuna={comuna} enviando={envio === 'enviando'} error={errorEnvio} alEnviar={alEnviar} alCancelar={alCancelarEnvio} />
        )}
        {enviado && (
          <div className="codigo" id="enviado" ref={refEnviado}>
            <div>
              <span className="sello ok">Recibido por la Oficina de Vivienda</span>
              <strong>{enviado.codigo}</strong>
              <p>La Oficina de Vivienda de {enviado.comuna} te llamará al teléfono que dejaste. Guarda este código: si llamas o vas a la oficina, con él encuentran tu caso.</p>
              <p><b>Vuelve en unos días</b> y entra a «Revisar mi caso», arriba a la derecha, con este código: ahí verás la orientación que revisó la oficina y tu siguiente paso.</p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
