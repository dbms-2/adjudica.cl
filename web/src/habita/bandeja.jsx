/* Mesa de trabajo de la oficina: una lista de expedientes y un expediente activo, por necesidad y por tarea.
   La lógica vive en dos módulos sin React: `bandeja-datos.js` (necesidad, tarea y filtros de la gestión) y
   `bandeja.js` (urgencia, espera, llamados que corren, búsqueda y textos de partida). */
import { useMemo, useState } from 'react'
import { OtraPestana, Rutas } from './rutas.jsx'
import { llamadosDe, PREGUNTAS, textoCierre, valTxt } from './datos.js'
import { ESTADOS_TRABAJO, NECESIDADES, necesidadCaso, resumenBandeja, filtrarCasos } from './bandeja-datos.js'
import {
  agregarTexto, cierraPronto, coincide, DIAS_PRONTO, estadoDe, LARGO_MOTIVO, ordenar, ORDENES, plantillasMotivo,
  resumenBandeja as resumenUrgencia, textoEspera, textoLlamado, zonaDe,
} from './bandeja.js'

const fecha = s => s ? new Date(s).toLocaleString('es-CL', {day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'}) : 'Sin fecha'
const ACCIONES = {pedir_antecedentes:'Pedir antecedentes', solicitar_evaluacion:'Solicitar evaluación técnica', orientar:'Registrar orientación', derivar:'Registrar derivación'}
// Seguimiento del contacto con la familia. Lo registra el funcionario; no es el estado de la postulación en el SERVIU.
const CONTACTO = [['recibido', 'Por contactar'], ['contactado', 'Contactado'], ['derivado', 'Derivado'], ['cerrado', 'Cerrado']]
const CONTACTO_TXT = Object.fromEntries(CONTACTO)
// +56912345678 → +56 9 1234 5678, para leerlo de corrido al marcar.
const telTxt = t => (/^\+?569\d{8}$/.test(t || '') ? t.replace(/^\+?56(9)(\d{4})(\d{4})$/, '+56 $1 $2 $3') : t)
const ETI_PROG = {
  cumple_requisitos_basicos: ['Cumple lo revisado', 'ok'],
  falta_dato: ['Falta información', 'ojo2'],
  no_cumple: ['No cumple un requisito', 'no'],
}
const SITIO = { propio: 'Sí, a su nombre, por verificar', si: 'Sí, de un familiar, por verificar', no: 'No declara un terreno' }

function NecesidadFamilia({ c }) {
  const hogar = c.hogar || {}
  const situacion = c.situacion || c.evaluacion?.situacion || {}
  const prioridades = { cuidados: 'Familia y red de cuidados', colegio: 'Colegio', trabajo: 'Trabajo', flexible: 'Puede evaluar otro barrio' }
  return <section className="paso-trabajo necesidad-simple" aria-label="Entender la necesidad">
    <p className="paso-num">1 · Entender la necesidad</p>
    <h3>{necesidadCaso(c).titulo}</h3>
    <dl className="datos-necesidad">
      <div><dt>Grupo familiar</dt><dd>{hogar.family_size == null ? 'Sin respuesta' : `${hogar.family_size} ${hogar.family_size === 1 ? 'persona' : 'personas'}`}</dd></div>
      <div><dt>¿Tiene vivienda propia?</dt><dd>{hogar.owns_home == null ? 'Sin respuesta' : hogar.owns_home ? 'Sí, según lo declarado' : 'No, según lo declarado'}</dd></div>
      <div><dt>Prioridad de cercanía</dt><dd>{prioridades[situacion.prioridad] || 'Por conversar con la familia'}</dd></div>
      {situacion.necesidad === 'independencia' && <div><dt>Terreno propio o de un familiar</dt><dd>{SITIO[situacion.sitio_familiar] || 'Sin respuesta'}</dd></div>}
      {/* un expediente antiguo no trae la zona: no se muestra en vez de inventarla */}
      {zonaDe(c) && <div><dt>Zona</dt><dd>{zonaDe(c)}</dd></div>}
    </dl>
    <div className="contacto-necesidad"><span>Contactar a la familia</span>
      {c.contacto?.telefono && <a href={`tel:${c.contacto.telefono}`} aria-label={`Llamar a ${c.contacto.nombre}: ${telTxt(c.contacto.telefono)}`}>{telTxt(c.contacto.telefono)}</a>}
      {c.contacto?.correo && <a href={`mailto:${c.contacto.correo}`}>Enviar correo</a>}
      {!c.contacto?.telefono && !c.contacto?.correo && <span>Sin contacto registrado</span>}
    </div>
    <p className="nota declaracion-familia">Información declarada por la familia. Los antecedentes se revisan en el paso 2.</p>
  </section>
}

export function DemandaRecibida({ casos=[] }) {
  const r=resumenBandeja(casos)
  return <section className="demanda-recibida" aria-label="Necesidades de los casos recibidos">
    <div><h3>Qué necesitan las familias que nos escribieron</h3><p className="nota">{r.total} expedientes recibidos. Esta distribución no representa el déficit total de la comuna.</p></div>
    <div className="necesidades-recibidas">{Object.entries(r.necesidades).map(([id,n]) => <span key={id}><b>{n}</b> {NECESIDADES[id]}</span>)}
      {!r.total && <p className="nota">La distribución aparecerá cuando lleguen casos.</p>}</div>
    <p className="nota">{r.estados.esperando_antecedentes || 0} casos esperan antecedentes · {r.estados.esperando_evaluacion || 0} esperan evaluación técnica. Estos grupos permiten organizar el seguimiento de la oficina.</p>
  </section>
}

// «Chequeo de requisitos básicos»: cada programa revisado por las reglas, con su estado, la razón y la ficha oficial.
function Chequeo({ c }) {
  const ps = c.programas || []
  const si = ps.filter(p => p.status === 'cumple_requisitos_basicos').length
  return (
    <details className="soporte-caso evaluacion">
      <summary>Chequeo de requisitos básicos: {si} de {ps.length} programas cumplen lo revisado</summary>
      <p className="nota">Diagnóstico preliminar con lo que declaró la familia; no verifica registros del Estado ni acredita elegibilidad. No reemplaza los antecedentes que la oficina revisa en el paso 2. Reglas: {c.version_reglas || 'sin versión'}.</p>
      <ul>
        {ps.map(p => {
          const [t, s] = ETI_PROG[p.status] || ['', '']
          return (
            <li key={p.key || p.program}>
              <span className={`sello ${s}`}>{t}</span> <b>{p.program}</b>
              <span className="nota">
                {p.fails?.length ? ' · ' + p.fails.join('; ') : p.missing?.length ? ' · Falta saber: ' + p.missing.join(' ') : ' · Cumple los requisitos básicos revisados.'}
                {p.note && <> · {p.note}</>}
                {p.source && <> · <a href={p.source} target="_blank" rel="noopener noreferrer">ficha oficial{p.valid_as_of ? ` (${p.valid_as_of})` : ''}<OtraPestana /></a></>}
              </span>
            </li>
          )
        })}
      </ul>
    </details>
  )
}

// Contacto con la familia: estado y notas de la oficina. El desplegable guarda al elegir, así que se puede deshacer.
function Seguimiento({ c, responsable, alSeguir, alCambiarEstado }) {
  const [nota, setNota] = useState('')
  const [guardando, setGuardando] = useState(false)
  const [error, setError] = useState('')
  const [previo, setPrevio] = useState(null)
  const estado = estadoDe(c)
  const seguir = async cambio => {
    setGuardando(true); setError('')
    const r = await alSeguir(c.codigo, { ...cambio, responsable })
    setGuardando(false)
    if (r?.error) setError(r.error.replace('datos no válidos: ', ''))
    else if (cambio.nota) setNota('')
    return r
  }
  const cambiarEstado = async nuevo => {
    alCambiarEstado?.(c.codigo)
    const r = await seguir({ estado: nuevo, nota })
    if (!r?.error) setPrevio(estado)
  }
  const deshacer = async () => {
    const r = await seguir({ estado: previo, nota: 'Se deshizo el cambio de estado.' })
    if (!r?.error) setPrevio(null)
  }
  return (
    <section className="paso-trabajo seguimiento-caso" aria-label="Contacto con la familia">
      <p className="paso-num">Contacto con la familia</p>
      <form className="caso-pie" onSubmit={ev => { ev.preventDefault(); if (nota.trim()) seguir({ nota }) }}>
        <label className="caso-estado">Estado del contacto
          <select value={estado} disabled={guardando} onChange={ev => cambiarEstado(ev.target.value)}>
            {CONTACTO.map(([id, t]) => <option key={id} value={id}>{t}</option>)}
          </select>
        </label>
        <input type="text" value={nota} onChange={ev => setNota(ev.target.value)} maxLength={400}
          placeholder="Nota interna: «llamé, no contestó», «le falta abrir la cuenta»…" aria-label={`Nota para el caso ${c.codigo}`} />
        <button className="btn gris" type="submit" disabled={guardando || !nota.trim()}>Agregar nota</button>
        {/* Siempre presente para que el lector de pantalla anuncie el cambio cuando ocurre. */}
        <p className="caso-hecho" role="status">
          {previo && previo !== estado && <>
            El contacto pasó a «{CONTACTO_TXT[estado]}».{' '}
            <button type="button" className="btn sec" disabled={guardando} onClick={deshacer}>Deshacer: volver a «{CONTACTO_TXT[previo]}»</button>
          </>}
        </p>
        {error && <span className="error" role="alert">{error}</span>}
      </form>
      <p className="nota">Las notas son internas: la familia no las ve. Es el seguimiento de la oficina, no el estado de una postulación en el SERVIU.</p>
    </section>
  )
}

function Expediente({ c, responsable, alGestionar, alActualizarEvaluacion, alSeguir, alCambiarEstado, hoy }) {
  const e=c.evaluacion, t=c.trabajo
  const opciones=(e.rutas || []).filter(r=>r.estado!=='no_aplica')
  const [rutaId,setRutaId]=useState(opciones.some(r=>r.id===t.ruta_id) ? t.ruta_id : e.sugerida || '')
  const [checks,setChecks]=useState(t.opciones)
  const [accion,setAccion]=useState('')
  const [paso,setPaso]=useState('')
  const [motivo,setMotivo]=useState('')
  const [asignado,setAsignado]=useState(t.asignado_a || 'Oficina de Vivienda')
  const [ocupado,setOcupado]=useState(false), [error,setError]=useState('')
  const ruta=opciones.find(r=>r.id===rutaId), vs=checks[rutaId] || []
  const desfavorable=vs.some(v=>v.estado==='no_confirmado')
  const confirmados=vs.filter(v=>v.estado==='confirmado').length
  // Llamados abiertos hoy para la alternativa elegida: la oficina ve el plazo antes de comprometer un siguiente paso.
  const abiertos=llamadosDe(c.llamados, rutaId, hoy)
  const cambiarCheck=(id,cambio)=>setChecks(prev=>({...prev,[rutaId]:prev[rutaId].map(v=>v.id===id ? {...v,...cambio} : v)}))
  const elegirAccion=id=>{
    setAccion(id)
    // El paso lo lee la familia: si la alternativa lo trae escrito para ella, se parte de ese texto.
    setPaso(id==='pedir_antecedentes' ? 'Contacta a la Oficina de Vivienda para revisar los antecedentes que faltan de tu caso.' :
      id==='solicitar_evaluacion' ? 'La oficina coordinará contigo la evaluación técnica; espera la confirmación de la fecha.' : ruta?.vecino?.siguiente_paso || ruta?.siguiente_paso || '')
  }
  const guardar=async tipo=>{
    setOcupado(true);setError('')
    const r=await alGestionar(c.codigo,{revision:c.revision,evaluacion_id:e.id,ruta_id:rutaId,
      verificaciones:vs,accion:tipo,responsable,asignado_a:asignado,siguiente_paso:paso,motivo})
    setOcupado(false)
    if(r?.error)setError(r.error.replace('datos no válidos: ',''))
  }
  const actualizar=async()=>{
    setOcupado(true);setError('')
    const r=await alActualizarEvaluacion(c.codigo,{revision:c.revision,evaluacion_id:e.id,responsable})
    setOcupado(false)
    if(r?.error)setError(r.error)
  }
  const llamado=textoLlamado(c,hoy), tiempo=['recibido','contactado'].includes(estadoDe(c)) ? textoEspera(c,hoy) : ''
  return <article className="expediente-trabajo" aria-label={`Expediente ${c.codigo}`}>
    <header className="expediente-cab"><div><p className="ojo">{c.codigo} · recibido {fecha(c.recibido)}</p><h2>{c.contacto?.nombre}</h2>
      <p className="caso-sellos">
        {llamado && <span className={`sello ${cierraPronto(c,hoy) ? 'no' : 'ok'}`}>{llamado}</span>}
        {tiempo && <span className="sello">{tiempo}</span>}
        <span className="sello">{CONTACTO_TXT[estadoDe(c)] || CONTACTO_TXT.recibido}</span>
      </p></div><span className="sello az">{t.etiqueta}</span></header>
    {c.evaluacion_actualizable && <div className="aviso"><p>Este caso usa un catálogo anterior ({e.version}). Sigue valiendo tal como se guardó; si quieres, actualiza sus alternativas conservando el historial.</p><button className="btn gris" disabled={ocupado} onClick={actualizar}>Actualizar alternativas</button></div>}
    <NecesidadFamilia c={c} />
    <section className="paso-trabajo"><p className="paso-num">2 · Revisar una alternativa</p>
      <label className="campo-trabajo">Alternativa a revisar<select value={rutaId} onChange={ev=>{setRutaId(ev.target.value);setAccion('');setPaso('');setMotivo('')}} disabled={ocupado}>
        <option value="">Selecciona una alternativa</option>{opciones.map(r=><option key={r.id} value={r.id}>{r.nombre}{r.id===e.sugerida ? ' · sugerida' : ''}</option>)}
      </select></label>
      {!opciones.length && <p className="aviso">Actualiza las alternativas de este caso para revisar la necesidad declarada.</p>}
      {ruta && <><div className="razon-ruta"><b>Por qué revisarla</b><p>{ruta.motivo}</p>{ruta.programa && <small>{ruta.programa}</small>}</div>
        {abiertos.map(l => <p className="llamado-linea" key={l.nombre + l.cierra}><b>Llamado abierto para esta alternativa:</b> {l.nombre}. {textoCierre(l.cierra, l.dias)}.</p>)}
        {c.llamados && typeof c.llamados === 'object' && !abiertos.length && <p className="nota">Hoy no hay un llamado abierto para esta alternativa.</p>}
        {ruta.aviso_llamado && !abiertos.length && <p className="nota">{ruta.aviso_llamado}</p>}
        <div className="checks-cab"><h3>Qué falta comprobar</h3><span>{confirmados} de {vs.length} antecedentes confirmados</span></div>
        <p className="nota">Registra qué revisaste. Confirmar estos antecedentes no acredita elegibilidad ni adjudica un subsidio.</p>
        <details className="datos-complementarios"><summary>Consultar edad, RSH, ahorro e ingresos declarados</summary>
          <dl className="datos-necesidad">{PREGUNTAS.filter(p=>['age','rsh_percent','savings_uf','savings_account_months','monthly_income_uf'].includes(p.k)).map(p=><div key={p.k}><dt>{p.c}</dt><dd>{valTxt(p,c.hogar || {}) || 'Sin respuesta'}</dd></div>)}</dl>
        </details>
        <div className="verificaciones">{vs.map((v,i)=><div className={`verificacion ${v.estado}`} key={v.id}>
          <label htmlFor={`v-${v.id}`}>{i+1}. {v.texto}</label>
          <select id={`v-${v.id}`} value={v.estado} onChange={ev=>cambiarCheck(v.id,{estado:ev.target.value})} disabled={ocupado}>
            <option value="pendiente">Pendiente</option><option value="confirmado">Confirmado por la oficina</option><option value="no_confirmado">Antecedente desfavorable</option>
          </select>
          {v.estado!=='pendiente' && <label className="evidencia">Antecedente revisado · uso interno<input value={v.evidencia} onChange={ev=>cambiarCheck(v.id,{evidencia:ev.target.value})} maxLength={400} placeholder="Documento o revisión que respalda esta conclusión" disabled={ocupado}/></label>}
        </div>)}</div>
        {desfavorable ? <p className="aviso">Hay un antecedente desfavorable. Revisa la alternativa o solicita aclaración antes de orientar o derivar.</p> : confirmados===vs.length && vs.length>0 ? <p className="aviso">Antecedentes registrados: puedes revisar la orientación. Esto no confirma acceso al programa.</p> : null}
        <button type="button" className="btn sec" disabled={ocupado} onClick={()=>guardar('guardar')}>{ocupado ? 'Guardando…' : 'Guardar verificaciones'}</button>
        <details className="fuentes-trabajo"><summary>Fuentes y condiciones de esta alternativa</summary>{ruta.aviso_requisitos && <p>{ruta.aviso_requisitos}</p>}{ruta.modalidades?.map(m=><p key={m.id}><b>{m.nombre}:</b> {m.condicion}</p>)}{ruta.opcion_constructiva && <p>{ruta.opcion_constructiva}</p>}<ul>{(ruta.fuentes || []).map(f=><li key={f.url}><a href={f.url} target="_blank" rel="noopener noreferrer">{f.titulo}<OtraPestana /></a> · {f.consultada}</li>)}</ul></details>
      </>}
    </section>
    <section className="paso-trabajo"><p className="paso-num">3 · Dejar un siguiente paso</p>
      {c.gestion && !c.gestion.desactualizada && <div className="ultimo-paso"><b>Último paso registrado</b><p>{t.siguiente_paso}</p><small>A cargo de: {t.asignado_a || 'Oficina'} · {fecha(c.gestion.fecha)}</small></div>}
      <form onSubmit={ev=>{ev.preventDefault();guardar(accion)}}>
        <label className="campo-trabajo">Qué harás ahora<select value={accion} onChange={ev=>elegirAccion(ev.target.value)} required disabled={!ruta || ocupado}>
          <option value="">Elige el siguiente paso</option>{Object.entries(ACCIONES).map(([id,label])=><option key={id} value={id} disabled={desfavorable && ['orientar','derivar'].includes(id)}>{label}</option>)}
        </select></label>
        {accion && <><label className="campo-trabajo">Responsable o unidad del siguiente paso<input value={asignado} onChange={ev=>setAsignado(ev.target.value)} maxLength={100} required /></label>
          <label className="campo-trabajo">Instrucciones que verá la familia<textarea value={paso} onChange={ev=>setPaso(ev.target.value)} rows={3} maxLength={300} required /></label>
          {/* Textos de partida según la alternativa elegida: se agregan al motivo y se pueden editar antes de guardar. */}
          <div className="plantillas" role="group" aria-label="Textos de partida para el motivo">
            <span className="nota">Textos de partida (puedes editarlos):</span>
            {plantillasMotivo(c, rutaId, hoy).map(pl => (
              <button type="button" key={pl.id} onClick={() => setMotivo(m => agregarTexto(m, pl.texto))}>{pl.etiqueta}</button>
            ))}
          </div>
          <label className="campo-trabajo">Por qué damos este paso · visible para la familia <span className="nota">({motivo.length} de {LARGO_MOTIVO} letras)</span><textarea value={motivo} onChange={ev=>setMotivo(ev.target.value)} rows={3} maxLength={LARGO_MOTIVO} required /></label>
          <p className="nota">Registrado por {responsable}. La familia lo verá al consultar su código. No se envían correos ni solicitudes a otras instituciones.</p>
          <button className="btn" disabled={ocupado || (desfavorable && ['orientar','derivar'].includes(accion))}>{ocupado ? 'Guardando…' : 'Guardar siguiente paso'}</button></>}
      </form>
      {error && <p className="error" role="alert">{error}</p>}
    </section>
    {alSeguir && <Seguimiento c={c} responsable={responsable} alSeguir={alSeguir} alCambiarEstado={alCambiarEstado} />}
    <details className="soporte-caso"><summary>Historial y evidencia del caso</summary>
      {!c.historial_gestion?.length && !c.revisiones?.length && !c.notas?.length && <p>Aún no hay gestiones registradas.</p>}
      {[...(c.historial_gestion || [])].reverse().map((g,i)=><div className="evento-gestion" key={i}><b>{g.accion==='guardar' ? 'Verificaciones actualizadas' : ACCIONES[g.accion]}</b> · {fecha(g.fecha)}<p>{g.motivo || 'Revisión de antecedentes registrada.'}</p><p>{g.siguiente_paso}</p><small>{g.responsable} · {g.asignado_a}</small><details><summary>Antecedentes revisados en ese momento</summary><ul>{(g.verificaciones || []).map(v=><li key={v.id}>{v.texto} — {v.estado==='confirmado' ? 'Confirmado' : v.estado==='no_confirmado' ? 'Desfavorable' : 'Pendiente'}{v.evidencia && `: ${v.evidencia}`}</li>)}</ul></details></div>)}
      {c.revisiones?.length>0 && <details><summary>Orientaciones guardadas ({c.revisiones.length})</summary>{[...c.revisiones].reverse().map((o,i)=><div className="evento-gestion" key={i}><b>{o.ruta}</b><p>{o.motivo}</p><p>{o.siguiente_paso}</p><small>{o.responsable} · {fecha(o.fecha)}</small><details><summary>Evaluación original</summary><Rutas evaluacion={o.evaluacion}/>{!o.evaluacion && <p className="nota">Registro antiguo sin evaluación de rutas guardada.</p>}<p className="nota">Versión: {o.evaluacion?.version || o.version_reglas} · Revisión {o.revision || 'anterior'}</p></details></div>)}</details>}
      {c.notas?.length>0 && <ol className="historial" aria-label="Notas y cambios de estado">{c.notas.map((n,i)=><li key={i}><span className="nota">{fecha(n.fecha)}</span>{' '}
        {n.estado && <b>Pasó a «{CONTACTO_TXT[n.estado]}». </b>}{n.tipo==='orientacion' ? <b>{n.texto}</b> : n.texto}
        {n.responsable && <span className="nota"> · {n.responsable}</span>}</li>)}</ol>}
    </details>
    <details className="soporte-caso evaluacion"><summary>Comparar las {(e.rutas || []).length} alternativas del caso</summary><Rutas evaluacion={e} llamados={c.llamados} /></details>
    <Chequeo c={c} />
  </article>
}

const SIN_FILTROS = { estado:'todos', necesidad:'todas', busqueda:'' }

// Quien firma las gestiones y las notas es la persona que inició sesión.
// `hoy` solo se pasa en las pruebas; en la página es la fecha de quien mira.
export function Recibidos({datos,responsable='Oficina de Vivienda',alActualizar,alGestionar,alActualizarEvaluacion,alSeguir,hoy}) {
  const [f,setF]=useState(SIN_FILTROS),[orden,setOrden]=useState('urgencia'),[codigo,setCodigo]=useState(null)
  const [mensaje,setMensaje]=useState('')
  const [vuelta,setVuelta]=useState(0),[actualizando,setActualizando]=useState(false)
  // El caso recién cambiado sigue a la vista aunque deje de calzar con el filtro: así «Deshacer» no desaparece.
  const [recien,setRecien]=useState(null)
  const guardar=async(codigo,gestion)=>{
    setMensaje('')
    const r=await alGestionar(codigo,gestion)
    if(r && !r.error){setMensaje(`${codigo}: ${r.trabajo.etiqueta.toLowerCase()}. Gestión guardada.`);setRecien(codigo)}
    return r
  }
  const casos=datos?.casos || [], resumen=resumenBandeja(casos)
  const ahora=hoy || new Date()
  // El orden se calcula al cargar, al elegir otro criterio o al actualizar; no mientras se trabaja un caso,
  // para que la fila no salte de lugar al guardarle una gestión o cambiarle el estado.
  const llave=casos.map(c=>c.codigo).sort().join()
  // eslint-disable-next-line react-hooks/exhaustive-deps
  const codigos=useMemo(()=>ordenar(casos,orden,ahora).map(c=>c.codigo),[llave,orden,vuelta])
  const porCodigo=new Map(casos.map(c=>[c.codigo,c]))
  const ordenados=codigos.map(k=>porCodigo.get(k)).filter(Boolean)
  // Tarea y necesidad se filtran con las reglas de la gestión; la búsqueda mira nombre, código, correo y teléfono.
  const calzan=new Set(filtrarCasos(casos,{estado:f.estado,necesidad:f.necesidad}).filter(c=>coincide(c,f.busqueda)).map(c=>c.codigo))
  const visibles=ordenados.filter(c=>calzan.has(c.codigo) || c.codigo===recien)
  const filtrando=Object.keys(SIN_FILTROS).some(k=>f[k]!==SIN_FILTROS[k])
  const filtro=cambio=>{setF(x=>({...x,...cambio}));setRecien(null)}
  const urgencia=resumenUrgencia(casos,ahora)
  const seleccionado=visibles.find(c=>c.codigo===codigo) || visibles[0]
  const actualizar=async()=>{
    setActualizando(true)
    try{await alActualizar?.()}finally{setActualizando(false);setVuelta(v=>v+1);setRecien(null)}
  }
  return <div className="seccion oficina-trabajo">
    <div className="oficina-titulo"><div><p className="ojo">Oficina de Vivienda</p><h2>Qué necesita avanzar hoy</h2><p className="sub">Revisa la necesidad, comprueba los antecedentes y deja un siguiente paso para cada familia.</p></div><button className="btn gris" id="r-actualizar" onClick={actualizar} disabled={actualizando}>{actualizando ? 'Actualizando…' : 'Actualizar bandeja'}</button></div>
    <div className="resumen-trabajo">{[['por_revisar','Por revisar'],['esperando_antecedentes','Esperando antecedentes'],['esperando_evaluacion','Evaluación técnica'],['por_orientar','Listos para orientar']].map(([id,label])=><button key={id} className={f.estado===id ? 'activo' : ''} aria-pressed={f.estado===id} onClick={()=>filtro({estado:f.estado===id ? 'todos' : id})}><b>{resumen.estados[id] || 0}</b><span>{label}</span></button>)}</div>
    {casos.length>0 && <p className="bandeja-prio" id="r-prioridad">
      <b>Para partir:</b>{' '}
      {urgencia.pronto ? `${urgencia.pronto} ${urgencia.pronto===1 ? 'caso tiene' : 'casos tienen'} un llamado que cierra en ${DIAS_PRONTO} días o menos` : 'ningún caso en curso tiene un llamado que cierre esta semana'}
      {urgencia.sinContactar>0 && urgencia.mayorEspera>0 && ` · quien más espera lleva ${urgencia.mayorEspera} ${urgencia.mayorEspera===1 ? 'día' : 'días'} sin que la contacten`}.
    </p>}
    <div className="filtros-trabajo" role="search" aria-label="Buscar, filtrar y ordenar los casos"><label>Buscar por nombre, teléfono o código<input type="search" id="r-buscar" value={f.busqueda} onChange={ev=>filtro({busqueda:ev.target.value})} placeholder="Nombre, teléfono o HAB-…" autoComplete="off" /></label><label>Tarea pendiente<select value={f.estado} onChange={ev=>filtro({estado:ev.target.value})}><option value="todos">Todos los estados</option>{Object.entries(ESTADOS_TRABAJO).map(([id,t])=><option key={id} value={id}>{t} ({resumen.estados[id] || 0})</option>)}</select></label><label>Necesidad<select value={f.necesidad} onChange={ev=>filtro({necesidad:ev.target.value})}><option value="todas">Todas las necesidades</option>{Object.entries(NECESIDADES).map(([id,t])=><option key={id} value={id}>{t}</option>)}</select></label><label>Ordenar<select id="r-orden" value={orden} onChange={ev=>setOrden(ev.target.value)}>{ORDENES.map(([id,t])=><option key={id} value={id}>{t}</option>)}</select></label></div>
    {!datos ? <p role="status">Cargando expedientes…</p> : datos.error ? <p className="error" role="alert">No se pudo cargar la bandeja. Intenta actualizar. <button type="button" className="btn gris" onClick={actualizar} disabled={actualizando}>Reintentar</button></p> : !casos.length ? <div className="tarjeta"><h3>Todavía no hay expedientes recibidos</h3><p>Cuando una familia envíe su diagnóstico, aquí aparecerán su necesidad y los antecedentes por revisar.</p></div> : <div className="mesa-trabajo">
      <aside className="lista-trabajo" aria-label="Casos para revisar"><p className="nota" id="r-cuenta" role="status">Se {visibles.length===1 ? 'muestra' : 'muestran'} {visibles.length} de {casos.length} {casos.length===1 ? 'caso' : 'casos'} · {(ORDENES.find(o=>o[0]===orden) || ORDENES[0])[1].toLowerCase()}.{filtrando && <> <button type="button" className="btn sec" id="r-limpiar" onClick={()=>filtro(SIN_FILTROS)}>Quitar los filtros</button></>}</p>
        {visibles.map(c=>{
          const llamado=textoLlamado(c,ahora), tiempo=['recibido','contactado'].includes(estadoDe(c)) ? textoEspera(c,ahora) : '', zona=zonaDe(c)
          return <button key={c.codigo} className={`fila-trabajo ${c.codigo===seleccionado?.codigo ? 'seleccionado' : ''}`} onClick={()=>setCodigo(c.codigo)} aria-pressed={c.codigo===seleccionado?.codigo}><span className="fila-fecha">{c.codigo} · {fecha(c.recibido)}</span><b>{c.contacto?.nombre}</b><span className="necesidad-fila">{necesidadCaso(c).titulo}{zona && ` · ${zona}`}</span><span className="fila-sellos"><span className="sello az">{c.trabajo.etiqueta}</span>{llamado && <span className={`sello ${cierraPronto(c,ahora) ? 'no' : 'ok'}`}>{llamado}</span>}{tiempo && <span className="sello">{tiempo}</span>}</span><span className="pendiente-fila">{c.trabajo.bloqueo ? `Por revisar: ${c.trabajo.bloqueo}` : c.trabajo.siguiente_paso}</span></button>
        })}{!visibles.length && <p id="r-vacio" role="status">Ningún caso calza con la búsqueda y los filtros. Prueba con menos palabras o quita los filtros.</p>}</aside>
      {seleccionado ? <Expediente key={`${seleccionado.codigo}-${seleccionado.revision}`} c={seleccionado} responsable={responsable} alGestionar={guardar} alActualizarEvaluacion={alActualizarEvaluacion} alSeguir={alSeguir} alCambiarEstado={setRecien} hoy={ahora}/> : <p>Prueba otra necesidad o estado para ver expedientes.</p>}
    </div>}
    {mensaje && <p role="status" className="guardado-gestion">{mensaje}<button type="button" aria-label="Cerrar aviso" onClick={()=>setMensaje('')}>×</button></p>}
    <details className="demanda-desplegable"><summary>Ver necesidades y tareas de la bandeja completa</summary><DemandaRecibida casos={casos}/></details>
  </div>
}
