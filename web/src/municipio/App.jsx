import { useEffect, useMemo, useRef, useState } from 'react'
import VistaCatastro from './VistaCatastro.jsx'
import VistaComparar from './VistaComparar.jsx'
import VistaComuna from './VistaComuna.jsx'
import VistaInforme from './VistaInforme.jsx'
import VistaRegion from './VistaRegion.jsx'
import { VISTAS, pedir, t } from './util.js'

const url = new URLSearchParams(location.search)
const NOMBRE_VISTA = {
  comuna: 'Mi comuna',
  comparar: 'Comparar con otras comunas',
  catastro: 'Catastro de hogares',
  region: 'Región',
  informe: 'Informe para imprimir',
}
const ORDEN_NAV = ['comuna', 'comparar', 'catastro', 'region', 'informe']

export default function App() {
  // estado de carga y de error: {texto, tipo, reintento} o null
  const [estado, setEstado] = useState({ texto: 'Cargando los datos del panel…' })
  const [indice, setIndice] = useState(null)
  const [cut, setCut] = useState('')
  const [datos, setDatos] = useState(null)
  const [vista, setVista] = useState(VISTAS.includes(url.get('vista')) ? url.get('vista') : 'comuna')
  const [prog, setProg] = useState(url.get('prog') || 'ds49')
  const [comparadas, setComparadas] = useState(null)
  const [orden, setOrden] = useState({ clave: 'deficit_pct', desc: true })
  const [uvSel, setUvSel] = useState(null)
  const [buscar, setBuscar] = useState('')
  const [cat, setCat] = useState(null)
  const [catLista, setCatLista] = useState('listo')
  const [catUV, setCatUV] = useState(null)
  const contenido = useRef(null)
  const nombres = useRef({}) // cut -> nombre de la comuna, para los mensajes de carga

  const meta = indice?.meta
  const porCut = useMemo(() => Object.fromEntries((indice?.comunas || []).map(c => [c.cut, c])), [indice])

  /* ---------- inicio ---------- */
  async function iniciar() {
    setEstado({ texto: 'Cargando los datos del panel…' })
    let ind
    try {
      ind = await pedir('/api/municipio')
    } catch (e) {
      return setEstado({
        texto: 'No se pudo cargar el panel: ' + e.message + '. Revisa que el servidor esté encendido.',
        tipo: 'error',
        reintento: iniciar,
      })
    }
    const existe = Object.fromEntries(ind.comunas.map(c => [c.cut, c]))
    nombres.current = Object.fromEntries(ind.comunas.map(c => [c.cut, c.comuna]))
    setIndice(ind)
    setProg(p => (ind.meta.programas.some(x => x.id === p) ? p : 'ds49'))
    const pedido = url.get('cut')
    const inicial = existe[pedido] ? pedido : '13119'
    setCut(inicial)
    const con = (url.get('con') || '').split(',').filter(c => existe[c]).slice(0, 3)
    if (con.length) setComparadas(con)
    const noExiste = Boolean(pedido && !existe[pedido])
    if (noExiste)
      setEstado({ texto: `La comuna pedida (${pedido}) no existe en el panel; se muestra ${existe[inicial].comuna}.`, tipo: 'error' })
    await cargar(inicial, { conservarAviso: noExiste })
  }

  async function cargar(c, { conservarAviso = false, reiniciarComparadas = false } = {}) {
    const nombre = nombres.current[c]
    if (!conservarAviso) setEstado({ texto: `Cargando ${nombre}…` })
    let d
    try {
      d = await pedir('/api/municipio?cut=' + c)
    } catch (e) {
      return setEstado({
        texto: `No se pudieron cargar los datos de ${nombre}: ${e.message}.`,
        tipo: 'error',
        reintento: () => cargar(c, { reiniciarComparadas }),
      })
    }
    if (!conservarAviso) setEstado(null)
    setDatos(d)
    setComparadas(prev => ((reiniciarComparadas ? null : prev) || d.parecidas).filter(x => x !== c).slice(0, 3))
    setUvSel(null)
    setBuscar('')
    document.title = `${d.comuna} · Panel municipal de vivienda`
  }

  async function cargarCatastro(c) {
    setEstado({ texto: 'Clasificando el catastro de ejemplo…' })
    let nuevo
    try {
      nuevo = await pedir('/api/catastro?cut=' + c)
    } catch (e) {
      return setEstado({ texto: 'No se pudo cargar el catastro: ' + e.message + '.', tipo: 'error', reintento: () => cargarCatastro(c) })
    }
    setEstado(null)
    setCatUV(null)
    setCat(nuevo)
    setCatLista(prev => (nuevo.listas.find(l => l.id === prev && l.hogares) ? prev : nuevo.listas.find(l => l.hogares).id))
  }

  useEffect(() => {
    iniciar()
  }, [])

  // El catastro se pide la primera vez que se abre su vista para cada comuna.
  useEffect(() => {
    if (vista === 'catastro' && datos && (!cat || cat.cut !== datos.cut)) cargarCatastro(datos.cut)
  }, [vista, datos])

  // La dirección guarda comuna, vista, programa y comunas comparadas, para compartir el enlace.
  useEffect(() => {
    if (!datos || !cut) return
    const p = new URLSearchParams({ cut })
    if (vista !== 'comuna') p.set('vista', vista)
    if (prog !== 'ds49') p.set('prog', prog)
    if (comparadas && comparadas.join() !== datos.parecidas.join()) p.set('con', comparadas.join(','))
    history.replaceState(null, '', location.pathname + '?' + p)
  }, [cut, vista, prog, comparadas, datos])

  function ver(v) {
    setVista(v)
    if (datos) contenido.current.focus({ preventScroll: true })
  }
  function cambiarComuna(c) {
    setCut(c)
    cargar(c, { reiniciarComparadas: true })
  }
  function irAComuna(c) {
    setCut(c)
    setVista('comuna')
    cargar(c, { reiniciarComparadas: true })
    scrollTo(0, 0)
  }

  const esError = estado?.tipo === 'error'
  const listo = Boolean(datos && meta)

  return (
    <>
      <a className="saltar" href="#contenido">Saltar al contenido</a>
      <header>
        <div className="marca">
          <small>Panel municipal de vivienda · prototipo</small>Del subsidio a la llave
        </div>
        <div className="controles">
          <label htmlFor="cut" className="nota">Comuna</label>
          <select id="cut" aria-describedby="estado" value={cut} onChange={e => cambiarComuna(e.target.value)}>
            {(indice?.comunas || []).map(c => (
              <option key={c.cut} value={c.cut}>{t(c.comuna)}</option>
            ))}
          </select>
          <a href="/" className="nota">Atención en ventanilla</a>
        </div>
      </header>
      <nav className="vistas" aria-label="Vistas del panel">
        {ORDEN_NAV.map(v => (
          <button type="button" key={v} data-vista={v} aria-current={listo && v === vista ? 'page' : undefined} onClick={() => ver(v)}>
            {NOMBRE_VISTA[v]}
          </button>
        ))}
      </nav>
      <main id="contenido" tabIndex={-1} ref={contenido} aria-busy={estado && !esError ? 'true' : undefined}>
        <div id="estado" role={esError ? 'alert' : 'status'} aria-live="polite" className={esError ? 'error' : undefined} hidden={!estado}>
          {estado && (
            <>
              {!esError && <span className="giro" aria-hidden="true"></span>}
              <span>{t(estado.texto)}</span>
              {estado.reintento && (
                <>
                  {' '}
                  <button type="button" id="reintentar" onClick={estado.reintento}>Reintentar</button>
                </>
              )}
            </>
          )}
        </div>

        {listo && (
          <>
            <VistaComuna
              datos={datos}
              meta={meta}
              prog={prog}
              onPrograma={setProg}
              uvSel={uvSel}
              setUvSel={setUvSel}
              buscar={buscar}
              setBuscar={setBuscar}
              visible={vista === 'comuna'}
            />
            <VistaCatastro
              datos={datos}
              cat={cat}
              catLista={catLista}
              setCatLista={setCatLista}
              catUV={catUV}
              setCatUV={setCatUV}
              visible={vista === 'catastro'}
            />
            {vista === 'comparar' ? (
              <VistaComparar
                datos={datos}
                meta={meta}
                indice={indice}
                porCut={porCut}
                comparadas={comparadas || []}
                setComparadas={setComparadas}
                visible
              />
            ) : (
              <div className="vista" id="vista-comparar" hidden></div>
            )}
            {vista === 'region' ? (
              <VistaRegion datos={datos} meta={meta} indice={indice} orden={orden} setOrden={setOrden} onIrAComuna={irAComuna} visible />
            ) : (
              <div className="vista" id="vista-region" hidden></div>
            )}
            <VistaInforme datos={datos} meta={meta} visible={vista === 'informe'} />
          </>
        )}
      </main>
    </>
  )
}
