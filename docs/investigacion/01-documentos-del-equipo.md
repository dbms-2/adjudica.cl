# 01 — Los tres documentos que dejó el equipo: qué dicen y para qué sirven

Fecha: 2026-12-06. Marcas: **[V]** verificado leyendo la fuente, **[R]** solo resumen de buscador, **[I]** inferido.
Las cifras de la circular y de las planillas son del MINVU (organismo interesado). Las del estudio son del CEP (centro de estudios privado) y casi todas se apoyan en Censo 2024, CASEN y MINVU.

Texto extraído (corpus para RAG) y datos: `datos/vivienda/documentos/` (ver `FUENTES.md` ahí).

## 0. Lo que cambia la decisión

1. **El calendario 2026 ya casi terminó.** Hoy es 6 de diciembre de 2026. La circular solo cubre 2026. Casi todas las postulaciones cerraron. Quedan en diciembre los últimos cierres de DS 49 colectivo ("primera semana de diciembre", pág. 4-5), la selección del DS 10 (pág. 6) y las calificaciones de DS 27 capítulos 3 y 4 (pág. 7). [V] Una familia que pregunte "¿cuándo postulo?" necesita el calendario 2027, que todavía no existe: la circular 2026 se firmó el 5 de febrero. [I] La demo debe decir "así fue 2026, el patrón se repite" o mostrar la fecha de corte de cada dato.
2. **La circular no trae requisitos.** No dice ahorro mínimo, tramo del Registro Social de Hogares, puntajes ni documentos. Remite a las resoluciones de cada llamado (pág. 5). [V] Con estos tres documentos **no se puede responder "¿califico?"**. Para eso faltan los decretos (DS 49, DS 1, DS 19, DS 52, DS 10, DS 27) y las resoluciones de llamado.
3. **La circular es un documento interno**, dirigido a SEREMI y SERVIU. Dice "se planea realizar". Las fechas reales las fija cada resolución. [V] Sirve para mostrar cupos y calendario planificado, no para dar fechas firmes.
4. **Hay menos plata y los cupos del programa principal bajaron.** Marco 2026: 161.233 subsidios y 72,1 millones de UF (pág. 1). [V] Subsidios otorgados en 2025: 140.513 unidades y 95,1 millones de UF (planilla MINVU de otorgados a octubre de 2026, hoja `total país`). [V] En el DS 49: 25.785 otorgados en 2025 contra 19.587 de marco 2026. [V] Son conceptos distintos (marco contra otorgado), la comparación es [I].
5. **A octubre de 2026 la planilla registra 26.626 subsidios otorgados, el 16,5 % del marco de 161.233.** [V el dato, I el porcentaje] El DS 19 figura con 0 y el DS 27 con 1.186. Puede ser rezago de registro, no lo pude confirmar. Si es real, es el dato más fuerte para el argumento de impacto.
6. **El estudio del CEP respalda la idea del equipo**: pide instrumentos diferenciados por tipo de hogar y mejor focalización. Pero **no mide acceso, trámites ni tiempos de espera de las familias**. No sirve como evidencia de que "postular es difícil".

## 1. Circular N° 05 de 2026 (MINVU)

Archivo: `datos/2026_MINVU_circular-5-programa-habitacional-2026.pdf`. 22 páginas, escaneado, sin capa de texto. Extraído con OCR local (tesseract, español). Texto por página: `datos/vivienda/documentos/circular_5_2026.md`.

### 1.1 Ficha [V]

| Campo | Valor | Pág. |
|---|---|---|
| Qué es | Circular que comunica el marco del Programa Habitacional 2026 y las orientaciones del calendario de llamados | 1 |
| Fecha | Santiago, 5 de febrero de 2026 | 1 |
| De | Subsecretaría de Vivienda y Urbanismo | 1 |
| A | SEREMI MINVU y direcciones SERVIU de todas las regiones | 1 |
| Firma | Carlos Araya Salazar, Subsecretario (S) | 10 |
| Antecedente | Ley N° 21.796 de Presupuestos 2026 | 1 |
| Depende de | Res. Ex. N° 43 de 2026 (Resolución Conjunta N° 1), que autoriza los llamados | 1, 10 |
| Estructura | Texto (pág. 1-10), Anexo 1 cuantitativo por región (11-15), Anexo 2 cualitativo por región (16), síntesis (17), Anexo 3 por línea del Plan de Emergencia Habitacional (18-19), Anexo 4 calendario (20), Anexo 5 inversión (21-22) | |

### 1.2 Cómo se llegó al marco (pág. 1) [V]

| Etapa | Subsidios | UF | DS 49 |
|---|---|---|---|
| Propuesta MINVU en la formulación | 181.233 | 144.844.088 | 47.143 |
| Proyecto de ley tras ajuste de DIPRES | 166.233 | 77.914.675 | 25.000 (29.029.620 UF) |
| Marco inicial autorizado (esta circular) | 161.233 | 72.108.751 | 19.587 (22.743.696 UF) |

