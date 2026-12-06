import { Fragment, useEffect, useRef } from 'react'
import { COLS_PROYECTOS, INST, dec, fmt, pc } from './datos.js'
import { Ayuda } from './vecino.jsx'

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
        <div className="rejilla" id="m-hallazgos" style={{ gridTemplateColumns: 'repeat(auto-fit,minmax(330px,1fr))' }}>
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

export function Recibidos({ datos, alActualizar }) {
  const casos = datos?.casos || []
  return (
    <div className="seccion">
      <p className="ojo">Bandeja de casos</p><h2>Casos enviados por vecinos</h2>
      <p className="sub">Llegan desde el diagnóstico del portal, ya clasificados con las mismas reglas. Traen cómo contactar a la familia, con su autorización.</p>
      <p style={{ margin: '0 0 14px' }}><button className="btn gris" type="button" id="r-actualizar" onClick={alActualizar}>Actualizar</button></p>
      {casos.length ? (
        <div className="tabla"><table>
          <thead><tr><th>Código</th><th>Recibido</th><th>Contacto</th><th>Hogar</th><th>Resultado</th><th>Siguiente paso</th></tr></thead>
          <tbody id="r-filas">
            {casos.map(c => (
              <tr key={c.codigo}>
                <td style={{ whiteSpace: 'nowrap', fontVariantNumeric: 'tabular-nums' }}>{c.codigo}</td>
                <td style={{ whiteSpace: 'nowrap' }}>{fecha(c.recibido)}</td>
                <td><b>{c.contacto.nombre}</b><br />{c.contacto.telefono}{c.contacto.correo && <><br />{c.contacto.correo}</>}</td>
                <td>{hogarTxt(c.hogar)}</td>
                <td><span className={`sello ${LISTA_SELLO[c.lista] || ''}`}>{c.titulo}</span><br />{c.detalle}</td>
                <td>{c.accion}</td>
              </tr>
            ))}
          </tbody>
        </table></div>
      ) : (
        <p className="tarjeta" id="r-vacio">{datos ? 'Todavía no llegan casos de vecinos de esta comuna. Cuando alguien envía su diagnóstico, aparece aquí.' : 'Cargando…'}</p>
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
      <div className="filtros" id="c-filtros">
        {catastro?.listas.map(l => (
          <button type="button" key={l.id} aria-pressed={l.id === actual} onClick={() => setLista(l.id)}>{l.titulo}<b>{fmt(l.hogares)}</b></button>
        ))}
      </div>
      <p className="nota" id="c-texto" style={{ margin: '0 0 12px' }}>{L?.texto}</p>
      <div className="tabla"><table>
        <thead><tr><th>Caso</th><th>Sector</th><th>Situación del hogar</th><th>Programa</th><th>Qué le falta o qué pasa</th><th>Siguiente paso</th></tr></thead>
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
                <label>{i.t}<span><b>{Math.round(sim.mix[i.id] / total * 100)} %</b></span></label>
                <CampoCambio type="range" min="0" max="100" valor={sim.mix[i.id]} aria-label={`Porcentaje para ${i.t}`}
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
