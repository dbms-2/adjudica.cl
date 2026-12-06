// Panel «Uso en vivo» de la oficina: cómo avanza la gente por el diagnóstico y cómo responde el servidor.
// Lee /api/metricas cada pocos segundos mientras está a la vista. Solo muestra contadores y categorías
// (motor/metricas.py); no hay datos de personas. Las barras son CSS: sin librerías de gráficos.
import { useEffect, useState } from 'react'
import { getJson } from '../lib/api.js'
import { NOMBRE_RUTA, PREGUNTAS } from './datos.js'
import './metricas.css'

const CADA_MS = 3000
const num = n => (n == null ? 's/d' : Number(n).toLocaleString('es-CL'))
const pct = t => (t == null ? 's/d' : Math.round(t * 100) + ' %')
const ms = v => (v == null ? 's/d' : (v < 10 ? v.toLocaleString('es-CL', { maximumFractionDigits: 1 }) : Math.round(v).toLocaleString('es-CL')) + ' ms')
const ancho = t => ({ width: Math.max(0, Math.min(1, t || 0)) * 100 + '%' })

const PASOS = {
  inicio: 'Empezaron el diagnóstico', resultado: 'Vieron su resultado', guia: 'Abrieron la guía para postular',
  envio_abierto: 'Abrieron el formulario de envío', caso_enviado: 'Enviaron su caso a la oficina', orientado: 'La oficina ya los orientó',
}
const RUTA = id => NOMBRE_RUTA[id]?.[1] || 'Sin camino sugerido (faltan datos)'
const ETIQUETA = Object.fromEntries(PREGUNTAS.map(p => [p.k, p.c]))
const CON_NO_SE = new Set(PREGUNTAS.filter(p => p.ns).map(p => p.k))
const MODOS = {
  respuesta_verificada: 'Respuesta con cita verificada', elegibilidad: 'Revisión de requisitos', seguimiento: 'Plazo de un subsidio ganado',
  comuna: 'Cifras de la comuna', fragmentos: 'Mostró textos oficiales', sin_respaldo: 'Se abstuvo: sin respaldo', rechazada: 'Se abstuvo: no pasó el verificador',
  llamados: 'Llamados abiertos', limite: 'Frase fija (fuera de tema, claves, promesas)', otro: 'Otro',
}

function Barra({ t, clase = '' }) {
  return <span className={'met-barra ' + clase} aria-hidden="true"><i style={ancho(t)} /></span>
}

function Cifra({ n, t, nota, alerta }) {
  return <div className={'met-cifra' + (alerta ? ' alerta' : '')}><b>{n}</b><span>{t}</span>{nota && <small>{nota}</small>}</div>
}

