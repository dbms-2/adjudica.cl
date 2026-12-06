# Vivienda social: cifras y datos descargables

Fecha: 6 de diciembre de 2026. Frente: números y datos sobre población, déficit, subsidios y presupuesto.

Marcas: **[V]** leído en la fuente o calculado sobre el archivo descargado; **[R]** solo resumen de buscador; **[I]** inferido o cálculo propio que combina fuentes. "Parte interesada" = quien publica la cifra ejecuta el programa o tiene interés gremial (MINVU, CChC, ONG de vivienda).

Datos: `datos/vivienda/estadisticas/` (ver su `FUENTES.md`). Todos los cálculos se reproducen con `datos/vivienda/estadisticas/scripts/`.

## 0. Lo que importa para decidir

1. **El cuello de botella medible no es postular: es usar el subsidio.** De cada 100 familias que ganaron el subsidio de arriendo (DS 52) entre 2014 y 2023, 48 lo usaron [V, planilla MINVU]. En la RM, 32. Del subsidio de compra para sectores medios (DS 1), de los seleccionados en 2019 pagó el 62 %; de los de 2022, el 32 % cuatro años después [V].
2. **Hay evidencia experimental de que la asistencia digital sube el uso.** Una evaluación de impacto publicada por DIPRES (2023) con 10.741 beneficiarios del DS 52 midió que la asistencia en línea "Aprendo y Arriendo" subió 5,7 puntos porcentuales (31 %) la probabilidad de usar el subsidio [V]. Es el respaldo más fuerte que existe para un asistente como el que se quiere construir.
3. **La desinformación está medida:** 14 % de los beneficiarios del DS 52 no sabe que fue seleccionado y 31 % de los que sí saben cree que su beneficio expiró [V, misma evaluación].
4. **Ganar el subsidio es cada vez más difícil.** DS 1: de 70 % de postulantes seleccionados en 2011 a 21,5 % en 2025 y 12 % en el primer llamado de 2026 [V].
5. **En la RM el déficit está en comunas donde casi no llegan subsidios DS 49.** Recoleta, Conchalí, Independencia, Estación Central, Lo Prado y Lo Espejo: déficit de 13 % a 18 % de los hogares y menos de 2 subsidios DS 49 al año por cada 1.000 hogares vulnerables [V/I, sección 6].
6. **2026 viene con mucho menos subsidio.** A octubre de 2026 la planilla del MINVU registra 26.626 subsidios otorgados contra 140.513 en todo 2025 [V]. Ver sección 5 para el presupuesto.
7. **No existe una cifra oficial de "años de espera".** El propio evaluador de DIPRES dice que el programa no lo mide. Los "10, 12, 15 años" son testimonios o estimaciones de ONG. Lo medido: 23,1 meses entre subsidio y entrega (DS 49, 2016-2019) [V].

## 1. Qué se descargó

Detalle completo, URL y trampas en `datos/vivienda/estadisticas/FUENTES.md`.

| Carpeta | Contenido | Archivos | Cobertura |
|---|---|---|---|
| `minvu_cect/` | Las 40 planillas de la categoría "Estadísticas" del Centro de Estudios de Ciudad y Territorio del MINVU | 40 (18 MB) | Subsidios otorgados 1990-oct 2026 y pagados 1990-2025 por programa y región; embudo DS 1, DS 49, DS 52 y PPPF por región y comuna; déficit Censo 2002/2017/2024 y Casen 1996-2024; gasto en arriendo Casen 2024; permisos de edificación 2002-oct 2026 por comuna; parque habitacional SII |
| `mdsf_rsh/` | Registro Social de Hogares, noviembre 2026 | 5 (42 MB) | Hogares por tramo, hacinamiento y tipo de hogar, por unidad vecinal y comuna, todo el país |
| `minvu_geoide/` | Proyectos DS 49, DS 19, DS 10, DS 27; oficinas SERVIU | 8 (2,4 MB) | 1.120 proyectos DS 49 y 1.620 DS 19 con año de selección, inicio y término |
| `minvu_peh/` | Avance del Plan de Emergencia Habitacional por comuna, extraído del informe de cierre | 1 | 345 comunas, marzo 2022 a febrero 2026 |
| `derivados/` | CSV largos listos para usar e indicadores RM | 5 | Ver sección 6 |

Lo que el MINVU **no publica** en Excel o CSV (se buscó en el repositorio completo del CECT, 230 fichas, y en `geoide.minvu.cl`):

- Postulantes y seleccionados **por llamado** (solo por año).
- Subsidios **vigentes sin aplicar, caducados y vencidos** como serie. Solo existe "renunciados" para el DS 1.
- Pagados por cohorte del **DS 49** y del **DS 19**.
- Subsidios pagados u otorgados **por comuna** en las planillas financieras (`SUOtorgados`, `SUPagados` llegan a región).
- Viviendas terminadas y entregadas como serie anual por comuna (solo el corte del Plan de Emergencia, febrero 2026).
- Precios de vivienda: el CECT solo publica gasto en arriendo y dividendo (Casen 2024) y tramos de avalúo fiscal.

## 2. La brecha: postular, obtener, aplicar

### 2.1 Embudo calculado sobre las planillas del MINVU

Fuente: CECT-MINVU, sistema RUKAN, corte 1 de octubre de 2026 (DS 1, DS 49) y 27 de octubre de 2026 (DS 52). Parte interesada, pero es dato administrativo y es la única serie por cohorte que existe. Todo [V]: abierto y sumado. Archivos: `minvu_cect/caracterizacion_beneficiarios_*.xlsx`; tabla limpia en `derivados/minvu_embudo_ds01_ds52_ds49_region_anio.csv`.

**DS 1 (compra, sectores medios), país, por año de postulación**

