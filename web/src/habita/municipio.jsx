import { Fragment, useEffect, useMemo, useRef, useState } from 'react'
import { COLS_PROYECTOS, CUENTA_DEMO, INST, dec, fmt, llamadosDe, NOMBRE_RUTA, pc, textoCierre } from './datos.js'
import { Ayuda } from './vecino.jsx'
import { Rutas, Pendientes } from './rutas.jsx'
import {
  agregarTexto, cierraPronto, DIAS_PRONTO, estadoDe, filtrar, LARGO_MOTIVO, nombreRuta, ordenar, ORDENES, plantillasMotivo, queFalta,
  resumenBandeja, rutasPresentes, textoEspera, textoLlamado, zonaDe,
} from './bandeja.js'

/* ---------- ingreso de funcionarios (simulado) ---------- */

// Las credenciales de demostración vienen escritas y el foco queda en «Ingresar»: basta con Enter.
export function Login({ alEntrar, alVolver }) {
  const [usuario, setUsuario] = useState(CUENTA_DEMO.usuario)
  const [clave, setClave] = useState(CUENTA_DEMO.clave)
  const [error, setError] = useState('')
  const [entrando, setEntrando] = useState(false)
  const boton = useRef(null)
  useEffect(() => { boton.current?.focus() }, [])
  const entrar = async ev => {
    ev.preventDefault()
    setEntrando(true); setError('')
    const e = await alEntrar(usuario.trim(), clave)
    if (e) { setError(e); setEntrando(false) }
  }
  return (
    <div className="login">
      <form className="login-caja" onSubmit={entrar}>
        <div><h1>Ingreso de funcionarios</h1><p className="nota">Oficina de Vivienda municipal</p></div>
        <label>Usuario<input type="text" autoComplete="username" value={usuario} onChange={ev => setUsuario(ev.target.value)} required /></label>
        <label>Clave<input type="password" autoComplete="current-password" value={clave} onChange={ev => setClave(ev.target.value)} required /></label>
        {error && <p className="error" role="alert">{error}</p>}
        <button className="btn" ref={boton} disabled={entrando}>{entrando ? 'Ingresando…' : 'Ingresar'}</button>
        <p className="nota">Acceso de demostración: el usuario y la clave ya vienen escritos, presiona Enter. En producción se ingresaría con la cuenta municipal.</p>
        <button type="button" className="btn sec" onClick={alVolver}>Volver a la vista del vecino</button>
      </form>
    </div>
  )
}

/* ---------- mi comuna ---------- */

function Cifra({ n, t, e, g }) {
  return <div className="tarjeta dato"><b>{n}</b><span>{t}{g && <Ayuda t={g} />}</span>{e && <em>{e}</em>}</div>
}

function comparar(v, med, bajoEsMejor) {
  if (v == null || med == null) return null
  const peor = (v > med) === bajoEsMejor
  return <span className={`sello ${peor ? 'no' : 'ok'}`}>{peor ? 'Peor' : 'Mejor'} que la mediana regional ({dec(med)})</span>
}

const GRAVEDAD = { alta: ['Urgente', 'no'], media: ['Atención', 'ojo2'], info: ['Dato', 'az'] }

export function Resumen({ comuna }) {
  const r = comuna.resumen, i = comuna.indicadores, m = comuna.medianas, d = comuna.demanda
  return (
    <>
      <div className="seccion">
        <p className="ojo">Centro de comando habitacional</p>
        <h2 id="m-titulo">{comuna.comuna}, hoy</h2>
        <p className="sub" id="m-sub">{fmt(r.hogares_censo)} hogares en {r.unidades_vecinales} unidades vecinales. Datos públicos del MINVU, el Censo 2024 y el Registro Social de Hogares.</p>
        <div className="rejilla" id="m-cifras">
          <Cifra n={fmt(r.deficit)} t="hogares sin vivienda adecuada" e={comparar(i.deficit_pct, m.deficit_pct, true)} />
          <Cifra n={fmt(d.ds49)} t="hogares con perfil para vivienda vulnerable" g="demanda" />
          <Cifra n={dec(i.ds49_por_1000)} t="subsidios DS 49 al año por cada 1.000 hogares vulnerables" e={comparar(i.ds49_por_1000, m.ds49_por_1000, false)} g="ds49" />
          <Cifra n={pc(i.ds52_uso_pct)} t="de quienes ganaron arriendo llegaron a usarlo" e={comparar(i.ds52_uso_pct, m.ds52_uso_pct, false)} g="ds52" />
        </div>
      </div>
      <div className="seccion">
        <h2>Qué mirar primero</h2>
        <p className="sub">Conclusiones que salen de reglas fijas sobre datos públicos. Cada una dice de dónde viene.</p>
        <div className="rejilla" id="m-hallazgos" style={{ gridTemplateColumns: 'repeat(auto-fit,minmax(min(330px,100%),1fr))' }}>
          {comuna.hallazgos.map((h, n) => (
            <div className="ruta" key={n}>
              <span><span className={`sello ${GRAVEDAD[h.gravedad][1]}`}>{GRAVEDAD[h.gravedad][0]}</span></span>
              <h3>{h.titulo}</h3>
              <p style={{ margin: 0, color: 'var(--suave)', fontSize: '15.5px' }}>{h.texto}</p>
              <p style={{ margin: 0, fontWeight: 600, fontSize: '15.5px' }}>{h.accion}</p>
              <details className="nota"><summary>De dónde sale</summary>{h.regla}. Fuente: {h.fuente}.</details>
            </div>
          ))}
        </div>
      </div>
    </>
  )
}