- En el Congreso se acordó sumar 15.000 unidades de DS 49. No están en la Res. Ex. 43. "Se podrán incorporar gradualmente", sujeto a DIPRES.
- 161.233 es el **máximo** que pueden otorgar los SERVIU.
- Reparto: 81,2 % de las UF al déficit cuantitativo (58.555.311 UF, 88.700 subsidios) y 18,8 % al cualitativo (13.553.440 UF, 72.533 subsidios).

### 1.3 Metas 2026 por programa (pág. 2) [V, sumas comprobadas]

| Programa (decreto) | Unidades | UF por subsidio | Total UF |
|---|---|---|---|
| **Fondo Solidario de Elección de Vivienda (DS 49)** | **19.587** | 1.161 | 22.743.696 |
| Colectivo, línea regular (construcción en nuevos terrenos y megaproyectos) | 13.420 | 1.256 | 16.857.637 |
| Colectivo, oferta de Arriendo a Precio Justo | 1.302 | 1.286 | 1.673.857 |
| Colectivo, micro radicación | 462 | 914 | 422.237 |
| Colectivo, industrializada y autoconstrucción asistida | 963 | 1.109 | 1.067.967 |
| Colectivo, cooperativas | 78 | 1.101 | 85.878 |
| Colectivo, otros | 600 | 1.289 | 773.400 |
| Individual, línea regular | 2.570 | 658 | 1.692.299 |
| Individual, micro radicación | 192 | 888 | 170.421 |
| **Viviendas Progresivas y Autoconstrucción (DS 140)** | **2.500** | 1.450 | 3.625.000 |
| **Sistema Integrado de Subsidio (DS 1)** | **16.717** | 444 | 7.421.794 |
| Tramo 1 | 4.173 | 662 | 2.761.582 |
| Tramo 2 | 5.964 | 458 | 2.731.512 |
| Tramo 3 | 5.580 | 265 | 1.478.700 |
| Llamado Arriendo a Precio Justo | 1.000 | 450 | 450.000 |
| **Habitabilidad Rural, vivienda nueva (DS 10)** | **2.896** | 2.020 | 5.849.894 |
| **Integración Social y Territorial (DS 19)** | **22.000** | 609 | 13.404.927 |
| En terrenos privados | 20.062 | 609 | 12.224.685 |
| En terrenos SERVIU | 1.938 | 609 | 1.180.242 |
| **Subsidio de Arriendo (DS 52)** | **20.000** | 188 | 3.760.000 |
| Llamado regular | 10.000 | 170 | 1.700.000 |
| Llamado especial adulto mayor | 3.500 | 213 | 745.500 |
| Otros | 6.500 | 202 | 1.314.500 |
| **Leasing (DS 120)** | **5.000** | 350 | 1.750.000 |
| *Total déficit cuantitativo* | *88.700* | *660* | *58.555.311* |
| **Mejoramiento de Viviendas y Barrios (DS 27)** | **70.565** | 176 | 12.419.440 |
| Cap. 1 Equipamiento comunitario | 279 | 4.318 | 1.204.611 |
| Cap. 2 Vivienda: mejoramiento | 21.779 | 108 | 2.350.810 |
| Cap. 2 Vivienda: ampliación | 1.092 | 239 | 261.500 |
| Cap. 2 Vivienda: adecuación | 13 | 365 | 4.750 |
| Cap. 3 Condominios: bienes comunes | 21.727 | 176 | 3.830.665 |
| Cap. 4 Acondicionamiento térmico | 13.181 | 316 | 4.167.104 |
| Cap. 4 Eficiencia energética e hídrica | 12.494 | 48 | 600.000 |
| **Habitabilidad Rural, mejoramiento (DS 10)** | **1.968** | 576 | 1.134.000 |
| *Total déficit cualitativo* | *72.533* | *187* | *13.553.440* |
| **Total Programa Habitacional 2026** | **161.233** | **447** | **72.108.751** |

Ojo: "UF por subsidio" es el promedio presupuestario, incluye asistencia técnica y fiscalización. **No es el monto que recibe una familia.**

### 1.4 Metas 2026 por región (pág. 17) [V, cuadra con totales]

CSV: `datos/vivienda/documentos/circular_5_2026_sintesis_regional.csv`.