| Año | Postulantes | Seleccionados | % seleccionado | Pagados a oct 2026 | % pagado | Renunciados | % renuncia | Ni pagado ni renunciado |
|---|---|---|---|---|---|---|---|---|
| 2011 | 64.127 | 45.066 | 70,3 | 36.051 | 80,0 | 9.687 | 21,5 | — |
| 2015 | 70.734 | 35.011 | 49,5 | 27.445 | 78,4 | 6.266 | 17,9 | 1.300 |
| 2018 | 52.713 | 20.892 | 39,6 | 14.457 | 69,2 | 4.049 | 19,4 | 2.386 |
| 2019 | 43.841 | 16.728 | 38,2 | 10.437 | 62,4 | 3.617 | 21,6 | 2.674 |
| 2020 | 56.579 | 20.444 | 36,1 | 10.891 | 53,3 | 4.974 | 24,3 | 4.579 |
| 2021 | 103.766 | 22.600 | 21,8 | 9.560 | 42,3 | 4.720 | 20,9 | 8.320 |
| 2022 | 40.261 | 10.571 | 26,3 | 3.416 | 32,3 | 1.823 | 17,2 | 5.332 |
| 2023 | 29.355 | 9.969 | 34,0 | 2.819 | 28,3 | 1.296 | 13,0 | 5.854 |
| 2024 | 37.736 | 11.894 | 31,5 | 2.187 | 18,4 | 1.170 | 9,8 | 8.537 |
| 2025 | 43.869 | 9.413 | 21,5 | 417 | 4,4 | 510 | 5,4 | 8.486 |

- Acumulado 2011-2026: 882.889 postulantes, 388.261 seleccionados (44 %), 262.668 pagados, 72.715 renunciados.
- Cohortes cerradas 2015-2020: 129.295 seleccionados, 90.842 pagados (**70,3 %**), 25.202 renunciados (**19,5 %**).
- **RM, cohortes 2015-2020: 45.721 seleccionados, 28.444 pagados (62,2 %), 13.683 renunciados (29,9 %).** En la RM se pierde casi uno de cada tres.
- La tasa de pago cae cohorte a cohorte incluso entre las ya vencidas: 78 % (2015), 69 % (2018), 62 % (2019), 53 % (2020), 42 % (2021). El subsidio dura 21 meses, prorrogables.
- Cuidado: 2023 en adelante siguen vigentes; su tasa baja es en parte tiempo, no pérdida.
- "Ni pagado ni renunciado" mezcla vigentes, vencidos y caducados. El MINVU no los separa.

**DS 52 (arriendo), país, por año de postulación**

| Año | Postulantes | Seleccionadas | Pagados (subsidio en uso o usado) | % uso |
|---|---|---|---|---|
| 2018 | 14.594 | 7.240 | 3.525 | 48,7 |
| 2019 | 8.891 | 7.536 | 3.948 | 52,4 |
| 2020 | 14.229 | 9.246 | 4.520 | 48,9 |
| 2021 | 21.006 | 13.754 | 6.735 | 49,0 |
| 2022 | 20.966 | 6.899 | 3.125 | 45,3 |
| 2023 | 15.584 | 7.999 | 4.585 | 57,3 |
| 2024 | 14.482 | 8.500 | 5.053 | 59,4 |
| 2025 | 20.451 | 6.691 | 2.601 | 38,9 |

- 2014-2023: 82.088 seleccionadas, 39.381 con pago (**48,0 %**). Más de 42.000 subsidios de arriendo ganados y no usados en diez años.
- **RM 2014-2023: 19.812 seleccionadas, 6.384 con pago (32,2 %).** RM 2019-2023: 37,2 %.
- La selección también se estrechó: 2025, 26,6 % de las postulaciones (RM: 14,8 %).
- La planilla no incluye los 93.728 subsidios del llamado especial de pandemia (2020-2021).

**DS 49 (vivienda sin deuda, sectores vulnerables)**

- 404.051 postulantes beneficiados entre 2012 y septiembre de 2026; RM: 100.907 [V].
- La planilla no trae pagados por cohorte. Flujo anual (planillas financieras) [V]: otorgados 2021-2025: 33.191, 42.531, 38.456, 33.571, 25.785; pagados 2021-2025: 27.878, 22.320, 24.664, 27.530, 26.807.
- Acumulado 2012-2025: 415.775 otorgados y 285.212 pagados (68,6 %) [I: no es tasa por cohorte; la diferencia incluye obras en ejecución].
- Proyectos georreferenciados (`minvu_geoide/ds49_proyectos.csv`) [V]: 641 proyectos terminados con año de término, 97.419 viviendas. Entre selección del proyecto y término: media 2,8 años, mediana 2, 22 % tarda 4 años o más. **RM: media 3,5 años, mediana 3, 46 % tarda 4 años o más.** Es solo el tramo de obra, con años enteros.
- Monto promedio por subsidio DS 49 otorgado: 964 UF (2016), 1.184 UF (2021), 1.937 UF (2025) [V, UF/unidades de la planilla]. Se duplicó en nueve años.

**DS 19 (integración social)**

- 297.316 cupos otorgados (2015-2025) y 92.103 pagados (31 %) [I: "otorgado" es cupo en proyecto, no familia con subsidio]. En 2026, cero otorgados a octubre [V].

**Total de subsidios, todos los programas** [V]

| | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (a oct) |
|---|---|---|---|---|---|---|---|---|
| Otorgados | 212.470 | 281.586 | 288.741 | 181.618 | 173.548 | 169.195 | 140.513 | 26.626 |
| Pagados | 174.784 | 142.496 | 161.595 | 123.534 | 148.995 | 132.754 | 115.874 | sin dato |
| Otorgados, millones de UF | 71,0 | 80,3 | 88,5 | 113,9 | 109,5 | 115,8 | 95,1 | 31,1 |

Incluye mejoramiento (PPPF, DS 27) y arriendo. La caída de 2026 puede ser rezago de carga de la planilla: no se pudo descartar.

