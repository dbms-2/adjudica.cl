// Cliente mínimo de la API. Las rutas son relativas: en desarrollo Vite reenvía /api a FastAPI.
// Si el funcionario inició sesión, su token viaja en cada solicitud; la bandeja no responde sin él.
const CLAVE_SESION = 'adjudica-sesion'

function cabeceras(base = {}) {
  try {
    const token = JSON.parse(sessionStorage.getItem(CLAVE_SESION))?.token
    return token ? { ...base, Authorization: 'Bearer ' + token } : base
  } catch {
    return base
  }
}

// La sesión venció o el servidor se reinició: se borra y se vuelve a la pantalla de ingreso.
function revisarSesion(r, ruta) {
  if (r.status !== 401 || ruta === '/api/oficina/sesion') return
  try {
    if (!sessionStorage.getItem(CLAVE_SESION)) return
    sessionStorage.removeItem(CLAVE_SESION)
  } catch { return }
  location.hash = '#m-login'
  location.reload()
}

export async function getJson(ruta) {
  const r = await fetch(ruta, { headers: cabeceras() })
  revisarSesion(r, ruta)
  return r.json()
}

export async function postJson(ruta, datos) {
  const r = await fetch(ruta, { method: 'POST', headers: cabeceras({ 'Content-Type': 'application/json' }), body: JSON.stringify(datos) })
  revisarSesion(r, ruta)
  return r.json()
}