| Región | Cuantitativo (unid.) | Cualitativo (unid.) | Total unid. | Total UF | % |
|---|---|---|---|---|---|
| Arica y Parinacota | 1.611 | 1.018 | 2.629 | 1.491.071 | 2 % |
| Tarapacá | 2.011 | 920 | 2.931 | 1.447.188 | 2 % |
| Antofagasta | 2.818 | 1.362 | 4.180 | 2.139.392 | 3 % |
| Atacama | 1.685 | 557 | 2.242 | 1.236.608 | 2 % |
| Coquimbo | 3.748 | 1.615 | 5.363 | 2.744.486 | 4 % |
| Valparaíso | 7.750 | 5.960 | 13.710 | 5.246.740 | 7 % |
| O'Higgins | 3.504 | 2.631 | 6.135 | 2.485.762 | 3 % |
| Maule | 5.431 | 4.118 | 9.549 | 4.264.971 | 6 % |
| Ñuble | 2.242 | 3.802 | 6.044 | 2.605.118 | 4 % |
| Biobío | 8.063 | 7.613 | 15.676 | 6.654.404 | 9 % |
| La Araucanía | 4.876 | 3.641 | 8.517 | 4.401.308 | 6 % |
| Los Ríos | 1.701 | 1.558 | 3.259 | 1.629.109 | 2 % |
| Los Lagos | 4.200 | 2.215 | 6.415 | 3.914.137 | 5 % |
| Aysén | 1.015 | 1.075 | 2.090 | 1.389.549 | 2 % |
| Magallanes | 1.487 | 567 | 2.054 | 1.215.190 | 2 % |
| Metropolitana | 18.332 | 14.150 | 32.482 | 13.028.681 | 18 % |
| Sin regionalizar | 18.226 | 19.731 | 37.957 | 16.215.037 | 22 % |
| **Total país** | **88.700** | **72.533** | **161.233** | **72.108.751** | 100 % |

- "Sin regionalizar" es una bolsa para cada llamado, no una región.
- La RM recibe 18 % del marco. El estudio del CEP dice que concentra 48,6 % del déficit cuantitativo (pág. 9 del estudio). [V ambos datos; la comparación es I, porque 22 % está sin regionalizar y los conceptos difieren]
- Detalle por región y por línea (17 líneas del déficit cuantitativo): `circular_5_2026_anexo3_cuantitativo_region_linea.csv` (pág. 18-19). Ejemplos RM: DS 49 total 3.110; DS 1 total 4.663 (tramo 1: 1.082, tramo 2: 1.271, tramo 3: 1.860, arriendo a precio justo: 450); DS 19: 6.500; arriendo DS 52: 3.849; DS 10 vivienda nueva: 210. [V]
- Detalle cualitativo por región (DS 27 por capítulo y DS 10 mejoramiento): pág. 16 del `.md`. RM: 14.005 subsidios DS 27, de ellos 7.880 para condominios. [V]

### 1.5 Calendario de llamados 2026 (texto pág. 4-8, Gantt pág. 20) [V el texto; la Gantt leída a nivel de mes]

| Programa | Llamado | Fechas planificadas | Pág. |
|---|---|---|---|
| DS 49 | Construcción en nuevos terrenos y megaproyectos | Banco de postulaciones (sistema Umbral) abierto de forma permanente. Primer cierre: 2ª semana de abril. Luego trimestral hasta la 1ª semana de diciembre, si hay recursos | 4 |
| DS 49 | Especial comunas rurales | Igual que el anterior | 4 |
| DS 49 | Glosa 26, adquisición de suelo en grandes ciudades | Cierre en febrero. Completar nóminas: cierres en julio y octubre | 4-5 |
| DS 49 | Micro radicación (pequeños condominios, densificación predial, sitio propio) | Primer cierre 2ª semana de abril; luego julio y noviembre | 5 |
| DS 49 | Cooperativas | Primer cierre 2ª semana de abril; luego trimestral hasta 1ª semana de diciembre. Grupos autogestionados RM: cierre único en febrero | 5 |
| DS 49 | Dos fases, autoconstrucción asistida e industrialización | Primer cierre 2ª semana de abril; luego trimestral | 5 |
| DS 49 | Industrializada en terreno SERVIU | 2ª semana de abril a junio, selección continua | 5 |
| DS 49 | Arriendo a Precio Justo y Vivienda Municipal | Cierres en abril, julio y octubre | 5 |
| DS 1 | Primer llamado nacional | Ahorro acreditado al 30 de abril. Postulación y cierre en mayo de 2026 | 5 |
| DS 1 | Segundo llamado nacional | Ahorro acreditado al 30 de octubre. Postulación y cierre en noviembre de 2026 | 5 |
| DS 1 | Arriendo a Precio Justo (glosa 3) | Postulación y cierre en septiembre | 5 |
| DS 19 | Llamado nacional (lo postulan proyectos, no familias) | Abre en marzo. Cierre único: 28 de agosto de 2026 | 5 |
| DS 52 arriendo | Regular | Postulación mayo y junio. Un cierre, en junio | 6 |
| DS 52 arriendo | Personas mayores y personas con discapacidad | Postulación en agosto, cierre a fin de mes | 6 |
| DS 10 rural | Vivienda nueva (sitio residente y conjuntos) | Abre 2ª semana de marzo. Cierres en mayo, julio, septiembre y diciembre. Una selección, en diciembre | 6 |
| DS 10 rural | Pueblos indígenas (con CONADI) | Abre 3ª semana de marzo. Cierres en mayo, agosto y noviembre. Selección en diciembre | 6 |
| DS 10 rural | Asociación territorial (grupos de hasta 160 familias) | Abre última semana de abril. Cierre 3ª semana de noviembre. Obras desde el 4° trimestre de 2027 | 6 |
| DS 27 | Cap. 1 equipamiento comunitario | Abre en abril, cierra en septiembre. Exige carta de apoyo del municipio | 7 |
| DS 27 | Cap. 2 mejoramiento y ampliación de vivienda | Abre 3ª semana de mayo, cierra en noviembre. Énfasis: hacinamiento, techumbre, asbesto, discapacidad, plagas, patrimonio | 7 |
| DS 27 | Cap. 3 condominios | Abre 3ª semana de abril, cierra en diciembre. Nacional para siete regiones; regional en O'Higgins, RM, Valparaíso, Biobío y Araucanía | 7 |
| DS 27 | Cap. 4 acondicionamiento térmico y eficiencia energética | Abre en junio, cierra en diciembre. Exige diagnóstico técnico constructivo. Énfasis en zonas con plan de descontaminación | 7 |
| DS 27 | Zona norte, suelos salinos y socavones (Arica, Tarapacá, Antofagasta) | Abre 2ª semana de junio, cierra en noviembre | 7 |
| DS 27 | Polígonos de programas urbanos | Abre en abril, selección en septiembre | 7-8 |
| DS 27 | Térmico en barrios sustentables | Abre 2ª semana de junio, cierre 1ª semana de noviembre | 8 |
| DS 27 | Rapa Nui, recambio de techos con asbesto | Sin fecha, sujeto a logística | 8 |
| DS 10 rural | Mejoramiento y ampliación de vivienda existente | Desde abril, cierres en agosto y noviembre | 8 |
| DS 10 rural | Entorno y equipamiento comunitario | Desde 3ª semana de abril, cierres en agosto y noviembre | 8 |