### 2.2 Cifras de evaluaciones y terceros

| Cifra | Definición | Periodo | Programa | Fuente | Tipo | Marca |
|---|---|---|---|---|---|---|
| 23,1 meses | Promedio entre otorgamiento del subsidio y entrega de la vivienda | 2016-2019 | DS 49 | DIPRES, EPG FSEV 2020, p. 32. `https://www.dipres.gob.cl/597/articles-205713_informe_final.pdf` | Estado evaluador | [V] |
| 13,1 → 27,5 meses | El mismo indicador por año de entrega, 2016 → 2019 | 2016-2019 | DS 49 | Ídem, cuadro 19 | Estado evaluador | [V] |
| 57,7 % (79,7 % en 2019) | Viviendas entregadas después de los 21 meses de vigencia del subsidio | 2016-2019 | DS 49 | Ídem, p. 33 | Estado evaluador | [V] |
| 8,9 % | Familias postulantes que obtienen subsidio cada año, modalidad adquisición | 2016-2019 | DS 49 | Ídem, p. 26 | Estado evaluador | [V] |
| 59.900 postulantes, 3.030 seleccionados (5,1 %) | Peor año, modalidad adquisición | 2018 | DS 49 | Ídem, p. 73 | Estado evaluador | [V] |
| 1,3 % | Familias que obtienen subsidio al año sobre población potencial (948.059 hogares) | 2016-2019 | DS 49 | Ídem, p. 24 | Estado evaluador | [V] |
| "más de 10 años", "hasta 15 años" | Duración total según dirigentes y beneficiarios. El programa no la mide | 2020 | DS 49 | Ídem, p. 72 y anexo 2 | Estado evaluador, dato cualitativo | [V] |
| 35,7 % (9,0 % renuncia + 26,7 % caducidad) | Seleccionados que nunca activan el subsidio | Llamados 2014-2017 | DS 52 | DIPRES, Evaluación Focalizada de Ámbito 2019, p. 5. `https://www.dipres.gob.cl/597/articles-189331_r_ejecutivo_institucional.pdf` | Estado evaluador | [V] |
| 27,4 % | Seleccionados con contrato y subsidio activo | 2014-2017 | DS 52 | Ídem | Estado evaluador | [V] |
| 43,6 % | Beneficiarios que activaron el subsidio a mayo de 2022 | Llamados 2014-2020 | DS 52 | DIPRES, evaluación de impacto (Celhay y Selman), 2023, p. 17. `https://www.dipres.gob.cl/597/articles-341576_informe_final.pdf` | Estado evaluador, autores académicos | [V] |
| **+5,7 puntos (+31 %)** | Efecto de la asistencia en línea "Aprendo y Arriendo" sobre la probabilidad de usar el subsidio. Experimento, N = 10.741 | Cohorte 2021 | DS 52 | Ídem, p. 9 | Estado evaluador | [V] |
| 14 % | Beneficiarios que no saben que fueron seleccionados | 2022 | DS 52 | Ídem, p. 50 | Estado evaluador | [V] |
| 31 % | De los que saben, creen que su beneficio expiró | 2022 | DS 52 | Ídem, p. 50 | Estado evaluador | [V] |
| −5 puntos (−39 %) | Caída, con asistencia, de quienes no activaron "porque no sabían cómo" | 2022 | DS 52 | Ídem, p. 51 | Estado evaluador | [V] |
| 15 % contra 22 % | Uso del subsidio en comunas sin y con oficina SERVIU | 2022 | DS 52 | Ídem, tabla 11 | Estado evaluador | [V] |
| 2,7 % | Beneficiarios sobre población objetivo (913.739 hogares) | 2022 | DS 52 | DIPRES, evaluación ex ante 2022. `https://www.dipres.gob.cl/597/articles-244291_doc_pdf.pdf` | Estado, dato declarado por MINVU | [V] |
| 84 % | Subsidios que se hacen efectivos después de 21 meses | Llamados 2011-2012 | DS 1 | DIPRES, EPG DS 1, 2014, p. 18. `https://www.dipres.gob.cl/597/articles-141234_informe_final.pdf` | Estado evaluador, antiguo | [V] |
| 15 a 24 meses | Tiempo que demora en pagarse el subsidio | 2011-2013 | DS 1 | Ídem, resumen ejecutivo | Estado evaluador, antiguo | [V] |
| 6.943 de 56.956 (12,2 %) | Seleccionados sobre postulantes, primer llamado nacional 2026 | 2026 | DS 1 | MINVU, noticia del 30-09-2026 | Parte interesada | [V] |
| 682 subsidios | Operaciones DS 1 y DS 49 aprobadas y en espera de pago en SERVIU Metropolitano | Sept. 2025 | DS 1, DS 49 | CIPER, 01-09-2025 | Prensa independiente | [V] |
| 12 años | Promedio para obtener vivienda definitiva según TECHO-Chile | 2023 | DS 49 | Pauta, 23-03-2023, citando a TECHO | ONG, vía prensa | [V en la nota, no en documento de TECHO] |
| 31 y 17 años | Proyección de la CChC para atender a familias allegadas de ingresos bajos y medios del Gran Santiago al ritmo actual | — | — | Diario Financiero, citando a CChC | Parte interesada (gremio) | [V en la nota] |

Lectura:

- La evaluación de 2019 (35,7 % nunca activa) y la planilla de 2026 (48 % usa) cuentan la misma historia con cortes distintos: **la mitad del subsidio de arriendo no se usa.**
- Las únicas barreras de información **medidas** están en el DS 52. Para DS 1 y DS 49 no hay encuesta ni experimento.

## 3. Déficit habitacional

### 3.1 Mediciones vigentes

