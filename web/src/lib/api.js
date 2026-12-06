// Cliente mínimo de la API. Las rutas son relativas: en desarrollo Vite reenvía /api a FastAPI.
export async function getJson(ruta) {
  const r = await fetch(ruta)
  return r.json()
}

export async function postJson(ruta, datos) {
  const r = await fetch(ruta, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(datos),
  })
  return r.json()
}