### 1.6 Cambios respecto de 2025

Lo que la circular dice de forma explícita [V]:
- DS 49: "se mantendrán las medidas dispuestas en el llamado realizado durante el año 2025" en montos, requisitos y condiciones (pág. 4).
- Arriendo de personas mayores y con discapacidad: "en condiciones similares a los años anteriores" (pág. 6).
- Desde 2025 el DS 255 dejó de atender localidades urbanas de menos de 5.000 habitantes. El DS 10 las cubre e incorpora acondicionamiento térmico (pág. 8).
- En 2026 el acondicionamiento térmico se rige por las condiciones del DS 27 y exige diagnóstico técnico constructivo (pág. 7).
- Nuevo: requisitos especiales y recursos diferenciados para familias del Registro de Asentamientos Precarios, y montos especiales en zonas extremas (pág. 4).
- Glosa 3 letra m): subsidios DS 49 para residencias transitorias de personas en situación de calle, con el programa Vivienda Primero (pág. 9-10).
- Glosa 3 letra t): DS 140 para radicar campamentos del catastro 2024 (pág. 10).
- Inversión 2026: solo proyectos de arrastre, M$ 13.907.682 (pág. 8).

La circular **no trae una tabla comparativa con 2025**. Lo armé con la planilla de otorgados del MINVU (a octubre de 2026). Otorgado 2025 [V] contra marco 2026 [V]; la comparación es [I]:

| Programa | Otorgados 2025 (unid.) | Otorgados 2025 (UF) | Marco 2026 (unid.) | Marco 2026 (UF) | Otorgados ene-oct 2026 (unid.) |
|---|---|---|---|---|---|
| DS 49 | 25.785 | 49.951.820 | 19.587 | 22.743.696 | 11.379 |
| DS 1 tramos 1, 2 y 3 | 15.871 | 6.971.207 | 15.717 | 6.971.794 | 7.670 |
| DS 1 llamado arriendo | 1.000 | 525.871 | 1.000 | 450.000 | 0 |
| DS 19 | 23.815 | 14.503.335 | 22.000 | 13.404.927 | 0 |
| DS 10 vivienda nueva | 3.599 | 6.974.088 | 2.896 | 5.849.894 | 1.759 |
| DS 52 arriendo | 20.501 | 3.700.768 | 20.000 | 3.760.000 | 1.975 |
| DS 120 leasing | 2.393 | 719.174 | 5.000 | 1.750.000 | 2.626 |
| DS 140 | 457 | 662.650 | 2.500 | 3.625.000 | 0 |
| DS 27 | 46.160 | 10.191.038 | 70.565 | 12.419.440 | 1.186 |
| DS 10 mejoramiento | 1 | 9.332 | 1.968 | 1.134.000 | 31 |
| **Total** | **140.513** | **95.130.817** | **161.233** | **72.108.751** | **26.626** |

El total 2025 incluye además 931 subsidios DS 1 para organizaciones de trabajadores (921.535 UF), sin línea equivalente en el marco 2026. [V]

Lectura [I]: más unidades pero 24 % menos UF. El marco se movió desde vivienda nueva para los más vulnerables (DS 49: 54 % menos UF) hacia mejoramiento (DS 27: 53 % más unidades). El avance a octubre es muy bajo. No pude confirmar si es rezago de registro.

### 1.7 Otras tablas