| Medición | País | RM | Qué cuenta | Año del dato | Fuente | Tipo | Marca |
|---|---|---|---|---|---|---|---|
| MINVU, Censo 2024, cuantitativo (metodología completa, oficial) | **491.904** (7,5 % de los hogares) | **238.934** (48,6 %) | Viviendas irrecuperables 72.642 + hogares allegados 188.355 + núcleos allegados hacinados 103.749 + viviendas hacinadas no ampliables 127.158 | 2024, corregido por el INE el 4-12-2025 | `minvu_cect/deficit_habitacional_cuantitativo_censos_2024_2017_y_2002.xlsx` | Parte interesada (MINVU) sobre dato INE | [V] |
| MINVU, Censo 2024, metodología abreviada (comparable con 2017) | 419.875 (2017: 467.751; 2002: 648.271) | 210.493 | Igual, sin las preguntas que el Censo 2017 no hizo | 2024 | Mismo archivo, hoja "Abreviada" | MINVU | [V] |
| MINVU, Censo 2024, cualitativo | 908.956 viviendas | 236.341 | Viviendas que requieren mejoramiento (556.996), ampliación (111.771) o servicios sanitarios (373.400) | 2024 | `minvu_cect/deficit_habitacional_cualitativo_censo_2024.xlsx` | MINVU | [V] |
| Casen 2024, cuantitativo | 405.552 | 235.302 | Misma definición sobre encuesta de hogares | 2024 | `minvu_cect/deficit_habitacional_cuantitativo_casen_1996_2024.xlsx`; MDSF, informe de vivienda Casen 2024, `https://observatorio.ministeriodesarrollosocial.gob.cl/storage/docs/casen/2024/Informe_Vivienda_Casen_2024.pdf` | Estado (MDSF) | [V] |
| Casen 2022, cuantitativo | 552.046 | 331.663 | Ídem | 2022 | Mismo archivo | Estado | [V] |
| Casen 2024, cualitativo | 1.239.815 | 438.347 | Mejora, ampliación, saneamiento | 2024 | MDSF, informe citado, p. 15-17 | Estado | [V] |
| Déficit Cero | 634.238 | 269.615 | Censo 2024 + 120.584 familias en campamentos + 21.750 personas en calle. El informe advierte doble conteo | Enero 2026 | `https://deficitcero.cl/uploads/estudios/Déficit_Habitacional_en_Chile.pdf` (copia en `evaluaciones_pdf/`) | Parte interesada (ONG ligada a CChC y TECHO) | [V] |
| CChC, Balance de Vivienda 2025 | 834.000 (977.000 con campamentos y calle) | 348.610 | "Requerimientos": allegados por incapacidad financiera 412.349 + allegados hacinados 110.128 + viviendas irreparables, sobre Casen 2024 | 2024 | Presentación regional de Valparaíso del Balance, p. 7-16 | Parte interesada (gremio) | [V] en presentación regional; el informe nacional no se leyó |
| TECHO-Chile, catastro de campamentos 2024-2025 | 1.428 campamentos, 120.584 familias | 153 campamentos, 22.223 familias | 8 o más familias, tenencia irregular, sin al menos un servicio básico | 2024-2025 | Catastro Nacional de Campamentos, p. 22, 33, 147 (leído en copia de un medio; no se bajó de techo.org) | Parte interesada (ONG) | [V] |
| MINVU, catastro de campamentos 2024 | 1.432 campamentos, 81.608 hogares | 168 campamentos, 13.686 hogares | Catastro oficial | 2024 | MDSF, Nota Técnica N.° 8 Casen 2024, p. 7 | Estado | [V] |
| MINVU, catastro de campamentos 2026 | 1.345 polígonos, 82.576 hogares | 197 polígonos, 16.799 hogares | Capa "catastro 2026"; suma propia, no hay cifra oficial publicada | 2026 | `datos/construccion/campamentos_minvu.gpkg` | MINVU | [V] dato, [I] suma |

Para tener presente:

- **Tres cifras del MINVU para el mismo Censo 2024:** 491.904 (planilla corregida), 491.804 (cuadernillo y capa ArcGIS, antes de la corrección) y 419.875 (abreviada). En el pitch usar 491.904 y decir "metodología completa".
- **Censo contra Casen:** 86.000 de diferencia en el mismo año. El MDSF lo reconoce en su informe.
- **TECHO cuenta 39.000 familias más en campamentos que el MINVU** con casi el mismo número de campamentos.
- El déficit según Casen bajó de 552.046 (2022) a 405.552 (2024). Con el Censo no hay tendencia limpia: 2002 a 2024 baja de 741.832 a 491.904 (metodología completa).

### 3.2 Por comuna en la RM

Fuente: planilla MINVU, Censo 2024, metodología completa [V]. Tabla completa (52 comunas, con los cuatro componentes) en `derivados/indicadores_vivienda_rm_comunal.csv`.

| Comuna | Déficit | % de los hogares |
|---|---|---|
| Santiago | 25.968 | 12,6 |
| Puente Alto | 12.480 | 6,8 |
| Estación Central | 12.348 | 18,2 |
| Maipú | 10.724 | 6,4 |
| La Florida | 10.406 | 7,8 |
| Recoleta | 9.140 | 16,4 |
| San Bernardo | 8.922 | 9,1 |
| Independencia | 7.502 | 16,5 |
| Pudahuel | 7.301 | 9,9 |
| Peñalolén | 7.063 | 9,3 |

Por manzana: `datos/poblacion/deficit_habitacional_2024_rm.gpkg` (68.945 manzanas; es la versión previa a la corrección, difiere en 56 hogares en toda la RM).

### 3.3 Tiempos de espera documentados

