import { useState } from 'react'
import { Rutas } from './rutas.jsx'
import { PREGUNTAS, valTxt } from './datos.js'
import { ESTADOS_TRABAJO, NECESIDADES, necesidadCaso, resumenBandeja, filtrarCasos } from './bandeja-datos.js'

const fecha = s => s ? new Date(s).toLocaleString('es-CL', {day:'2-digit',month:'2-digit',hour:'2-digit',minute:'2-digit'}) : 'Sin fecha'
const ACCIONES = {pedir_antecedentes:'Pedir antecedentes', solicitar_evaluacion:'Solicitar evaluación técnica', orientar:'Registrar orientación', derivar:'Registrar derivación'}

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
      {situacion.necesidad === 'independencia' && <div><dt>Posible sitio familiar</dt><dd>{situacion.sitio_familiar === 'si' ? 'Sí, por verificar' : situacion.sitio_familiar === 'no' ? 'No declara un sitio' : 'Sin respuesta'}</dd></div>}
    </dl>
    <div className="contacto-necesidad"><span>Contactar a la familia</span>
      {c.contacto.telefono && <a href={`tel:${c.contacto.telefono}`}>{c.contacto.telefono}</a>}
      {c.contacto.correo && <a href={`mailto:${c.contacto.correo}`}>Enviar correo</a>}
      {!c.contacto.telefono && !c.contacto.correo && <span>Sin contacto registrado</span>}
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