/* ---------- bandeja: casos enviados por vecinos desde su diagnóstico ---------- */

const LISTA_SELLO = { listo: 'ok', falta_dato: 'ojo2', falta_poco: 'ojo2', no_cumple: 'no' }
const fecha = iso => (iso ? `${iso.slice(8, 10)}-${iso.slice(5, 7)} ${iso.slice(11, 16)}` : '')
const hogarTxt = h => [
  h.age != null && `${h.age} años`,
  h.family_size != null && `${h.family_size} ${h.family_size === 1 ? 'persona' : 'personas'}`,
  h.rsh_percent != null ? `tramo ${h.rsh_percent} %` : 'tramo: no lo sabe',
  h.savings_uf != null && `${fmt(h.savings_uf)} UF ahorradas`,
].filter(Boolean).join(' · ')

// Seguimiento interno de la oficina. Lo registra el funcionario; no es el estado de la postulación en el SERVIU.
const ESTADOS = [
  ['recibido', 'Por contactar', 'ojo2'],
  ['contactado', 'Contactado', 'az'],
  ['derivado', 'Derivado', 'ok'],
  ['cerrado', 'Cerrado', ''],
]
const ESTADO = Object.fromEntries(ESTADOS.map(([id, t, s]) => [id, { t, s }]))
// +56912345678 → +56 9 1234 5678, para leerlo de corrido al marcar.
const telTxt = t => (/^\+?569\d{8}$/.test(t) ? t.replace(/^\+?56(9)(\d{4})(\d{4})$/, '+56 $1 $2 $3') : t)
const DIAS_PRONTO_TXT = `${DIAS_PRONTO} días`
const CLASES = [['listo', 'Cumple lo básico'], ['falta_dato', 'Falta un dato'], ['falta_poco', 'Le falta ahorro o antigüedad'], ['no_cumple', 'No cumple hoy']]

function Filtro({ opciones, valor, alElegir, cuenta, etiqueta }) {
  return (
    <div className="filtros" role="group" aria-label={etiqueta}>
      {opciones.map(([id, t]) => (
        <button type="button" key={id} aria-pressed={valor === id} onClick={() => alElegir(id)}>{t}<b>{cuenta(id)}</b></button>
      ))}
    </div>
  )
}

// «Evaluar caso»: cada ruta revisada por el motor, con su estado, la razón y la ficha oficial.
const ETI_PROG = {
  cumple_requisitos_basicos: ['Cumple lo revisado', 'ok'],
  falta_dato: ['Falta información', 'ojo2'],
  no_cumple: ['No cumple un requisito', 'no'],
}
function Evaluacion({ c }) {
  const ps = c.programas || []
  const si = ps.filter(p => p.status === 'cumple_requisitos_basicos').length
  return (
    <details className="evaluacion">
      <summary>Requisitos básicos: {si} de {ps.length} programas cumplen lo revisado</summary>
      <ul>
        {ps.map(p => {
          const [t, s] = ETI_PROG[p.status] || ['', '']
          return (
            <li key={p.program}>
              <span className={`sello ${s}`}>{t}</span> <b>{p.program}</b>
              <span className="nota">
                {p.fails?.length ? ' · ' + p.fails.join('; ') : p.missing?.length ? ' · Falta saber: ' + p.missing.join(' ') : ' · Cumple los requisitos básicos revisados.'}
                {p.note && <> · {p.note}</>}
                {p.source && <> · <a href={p.source} target="_blank" rel="noopener">ficha oficial{p.valid_as_of ? ` (${p.valid_as_of})` : ''}</a></>}
              </span>
            </li>
          )
        })}
      </ul>
      <p className="nota">Diagnóstico preliminar con lo que declaró la familia; no verifica registros del Estado. Reglas: {c.version_reglas || 'sin versión'}.</p>
    </details>
  )
}