| Tramo | Cifra | Fuente | Marca |
|---|---|---|---|
| Subsidio DS 49 otorgado → vivienda entregada | 23,1 meses promedio (2016-2019); 27,5 en 2019 | DIPRES, EPG 2020 | [V] |
| Proyecto DS 49 seleccionado → obra terminada | Mediana 2 años, media 2,8; RM media 3,5 | `minvu_geoide/ds49_proyectos.csv`, 641 proyectos | [V], años enteros |
| Proyecto habitacional completo | 2 a 4 años de obra + 6 a 18 meses de revisión en SERVIU | Déficit Cero, Reporte XI, parte I, p. 3, citando a CChC | [V], parte interesada |
| Ejecución por vivienda, por región | Más de 39 meses en Tarapacá y Antofagasta; unos 21 en Arica y Los Ríos | Déficit Cero, Reporte XI, parte II, p. 4 | [V], parte interesada |
| DS 1 seleccionado → pagado | 15 a 24 meses (2011-2013) | DIPRES, EPG 2014 | [V], antiguo |
| Desde que la familia se organiza hasta la llave | **No existe medición.** "Más de 10 años" (EPG 2020, dirigentes), "12 años" (TECHO en prensa), "12 a 15 años" (testimonio en cuadernillo MINVU, enero 2026) | Varias | Testimonial |

### 3.4 Acceso y precios

| Cifra | Definición | Año | Fuente | Tipo | Marca |
|---|---|---|---|---|---|
| 11,4 años (7,6 en 2019) | Índice de acceso a la vivienda (PIR): años de ingreso familiar completo para comprar una vivienda de precio medio. Sobre 5 es "no asequible" | Publicado nov. 2024 | CChC, leído vía Pauta y Libertad y Desarrollo (Temas Públicos 1680) | Parte interesada (gremio) | [V] en fuente secundaria |
| 13,1 % (6,9 % en 2011) | Hogares que gastan más del 30 % del ingreso en arriendo o dividendo | Casen 2024 | MDSF, informe de vivienda, p. 4 | Estado | [V] |
| 27 % de los hogares arrienda (20 % en 2013); 30 % sin contrato | Arrendatarios | Casen 2024 | Universidad San Sebastián, "Vivienda y arriendo", p. 1 | Independiente | [V] |
| 1.161 UF | Costo unitario promedio del subsidio DS 49 en el programa 2026 (colectivo 1.241; individual 674) | 2026 | MINVU, Circular N.° 5, p. 2 | MINVU | [V] |
| 2.086 UF | Costo promedio real estimado de una vivienda DS 49 para 2027 | 2027 | Déficit Cero, Reporte XI, parte II, p. 3 | Parte interesada | [V] |

El Excel completo de vivienda de la Casen 2024 (306 hojas: tenencia, hacinamiento, allegamiento y déficit, 2006-2024, por región, quintil, sexo, edad) está en `mdsf_casen/Vivienda_Casen_2024.xlsx`. No tiene desagregación comunal.

## 4. Demanda potencial

**Registro Social de Hogares, noviembre 2026** [V, `mdsf_rsh/`, MDSF, fuente estatal no ejecutora]

| | País | RM |
|---|---|---|
| Hogares en el RSH | 9.206.273 | 3.488.164 |
| Tramo 0-40 % (el que exige el DS 49) | 4.975.873 | 1.740.708 |
| Hogares hacinados en el RSH | 715.498 | 269.950 |
| Hacinados en el tramo 0-40 % | 531.349 | — |

- Mayor número de hogares en tramo 0-40 % en la RM: Puente Alto 140.694, Maipú 113.187, Santiago 86.855, La Florida 85.909, San Bernardo 79.136.
- **Trampa:** el RSH cuenta 9,2 millones de hogares y el Censo 2024, 6,6 millones. No son el mismo universo. Sirve para ordenar comunas, no para calcular "porcentaje de la población".
- Por comuna: `derivados/rsh_202611_comunal.csv` (345 comunas, 7 tramos). Por unidad vecinal: los CSV originales (7.198 unidades).

**Arriendo, Casen 2024** [V, `minvu_cect/gasto_en_arriendo_y_dividendo.xlsx`; elabora MINVU sobre encuesta del MDSF]

| | País | RM |
|---|---|---|
| Hogares que pagan arriendo | 1.915.159 | 988.169 |
| Hogares que gastan más del 30 % del ingreso en arriendo | 762.558 | 381.496 |
| Como % de los arrendatarios | 39,8 % [I] | 38,6 % [I] |
| Arriendo promedio | $384.307 | $436.074 |
| Arriendo promedio, quintil I | $266.459 (ingreso $443.276: 60 %) | $297.525 (ingreso $465.848: 64 %) |

Solo por región y quintil. No hay dato comunal de carga de arriendo.

**Allegamiento y hacinamiento por comuna:** están como componentes del déficit del Censo 2024 (sección 3 y columnas `def_*` de la tabla de indicadores). RM: 100.091 hogares allegados, 49.631 núcleos allegados hacinados, 73.622 viviendas hacinadas no ampliables [V].

## 5. Presupuesto y Plan de Emergencia Habitacional

### 5.1 Presupuesto