- Pág. 8: inversión de arrastre. Básicas Adulto Mayor M$ 7.135.002; Saneamiento de Poblaciones M$ 6.184.370; Plan Asbesto M$ 588.310. [V]
- Pág. 21-22 (Anexo 5): 35 proyectos con código BIP, comuna, viviendas y presupuesto 2026. Viviendas tuteladas para adultos mayores (por ejemplo Limache, Rancagua, Lebu), muros de contención en Iquique y Tomé, cubiertas con asbesto en seis conjuntos de la RM (Macul, Pedro Aguirre Cerda, La Florida, Melipilla, Lo Prado). [V]

## 2. Catálogo de programas (`minvu_resumen-programas.docx`)

Documento del equipo, 3 secciones más fuentes. Texto íntegro: `datos/vivienda/documentos/minvu_resumen_programas.md`. Es fuente secundaria: la descripción de cada programa es redacción del equipo. No tiene páginas.

Recalculé el gasto 2016-2025 con la planilla oficial `SU-Pagados-1990-a-Diciembre-2025.xlsx` (hoja `total país`, primer bloque). [V]

| Segmento | Programa (decreto) | A quién va (según el docx) | Tope o monto (según el docx) | Crédito | Pagado 2016-2025 (MM UF), docx | Recalculado | Pagado 2025 (MM UF) |
|---|---|---|---|---|---|---|---|
| Vulnerables | Fondo Solidario de Elección de Vivienda (DS 49) | 40 % más vulnerable del Registro Social de Hogares. Compra individual o construcción colectiva con entidad patrocinante | Vivienda de hasta 950 UF; subsidio de hasta unas 800 UF | No | 256,6 | 256,6 | 38,86 |
| Vulnerables | Fondo Solidario de Vivienda (DS 174) | Mismo segmento. Reemplazado por el DS 49 desde 2011 | Sin dato | No | 2,7 | 2,7 | 0 |
| Vulnerables | Habitabilidad Rural, vivienda nueva (DS 10) | Familias vulnerables en localidades de hasta 5.000 habitantes | Sin dato | No | 19,6 | 19,6 | 5,00 |
| Medios | Sistema Integrado de Subsidio (DS 1), tramos 1, 2 y 3 | Sectores medios con ahorro | Vivienda de hasta 1.100, 1.600 y 2.200 UF. Subsidio decreciente | Sí, más ahorro | 80,8 | 80,6 | 7,58 |
| Medios | Integración Social y Territorial (DS 19) | Familias vulnerables y medias en un mismo conjunto. La inmobiliaria desarrolla y la familia se inscribe | Sin dato | Sí para sectores medios | 45,1 | 45,1 | 7,33 |
| Medios | Reactivación con Integración Social (DS 116) | Antecesor del DS 19 (2014) | Sin dato | Sin dato | 14,5 | 14,5 | 0 |
| Medios | DS 1 llamado arriendo | Modalidad de arriendo dentro del DS 1 | Sin dato | Sin dato | 0,5 | no aparece separado en pagados | Sin dato |
| Medios | DS 1 reconstrucción | Viviendas dañadas por catástrofes | Sin dato | Sin dato | 0,3 | no aparece separado en pagados | Sin dato |
| Medios | Sistema de Subsidio Habitacional (DS 40) | Antecesor del DS 1 | Sin dato | Sin dato | 0,4 | 0,4 | 0 |
| Mejoramiento | Protección del Patrimonio Familiar (DS 255) | Propietarios vulnerables: reparación, ampliación, térmico | Sin dato | No | 78,6 | 78,6 | 3,98 |
| Mejoramiento | Mejoramiento de Viviendas y Barrios (DS 27) | Vivienda, equipamiento comunitario, eficiencia energética | Sin dato | No | 30,0 | 30,0 | 7,57 |
| Mejoramiento | Habitabilidad Rural, mejoramiento (DS 10) | Viviendas existentes en localidades rurales | Sin dato | No | 4,4 | 4,4 | 0,81 |

Observaciones:
- Las cifras del equipo cuadran con la planilla oficial. Diferencia menor en DS 1 (80,8 contra 80,6). [V]
- El docx dice que el DS 27 llegó a "~7,8 MM UF (2024)". La planilla da 6,29 en 2024 y 7,57 en 2025. [V] Conviene corregir.
- **Faltan en el catálogo programas vigentes con cupos 2026**: Subsidio de Arriendo DS 52 (20.000 cupos), Leasing DS 120 (5.000) y Vivienda Progresiva DS 140 (2.500), que el docx da por extinguida. La planilla de pagados no los trae, por eso no aparecen. [V]
- Los montos por familia son aproximados ("~800 UF"). Para la demo hay que tomarlos del decreto o de la página del MINVU de cada programa.
- Total pagado 2025, todos los programas: 71,14 MM UF. Total 2016-2025: 532,3 MM UF. [V, planilla]

## 3. Estudio del CEP (`17-191441_soye_PdR771_rodriguezpalacios.pdf`)

Texto por página: `datos/vivienda/documentos/estudio_cep_pdr771_deficit_vivienda.md`.