export function Metricas({ activo }) {
  const [m, setM] = useState(null)
  const [fallo, setFallo] = useState(false)
  const [leido, setLeido] = useState(null)

  useEffect(() => {
    if (!activo) return
    let vivo = true
    const leer = async () => {
      if (document.hidden) return // pestaña en segundo plano: no se consulta
      try {
        const r = await getJson('/api/metricas')
        if (!vivo) return
        if (!r?.embudo) throw new Error('sin métricas')
        setM(r); setFallo(false); setLeido(new Date())
      } catch { if (vivo) setFallo(true) }
    }
    leer()
    const reloj = setInterval(leer, CADA_MS)
    return () => { vivo = false; clearInterval(reloj) }
  }, [activo])

  if (!m) {
    return (
      <div className="seccion met">
        <p className="ojo">Uso en vivo</p><h2>Cómo se está usando el portal</h2>
        <p className="tarjeta">{fallo ? 'No pudimos leer las mediciones. Revisa que el servidor esté arriba; se vuelve a intentar solo.' : 'Cargando…'}</p>
      </div>
    )
  }

  const inicio = m.embudo[0].n
  const tramos = m.http.trafico.tramos, tope = Math.max(1, ...tramos)
  const porMinuto = tramos.slice(-13, -1).reduce((a, b) => a + b, 0) // el último minuto completo (12 tramos de 5 s)
  const rutasTotal = Object.values(m.chequeos.rutas).reduce((a, b) => a + b, 0)
  const validacion = Object.entries(m.validacion).sort((a, b) => b[1] - a[1])
  const descartados = Object.values(m.navegador_rechazados).reduce((a, b) => a + b, 0)
  const sinDatos = !inicio && !m.http.total

  return (
    <div className="seccion met">
      <p className="ojo">Uso en vivo</p>
      <h2>Cómo se está usando el portal</h2>
      <p className="sub">Solo contamos pasos y categorías: nunca nombres, RUT, teléfonos ni lo que la gente escribe. Los números parten de cero cada vez que se reinicia el servidor.</p>
      <p className="met-estado">
        <span className={'met-pulso' + (fallo ? ' off' : '')} aria-hidden="true" />
        {fallo ? 'Sin conexión con el servidor: se muestra la última lectura.' : `Se actualiza cada ${CADA_MS / 1000} segundos.`}
        {' '}Midiendo desde las {m.desde.slice(11, 16)}{leido ? ` · última lectura ${leido.toLocaleTimeString('es-CL')}` : ''}.
      </p>
      {sinDatos && <p className="tarjeta">Todavía no hay visitas desde que partió el servidor. Para ver el panel moverse en una demostración: <code>python demo/trafico.py</code>.</p>}

      <div className="met-cifras" id="met-cifras">
        <Cifra n={num(inicio)} t="personas empezaron el diagnóstico" nota={`${num(m.embudo[1].n)} llegaron a su resultado (${pct(m.embudo[1].de_inicio)})`} />
        <Cifra n={pct(m.chequeos.tasa_con_programa)} t="de los diagnósticos cumple lo básico de algún programa" nota={`${num(m.chequeos.con_programa)} de ${num(m.chequeos.total)} diagnósticos`} />
        <Cifra n={num(m.casos.enviados)} t="casos enviados a la oficina" nota={`${num(m.casos.orientados)} ya tienen orientación`} />
        <Cifra n={ms(m.http.p95_ms)} t="tarda como máximo el 95 % de las respuestas" nota={`${num(m.http.errores_5xx)} fallas del servidor en ${num(m.http.total)} peticiones`} alerta={m.http.errores_5xx > 0} />
      </div>

      <section className="met-bloque" aria-labelledby="met-trafico">
        <h3 id="met-trafico">Tráfico de los últimos 3 minutos</h3>
        <p className="nota"><b>{num(porMinuto)}</b> peticiones en el último minuto. Cada barra son {m.http.trafico.segundos_por_tramo} segundos; la de la derecha es ahora.</p>
        <div className="met-trafico" role="img" aria-label={`Peticiones por tramos de ${m.http.trafico.segundos_por_tramo} segundos; ${num(porMinuto)} en el último minuto`}>
          {tramos.map((n, i) => <i key={i} style={{ height: Math.max(n ? 6 : 2, (n / tope) * 100) + '%' }} className={n ? '' : 'cero'} title={`${n} peticiones`} />)}
        </div>
      </section>

      <section className="met-bloque" aria-labelledby="met-embudo">
        <h3 id="met-embudo">Hasta dónde llega la gente</h3>
        <p className="nota">Porcentaje sobre quienes empezaron. Los cuatro primeros pasos los cuenta el navegador (una vez por visita); el envío y la orientación los cuenta el servidor cuando ocurren.</p>
        <ol className="met-lista" id="met-pasos">
          {m.embudo.map(p => (
            <li key={p.paso}>
              <span className="met-nombre">{PASOS[p.paso]}</span>
              <Barra t={p.de_inicio} />
              <span className="met-valor"><b>{num(p.n)}</b> {inicio ? pct(p.de_inicio) : ''}</span>
            </li>
          ))}
        </ol>
      </section>

      <div className="met-dos">
        <section className="met-bloque" aria-labelledby="met-preguntas">
          <h3 id="met-preguntas">Pregunta por pregunta</h3>
          <p className="nota">Cuántos respondieron cada pregunta y cuántos eligieron «No lo sé todavía». Donde cae la barra, la gente se va.</p>
          <table className="met-tabla">
            <thead><tr><th scope="col">Pregunta</th><th scope="col">Respondieron</th><th scope="col">«No lo sé»</th></tr></thead>
            <tbody>
              {m.preguntas.map(p => (
                <tr key={p.pregunta}>
                  <th scope="row">{ETIQUETA[p.pregunta] || p.pregunta}</th>
                  <td><Barra t={p.de_inicio} /> {num(p.respondidas)}</td>
                  <td>{CON_NO_SE.has(p.pregunta) ? <><Barra t={p.tasa_ns} clase="ambar" /> {pct(p.tasa_ns)}</> : <span className="met-na">no aplica</span>}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

        <div>
          <section className="met-bloque" aria-labelledby="met-rutas">
            <h3 id="met-rutas">Camino que sugiere el diagnóstico</h3>
            <p className="nota">{num(m.chequeos.total)} diagnósticos calculados. En {pct(m.chequeos.tasa_con_llamado)} había un llamado abierto ese día.</p>
            <ul className="met-lista">
              {Object.entries(m.chequeos.rutas).map(([id, n]) => (
                <li key={id}>
                  <span className="met-nombre">{RUTA(id)}</span>
                  <Barra t={rutasTotal ? n / rutasTotal : 0} />
                  <span className="met-valor"><b>{num(n)}</b> {rutasTotal ? pct(n / rutasTotal) : ''}</span>
                </li>
              ))}
            </ul>
          </section>

          <section className="met-bloque" aria-labelledby="met-adi">
            <h3 id="met-adi">Asistente y ayudas</h3>
            <ul className="met-datos">
              <li><b>{num(m.chat.preguntado)}</b> preguntas al asistente; se abstuvo en <b>{pct(m.chat.tasa_abstenido)}</b></li>
              {Object.entries(m.chat.modos).filter(([, n]) => n).map(([modo, n]) => <li key={modo} className="sub">{MODOS[modo] || modo}: {num(n)}</li>)}
              <li><b>{num(m.eventos.glosario_abierto)}</b> veces se abrió una explicación del glosario</li>
              <li><b>{num(m.eventos.uf_conversor_usado)}</b> veces se usó el conversor de pesos a UF</li>
              <li><b>{num(m.eventos.guia_impresa)}</b> guías enviadas a imprimir</li>
              <li><b>{num(m.voz.ok)}</b> dictados por voz y <b>{num(m.lectura.ok)}</b> lecturas en voz alta</li>
            </ul>
          </section>
        </div>
      </div>

      <section className="met-bloque" aria-labelledby="met-operacion">
        <h3 id="met-operacion">Salud del servicio</h3>
        <ul className="met-datos fila">
          <li className={m.http.errores_5xx ? 'alerta' : ''}><b>{num(m.http.errores_5xx)}</b> fallas del servidor</li>
          <li><b>{num(m.http.errores_4xx)}</b> peticiones rechazadas por datos no válidos</li>
          <li className={m.uf.sin_valor ? 'alerta' : ''}><b>{num(m.uf.sin_valor)}</b> veces sin valor de la UF</li>
          <li className={descartados ? 'alerta' : ''}><b>{num(descartados)}</b> mediciones descartadas por no calzar con la lista</li>
        </ul>
        {validacion.length > 0 && <p className="nota">Datos que más se rechazan: {validacion.map(([k, n]) => `${ETIQUETA[k] || (k === 'otro' ? 'otro motivo' : k)} (${num(n)})`).join(' · ')}.</p>}
        <div className="met-desborde">
          <table className="met-tabla">
            <thead><tr><th scope="col">Ruta del servidor</th><th scope="col">Peticiones</th><th scope="col">Rechazadas</th><th scope="col">Fallas</th><th scope="col">Mitad tarda menos de</th><th scope="col">El 95 % tarda menos de</th></tr></thead>
            <tbody>
              {m.http.rutas.map(r => (
                <tr key={r.ruta} className={r.errores_5xx ? 'alerta' : ''}>
                  <th scope="row"><code>{r.ruta}</code></th><td>{num(r.n)}</td><td>{num(r.errores_4xx)}</td><td>{num(r.errores_5xx)}</td><td>{ms(r.p50_ms)}</td><td>{ms(r.p95_ms)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  )
}