| Cifra | Qué es | Fuente | Tipo | Marca |
|---|---|---|---|---|
| $6.673.427 millones | Ley de Presupuestos 2026 (Ley 21.796), gasto total del MINVU (Partida 18) | DIPRES, `https://www.dipres.gob.cl/597/articles-397483_doc_pdf.pdf` | Estado | [V] |
| $3.680.035 millones / $2.258.714 millones | Transferencias de capital (subtítulo 33, donde van los subsidios) / préstamos (subtítulo 32), ley inicial 2026 | Ídem; `dipres_presupuesto/dipres_ejecucion_2026_octubre_partida18_440114.csv` | Estado | [V] |
| **161.233 subsidios, 72,1 millones de UF** | Programa Habitacional realmente autorizado para 2026 | MINVU, Circular N.° 5, 5-02-2026, p. 1 (escaneada; OCR en `dipres_presupuesto/`) | MINVU | [V] |
| 166.233 subsidios, 77,9 millones de UF (2025: 196.233) | Programa Habitacional del proyecto de ley 2026 | DIPRES, `https://www.dipres.gob.cl/597/articles-387341_doc_pdf.pdf`, p. 2 | Estado | [V] |
| 181.233 subsidios, 144,8 millones de UF | Lo que el MINVU había pedido para 2026, con 47.143 DS 49 | Circular N.° 5, p. 1 | MINVU | [V] |
| −$298.138 millones (−13,2 %) | Rebaja de préstamos durante 2026: de $2.258.714 a $1.960.576 millones | CSV de ejecución a octubre 2026 | Estado | [V] dato, [I] resta |
| 97,9 % | Ejecución 2025 (subtítulo 33: 99,0 %) | DIPRES, cuarto trimestre 2025, `articles-403390` | Estado | [V] |
| 74,8 % | Ejecución a octubre de 2026. Subtítulo 33: 77,6 %; préstamos: 71,3 % | DIPRES, octubre 2026, `articles-440114` | Estado | [V] |
| $224.519 millones (2025: $40.816 millones) | Servicio de la deuda pagado a octubre 2026 | Ídem | Estado | [V]; que sea arrastre impago es [I] |
| $6.689.820 millones (+1,8 % neto) | Proyecto de Ley de Presupuestos 2027, MINVU | DIPRES, `https://www.dipres.gob.cl/597/articles-432141_doc_pdf.pdf` | Estado | [V] |
| 166.233 subsidios, 77,9 millones de UF | Programa Habitacional 2027 | DIPRES, `https://www.dipres.gob.cl/597/articles-431283_doc_pdf.pdf`, p. 2 | Estado | [V] |
| −17,1 % arriendo; −25,6 % préstamos a sectores medios; −48,5 % asentamientos precarios | Variaciones por línea en el proyecto 2027 | `articles-432141` | Estado | [V] |
| +23,9 % pedido, +1,8 % obtenido | Lo que el MINVU pidió para 2027 contra lo que quedó en el proyecto | Déficit Cero, Reporte XI, parte II, p. 2 | Parte interesada | [V] |
| 2.086 UF contra 1.161 UF | Costo real estimado de un DS 49 contra el valor presupuestado: alcanzaría para unas 13.900 de las 25.000 unidades | Ídem, p. 3 | Parte interesada | [V] |
| US$130 millones contra US$1.000 millones | Deuda del MINVU con constructoras según el ministro de entonces y según la industria | La Tercera, 3-10-2025 | Prensa | [V] en la nota |

**Subsidios por programa (unidades)**

| Programa | Ley 2025 | Proyecto 2026 | Autorizado 2026 (Circular 5) | Proyecto 2027 | UF por subsidio |
|---|---|---|---|---|---|
| DS 49 (vulnerables) | 50.000 | 25.000 | **19.587** | 25.000 | 1.161 |
| DS 1 (sectores medios) | 18.804 | 18.804 | 16.717 | 18.804 | 444 a 562 |
| DS 19 (integración) | 27.000 | 22.000 | 22.000 | 22.000 | 609 |
| DS 52 (arriendo) | 20.000 | 20.000 | 20.000 | 20.000 | 188 |
| DS 10 (rural) | 4.864 | 4.864 | 4.864 | 4.864 | 1.436 |
| DS 120 (leasing) | 5.000 | 5.000 | 5.000 | 5.000 | 350 |
| DS 27 (mejoramiento) | 70.565 | 70.565 | 70.565 | 70.565 | 176 |
| DS 140 (progresivas) | — | — | 2.500 | — | 1.450 |

Fuentes: DIPRES `articles-387341` y `articles-431283`; Circular N.° 5. Todo [V].

Lectura:

- **El DS 49 pasó de 50.000 cupos (2025) a 19.587 autorizados (2026).** Es el programa de las familias más vulnerables. El Congreso acordó 15.000 más, "sujeto a la evaluación de la Dirección de Presupuestos" (Circular 5).
- DIPRES, sobre 2027: los recursos del DS 49 colectivo "sólo cubren el pago de subsidios de obras terminadas" [V, `articles-431283`]. Es decir, el presupuesto paga arrastre, no proyectos nuevos.
- Cruce con la planilla de otorgados: a octubre de 2026, 11.379 DS 49 y 7.670 DS 1 otorgados [V]. Coherente con un año de pocos llamados.
- El Presupuesto 2027 fue despachado por el Congreso el 25-11-2026 (prensa) [V en la nota]. El monto final para el MINVU tras la comisión mixta no se pudo leer.

### 5.2 Plan de Emergencia Habitacional (marzo 2022 a febrero 2026)

Fuente: MINVU, informe nacional de cierre, `https://www.minvu.gob.cl/wp-content/uploads/2026/03/INFORME-PEH.pdf` (187 páginas, 53 MB) y boletín final (copia en `evaluaciones_pdf/minvu_boletin_final_PEH.pdf`). Parte interesada. Todo [V].

- **262.390 viviendas "terminadas, entregadas o adquiridas"** sobre una meta de 260.000 (100,9 %). Incluye subsidios DS 1 pagados, leasing y arriendo: según Déficit Cero, cerca de 27 % no fue construcción [V, parte interesada].
- 179.386 en desarrollo: 111.354 en ejecución y 68.032 por iniciar.
- **RM: 67.006 de 81.155 (82,6 %).** Peores: Antofagasta 40,5 %, Tarapacá 67,9 %. Diez regiones sobre 100 %.
- 24.519 subsidios de arriendo aplicados en el período.
- **Por comuna:** el informe trae la tabla solo en PDF. Se extrajo completa a `minvu_peh/peh_avance_comunal_feb2026.csv` (345 comunas; las sumas calzan con los totales regionales y nacional). En la RM, bajo 35 % de la meta con metas sobre 1.000 viviendas: Recoleta 15,8 %, Lo Barnechea 16,6 %, Independencia 27,0 %, Santiago 30,5 %, Conchalí 32,6 %.

