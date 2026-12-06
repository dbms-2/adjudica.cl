// Trampa de foco para lo que tapa la página (la hoja de la guía; el chat en teléfono): Tab y Mayús+Tab dan la
// vuelta dentro del contenedor en vez de irse a lo que quedó detrás.

// A qué posición salta el foco para no salir: de la última a la primera con Tab, de la primera a la última con
// Mayús+Tab, y hacia adentro si el foco estaba fuera (-1). Devuelve -1 cuando el navegador puede seguir solo.
export const destinoTab = (total, indice, atras) => {
  if (total <= 0) return -1
  if (indice < 0) return atras ? total - 1 : 0
  if (!atras && indice === total - 1) return 0
  if (atras && indice === 0) return total - 1
  return -1
}

const ENFOCABLES = 'a[href],button:not([disabled]),input:not([disabled]):not([type="hidden"]),select:not([disabled]),textarea:not([disabled]),summary,[tabindex]:not([tabindex="-1"])'

// Para llamar desde un manejador de `keydown`. No hace nada con otras teclas.
export const atraparFoco = (contenedor, e) => {
  if (e.key !== 'Tab' || !contenedor) return
  const lista = [...contenedor.querySelectorAll(ENFOCABLES)].filter(x => x.getClientRects().length > 0)
  const destino = destinoTab(lista.length, lista.indexOf(document.activeElement), e.shiftKey)
  if (destino < 0) return
  e.preventDefault()
  lista[destino].focus()
}