// Revisión humana: aprobar el diagnóstico preliminar o modificar la orientación, siempre con motivo.
function Revision({ c, responsable, alOrientar, hoy }) {
  const e = c.evaluacion
  const opciones = (e?.rutas || []).filter(r => r.estado !== 'no_aplica')
  const inicial = c.orientacion?.ruta_id || e?.sugerida || opciones[0]?.id || ''
  const o = c.orientacion
  const [editando, setEditando] = useState(!o)
  const [ruta, setRuta] = useState(inicial)
  const decision = ruta && ruta === e?.sugerida ? 'aprobada' : 'modificada'
  // El paso se escribe para la familia, no es la tarea interna de la oficina (`c.accion`).
  const sugerido = opciones.find(r => r.id === inicial)
  const pasoDe = r => r?.vecino?.siguiente_paso || r?.siguiente_paso || ''
  const [paso, setPaso] = useState(o?.siguiente_paso || pasoDe(sugerido))
  // Llamados abiertos hoy para la ruta elegida: la oficina ve el plazo antes de comprometer un siguiente paso.
  const abiertos = llamadosDe(c.llamados, ruta)
  const [motivo, setMotivo] = useState('')
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState('')
  const guardar = async ev => {
    ev.preventDefault()
    setGuardando(true); setError('')
    const r = await alOrientar(c.codigo, { decision, ruta_id: ruta, evaluacion_id: e.id,
      revision: c.revision, motivo, siguiente_paso: paso, responsable })
    setGuardando(false)
    if (r?.error) setError(r.error.replace('datos no válidos: ', ''))
    else { setEditando(false); setMotivo('') }
  }
  if (o && !editando) {
    return (
      <div className="orientacion-lista">
        <div>
          <span className={`sello ${o.decision === 'aprobada' ? 'ok' : 'az'}`}>Orientación {o.decision}</span>
          <span className="nota"> por {o.responsable} el {fecha(o.fecha)}</span>
          {o.ruta && <p><b>Ruta:</b> {o.ruta}</p>}
          <p><b>Motivo:</b> {o.motivo}</p>
          <p><b>Siguiente paso para la familia:</b> {o.siguiente_paso}</p>
          <Pendientes items={o.pendientes} />
        </div>
        <button type="button" className="btn gris" onClick={() => setEditando(true)}>Cambiar orientación</button>
      </div>
    )
  }
  if (!opciones.length) return <p className="aviso">Estas rutas no resuelven la necesidad declarada. Contacta a la familia y registra el siguiente paso en el seguimiento de abajo.</p>
  return (
    <form className="revision" onSubmit={guardar}>
      <h4>Revisar y dejar la orientación</h4>
      <p className="nota">Apruebas una orientación para revisar, no un subsidio. Las verificaciones pendientes se mantienen.</p>
      <label>Ruta que revisarás con la familia
        <select value={ruta} onChange={ev => {
          setRuta(ev.target.value)
          setPaso(pasoDe(opciones.find(r => r.id === ev.target.value)))
        }} required>
          {opciones.map(r => <option key={r.id} value={r.id}>{r.nombre || NOMBRE_RUTA[r.id]?.[1] || r.id}{r.id === e.sugerida ? ' · sugerida' : ''}</option>)}
        </select>
      </label>
      {abiertos.map(l => <p className="llamado-linea" key={l.nombre + l.cierra}><b>Llamado abierto para esta ruta:</b> {l.nombre}. {textoCierre(l.cierra, l.dias)}.</p>)}
      {c.llamados && typeof c.llamados === 'object' && ruta && !abiertos.length && <p className="nota">Hoy no hay un llamado abierto para esta ruta.</p>}
      {decision === 'modificada' && <p className="nota">Guardarás una alternativa a la sugerencia inicial. Explica el motivo a la familia.</p>}
      {o && <p className="nota">Esto reemplaza la orientación que la familia ve hoy. La anterior queda en el historial.</p>}
      <label>Siguiente paso para la familia
        <input type="text" value={paso} onChange={ev => setPaso(ev.target.value)} maxLength={300} required />
      </label>
      {/* Textos de partida según la ruta elegida: se agregan al motivo y se pueden editar antes de guardar. */}
      <div className="plantillas" role="group" aria-label="Textos de partida para el motivo">
        <span className="nota">Textos de partida (puedes editarlos):</span>
        {plantillasMotivo(c, ruta, hoy).map(p => (
          <button type="button" key={p.id} onClick={() => setMotivo(m => agregarTexto(m, p.texto))}>{p.etiqueta}</button>
        ))}
      </div>
      <label>Motivo <span className="nota">(lo verá la familia · {motivo.length} de {LARGO_MOTIVO} letras)</span>
        <textarea value={motivo} onChange={ev => setMotivo(ev.target.value)} maxLength={LARGO_MOTIVO} rows={3} required
          placeholder="Ej.: Priorizamos revisar el sitio declarado para mantener su red de cuidados. Falta verificar propiedad y factibilidad." />
      </label>
      <div className="botones">
        <button className="btn" type="submit" disabled={guardando || !ruta || !motivo.trim() || !paso.trim()}>{guardando ? 'Guardando…' : 'Guardar orientación'}</button>
        {o && <button type="button" className="btn sec" onClick={() => setEditando(false)}>Cancelar</button>}
        {error && <span className="error" role="alert">{error}</span>}
      </div>
    </form>
  )
}

