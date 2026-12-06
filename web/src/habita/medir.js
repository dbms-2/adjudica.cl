// Medición de uso anónima: avisa al servidor que ocurrió un paso del recorrido («se abrió la guía»), nada más.
// No envía textos, respuestas, comuna ni identificadores; el servidor solo acepta nombres y categorías de una
// lista cerrada (motor/metricas.py) y descarta todo lo demás. No usa cookies ni almacenamiento.
// Cada paso se cuenta una vez por carga de la página: repetir un clic no infla los números.
// Nunca bloquea ni rompe la interfaz: si falla, no pasa nada.
const enviados = new Set()

export function medir(e, etiquetas = {}) {
  try {
    if (navigator.doNotTrack === '1') return // la persona pidió no ser medida
    const cuerpo = JSON.stringify({ e, ...etiquetas })
    if (enviados.has(cuerpo)) return
    enviados.add(cuerpo)
    // sendBeacon no espera respuesta y sobrevive a que se cierre la pestaña; si no existe, fetch sin esperar.
    if (navigator.sendBeacon?.('/api/evento', cuerpo)) return
    fetch('/api/evento', { method: 'POST', body: cuerpo, keepalive: true }).catch(() => {})
  } catch { /* medir es opcional */ }
}
