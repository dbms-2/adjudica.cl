export const ESTADOS_TRABAJO = {
  por_revisar:'Por revisar', esperando_antecedentes:'Esperando antecedentes',
  esperando_evaluacion:'Evaluación técnica pendiente', por_orientar:'Listos para orientar',
  revisar_alternativa:'Revisar alternativa', orientado:'Orientados', derivado:'Derivados', cerrado:'Cerrados',
}
export const NECESIDADES = { ampliar:'Ampliar su vivienda', reparar:'Reparar su vivienda', adaptar:'Mejorar accesibilidad',
  reconstruir:'Evaluar daños graves', mejorar:'Precisar la mejora', independencia:'Vivienda independiente', arriendo:'Apoyo para arrendar', sin_dato:'Necesidad por precisar' }
export function necesidadCaso(c) {
  const s=c.situacion || c.evaluacion?.situacion || {}
  const id=(s.necesidad==='mejorar' ? s.tipo_mejora || 'mejorar' : s.necesidad) || 'sin_dato'
  return {id,titulo:NECESIDADES[id] || NECESIDADES.sin_dato}
}
export function resumenBandeja(casos) {
  const estados={}, necesidades={}
  for(const c of casos) {
    const e=c.trabajo?.estado || 'por_revisar', n=necesidadCaso(c).id
    estados[e]=(estados[e] || 0)+1; necesidades[n]=(necesidades[n] || 0)+1
  }
  return {total:casos.length,estados,necesidades}
}
const limpio = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()
export function filtrarCasos(casos,{estado='todos',necesidad='todas',busqueda=''}={}) {
  return casos.filter(c => (estado==='todos' || c.trabajo?.estado===estado) &&
    (necesidad==='todas' || necesidadCaso(c).id===necesidad) &&
    limpio(`${c.codigo} ${c.contacto?.nombre || ''}`).includes(limpio(busqueda)))
    .sort((a,b)=>String(a.recibido || '').localeCompare(String(b.recibido || '')))
}