// Una fila por caso con lo que se necesita para decidir a quién llamar: quién es, cómo llamarle, en qué estado está,
// si corre un llamado, cuánto lleva esperando, la ruta, la zona y qué falta. La ficha completa se abre a pedido.
function FichaCaso({ c, alSeguir, alOrientar, responsable, hoy, abierta, alAlternar, alCambiarEstado }) {
  const [nota, setNota] = useState('')
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState('')
  // Estado anterior, para poder deshacer un cambio hecho sin querer (el desplegable guarda al elegir).
  const [previo, setPrevio] = useState(null)
  const seguir = async cambio => {
    setGuardando(true); setError('')
    const r = await alSeguir(c.codigo, { ...cambio, responsable })
    setGuardando(false)
    if (r?.error) setError(r.error.replace('datos no válidos: ', ''))
    else if (cambio.nota) setNota('')
    return r
  }
  const cambiarEstado = async nuevo => {
    const antes = estadoDe(c)
    alCambiarEstado?.(c.codigo)
    const r = await seguir({ estado: nuevo, nota })
    if (!r?.error) setPrevio(antes)
  }
  const deshacer = async () => {
    const r = await seguir({ estado: previo, nota: 'Se deshizo el cambio de estado.' })
    if (!r?.error) setPrevio(null)
  }
  const estado = estadoDe(c), e = ESTADO[estado] || ESTADO.recibido
  const enCurso = estado === 'recibido' || estado === 'contactado'
  const llamado = textoLlamado(c, hoy), tiempo = enCurso ? textoEspera(c, hoy) : ''
  const ruta = nombreRuta(c), zona = zonaDe(c)
  const idFicha = `ficha-${c.codigo}`
  return (
    <article className={`caso ${estado}`} id={`caso-${c.codigo}`}>
      <div className="caso-fila">
        <h3 className="caso-titulo">
          <button type="button" className="caso-abrir" aria-expanded={abierta} aria-controls={idFicha} onClick={() => alAlternar(c.codigo)}>
            <b className="caso-cod">{c.codigo}</b>
            <span className="caso-nombre">{c.contacto.nombre}</span>
            <span className="caso-ver">{abierta ? 'Cerrar la ficha' : 'Abrir la ficha'}</span>
          </button>
        </h3>
        <a className="caso-llamar" href={`tel:${c.contacto.telefono}`} aria-label={`Llamar a ${c.contacto.nombre}: ${telTxt(c.contacto.telefono)}`}>{telTxt(c.contacto.telefono)}</a>
        <p className="caso-sellos">
          <span className={`sello ${e.s}`}>{e.t}</span>
          {llamado && <span className={`sello ${cierraPronto(c, hoy) ? 'no' : 'ok'}`}>{llamado}</span>}
          {tiempo && <span className="sello">{tiempo}</span>}
          {c.orientacion && <span className="sello ok">Orientación lista</span>}
        </p>
        <dl className="caso-datos">
          <div><dt>{c.orientacion ? 'Ruta de la orientación' : 'Ruta sugerida'}</dt><dd>{ruta || 'Sin ruta sugerida'}{zona && ` · ${zona}`}</dd></div>
          <div><dt>Resultado</dt><dd><span className={`sello ${LISTA_SELLO[c.lista] || ''}`}>{c.titulo}</span></dd></div>
          <div><dt>Qué falta</dt><dd>{queFalta(c)}</dd></div>
        </dl>
      </div>
      {abierta && <div className="caso-ficha" id={idFicha}>
        <div className="caso-cuerpo">
          <div>
            <p className="nota">Recibido el {fecha(c.recibido)}{c.actualizado && ` · actualizado el ${fecha(c.actualizado)}`}</p>
            <p className="nota">{hogarTxt(c.hogar || {})}</p>
            {c.contacto.correo && <p className="nota">{c.contacto.correo}</p>}
          </div>
          <div>
            <p className="caso-det">{c.detalle}</p>
            <p className="caso-acc"><b>Tarea de la oficina:</b> {c.accion}</p>
          </div>
        </div>
        <details className="evaluacion" open={!c.orientacion}>
          <summary>Comparar las {c.evaluacion?.rutas?.length || ''} rutas habitacionales</summary>
          <Rutas evaluacion={c.evaluacion} llamados={c.llamados} />
        </details>
        <Evaluacion c={c} />
        <Revision key={c.revision || c.orientacion?.fecha || 'nueva'} c={c} responsable={responsable} alOrientar={alOrientar} hoy={hoy} />
        {c.revisiones?.length > 0 && <details className="evaluacion">
          <summary>Historial de orientaciones ({c.revisiones.length})</summary>
          {c.revisiones.map((r, i) => <div key={i}>
            <p><b>{r.ruta}</b> · {r.responsable} · {fecha(r.fecha)}</p>
            <p>{r.motivo}</p><p><b>Siguiente paso para la familia:</b> {r.siguiente_paso}</p>
            <details><summary>Ver evidencia guardada con esta decisión</summary>
              <Rutas evaluacion={r.evaluacion} />
              {!r.evaluacion && <p className="nota">Registro antiguo sin evaluación de rutas guardada.</p>}
              <p className="nota">Versión: {r.evaluacion?.version || r.version_reglas} · Revisión {r.revision || 'anterior'}</p>
            </details>
          </div>)}
        </details>}
        {c.notas?.length > 0 && (
          <ol className="historial" aria-label="Historial del caso">
            {c.notas.map((n, i) => (
              <li key={i}><span className="nota">{fecha(n.fecha)}</span>{' '}
                {n.estado && <b>Pasó a «{ESTADO[n.estado]?.t}». </b>}{n.tipo === 'orientacion' ? <b>{n.texto}</b> : n.texto}
                {n.responsable && <span className="nota"> · {n.responsable}</span>}</li>
            ))}
          </ol>
        )}
        <form className="caso-pie" onSubmit={ev => { ev.preventDefault(); if (nota.trim()) seguir({ nota }) }}>
          <label className="caso-estado">Estado
            <select value={estado} disabled={guardando} onChange={ev => cambiarEstado(ev.target.value)}>
              {ESTADOS.map(([id, t]) => <option key={id} value={id}>{t}</option>)}
            </select>
          </label>
          <input type="text" value={nota} onChange={ev => setNota(ev.target.value)} maxLength={400}
            placeholder="Nota: «llamé, no contestó», «le falta abrir la cuenta»…" aria-label={`Nota para el caso ${c.codigo}`} />
          <button className="btn gris" type="submit" disabled={guardando || !nota.trim()}>Agregar nota</button>
          {/* Siempre presente para que el lector de pantalla anuncie el cambio cuando ocurre. */}
          <p className="caso-hecho" role="status">
            {previo && previo !== estado && <>
              El caso pasó a «{e.t}».{' '}
              <button type="button" className="btn sec" disabled={guardando} onClick={deshacer}>Deshacer: volver a «{ESTADO[previo]?.t}»</button>
            </>}
          </p>
          {error && <span className="error" role="alert">{error}</span>}
        </form>
      </div>}
    </article>
  )
}