| Campo | Valor |
|---|---|
| Título | "Claves para enfrentar el déficit de vivienda: heterogeneidad de la demanda, alza de costos y estrechez fiscal" |
| Autores | Jorge Rodríguez y Rosario Palacios (investigadores CEP), Francisco Nova (pasante CEP) |
| Fecha | Junio de 2026 (PDF creado el 17-06-2026) |
| Serie e institución | Puntos de Referencia N° 771, Economía y Políticas Públicas, Centro de Estudios Públicos |
| Tipo | Documento de política. Descriptivo. No es un artículo con revisión de pares ni una evaluación de impacto |
| Extensión | 39 páginas: texto 2-28, bibliografía 29-31, anexos 32-38 |
| URL | https://static.cepchile.cl/uploads/cepchile/2026/06/17-191441_soye_PdR771_rodriguezpalacios.pdf [V] |

**Pregunta** (pág. 5): cuatro preguntas. Cuántas viviendas se requieren, dónde, de qué tipo y qué gasto se puede sostener.

**Método y datos** [V]: estadística descriptiva. Déficit cuantitativo con la definición MINVU sobre Censo 2024 (y Censos 2002 y 2017). CASEN 1990-2024. Gasto y costo unitario por programa con datos del Centro de Estudios del MINVU, 2010-2025 (la misma familia de planillas que usa el equipo). Banco Central e INE para precios y salarios. Fuentes secundarias: Déficit Cero, Espacio Público, ADI con TocToc y la UC, Colliers, Atisba. No hay encuesta propia ni modelo causal.

**Hallazgos** [V, con página del estudio]:

| Tema | Hallazgo | Pág. |
|---|---|---|
| Magnitud | Déficit cuantitativo: de unas 741.000 viviendas (2002) a 491.904 (Censo 2024). Cerca del 80 % de la baja ocurrió entre 2002 y 2017 | 6, 8 |
| Composición | Hogares allegados 188.355 (38 %); hacinamiento no ampliable 127.158 (26 %); núcleos allegados hacinados 103.749 (21 %); viviendas irrecuperables 72.642 (15 %) | 8 |
| Campamentos | El conteo del déficit no los refleja por completo | 7 |
| Dónde | RM: 238.934 requerimientos, 48,6 % del país. Mayor número: Santiago, Antofagasta, Estación Central, Puente Alto, Arica, Maipú, La Florida, Iquique, Recoleta, San Bernardo. Mayor proporción de hogares: Huara, San Pedro de Atacama, San Ramón, Estación Central, María Elena, Independencia, Alto Hospicio, Recoleta, Pica, Conchalí | 9 |
| Otras regiones | Viña del Mar 8.921; Valparaíso 7.904; Concepción 6.672 | 35 |
| Vivienda vacía | 907.933 desocupadas (11,8 %). Solo 173.315 en venta o arriendo; 476.135 son de temporada | 10 |
| Quiénes | 56,9 % hogares con niños; 28,1 % con adulto mayor; 21,5 % unipersonales. Tamaño: 35,5 % de 1-2 personas, 34,9 % de 3-4, 29,6 % de 5 o más | 11 |
| Asequibilidad | 956.185 hogares gastan más de 30 % del ingreso en arriendo o dividendo (CASEN 2022). Desde 2010 el precio de la vivienda subió cerca de 110 % y los salarios reales cerca de 34 % | 13 |
| Tramitación de proyectos | En la RM pasó de 1.298 días (2018) a 2.001 días (2025), según Colliers. Es el plazo de proyectos inmobiliarios, no el de una familia | 21 |
| Gasto | El gasto real en subsidios se multiplicó cerca de 8 veces entre 1990 y 2025. El DS 49 pasó de 24 % del gasto por programas (2010-2019) a más de 50 % (2020-2025) y cuesta más de 1.000 UF por unidad | 4, 14 |
| Costo de cerrar el déficit | Unos 490 millones de UF con costos DS 49: 7 % del PIB (Déficit Cero y FEN U. de Chile, 2025) | 16 |
| Deuda oculta | Préstamos del MINVU a constructoras: cerca de 41 % del presupuesto de gasto del MINVU en 2024 | 16 |

**Qué dice sobre acceso, focalización y efectos de los subsidios** [V]:
- **Focalización**: los hogares de ingresos medios y medios-bajos quedan en una "zona intermedia": no califican para subsidios focalizados y no acceden a crédito. Eso ha dado pie a "imprecisiones, e incluso eventuales fraudes" en el Registro Social de Hogares (pág. 22-23, cita a Contreras, 2021). Pide "alta precisión" del registro (pág. 25, 28).
- **Acceso**: las barreras que describe son financieras. Pie, ahorro previo, tasas, informalidad laboral, falta de historial crediticio (pág. 13-14, 23). **No habla de información, trámites, postulación ni tiempos de espera.**
- **Efectos**: si la oferta es rígida, subir subsidios o garantías se traspasa en parte a precios (pág. 23, 24, 26). Subir el subsidio por vivienda no es sostenible como ajuste (pág. 25). Lo argumenta, no lo estima.
- **Arriendo**: el DS 52 da 170 UF en total, tope mensual de 4,2 UF, hasta 8 años, para hogares con capacidad de copago (pág. 26). Propone el arriendo como pieza permanente.
- **Estándar DS 49**: mínimo estar-comedor-cocina, dos dormitorios y un baño; 50 m² en vivienda usada y hasta 55 m² en ciertos casos (pág. 18).
- **Propuesta central**: instrumentos distintos según tipo de hogar y etapa de vida (subsidio completo, apoyo al pie, garantía, arriendo protegido, solución progresiva, mejoramiento) (pág. 25, 28).

