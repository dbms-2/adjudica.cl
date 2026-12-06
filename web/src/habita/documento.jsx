// Lectura de documentos (Mistral Document AI). El vecino sube su cartola y el sistema le propone el dato
// de la pregunta actual, con la frase del documento donde lo leyó. Nada se usa sin que el vecino lo confirme,
// y el diagnóstico lo siguen calculando las reglas: el modelo solo transcribe.
import { useEffect, useRef, useState } from 'react'
import { getJson, postJson } from '../lib/api.js'

export const CAMPOS_DOCUMENTO = {
  rsh_percent: { que: 'tu Cartola Hogar del Registro Social de Hogares', ver: v => `tramo del ${v} %` },
  savings_uf: { que: 'la cartola de tu cuenta de ahorro para la vivienda', ver: v => `${String(v).replace('.', ',')} UF ahorradas` },
  savings_account_months: { que: 'la cartola de tu cuenta de ahorro para la vivienda', ver: v => `cuenta abierta hace ${v} meses` },
}
const MAX_MB = 8
let activo // promesa compartida: se pregunta una sola vez si el servidor tiene la lectura de documentos

const comoDataUrl = archivo => new Promise((ok, mal) => {
  const lector = new FileReader()
  lector.onload = () => ok(lector.result)
  lector.onerror = () => mal(lector.error)
  lector.readAsDataURL(archivo)
})

export function LeerDocumento({ campo, alUsar }) {
  const def = CAMPOS_DOCUMENTO[campo]
  const [disponible, setDisponible] = useState(false)
  const [abierto, setAbierto] = useState(false)
  const [autoriza, setAutoriza] = useState(false)
  const [estado, setEstado] = useState(null) // null | 'leyendo' | { valor, cita } | { error }
  const archivo = useRef(null)

  useEffect(() => {
    let vivo = true
    activo ||= getJson('/api/comunas').then(r => Boolean(r?.documentos)).catch(() => false)
    activo.then(si => { if (vivo) setDisponible(si) })
    return () => { vivo = false }
  }, [])
  if (!def || !disponible) return null

  const leer = async e => {
    const f = e.target.files?.[0]
    if (!f) return
    if (f.size > MAX_MB * 1024 * 1024) return setEstado({ error: `El archivo pesa más de ${MAX_MB} MB. Prueba con una foto más liviana.` })
    setEstado('leyendo')
    try {
      const r = await postJson('/api/documento', { archivo: await comoDataUrl(f), autoriza: true })
      if (r?.error) setEstado({ error: r.error.replace('datos no válidos: ', '') })
      else if (r.campos?.[campo] === undefined) setEstado({ error: 'No encontré ese dato en el documento. Puedes responderlo a mano.' })
      else setEstado({ valor: r.campos[campo], cita: r.evidencia?.[campo] })
    } catch {
      setEstado({ error: 'No pudimos leer el documento. Puedes responder a mano.' })
    } finally {
      if (archivo.current) archivo.current.value = ''
    }
  }

  if (!abierto) return <p className="doc"><button type="button" className="doc-abrir" onClick={() => setAbierto(true)}>¿Tienes el documento? Léelo por mí</button></p>
  return (
    <div className="doc doc-caja" aria-live="polite">
      <p><b>Sube {def.que}</b> en PDF o como foto y te propongo la respuesta. Tú decides si usarla.</p>
      <label className="doc-ok">
        <input type="checkbox" checked={autoriza} onChange={e => setAutoriza(e.target.checked)} />
        <span>Autorizo enviar este archivo a un servicio externo de lectura de documentos (Mistral). Se usa solo para leer este dato: no se guarda, y si trae tu RUT se descarta.</span>
      </label>
      <input type="file" ref={archivo} accept="application/pdf,image/png,image/jpeg,image/webp" disabled={!autoriza || estado === 'leyendo'} onChange={leer} aria-label="Archivo del documento" />
      {estado === 'leyendo' && <p className="nota">Leyendo el documento…</p>}
      {estado?.error && <p className="error">{estado.error}</p>}
      {estado?.valor !== undefined && (
        <div className="doc-res">
          <p>En tu documento leí: <b>{def.ver(estado.valor)}</b>.</p>
          {estado.cita && <p className="nota">Donde lo dice: «{estado.cita}»</p>}
          <button type="button" className="btn" onClick={() => alUsar(estado.valor)}>Usar este dato</button>
        </div>
      )}
    </div>
  )
}
