import test from 'node:test'
import assert from 'node:assert/strict'
import { necesidadCaso, resumenBandeja, filtrarCasos } from './bandeja-datos.js'
const casos = [
 {codigo:'A',recibido:'2026-12-01',situacion:{necesidad:'mejorar',tipo_mejora:'ampliar'},contacto:{nombre:'Ana'},trabajo:{estado:'esperando_antecedentes'}},
 {codigo:'B',recibido:'2026-11-01',situacion:{necesidad:'arriendo'},contacto:{nombre:'Pedro'},trabajo:{estado:'por_revisar'}},
 {codigo:'C',recibido:'2026-12-02',trabajo:{estado:'por_orientar'}}
]
test('agrupa expedientes recibidos por necesidad sin inferir demanda comunal',()=>{
 assert.equal(necesidadCaso(casos[0]).titulo,'Ampliar su vivienda')
 const r=resumenBandeja(casos)
 assert.equal(r.total,3)
 assert.equal(r.estados.esperando_antecedentes,1)
 assert.equal(r.necesidades.ampliar,1)
 assert.equal(r.necesidades.sin_dato,1)
})
test('filtra por tarea, necesidad y búsqueda; ordena por antigüedad',()=>{
 assert.deepEqual(filtrarCasos(casos,{}).map(c=>c.codigo),['B','A','C'])
 assert.deepEqual(filtrarCasos(casos,{estado:'esperando_antecedentes',necesidad:'ampliar',busqueda:'ana'}).map(c=>c.codigo),['A'])
 assert.equal(filtrarCasos(casos,{busqueda:'inexistente'}).length,0)
})