const SIN_FILTROS = { estado: 'todos', clase: 'todas', ruta: 'todas', texto: '' }

// Quien firma las notas y las orientaciones es la persona que inició sesión.
// `hoy` solo se pasa en las pruebas; en la página es la fecha de quien mira.
export function Recibidos({ datos, responsable = 'Oficina de Vivienda', alActualizar, alSeguir, alOrientar, hoy }) {
  const [f, setF] = useState(SIN_FILTROS)
  const [orden, setOrden] = useState('urgencia')
  const [fichas, setFichas] = useState({}) // código → abierta o cerrada, cuando la persona la tocó
  const [vuelta, setVuelta] = useState(0)
  const [actualizando, setActualizando] = useState(false)
  // El caso recién cambiado sigue a la vista aunque deje de calzar con el filtro: así «Deshacer» no desaparece.
  const [recien, setRecien] = useState(null)
  const casos = datos?.casos || []
  const ahora = hoy || new Date()
  // El orden se calcula al cargar, al elegir otro criterio o al actualizar; no mientras se trabaja un caso,
  // para que la ficha no salte de lugar al cambiarle el estado.
  const llave = casos.map(c => c.codigo).sort().join()
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const codigos = useMemo(() => ordenar(casos, orden, ahora).map(c => c.codigo), [llave, orden, vuelta])
  const porCodigo = new Map(casos.map(c => [c.codigo, c]))
  const ordenados = codigos.map(k => porCodigo.get(k)).filter(Boolean)
  const calzan = new Set(filtrar(ordenados, f).map(c => c.codigo))
  const visibles = ordenados.filter(c => calzan.has(c.codigo) || c.codigo === recien)
  const filtrando = Object.keys(SIN_FILTROS).some(k => f[k] !== SIN_FILTROS[k])
  const filtro = cambio => { setF(x => ({ ...x, ...cambio })); setRecien(null) }
  const res = resumenBandeja(casos, ahora)
  const rutas = rutasPresentes(casos)
  // Con pocos casos las fichas vienen abiertas; con muchos, cerradas, para ver la lista de un vistazo.
  const abierta = c => fichas[c.codigo] ?? casos.length <= 3
  const actualizar = async () => {
    setActualizando(true)
    try { await alActualizar?.() } finally { setActualizando(false); setVuelta(v => v + 1); setRecien(null) }
  }
  return (
    <div className="seccion">
      <p className="ojo">Bandeja de casos</p><h2>Casos enviados por vecinos</h2>
      <p className="sub">Llegan desde el diagnóstico del portal, ya clasificados con las mismas reglas y con el contacto que la familia autorizó. Aquí la oficina revisa cada diagnóstico, deja la orientación que verá la familia y anota su avance.</p>
      <div className="bandeja-cab">
        <p className={`contador ${res.sinContactar ? 'hay' : ''}`} id="r-contador" role="status">
          {datos ? (res.sinContactar ? <><b>{res.sinContactar}</b> {res.sinContactar === 1 ? 'caso nuevo' : 'casos nuevos'} sin contactar</> : casos.length ? 'Todos los casos tienen seguimiento' : 'Sin casos por ahora') : 'Cargando los casos…'}
        </p>
        <span className="bandeja-acc">
          <button className="btn gris" type="button" id="r-actualizar" onClick={actualizar} disabled={actualizando}>{actualizando ? 'Actualizando…' : 'Actualizar'}</button>
        </span>
      </div>
      {datos?.error && (
        <p className="error-campo" id="r-error" role="alert">{datos.error}{' '}
          <button type="button" className="btn gris" onClick={actualizar} disabled={actualizando}>Reintentar</button></p>
      )}
      {casos.length > 0 && <>
        <p className="bandeja-prio" id="r-prioridad">
          <b>Para partir:</b>{' '}
          {res.pronto ? `${res.pronto} ${res.pronto === 1 ? 'caso tiene' : 'casos tienen'} un llamado que cierra en ${DIAS_PRONTO_TXT} o menos` : 'ningún caso en curso tiene un llamado que cierre esta semana'}
          {res.sinContactar > 0 && res.mayorEspera > 0 && ` · quien más espera lleva ${res.mayorEspera} ${res.mayorEspera === 1 ? 'día' : 'días'} sin que la contacten`}.
        </p>
        <div className="bandeja-herr" role="search" aria-label="Buscar y ordenar los casos">
          <label>Buscar por nombre, teléfono o código
            <input type="search" id="r-buscar" value={f.texto} onChange={ev => filtro({ texto: ev.target.value })} autoComplete="off" />
          </label>
          <label>Ordenar
            <select id="r-orden" value={orden} onChange={ev => setOrden(ev.target.value)}>
              {ORDENES.map(([id, t]) => <option key={id} value={id}>{t}</option>)}
            </select>
          </label>
          <label>Ruta
            <select id="r-ruta" value={f.ruta} onChange={ev => filtro({ ruta: ev.target.value })}>
              <option value="todas">Todas las rutas</option>
              {rutas.map(([id, t]) => <option key={id} value={id}>{t}</option>)}
            </select>
          </label>
        </div>
        <Filtro etiqueta="Filtrar por estado" valor={f.estado} alElegir={estado => filtro({ estado })}
          opciones={[['todos', 'Todos'], ...ESTADOS]}
          cuenta={id => filtrar(casos, { ...f, estado: id }).length} />
        <Filtro etiqueta="Filtrar por resultado" valor={f.clase} alElegir={clase => filtro({ clase })}
          opciones={[['todas', 'Todo resultado'], ...CLASES]}
          cuenta={id => filtrar(casos, { ...f, clase: id }).length} />
        <p className="bandeja-cuenta" id="r-cuenta" role="status">
          Se {visibles.length === 1 ? 'muestra' : 'muestran'} {visibles.length} de {casos.length} {casos.length === 1 ? 'caso' : 'casos'}.
          {filtrando && <button type="button" className="btn sec" id="r-limpiar" onClick={() => filtro(SIN_FILTROS)}>Quitar los filtros</button>}
        </p>
      </>}
      {visibles.length ? (
        <div className="casos" id="r-casos">{visibles.map(c => (
          <FichaCaso key={c.codigo} c={c} alSeguir={alSeguir} alOrientar={alOrientar} responsable={responsable} hoy={ahora}
            abierta={abierta(c)} alAlternar={k => setFichas(x => ({ ...x, [k]: !abierta(c) }))} alCambiarEstado={setRecien} />
        ))}</div>
      ) : (
        <p className="tarjeta" id="r-vacio" role="status">{!datos ? 'Cargando los casos…' : casos.length ? 'Ningún caso calza con la búsqueda y los filtros. Prueba con menos palabras o quita los filtros.' : datos.error ? 'No hay casos que mostrar.' : 'Todavía no llegan casos de vecinos de esta comuna. Cuando alguien envía su diagnóstico, aparece aquí.'}</p>
      )}
    </div>
  )
}

