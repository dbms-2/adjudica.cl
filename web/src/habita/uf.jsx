// Conversor UF ↔ pesos junto a las preguntas que se responden en UF (ahorro e ingreso).
// La gente piensa en pesos: aquí ve cuánto es en pesos lo que escribió y puede partir desde pesos.
// El valor de la UF lo entrega el servidor (/api/uf, tomado de mindicador.cl); si no hay valor, no se muestra nada.
import { useEffect, useState } from 'react'
import { getJson } from '../lib/api.js'
import { leerNumero } from './datos.js'
import './uf.css'

let consulta // una sola consulta por visita
const pesos = n => '$' + Math.round(n).toLocaleString('es-CL')
const enUF = n => (Math.round(n * 100) / 100).toLocaleString('es-CL', { maximumFractionDigits: 2 })

export function ConversorUF({ p, valor, alUsar }) {
  const [uf, setUf] = useState(null)
  const [enPesos, setEnPesos] = useState('')
  useEffect(() => {
    let vivo = true
    consulta ||= getJson('/api/uf').catch(() => null)
    consulta.then(r => { if (vivo && r?.valor > 0) setUf(r) })
    return () => { vivo = false }
  }, [])
  if (!uf) return null

  const escrito = leerNumero(p, valor).valor
  const monto = Number(enPesos.replace(/\D/g, '')) || 0
  const convertido = Math.round((monto / uf.valor) * 100) / 100
  const cabe = convertido <= p.max
  const mensual = /mes/.test(p.u)
  return (
    <div className="uf">
      <p className="uf-eq" aria-live="polite">
        {escrito > 0
          ? <>{enUF(escrito)} UF son cerca de <b>{pesos(escrito * uf.valor)}</b>{mensual ? ' al mes' : ''}.</>
          : <>Hoy 1 UF vale cerca de <b>{pesos(uf.valor)}</b>.</>}
      </p>
      <div className="uf-pesos">
        <label htmlFor="uf-pesos">¿Lo sabes en pesos? Escríbelo aquí y lo pasamos a UF</label>
        <div className="uf-fila">
          <span className="uf-campo"><span aria-hidden="true">$</span>
            <input id="uf-pesos" type="text" inputMode="numeric" autoComplete="off" placeholder="500.000" maxLength={15}
              value={monto ? monto.toLocaleString('es-CL') : ''} onChange={e => setEnPesos(e.target.value)}
              onKeyDown={e => { if (e.key === 'Enter' && monto && cabe) { e.preventDefault(); alUsar(enUF(convertido).replace(/\./g, '')) } }} />
          </span>
          {monto > 0 && cabe && (
            <button type="button" className="btn sec" onClick={() => alUsar(enUF(convertido).replace(/\./g, ''))}>Usar {enUF(convertido)} UF</button>
          )}
        </div>
        {monto > 0 && <p className="uf-res" aria-live="polite">{cabe
          ? <>{pesos(monto)} son cerca de <b>{enUF(convertido)} UF</b>{mensual ? ' al mes' : ''}.</>
          : <>Ese monto es muy alto para esta pregunta. Revisa los ceros.</>}</p>}
      </div>
      <p className="uf-nota">Valor aproximado: 1 UF = {pesos(uf.valor)} al {uf.fecha.split('-').reverse().join('-')} ({uf.fuente}). La UF cambia un poco cada día.</p>
    </div>
  )
}