**Gobierno actual (desde marzo de 2026):** meta de 400.000 soluciones habitacionales en el período [V, DIPRES `articles-431283`]. Avance: 13.957 al 30-06-2026 (3,5 %) según Déficit Cero; ritmo necesario, 8.333 al mes [V, parte interesada].

## 6. Indicadores comunales para la RM

Archivo: `datos/vivienda/estadisticas/derivados/indicadores_vivienda_rm_comunal.csv` (52 comunas, 42 columnas). Script: `scripts/04_indicadores_rm.py`. Llave: `cut` (código comunal), se une directo con `datos/poblacion/limites_censo2024.gpkg`.

### Método

| Indicador | Fórmula | Fuente | Advertencia |
|---|---|---|---|
| `i1_deficit_pct_hogares` | Déficit cuantitativo ÷ hogares | Censo 2024, metodología completa (MINVU) | Cifra corregida del 4-12-2025 |
| `i2_ds49_benef_anual_por_1000_hog_rsh40` | Promedio anual de beneficiados DS 49 2021-2025 por cada 1.000 hogares RSH del tramo 0-40 % | MINVU + MDSF | Comuna de postulación. El RSH sobrecuenta hogares |
| `i3_anios_para_cubrir_deficit_ritmo_ds49` | Déficit ÷ beneficiados DS 49 por año (2021-2025) | MINVU | No es predicción: el déficit no es estático y hay otros programas. Sirve para comparar comunas |
| `i4_ds01_tasa_seleccion_2021_2025_pct` | Seleccionados ÷ postulantes DS 1 | MINVU | Un postulante puede postular varios años |
| `i5_ds01_tasa_pago_cohortes_2015_2020_pct` | Pagados ÷ seleccionados, cohortes ya vencidas | MINVU | `i5b` es la tasa de renuncia |
| `i6_ds52_tasa_uso_cohortes_2019_2023_pct` | Pagados ÷ seleccionadas | MINVU | Comunas chicas con pocos casos |
| `i7_hog_hacinados_rsh_pct` | Hogares hacinados ÷ hogares, ambos del RSH | MDSF | — |
| `i8_subsidios_sin_usar_estimados` | (Seleccionados − pagados) DS 1 2015-2020 + DS 52 2019-2023 | MINVU | Cota: incluye algunos aún vigentes del DS 52 2023 |
| `i9_peh_pct_terminadas_sobre_meta` | Viviendas terminadas ÷ meta comunal del Plan de Emergencia | MINVU, informe de cierre | Comuna donde se construye |
| `indice_brecha_0_100` | Promedio de los rangos percentiles de i1, i3, i5 (invertido), i6 (invertido) e i7 | — | Ponderación pareja, arbitraria. Ordena, no mide |

También trae: componentes del déficit, déficit cualitativo, hogares RSH por tramo, campamentos 2026 (catastro MINVU), viviendas en proyectos DS 49 y DS 19 ubicados en la comuna.

Totales RM de control [V]: déficit 238.934; hogares censo 2.599.621; beneficiados DS 49 2021-2025 42.472; 197 campamentos con 16.799 hogares; meta del Plan 81.155 y 67.006 terminadas.

### Las 15 comunas con mayor brecha

| # | Comuna | Déficit | % hogares | Hogares RSH 0-40 % | DS 49 2021-25 | DS 49/año por 1.000 | Años al ritmo DS 49 | % pago DS 1 | % uso DS 52 | % hacinados RSH | Hogares en campamentos | % meta PEH | Índice |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Recoleta | 9.140 | 16,4 | 47.026 | 307 | 1,3 | 149 | 60,4 | 31,7 | 10,1 | 13 | 15,8 | 79,2 |
| 2 | San Ramón | 4.861 | 19,5 | 29.006 | 380 | 2,6 | 64 | 57,7 | 33,9 | 10,5 | 0 | 44,0 | 77,3 |
| 3 | Conchalí | 6.478 | 15,9 | 35.428 | 191 | 1,1 | 170 | 61,0 | 32,7 | 8,7 | 41 | 32,6 | 72,7 |
| 4 | Lo Espejo | 4.178 | 15,3 | 31.331 | 272 | 1,7 | 77 | 67,8 | 29,4 | 11,5 | 95 | 67,5 | 72,3 |
| 5 | Lo Prado | 4.241 | 13,3 | 29.229 | 170 | 1,2 | 125 | 63,6 | 32,9 | 9,8 | 0 | 55,5 | 70,2 |
| 6 | María Pinto | 265 | 5,0 | 4.673 | 14 | 0,6 | 95 | 57,6 | 22,2 | 10,3 | 0 | 20,7 | 69,2 |
| 7 | Cerro Navia | 6.329 | 15,1 | 44.331 | 1.869 | 8,4 | 17 | 61,2 | 31,9 | 10,2 | 845 | 79,3 | 66,7 |
| 8 | Independencia | 7.502 | 16,5 | 29.426 | 211 | 1,4 | 178 | 62,8 | 41,9 | 9,4 | 0 | 27,0 | 65,8 |
| 9 | Estación Central | 12.348 | 18,2 | 46.283 | 429 | 1,9 | 144 | 63,5 | 39,8 | 9,3 | 177 | 33,4 | 65,4 |
| 10 | Pedro Aguirre Cerda | 4.527 | 14,0 | 31.476 | 421 | 2,7 | 54 | 59,7 | 37,1 | 9,6 | 0 | 50,0 | 64,4 |
| 11 | Pirque | 595 | 6,5 | 6.581 | 204 | 6,2 | 15 | 48,0 | 24,0 | 9,3 | 30 | 16,9 | 62,9 |
| 12 | San Pedro | 287 | 7,2 | 3.581 | 8 | 0,5 | 179 | 73,7 | 25,0 | 9,8 | 42 | 25,0 | 62,7 |
| 13 | Alhué | 164 | 5,9 | 2.455 | 1 | 0,1 | 820 | 57,9 | 11,1 | 6,8 | 0 | 0,8 | 61,9 |
| 14 | Huechuraba | 3.707 | 11,6 | 20.834 | 1.355 | 13,0 | 14 | 56,4 | 29,9 | 8,6 | 245 | 157,8 | 61,5 |
| 15 | Las Condes | 3.939 | 3,4 | 23.331 | 45 | 0,4 | 438 | 20,6 | 26,9 | 3,3 | 0 | 17,7 | 58,1 |