/* ---------- catastro de ejemplo ---------- */

export function Casos({ catastro, lista, setLista }) {
  const actual = catastro ? lista || catastro.listas.find(l => l.hogares)?.id : null
  const L = catastro?.listas.find(l => l.id === actual)
  const hs = catastro
    ? catastro.hogares.filter(h => h.lista === actual).sort((a, b) => (a.dias ?? 1e9) - (b.dias ?? 1e9)).slice(0, 60)
    : []
  return (
    <div className="seccion">
      <p className="ojo">Catastro de ejemplo</p><h2>A quién contactar hoy</h2>
      <p className="sub">Cada hogar llega clasificado: qué programa le corresponde, qué le falta y qué hacer. El sistema ordena; la decisión es del equipo.</p>
      <div className="filtros" id="c-filtros" role="group" aria-label="Elegir una lista del catastro">
        {catastro?.listas.map(l => (
          <button type="button" key={l.id} aria-pressed={l.id === actual} onClick={() => setLista(l.id)}>{l.titulo}<b>{fmt(l.hogares)}</b></button>
        ))}
      </div>
      <p className="nota" id="c-texto" style={{ margin: '0 0 12px' }}>{L?.texto}</p>
      <div className="tabla" tabIndex={0} role="region" aria-label="Hogares de ejemplo de la lista elegida"><table>
        <thead><tr>{['Caso', 'Sector', 'Situación del hogar', 'Programa', 'Qué le falta o qué pasa', 'Siguiente paso'].map(t => <th scope="col" key={t}>{t}</th>)}</tr></thead>
        <tbody id="c-filas">
          {hs.map(h => (
            <tr key={h.id}>
              <td style={{ whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' }}>{h.id}</td>
              <td>{catastro.unidades[h.uv]?.nombre || ''}</td>
              <td>{catastro.necesidades[h.nec].split(' (')[0]} · tramo {h.tramo} % · {h.n} {h.n === 1 ? 'persona' : 'personas'}</td>
              <td>{h.rec_nombre}</td><td>{h.detalle}</td><td>{h.accion}</td>
            </tr>
          ))}
        </tbody>
      </table></div>
      <p className="aviso" style={{ marginTop: 14 }}><b>Hogares de ejemplo.</b> Ninguno corresponde a una familia real; la distribución por sector sí sigue los datos del Censo 2024.</p>
    </div>
  )
}

/* ---------- simulador ---------- */

// Campo que avisa solo al confirmar el valor (evento `change` nativo: al soltar el control o salir del campo),
// igual que el prototipo original. `alCambiar` devuelve el valor ya normalizado, que queda escrito en el campo.
function CampoCambio({ valor, alCambiar, ...resto }) {
  const ref = useRef(null), cb = useRef(alCambiar)
  cb.current = alCambiar
  useEffect(() => {
    const el = ref.current
    const oir = () => { el.value = cb.current(el.value) }
    el.addEventListener('change', oir)
    return () => el.removeEventListener('change', oir)
  }, [])
  return <input ref={ref} defaultValue={valor} {...resto} />
}

export function Simulador({ comuna, catastro, sim, setSim, costos, setCostos }) {
  const listo = Boolean(catastro)
  const alleg = listo ? Object.values(catastro.unidades).reduce((a, u) => a + u.allegados, 0) : 0
  const total = Object.values(sim.mix).reduce((a, b) => a + b, 0) || 1
  const todoNuevo = Math.floor(sim.pres / costos[INST[0].id])
  let mixto = 0
  const filas = listo ? INST.map(i => {
    const plata = sim.pres * sim.mix[i.id] / total, puede = Math.floor(plata / costos[i.id])
    const dem = Math.round(i.dem(comuna.demanda, { allegados: alleg })), n = Math.min(puede, dem)
    mixto += n
    return { i, n, puede, dem }
  }) : []

  return (
    <div className="seccion">
      <p className="ojo">Simulador</p><h2>El mismo presupuesto, ¿cuántas familias?</h2>
      <p className="sub">Compara mandar todo a construcción en terreno nuevo con repartirlo entre instrumentos según la necesidad real de la comuna.</p>
      <div className="sim">
        <div className="tarjeta" id="sim-controles">
          {listo && <>
            <h3>Presupuesto disponible</h3>
            <label>Total en UF<CampoCambio type="number" id="s-pres" step="10000" min="0" valor={sim.pres}
              alCambiar={v => { const pres = Number(v) || 0; setSim(s => ({ ...s, pres })); return pres }} /></label>
            <h3 style={{ marginTop: 26 }}>Cómo repartirlo</h3>
            {INST.map(i => (
              <Fragment key={i.id}>
                <label htmlFor={`s-mix-${i.id}`}>{i.t}<span><b>{Math.round(sim.mix[i.id] / total * 100)} %</b></span></label>
                <CampoCambio type="range" id={`s-mix-${i.id}`} min="0" max="100" valor={sim.mix[i.id]} aria-label={`Porcentaje para ${i.t}`}
                  alCambiar={v => { const n = Number(v); setSim(s => ({ ...s, mix: { ...s.mix, [i.id]: n } })); return n }} />
                <label className="nota" style={{ marginTop: 2 }}>Costo por solución (UF)<CampoCambio type="number" min="1" valor={costos[i.id]}
                  alCambiar={v => { const uf = Math.max(1, Number(v)); setCostos(c => ({ ...c, [i.id]: uf })); return uf }} /></label>
              </Fragment>
            ))}
          </>}
        </div>
        <div className="tarjeta" id="sim-resultado">
          {listo && <>
            <h3>Familias atendidas</h3>
            <div className="comparar">
              <div><span className="nota">Todo a terreno nuevo</span><b>{fmt(todoNuevo)}</b></div>
              <div className="mejor"><span className="nota">Repartido según necesidad</span><b>{fmt(mixto)}</b></div>
            </div>
            <p style={{ margin: '14px 0 4px', fontWeight: 600 }}>{mixto > todoNuevo ? `${fmt(mixto - todoNuevo)} familias más con el mismo presupuesto.` : 'Con este reparto no se atiende a más familias.'}</p>
            {filas.map(f => (
              <div style={{ marginTop: 14 }} key={f.i.id}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 15 }}><span>{f.i.t}</span><b>{fmt(f.n)}</b></div>
                <div className="barra-h"><i style={{ width: `${mixto ? f.n / mixto * 100 : 0}%` }}></i></div>
                <span className="nota">{f.puede > f.dem ? `Tope: la comuna tiene unos ${fmt(f.dem)} hogares con este perfil.` : `De unos ${fmt(f.dem)} hogares con este perfil.`}</span>
              </div>
            ))}
          </>}
        </div>
      </div>
      <p className="aviso" style={{ marginTop: 14 }}><b>Los costos por solución son editables y aún no están verificados.</b> Los valores iniciales vienen del documento del equipo; hay que contrastarlos con la Circular N° 5 antes de presentar. El subsidio de arriendo es una solución temporal: no equivale a una vivienda definitiva.</p>
    </div>
  )
}

