// Lo ejecuta pruebas/render_bandeja.py: dibuja la bandeja y la consulta con los datos que le entrega la API.
import { readFileSync } from 'node:fs'
import { renderToStaticMarkup } from 'react-dom/server'
import { Recibidos, DemandaRecibida } from '../web/src/habita/bandeja.jsx'
import { Rutas } from '../web/src/habita/rutas.jsx'

const { bandeja, consultas } = JSON.parse(readFileSync(process.argv[2], 'utf8'))
const nada = async () => ({})
const hoy = new Date(2026, 11, 6, 10, 0)
let fallas = 0
const revisar = (nombre, fn, ...esperados) => {
  try {
    const html = fn()
    const faltan = esperados.filter(t => !html.includes(t))
    if (faltan.length) { fallas++; console.log(`FALLA  ${nombre}: no aparece «${faltan.join('», «')}»`) }
    else console.log(`ok     ${nombre} (${html.length} caracteres)`)
  } catch (e) { fallas++; console.log(`FALLA  ${nombre}: ${e.stack || e}`) }
}
const mesa = casos => renderToStaticMarkup(<Recibidos datos={{ casos }} responsable="Funcionaria demo" hoy={hoy}
  alActualizar={nada} alGestionar={nada} alActualizarEvaluacion={nada} alSeguir={nada} />)

revisar('bandeja completa', () => mesa(bandeja.casos), 'Qué necesita avanzar hoy', 'Para partir:', 'Ordenar', 'Más urgente primero')
revisar('bandeja vacía', () => mesa([]), 'Todavía no hay expedientes recibidos')
revisar('bandeja cargando', () => renderToStaticMarkup(<Recibidos datos={null} />), 'Cargando expedientes')
revisar('bandeja con error', () => renderToStaticMarkup(<Recibidos datos={{ error: 'x' }} />), 'No se pudo cargar la bandeja')
// Cada expediente como el seleccionado: es el que dibuja el detalle completo.
for (const c of bandeja.casos) {
  const v = c.evaluacion.version
  revisar(`expediente ${v} · ${c.contacto.nombre}`, () => mesa([c]), c.codigo, '2 · Revisar una alternativa', 'Contacto con la familia',
    'Chequeo de requisitos básicos', ...(c.evaluacion_actualizable ? ['Actualizar alternativas'] : []),
    ...(c.gestion ? ['Último paso registrado'] : []), ...(c.notas?.some(n => n.estado) ? ['Pasó a «Contactado»'] : []))
  revisar(`alternativas para la oficina ${v}`, () => renderToStaticMarkup(<Rutas evaluacion={c.evaluacion} llamados={c.llamados} />), c.evaluacion.resumen)
  revisar(`alternativas para la familia ${v}`, () => renderToStaticMarkup(<Rutas evaluacion={c.evaluacion} llamados={c.llamados} vecino />),
    c.evaluacion.vecino?.resumen || c.evaluacion.resumen)
}
for (const k of consultas) revisar(`consulta ${k.codigo}`, () => renderToStaticMarkup(<Rutas evaluacion={k.preliminar.evaluacion} llamados={k.llamados} vecino />), 'opcion-ruta')
revisar('necesidades recibidas', () => renderToStaticMarkup(<DemandaRecibida casos={bandeja.casos} />), 'Ampliar su vivienda', 'Precisar la mejora')
console.log(fallas ? `${fallas} FALLA` : 'render de la bandeja: todo ok')
process.exit(fallas ? 1 : 0)
