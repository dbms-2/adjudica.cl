// Guía para postular, hecha con las respuestas de cada persona. Se abre como una hoja sobre la página
// y está pensada para imprimirse (o guardarse como PDF) y seguirla con un lápiz en la mano.
// No reemplaza el sitio oficial: dice a dónde ir, qué llevar y qué hacer con lo que falta.
import { useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { getJson } from '../lib/api.js'
import { NOMBRE_RUTA, fechaLarga, llamadosDe, paraVecino, preguntasPara, textoCierre, valTxt } from './datos.js'
import { documentos, programaObjetivo, recomendaciones } from './guia.js'
import { atraparFoco } from './foco.js'
import './guia.css'
import { medir } from './medir.js'

const sinProtocolo = url => String(url || '').replace(/^https?:\/\//, '')

export function BotonGuia({ r, hogar, comuna, enviado }) {
  const [abierta, setAbierta] = useState(false)
  const boton = useRef(null)
  const cerrar = () => { setAbierta(false); setTimeout(() => boton.current?.focus(), 0) }
  return (
    <div className="guia-llamar">
      <div>
        <h3>Tu guía para postular</h3>
        <p>Una hoja hecha con tus respuestas: qué te falta, qué llevar y cómo postular paso a paso. Puedes imprimirla o guardarla en tu teléfono.</p>
      </div>
      <button type="button" className="btn" id="ver-guia" ref={boton} onClick={() => { medir('guia_abierta'); setAbierta(true) }}>Ver mi guía para postular</button>
      {abierta && createPortal(<Hoja r={r} hogar={hogar} comuna={comuna} enviado={enviado} alCerrar={cerrar} />, document.body)}
    </div>
  )
}

function Hoja({ r, hogar, comuna, enviado, alCerrar }) {
  const [uf, setUf] = useState(null)
  const hoja = useRef(null), fondo = useRef(null)
  useEffect(() => {
    let vivo = true
    getJson('/api/uf').then(x => { if (vivo && x?.valor > 0) setUf(x) }).catch(() => {})
    hoja.current?.focus()
    document.body.classList.add('con-guia')
    // Escape cierra la hoja; se detiene aquí para que no cierre además otras cosas de la página.
    // Tab da la vuelta dentro de la hoja: lo que queda detrás no se ve y no debe recibir el foco.
    const tecla = e => { if (e.key === 'Escape') { e.stopPropagation(); alCerrar() } else atraparFoco(fondo.current, e) }
    document.addEventListener('keydown', tecla, true)
    return () => { vivo = false; document.body.classList.remove('con-guia'); document.removeEventListener('keydown', tecla, true) }
  }, [])

  const e = paraVecino(r.evaluacion)
  const ruta = e?.rutas?.find(x => x.id === e.sugerida) || null
  const nombreRuta = ruta?.nombre || NOMBRE_RUTA[ruta?.id]?.[0]
  const objetivo = programaObjetivo(r)
  const cumple = (r.programas || []).filter(p => p.status === 'cumple_requisitos_basicos')
  const llamados = ruta ? llamadosDe(r.llamados, ruta.id) : []
  const recs = recomendaciones(r, hogar, uf?.valor)
  const docs = documentos(r, hogar)
  const hoy = new Date().toISOString().slice(0, 10)
  let n = 0

  return (
    <div className="guia-fondo" ref={fondo} role="dialog" aria-modal="true" aria-labelledby="guia-titulo">
      <div className="guia-barra">
        <button type="button" className="btn" onClick={() => { medir('guia_impresa'); window.print() }}>Imprimir o guardar como PDF</button>
        <button type="button" className="btn sec" onClick={alCerrar}>Cerrar</button>
      </div>
      <article className="guia-hoja" ref={hoja} tabIndex={-1}>
        <div className="guia-cab">
          <p className="guia-marca">adjudica<span>.cl</span> · Oficina de Vivienda{comuna ? ` de ${comuna}` : ''}</p>
          <h1 id="guia-titulo">Tu guía para postular</h1>
          <p className="guia-meta">Hecha el {fechaLarga(hoy)} con las respuestas que diste.{enviado?.codigo ? <> Código de tu caso: <b>{enviado.codigo}</b>.</> : ''}</p>
          <p className="guia-aviso">Esta guía es una orientación. No es una postulación ni asegura un subsidio: los requisitos y las fechas los confirma siempre el sitio oficial y tu Oficina de Vivienda. Postular es gratis; nadie puede cobrarte por inscribirte.</p>
        </div>

        <section>
          <h2><span>{++n}</span>Por dónde partir</h2>
          {ruta ? <p className="guia-grande">{e.resumen}</p> : <p className="guia-grande">Todavía falta información para sugerirte un camino. Completa lo de «Lo que te conviene hacer ahora».</p>}
          {ruta && <p><b>Tu camino:</b> {nombreRuta}. {ruta.motivo}</p>}
          {cumple.length > 0
            ? <p><b>Con lo que nos contaste, cumples lo básico en:</b> {cumple.map(p => p.program).join('; ')}.</p>
            : <p><b>Hoy no cumples lo básico de ningún subsidio de los que revisamos.</b> No es un no definitivo: abajo está lo que puedes hacer para llegar.</p>}
          {llamados.map(l => (
            <p className="guia-llamado" key={l.nombre + l.cierra}><b>Llamado abierto:</b> {l.nombre}. {textoCierre(l.cierra, l.dias)}.{l.alcance ? ` ${l.alcance}` : ''}</p>
          ))}
          {ruta && r.llamados && !llamados.length && <p className="guia-nota">Hoy no hay un llamado abierto para este camino. Usa este tiempo para dejar todo listo: cuando abra, tendrás pocos días para postular.</p>}
        </section>

        {recs.length > 0 && (
          <section>
            <h2><span>{++n}</span>Lo que te conviene hacer ahora</h2>
            {recs.map(x => (
              <div className="guia-rec" key={x.tipo}>
                <h3><i aria-hidden="true" />{x.titulo}</h3>
                <p>{x.texto}</p>
                {x.pasos.length > 0 && <ul>{x.pasos.map(p => <li key={p}>{p}</li>)}</ul>}
              </div>
            ))}
          </section>
        )}

        <section>
          <h2><span>{++n}</span>Qué tener a mano antes de postular</h2>
          <ul className="guia-lista">{docs.map(d => <li key={d}><i aria-hidden="true" />{d}</li>)}</ul>
          {ruta?.pendientes?.length > 0 && <>
            <h3>Lo que la oficina tiene que revisar contigo</h3>
            <ul className="guia-lista">{ruta.pendientes.map(p => <li key={p}><i aria-hidden="true" />{p}</li>)}</ul>
          </>}
          <p className="guia-nota">Es una lista general. La lista exacta de cada llamado está en su ficha oficial.</p>
        </section>

        <section>
          <h2><span>{++n}</span>Cómo postular, paso a paso</h2>
          <ol className="guia-pasos">
            <li><b>Deja listo lo de arriba.</b> Marca cada casilla cuando lo tengas.</li>
            {objetivo && <li><b>Entra a la ficha oficial del subsidio.</b> Escribe esta dirección en tu navegador:
              <span className="guia-url">{sinProtocolo(objetivo.source)}</span>
              Es la ficha de «{objetivo.program}».</li>}
            <li><b>Busca el botón para hacer el trámite en línea.</b> Solo aparece cuando hay un llamado abierto. Si no lo ves, no es un error: todavía no se puede postular.</li>
            <li><b>Ingresa con tu ClaveÚnica.</b> Nunca se la des a otra persona ni la escribas en un sitio que no termine en «.gob.cl».</li>
            <li><b>Revisa tus datos.</b> El sistema muestra los del Registro Social de Hogares y de tu cuenta de ahorro. Si algo está mal, corrígelo en el Registro o en tu banco antes de seguir.</li>
            <li><b>Confirma y guarda el comprobante.</b> Descárgalo o sácale una foto: es la prueba de que postulaste.</li>
            <li><b>Si te complicas, no postules a ciegas.</b> Lleva esta hoja a la Oficina de Vivienda{comuna ? ` de ${comuna}` : ''} y te ayudan sin costo.</li>
          </ol>
          {ruta?.siguiente_paso && <p><b>Tu siguiente paso con la oficina:</b> {ruta.siguiente_paso}</p>}
        </section>

        <section className="guia-respuestas">
          <h2><span>{++n}</span>Las respuestas que diste</h2>
          <dl>{preguntasPara(hogar).map(p => <div key={p.k}><dt>{p.c}</dt><dd>{valTxt(p, hogar) || '—'}</dd></div>)}</dl>
          <p className="guia-nota">Si algo cambió, vuelve a adjudica.cl y haz el diagnóstico otra vez.{uf ? ` Los montos en pesos usan la UF del ${fechaLarga(uf.fecha)}: $${Math.round(uf.valor).toLocaleString('es-CL')}.` : ''}</p>
        </section>

        <div className="guia-pie">
          <p>Notas:</p><i /><i /><i />
          <p className="guia-nota">adjudica.cl es un prototipo de hackathon. No reemplaza la postulación oficial ni la evaluación del SERVIU.</p>
        </div>
      </article>
    </div>
  )
}
