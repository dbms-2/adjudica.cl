// Constantes y formateadores compartidos por las piezas del orientador.
export const fmt = n => (n == null ? 's/d' : Number(n).toLocaleString('es-CL'))

export const NUMS = ['age', 'family_size', 'rsh_percent', 'savings_uf', 'savings_account_months', 'monthly_income_uf']
export const BOOLS = ['owns_home', 'has_disability', 'foreigner_without_permanent_residence']
export const TRAMOS_RSH = ['40', '50', '60', '70', '80', '90', '100']

export const EJ = {
  maria: { age: 34, family_size: 3, rsh_percent: 40, savings_uf: 12, savings_account_months: 14, monthly_income_uf: 14, cut: '13119' },
  rosa: { age: 68, family_size: 1, rsh_percent: 70, savings_uf: 0, savings_account_months: 0, monthly_income_uf: 6, cut: '13127' },
  diego: { age: 29, family_size: 1, rsh_percent: 60, savings_uf: 35, savings_account_months: 24, monthly_income_uf: 20, cut: '13201' },
}

export const ESTADOS = {
  cumple_requisitos_basicos: ['ok', 'Cumple lo básico'],
  no_cumple: ['no', 'No cumple'],
  falta_dato: ['falta', 'Falta un dato'],
}

export const MODOS = {
  respuesta_verificada: ['verificada', 'Respuesta con citas verificadas'],
  fragmentos: ['', 'Textos oficiales más cercanos'],
  sin_respaldo: ['sin', 'Sin respaldo en los documentos'],
  elegibilidad: ['verificada', 'Requisitos revisados con reglas'],
  comuna: ['', 'Cifras de la comuna'],
  seguimiento: ['verificada', 'Plazo calculado con reglas'],
}

// Los ejemplos de plazo se calculan desde hoy para que la demo muestre siempre el mismo estado
export const MESES_ATRAS = { por_vencer: [21, -25], vencido: [30, 0], vigente: [6, 0] }

const MES = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']
const MES_LARGO = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre',
  'noviembre', 'diciembre']

export const fcorta = iso => {
  const [a, m, d] = iso.split('-')
  return `${Number(d)} ${MES[m - 1]} ${a}`
}
export const flarga = d => `${d.getDate()} de ${MES_LARGO[d.getMonth()]} de ${d.getFullYear()}`
export const ms = iso => new Date(iso + 'T00:00:00').getTime()
export const isoLocal = d =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`

export const FORM_VACIO = {
  age: '', family_size: '', rsh_percent: '', savings_uf: '', savings_account_months: '', monthly_income_uf: '', cut: '',
  owns_home: false, has_disability: false, foreigner_without_permanent_residence: false,
}