/* ---------- proyectos ---------- */

export function Proyectos({ comuna }) {
  const usados = new Set()
  const grupos = COLS_PROYECTOS.map(([t, re]) => {
    const g = comuna.proyectos.filter(p => !usados.has(p) && re.test(p.estado))
    g.forEach(p => usados.add(p))
    return [t, g]
  })
  return (
    <div className="seccion">
      <p className="ojo">Proyectos</p><h2>Dónde está detenido cada proyecto</h2>
      <p className="sub" id="p-sub">{comuna.proyectos.length} proyectos con subsidio en {comuna.comuna}, según su estado de obra.</p>
      <div className="tablero" id="tablero">
        {grupos.map(([t, g]) => (
          <div className="col" key={t}>
            <h3><span>{t}</span><span>{g.length}</span></h3>
            {g.length
              ? g.slice(0, 8).map((p, n) => <div className="ficha" key={n}><b>{p.nombre}</b><span>{p.programa} · {fmt(p.viviendas)} viviendas · {p.anio}</span></div>)
              : <p className="nota" style={{ margin: 6 }}>Ninguno</p>}
            {g.length > 8 && <p className="nota" style={{ margin: 6 }}>y {g.length - 8} más</p>}
          </div>
        ))}
      </div>
      <p className="nota" style={{ marginTop: 12 }}>Estado de obra según el geoportal del MINVU. Las etapas previas (terreno, factibilidad sanitaria, calificación, permiso) no son públicas: para mostrarlas hace falta que el municipio las registre.</p>
    </div>
  )
}