Uso para el pitch [I]: da el marco "la demanda es heterogénea y cada hogar necesita un instrumento distinto". Un asistente que oriente a cada familia hacia el programa que le corresponde es coherente con eso. No da evidencia del problema de información; hay que buscarla en otra parte (ver problema 5 del informe de Santiago).

## 4. Archivos citados que conviene tener

| Archivo | Lo cita | Estado | URL |
|---|---|---|---|
| `SUPagados1990aDiciembre2025.xlsx` | docx | **Bajado** a `datos/vivienda/documentos/citados/SU-Pagados-1990-a-Diciembre-2025.xlsx` | https://www.minvu.gob.cl/wp-content/uploads/2019/07/SU-Pagados-1990-a-Diciembre-2025.xlsx [V] |
| `SUOtorgados1990aJulio2026.xlsx` | docx | **Bajado** (misma carpeta) | https://www.minvu.gob.cl/wp-content/uploads/2019/07/SU-Otorgados-1990-a-Julio-2026.xlsx [V] |
| Versión vigente: otorgados a octubre de 2026 | no citada, la reemplaza | **Bajado** | https://www.minvu.gob.cl/wp-content/uploads/2019/07/SU-Otorgados-1990-a-Octubre-2026.xlsx [V] |
| `minuta_minvu_proempleo.docx` | docx | No conseguido. Es interno del equipo, no está en el repo | Sin URL |
| Res. Ex. N° 43 de 2026 (Resolución Conjunta N° 1) | circular | No conseguido. Otras resoluciones la fechan el 13-01-2026 [R] | Buscar en diariooficial.interior.gob.cl o bcn.cl/leychile |
| Resoluciones de cada llamado 2026, con requisitos y fechas reales. Ejemplo: Res. Ex. N° 669 de 30-04-2026, primer llamado DS 1 [R] | circular (pág. 5) | No bajado. **Es lo más útil para el RAG** | https://www.bcn.cl/leychile/navegar?idNorma=1228648 [R, no abierta] |
| Decretos: DS 49/2011, DS 1/2011, DS 19/2016, DS 52/2013, DS 10/2015, DS 27/2016, DS 140/1990, DS 120/1995, DS 255/2006 | circular, docx, estudio | No bajado en este frente | bcn.cl/leychile, por número de decreto |
| Ley N° 21.796 de Presupuestos 2026, partida MINVU (glosas 3, 6 y 26) | circular | No bajado | dipres.gob.cl o bcn.cl/leychile |
| Páginas de beneficio del MINVU por programa (10 URL listadas en el docx) | docx | Responden HTTP 200 el 2026-12-06 [V]. Contenido no bajado | https://www.minvu.gob.cl/beneficio/vivienda/ |
| MINVU 2025, "Déficit habitacional cuantitativo: estimación a partir del Censo 2024" | estudio | Ya hay datos del déficit por manzana y comuna en `datos/poblacion/` | Ver `datos/poblacion/FUENTES.md` |
| MINVU 2026, "Informe de avance del Plan de Emergencia Habitacional" | estudio | No buscado | Sin URL |
| Déficit Cero 2025, noveno reporte; Déficit Cero y FEN U. de Chile 2025 | estudio | No buscado | deficitcero.cl |
| Contreras 2021, sobre el Registro Social de Hogares (Revista Estudios de Políticas Públicas 7(1)) | estudio | No buscado. Es la única cita sobre focalización | Sin URL |
| TECHO-Chile 2025, Catastro nacional de campamentos 2024-2025 | estudio | Hay campamentos 2011-2026 en `datos/construccion/` | Ver `datos/construccion/FUENTES.md` |

## 5. Qué sirve directo para la demo

1. **Corpus RAG listo, con página**: los tres `.md` usan encabezados `## Página N`. Se puede trocear por página y citar "Circular N° 05, pág. 6". La circular es el documento más valioso: es oficial, es de este año y casi nadie la ha leído.
2. **Cupos por región y programa en CSV**: permite responder "¿cuántos subsidios de arriendo hay para Biobío?" con una consulta exacta, sin depender del modelo. Mejor una herramienta de consulta que RAG para las cifras: el OCR de tablas es frágil.
3. **Calendario como dato estructurado** (tabla 1.5): sirve para una línea de tiempo o un "¿qué llamado me toca y cuándo?". Hay que mostrar que es 2026 y que es planificado.
4. **Series oficiales 1990-2026** (planillas bajadas): un gráfico de "cupos prometidos contra subsidios otorgados" por región y programa. Es el dato en vivo más llamativo para el jurado.
5. **Cifras para el pitch**: 491.904 hogares en déficit, 48,6 % en la RM, 56,9 % con niños (estudio, pág. 8, 9, 11); 19.587 cupos DS 49 en 2026 (circular, pág. 2).