RM completa como referencia: 28 años al ritmo DS 49; 4,9 subsidios DS 49 al año por cada 1.000 hogares del tramo 0-40 %.

### Qué comunas quedan peor

- **Pericentro norte y poniente: mucho déficit, casi ningún subsidio.** Recoleta, Conchalí, Independencia, Estación Central, Lo Prado y Lo Espejo suman 43.887 hogares en déficit y recibieron 1.580 subsidios DS 49 en cinco años. La RM promedia 4,9 por 1.000 hogares vulnerables; ellas, entre 1,1 y 1,9. Son comunas sin suelo para proyectos: el subsidio no llega porque no hay dónde construir, y las familias terminan postulando a proyectos en otra comuna.
- **Mayor déficit absoluto:** Santiago 25.968, Puente Alto 12.480, Estación Central 12.348, Maipú 10.724, La Florida 10.406, Recoleta 9.140.
- **Mayor déficit relativo:** San Ramón 19,5 %, Estación Central 18,2 %, Independencia 16,5 %, Recoleta 16,4 %, Conchalí 15,9 %.
- **Dónde más se pierde el subsidio DS 1 ya ganado** (comunas con 300 o más seleccionados): Las Condes 20,6 % de pago, Ñuñoa 40,8 %, Macul 51,9 %, Peñalolén 52,5 %, La Florida 56,1 %, Maipú 58,3 %. Patrón: comunas caras, donde el subsidio no alcanza para comprar cerca.
- **Dónde menos se usa el subsidio de arriendo** (100 o más seleccionadas): Lampa 27,1 %, San Joaquín 28,7 %, Lo Espejo 29,4 %, Huechuraba 29,9 %, La Granja 31,2 %, Recoleta 31,7 %, Cerro Navia 31,9 %.
- **Más subsidios ganados y no usados, en número:** Maipú 2.042, Puente Alto 1.978, La Florida 1.708, Santiago 1.608, San Bernardo 1.066. RM: 23.793.
- **Campamentos:** Lampa 2.886 hogares, Colina 2.004, Cerrillos 2.002, Puente Alto 2.000, San Bernardo 1.095, Maipú 1.077.
- **Plan de Emergencia más atrasado** (metas sobre 1.000 viviendas): Recoleta 15,8 %, Lo Barnechea 16,6 %, Independencia 27,0 %, Santiago 30,5 %, Conchalí 32,6 %.
- **Dónde sí llegan los subsidios DS 49:** La Pintana 4.534, San Bernardo 4.043, Pudahuel 3.699, San Joaquín 2.400. La vivienda social nueva sigue yéndose a la periferia sur y poniente.

Límites del índice: mezcla comunas ricas (Las Condes, Pirque) con populares porque la tasa de pago del DS 1 pesa igual que el déficit. Para el mapa del pitch conviene mostrar `i1` e `i2` juntos, no el índice.

## 7. Lo que no se pudo confirmar

- **Subsidios vigentes sin aplicar, caducados y vencidos como serie oficial.** No existe publicada. Lo más cercano: "renunciados" del DS 1 y la evaluación DIPRES 2019 del DS 52 (26,7 % caducados).
- **Tasa de pago por cohorte del DS 49 y del DS 19.** No se publica.
- **Postulantes y seleccionados por llamado.** Solo por año.
- **Años de espera totales.** No hay medición administrativa; solo testimonios.
- **Si la caída de subsidios otorgados en 2026 (26.626 a octubre) es real o rezago de carga.** La planilla dice "publicado el 31-10-2026". El presupuesto reducido apunta a que es real en buena parte.
- **Ley de Presupuestos 2027 promulgada para el MINVU:** monto final y número de ley. El sitio de la Cámara bloquea la lectura automática.
- **Decreto de rebaja presupuestaria 2026:** número y monto. Solo la diferencia entre presupuesto inicial y vigente.
- **Deuda actual del MINVU con constructoras.** Sin cifra oficial 2026.
- **Cambio de ministro de Vivienda a inicios de diciembre de 2026.** Un subagente lo reportó como leído en radio.uchile.cl; una segunda búsqueda no lo confirmó. Tratar como [R] y verificar antes de mencionarlo.
- **Índice de acceso a la vivienda de la CChC posterior a noviembre de 2024** y el **Balance de Vivienda 2025 nacional completo** (solo se leyó una presentación regional).
- **Contraloría y Biblioteca del Congreso:** no se encontró auditoría ni asesoría parlamentaria con cifras de subsidios sin aplicar.
- **Fichas de monitoreo de programas sociales 2024-2025:** el sitio no respondió.
- **Estadísticas de consultas a la OIRS o a MINVU Aló:** no publicadas.
- **Encuestas sobre por qué las familias no postulan:** no se encontraron. La evidencia de barreras de información se limita al DS 52.
- **Carga de arriendo, allegamiento y tenencia por comuna:** solo región (Casen) o componentes del déficit censal.
- **Catastro de campamentos de TECHO y cifras comunales de Déficit Cero en formato de datos:** solo PDF; la plataforma `planlocaldeficitcero.cl` no se exploró.
- Las cifras de las secciones 2.2, 3 (terceros) y 5 las leyeron dos subagentes en los documentos originales; se revisó por muestreo contra los textos descargados (unas 20 cifras buscadas en el texto, todas encontradas), no una por una.