function Expediente({ c, responsable, alGestionar, alActualizarEvaluacion }) {
  const e=c.evaluacion, t=c.trabajo
  const opciones=e.rutas.filter(r=>r.estado!=='no_aplica')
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
  const cambiarCheck=(id,cambio)=>setChecks(prev=>({...prev,[rutaId]:prev[rutaId].map(v=>v.id===id ? {...v,...cambio} : v)}))
  const elegirAccion=id=>{
    setAccion(id)
    setPaso(id==='pedir_antecedentes' ? 'Contacta a la Oficina de Vivienda para revisar los antecedentes que faltan de tu caso.' :
      id==='solicitar_evaluacion' ? 'La oficina coordinará contigo la evaluación técnica; espera la confirmación de la fecha.' : ruta?.siguiente_paso || '')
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
  return <article className="expediente-trabajo" aria-label={`Expediente ${c.codigo}`}>
    <header className="expediente-cab"><div><p className="ojo">{c.codigo} · recibido {fecha(c.recibido)}</p><h2>{c.contacto.nombre}</h2></div><span className="sello az">{t.etiqueta}</span></header>
    {c.evaluacion_actualizable && <div className="aviso"><p>Este caso usa un catálogo anterior. Actualiza sus alternativas conservando el historial.</p><button className="btn gris" disabled={ocupado} onClick={actualizar}>Actualizar alternativas</button></div>}
    <NecesidadFamilia c={c} />
    <section className="paso-trabajo"><p className="paso-num">2 · Revisar una alternativa</p>
      <label className="campo-trabajo">Alternativa a revisar<select value={rutaId} onChange={ev=>{setRutaId(ev.target.value);setAccion('');setPaso('');setMotivo('')}} disabled={ocupado}>
        <option value="">Selecciona una alternativa</option>{opciones.map(r=><option key={r.id} value={r.id}>{r.nombre}{r.id===e.sugerida ? ' · sugerida' : ''}</option>)}
      </select></label>
      {!opciones.length && <p className="aviso">Actualiza las alternativas de este caso para revisar la necesidad declarada.</p>}
      {ruta && <><div className="razon-ruta"><b>Por qué revisarla</b><p>{ruta.motivo}</p><small>{ruta.programa}</small></div>
        {ruta.aviso_llamado && <p className="nota">{ruta.aviso_llamado}</p>}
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
        <details className="fuentes-trabajo"><summary>Fuentes y condiciones de esta alternativa</summary><p>{ruta.aviso_requisitos}</p>{ruta.modalidades?.map(m=><p key={m.id}><b>{m.nombre}:</b> {m.condicion}</p>)}<p>{ruta.opcion_constructiva}</p><ul>{ruta.fuentes.map(f=><li key={f.url}><a href={f.url} target="_blank" rel="noopener noreferrer">{f.titulo}</a> · {f.consultada}</li>)}</ul></details>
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
          <label className="campo-trabajo">Por qué damos este paso · visible para la familia<textarea value={motivo} onChange={ev=>setMotivo(ev.target.value)} rows={2} maxLength={600} required /></label>
          <p className="nota">Registrado por {responsable}. La familia lo verá al consultar su código. No se envían correos ni solicitudes a otras instituciones.</p>
          <button className="btn" disabled={ocupado || (desfavorable && ['orientar','derivar'].includes(accion))}>{ocupado ? 'Guardando…' : 'Guardar siguiente paso'}</button></>}
      </form>
      {error && <p className="error" role="alert">{error}</p>}
    </section>
    <details className="soporte-caso"><summary>Historial y evidencia del caso</summary>
      {!c.historial_gestion?.length && !c.revisiones?.length && <p>Aún no hay gestiones registradas.</p>}
      {[...(c.historial_gestion || [])].reverse().map((g,i)=><div className="evento-gestion" key={i}><b>{g.accion==='guardar' ? 'Verificaciones actualizadas' : ACCIONES[g.accion]}</b> · {fecha(g.fecha)}<p>{g.motivo || 'Revisión de antecedentes registrada.'}</p><p>{g.siguiente_paso}</p><small>{g.responsable} · {g.asignado_a}</small><details><summary>Antecedentes revisados en ese momento</summary><ul>{g.verificaciones.map(v=><li key={v.id}>{v.texto} — {v.estado==='confirmado' ? 'Confirmado' : v.estado==='no_confirmado' ? 'Desfavorable' : 'Pendiente'}{v.evidencia && `: ${v.evidencia}`}</li>)}</ul></details></div>)}
      {c.revisiones?.length>0 && <details><summary>Orientaciones guardadas ({c.revisiones.length})</summary>{[...c.revisiones].reverse().map((o,i)=><div className="evento-gestion" key={i}><b>{o.ruta}</b><p>{o.motivo}</p><p>{o.siguiente_paso}</p><small>{o.responsable} · {fecha(o.fecha)}</small><details><summary>Evaluación original</summary><Rutas evaluacion={o.evaluacion}/></details></div>)}</details>}
      {c.notas?.map((n,i)=><p key={i}>{fecha(n.fecha)} · {n.responsable}: {n.texto}</p>)}
    </details>
    <details className="soporte-caso"><summary>Chequeo complementario de compra y arriendo</summary><p className="nota">No determina la elegibilidad para mejoramiento ni construcción. No se utiliza para ordenar esta bandeja.</p>{c.programas.map(p=><div key={p.program}><b>{p.program}</b><p>{p.fails.length ? p.fails.join(' ') : p.missing.length ? p.missing.join(' ') : 'Cumple los requisitos básicos revisados.'}</p></div>)}</details>
  </article>
}

export function Recibidos({datos,responsable='Oficina de Vivienda',alActualizar,alGestionar,alActualizarEvaluacion}) {
  const [estado,setEstado]=useState('todos'),[necesidad,setNecesidad]=useState('todas'),[busqueda,setBusqueda]=useState(''),[codigo,setCodigo]=useState(null)
  const [mensaje,setMensaje]=useState('')
  const guardar=async(codigo,gestion)=>{
    setMensaje('')
    const r=await alGestionar(codigo,gestion)
    if(r && !r.error)setMensaje(`${codigo}: ${r.trabajo.etiqueta.toLowerCase()}. Gestión guardada.`)
    return r
  }
  const casos=datos?.casos || [], resumen=resumenBandeja(casos)
  const visibles=filtrarCasos(casos,{estado,necesidad,busqueda})
  const seleccionado=visibles.find(c=>c.codigo===codigo) || visibles[0]
  return <div className="seccion oficina-trabajo">
    <div className="oficina-titulo"><div><p className="ojo">Oficina de Vivienda</p><h2>Qué necesita avanzar hoy</h2><p className="sub">Revisa la necesidad, comprueba los antecedentes y deja un siguiente paso para cada familia.</p></div><button className="btn gris" onClick={alActualizar}>Actualizar bandeja</button></div>
    <div className="resumen-trabajo">{[['por_revisar','Por revisar'],['esperando_antecedentes','Esperando antecedentes'],['esperando_evaluacion','Evaluación técnica'],['por_orientar','Listos para orientar']].map(([id,label])=><button key={id} className={estado===id ? 'activo' : ''} onClick={()=>setEstado(estado===id ? 'todos' : id)}><b>{resumen.estados[id] || 0}</b><span>{label}</span></button>)}</div>
    <div className="filtros-trabajo"><label>Buscar familia o código<input type="search" value={busqueda} onChange={ev=>setBusqueda(ev.target.value)} placeholder="Nombre o HAB-…" /></label><label>Tarea pendiente<select value={estado} onChange={ev=>setEstado(ev.target.value)}><option value="todos">Todos los estados</option>{Object.entries(ESTADOS_TRABAJO).map(([id,t])=><option key={id} value={id}>{t} ({resumen.estados[id] || 0})</option>)}</select></label><label>Necesidad<select value={necesidad} onChange={ev=>setNecesidad(ev.target.value)}><option value="todas">Todas las necesidades</option>{Object.entries(NECESIDADES).map(([id,t])=><option key={id} value={id}>{t}</option>)}</select></label></div>
    {!datos ? <p role="status">Cargando expedientes…</p> : datos.error ? <p className="error" role="alert">No se pudo cargar la bandeja. Intenta actualizar.</p> : !casos.length ? <div className="tarjeta"><h3>Todavía no hay expedientes recibidos</h3><p>Cuando una familia envíe su diagnóstico, aquí aparecerán su necesidad y los antecedentes por revisar.</p></div> : <div className="mesa-trabajo">
      <aside className="lista-trabajo" aria-label="Casos para revisar"><p className="nota">{visibles.length} casos · más antiguos primero</p>{visibles.map(c=><button key={c.codigo} className={`fila-trabajo ${c.codigo===seleccionado?.codigo ? 'seleccionado' : ''}`} onClick={()=>setCodigo(c.codigo)} aria-pressed={c.codigo===seleccionado?.codigo}><span className="fila-fecha">{c.codigo} · {fecha(c.recibido)}</span><b>{c.contacto.nombre}</b><span className="necesidad-fila">{necesidadCaso(c).titulo}</span><span className="sello az">{c.trabajo.etiqueta}</span><span className="pendiente-fila">{c.trabajo.bloqueo ? `Por revisar: ${c.trabajo.bloqueo}` : c.trabajo.siguiente_paso}</span></button>)}{!visibles.length && <p>No hay casos con estos filtros.</p>}</aside>
      {seleccionado ? <Expediente key={`${seleccionado.codigo}-${seleccionado.revision}`} c={seleccionado} responsable={responsable} alGestionar={guardar} alActualizarEvaluacion={alActualizarEvaluacion}/> : <p>Prueba otra necesidad o estado para ver expedientes.</p>}
    </div>}
    {mensaje && <p role="status" className="guardado-gestion">{mensaje}<button type="button" aria-label="Cerrar aviso" onClick={()=>setMensaje('')}>×</button></p>}
    <details className="demanda-desplegable"><summary>Ver necesidades y tareas de la bandeja completa</summary><DemandaRecibida casos={casos}/></details>
  </div>
}