Lo que **no** se puede hacer solo con esto: decir si una familia califica, cuánto ahorro necesita, qué papeles llevar o dónde postular. Falta agregar decretos, resoluciones de llamado y las páginas de beneficio del MINVU.

## 6. Diez preguntas de una familia que se responden solo con estos documentos

| N° | Pregunta | Respuesta | Dónde |
|---|---|---|---|
| 1 | Tengo ahorro para el subsidio de clase media (DS 1). ¿Cuándo se postuló en 2026 y hasta cuándo valía mi ahorro? | Primer llamado: ahorro acreditado al 30 de abril, postulación y cierre en mayo. Segundo: ahorro al 30 de octubre, postulación y cierre en noviembre | Circular, pág. 5 |
| 2 | ¿Cuándo se postula al subsidio de arriendo? | Mayo y junio, con un solo cierre en junio | Circular, pág. 6 |
| 3 | Mi mamá tiene 70 años y arrienda. ¿Hay algo especial para ella? | Sí: llamado especial de arriendo para personas mayores y personas con discapacidad, postulación en agosto. 3.500 cupos en el país | Circular, pág. 6 y pág. 2 |
| 4 | ¿Cuánto cubre el subsidio de arriendo y por cuánto tiempo? | 170 UF en total, tope mensual de 4,2 UF, hasta 8 años, con copago del hogar | Estudio CEP, pág. 26 |
| 5 | Vivo en Valparaíso. ¿Cuántos subsidios de arriendo había para mi región en 2026? | 2.347: 1.422 del llamado regular, 498 de adulto mayor y 427 de otros | Circular, pág. 15 |
| 6 | Vivimos hacinados y el techo es de asbesto. ¿Hay ayuda para ampliar o cambiar el techo? | Sí: DS 27, capítulo 2. Postulación desde la 3ª semana de mayo, cierre en noviembre. Prioriza hacinamiento, techumbre y retiro de asbesto | Circular, pág. 7 |
| 7 | Vivo en un block. ¿Se pueden arreglar los espacios comunes? | Sí: DS 27, capítulo 3 (condominios). Desde la 3ª semana de abril, cierre en diciembre. 21.727 cupos en el país, 7.880 en la RM | Circular, pág. 7, 2 y 16 |
| 8 | Vivo en el campo, en mi propio sitio. ¿Cuándo postulo a una casa nueva? | DS 10: abre la 2ª semana de marzo, cierres en mayo, julio, septiembre y diciembre, selección en diciembre. Hay un llamado aparte para pueblos indígenas, con CONADI | Circular, pág. 6 |
| 9 | ¿Necesito crédito hipotecario para el subsidio de los más vulnerables? | No. El DS 49 cubre casi todo el valor de una vivienda de hasta 950 UF. El DS 1 sí exige ahorro y crédito | Catálogo del equipo, secciones 1 y 2. Estudio CEP, pág. 4 |
| 10 | Vivo en un campamento. ¿Hay algo para nosotros? | Sí: requisitos especiales y recursos diferenciados en el DS 49 para familias del Registro de Asentamientos Precarios; y DS 140 para campamentos del catastro 2024 con radicación confirmada (2.500 cupos) | Circular, pág. 4, 10 y 2 |
| 11 | ¿Qué debe tener como mínimo una vivienda DS 49? | Estar-comedor-cocina, dos dormitorios y un baño | Estudio CEP, pág. 18 |
| 12 | Quiero aislar mi casa del frío. ¿Qué me piden? | DS 27, capítulo 4: postulación desde junio, cierre en diciembre. Exige un diagnóstico técnico constructivo que acredite que la vivienda no tiene problemas estructurales, sanitarios o eléctricos más urgentes | Circular, pág. 7 |

Toda respuesta de calendario debe ir con la advertencia "fechas planificadas para 2026 en la circular; confirme en la resolución del llamado".

## 7. Lo que no pude confirmar

- La URL oficial de la Circular N° 05 y el texto de la Res. Ex. N° 43.
- Si las fechas planificadas se cumplieron. No revisé las resoluciones de llamado.
- Si el bajo número de otorgados a octubre de 2026 (26.626) es real o es rezago de la planilla.
- Los valores exactos de las figuras del estudio (costo unitario por programa por año): son gráficos. Se pueden recalcular con las planillas.
- El OCR de las páginas 11 a 15 se validó por sumas contra las páginas 2, 17, 18 y 19, no celda por celda. Las páginas 18 y 19 sí cuadran por región y por línea.
- No hice conversión de UF a pesos.
