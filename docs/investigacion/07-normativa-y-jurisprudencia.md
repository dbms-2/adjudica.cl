# 07 · Normativa y jurisprudencia de subsidios habitacionales (corpus para el RAG)

Fecha: 6 de diciembre de 2026. Datos en `datos/vivienda/normativa/` (226 MB, con `FUENTES.md`). Scripts reproducibles en `datos/vivienda/normativa/scripts/`.

Marcas: **[V]** verificado leyendo la fuente descargada · **[R]** solo resumen de buscador · **[I]** inferido.

## 1. Resumen

| Bloque | Qué quedó | Fuente | Costo |
|---|---|---|---|
| Normas vigentes | **49 leyes y decretos** + **64 resoluciones** (llamados 2025-2026 y complementarias). 2.291 registros por artículo, 3,5 millones de caracteres. XML oficial + JSONL listo para RAG | Biblioteca del Congreso (Ley Chile), sin llave | Gratis |
| Contraloría | **6.076 dictámenes** en el índice (metadatos y materia); **2.717 con texto completo** (todos de 2000 en adelante) | Croma | 5.407 créditos |
| Corte Suprema | **672 fallos** en el índice; **472 con texto** (500 pedidos, 28 vinieron vacíos) | Croma | 545 créditos |
| Ley Chile vía Croma | 30 búsquedas para detectar normas recientes | Croma | 30 créditos |

**Créditos Croma gastados por este frente: 5.982** de un tope de 12.000. **Saldo de la llave al terminar: 14.072** (cabecera `x-ratelimit-remaining`, 6-dic-2026; otros frentes también gastan de la misma llave). [V]

Lo que cambia la decisión del equipo:

1. **El corpus normativo completo es gratis y ya está troceado por artículo.** No hace falta Croma para las normas: el XML de la BCN trae fecha de versión por artículo y enlace oficial por artículo (`idParte`). Sirve para citar con precisión en la demo. [V]
2. **La normativa cambió hace seis semanas.** El DS 65 de 2026 (D.O. 22-oct-2026) creó un **tramo 4** en el DS 1 y dispuso que la calificación socioeconómica se consulta **en línea al momento de postular**. Un asistente que responda con material de 2025 queda mal. El XML de la BCN ya trae el texto refundido al 22-oct-2026. [V]
3. **Los llamados vigentes están en resoluciones exentas, no en los decretos.** Bajamos 44 resoluciones de 2026 (segundo llamado nacional DS 1, llamados DS 49, arriendo, mejoramiento). Ahí están fechas, cupos y requisitos concretos que una familia pregunta. [V]
4. **Contraloría publica poco sobre subsidios a personas.** De 2.717 textos, solo unos 320 mencionan "subsidio habitacional" y cerca de 130 (desde 2010) lo tratan de fondo. Alcanza para un módulo "qué pasa si…" con 15 a 20 criterios citables, no para un buscador masivo de jurisprudencia. [V]
5. **Croma no trae texto de dictámenes anteriores a 2000** (solo ficha con materia). Se gastaron unos 2.260 créditos en fichas sin texto antes de detectarlo. La materia de esos dictámenes antiguos sí es un resumen doctrinal útil y quedó en el índice. [V]
6. **Los textos de dictámenes y fallos traen nombres de personas** (reclamantes, recurrentes). No mostrarlos crudos en la demo; citar por número y enlace. Los índices CSV no llevan nombres. [V]

## 2. Tabla de normas (texto vigente bajado de la BCN)

"Versión vigente" es la fecha de la última versión del texto que publica la BCN, es decir, la fecha de su última modificación incorporada. Todas se bajaron el 6-dic-2026 de `https://www.leychile.cl/Consulta/obtxml?opt=7&idNorma=<id>`. Número de artículos contado en el XML (incluye transitorios). [V]

| Norma | Qué regula | Publicación | Versión vigente | Estado | Artículos | Enlace |
|---|---|---|---|---|---|---|
| DS 49 de 2011 | Fondo Solidario de Elección de Vivienda: subsidio sin deuda para familias vulnerables (compra, construcción, sitio propio) | 2012-04-26 | 2024-04-08 | vigente | 86 | [1039424](https://www.bcn.cl/leychile/navegar?idNorma=1039424) |
| DS 1 de 2011 | Sistema Integrado de Subsidio Habitacional: sectores medios, tramos 1 a 4, compra o construcción con ahorro y crédito | 2011-06-06 | 2026-10-22 | vigente | 84 | [1026260](https://www.bcn.cl/leychile/navegar?idNorma=1026260) |
| DS 19 de 2016 | Programa de Integración Social y Territorial: proyectos con familias vulnerables y medias | 2016-07-14 | 2025-12-20 | vigente | 41 | [1092547](https://www.bcn.cl/leychile/navegar?idNorma=1092547) |
| DS 52 de 2013 | Subsidio de arriendo de vivienda | 2013-11-22 | 2020-01-08 | vigente | 57 | [1056499](https://www.bcn.cl/leychile/navegar?idNorma=1056499) |
| DS 10 de 2015 | Programa de Habitabilidad Rural | 2015-10-21 | 2017-06-21 | vigente | 77 | [1082987](https://www.bcn.cl/leychile/navegar?idNorma=1082987) |
| DS 27 de 2016 | Mejoramiento de viviendas y barrios (reparación, ampliación, condominios) | 2018-02-10 | 2025-01-25 | vigente | 105 | [1114960](https://www.bcn.cl/leychile/navegar?idNorma=1114960) |
| DS 255 de 2006 | Protección del Patrimonio Familiar (antecesor del DS 27) | 2007-01-25 | 2010-04-01 | vigente | 58 | [257828](https://www.bcn.cl/leychile/navegar?idNorma=257828) |
| DS 120 de 1995 | Reglamento del leasing habitacional (Ley 19.281) | 1995-12-15 | 2023-05-11 | vigente | 46 | [9581](https://www.bcn.cl/leychile/navegar?idNorma=9581) |
| DS 174 de 2005 | Fondo Solidario de Vivienda (antecesor del DS 49) | 2006-02-09 | 2024-06-06 | vigente | 100 | [247299](https://www.bcn.cl/leychile/navegar?idNorma=247299) |
| DS 44 de 1988 | Sistema General Unificado de Subsidio (histórico) | 1988-04-09 | 2004-03-19 | **derogada** | 65 | [8130](https://www.bcn.cl/leychile/navegar?idNorma=8130) |
| DS 332 de 2000 | Atención habitacional en situaciones de emergencia (damnificados) | 2001-02-08 | 2026-03-12 | vigente | 4 | [181530](https://www.bcn.cl/leychile/navegar?idNorma=181530) |
| DS 61 de 2015 | Convivientes civiles en programas habitacionales | 2016-03-21 | 2016-03-21 | vigente | 2 | [1088573](https://www.bcn.cl/leychile/navegar?idNorma=1088573) |
| DS 10 de 2024 | Beneficios para deudores habitacionales | 2024-10-17 | 2025-08-26 | vigente | 8 | [1207544](https://www.bcn.cl/leychile/navegar?idNorma=1207544) |
| DS 355 de 1976 | Reglamento orgánico de los SERVIU | 1977-02-04 | 2018-08-21 | vigente | 78 | [12617](https://www.bcn.cl/leychile/navegar?idNorma=12617) |
| DS 22 de 2015 | Reglamento del Registro Social de Hogares (Desarrollo Social) | 2015-11-20 | 2021-07-10 | vigente | 59 | [1084161](https://www.bcn.cl/leychile/navegar?idNorma=1084161) |
| DS 7 de 2023 | Reglamento de la Ley 21.442 de copropiedad | 2025-01-09 | 2025-01-09 | vigente | 51 | [1210089](https://www.bcn.cl/leychile/navegar?idNorma=1210089) |
| DS 58 de 1997 | Texto refundido Ley 19.418: juntas de vecinos y organizaciones comunitarias (los comités de vivienda se constituyen aquí) | 1997-03-20 | 2022-09-02 | vigente | 61 | [70040](https://www.bcn.cl/leychile/navegar?idNorma=70040) |
| DFL 2 de 1959 | Plan habitacional: viviendas económicas (DFL 2) | 1959-07-31 | 1959-07-31 | vigente | 104 | [3483](https://www.bcn.cl/leychile/navegar?idNorma=3483) |
| Ley 21450 | Integración social, gestión de suelo y Plan de Emergencia Habitacional | 2022-05-27 | 2025-12-31 | vigente | 33 | [1176603](https://www.bcn.cl/leychile/navegar?idNorma=1176603) |
| Ley 20898 | Regularización simplificada de viviendas de autoconstrucción | 2016-02-04 | 2025-03-01 | vigente | 17 | [1087285](https://www.bcn.cl/leychile/navegar?idNorma=1087285) |
| Ley 19537 | Copropiedad inmobiliaria (antigua) | 1997-12-16 | 2015-05-30 | **derogada** | 59 | [81505](https://www.bcn.cl/leychile/navegar?idNorma=81505) |
| Ley 21442 | Nueva ley de copropiedad inmobiliaria | 2022-04-13 | 2026-09-23 | vigente | 116 | [1174663](https://www.bcn.cl/leychile/navegar?idNorma=1174663) |
| Ley 16741 | Saneamiento de títulos y urbanización de poblaciones en situación irregular | 1968-04-08 | 2025-04-26 | vigente | 74 | [28648](https://www.bcn.cl/leychile/navegar?idNorma=28648) |
| Ley 17635 | Cobro ejecutivo de créditos de vivienda (SERVIU) | 1972-04-08 | 2014-03-14 | vigente | 32 | [29171](https://www.bcn.cl/leychile/navegar?idNorma=29171) |
| DL 2695 de 1979 | Regularización de la posesión de la pequeña propiedad raíz | 1979-07-21 | 2025-04-21 | vigente | 46 | [6982](https://www.bcn.cl/leychile/navegar?idNorma=6982) |
| Ley 20530 | Crea el Ministerio de Desarrollo Social (base legal del RSH) | 2011-10-13 | 2026-08-14 | vigente | 45 | [1030861](https://www.bcn.cl/leychile/navegar?idNorma=1030861) |
| Ley 20379 | Sistema Intersectorial de Protección Social (art. 5: instrumento de caracterización socioeconómica) | 2009-09-12 | 2022-03-15 | vigente | 15 | [1006044](https://www.bcn.cl/leychile/navegar?idNorma=1006044) |
| Ley 16391 | Crea el Ministerio de Vivienda y Urbanismo | 1965-12-16 | 2026-02-16 | vigente | 79 | [28433](https://www.bcn.cl/leychile/navegar?idNorma=28433) |
| DL 1305 de 1976 | Reestructura y regionaliza el MINVU; crea los SERVIU | 1976-02-19 | 2026-02-16 | vigente | 55 | [6564](https://www.bcn.cl/leychile/navegar?idNorma=6564) |
| Ley 20234 | Saneamiento y regularización de loteos | 2008-01-05 | 2025-04-26 | vigente | 17 | [268116](https://www.bcn.cl/leychile/navegar?idNorma=268116) |
| Ley 19281 | Arrendamiento de viviendas con promesa de compraventa (leasing habitacional) | 1993-12-27 | 2025-05-29 | vigente | 75 | [30648](https://www.bcn.cl/leychile/navegar?idNorma=30648) |
| Ley 19880 | Procedimiento administrativo: plazos, recursos de reposición y jerárquico, invalidación | 2003-05-29 | 2026-10-17 | vigente | 73 | [210676](https://www.bcn.cl/leychile/navegar?idNorma=210676) |
| Ley 20285 | Transparencia y acceso a la información pública | 2008-08-20 | 2025-07-11 | vigente | 64 | [276363](https://www.bcn.cl/leychile/navegar?idNorma=276363) |
| Ley 21558 | Adecua normas al Plan de Emergencia Habitacional | 2023-04-25 | 2023-04-25 | vigente | 9 | [1191531](https://www.bcn.cl/leychile/navegar?idNorma=1191531) |
| Ley 21741 | Fenómenos urbanos consolidados (modifica leyes 16.741 y 20.234) | 2025-04-26 | 2025-04-26 | vigente | 10 | [1212763](https://www.bcn.cl/leychile/navegar?idNorma=1212763) |
| Ley 21748 | Subsidio a la tasa de interés hipotecaria para viviendas nuevas | 2025-05-29 | 2026-08-17 | vigente | 8 | [1213759](https://www.bcn.cl/leychile/navegar?idNorma=1213759) |
| Ley 21798 | Prorroga el Plan de Emergencia Habitacional hasta 2029 | 2025-12-31 | 2025-12-31 | vigente | 2 | [1219906](https://www.bcn.cl/leychile/navegar?idNorma=1219906) |
| Ley 21836 | Extiende y amplía la Ley 21.748 | 2026-08-17 | 2026-08-17 | vigente | 5 | [1227071](https://www.bcn.cl/leychile/navegar?idNorma=1227071) |
| Ley 21725 | Amplía plazos de la Ley 20.898 | 2025-03-01 | 2025-03-01 | vigente | 1 | [1211463](https://www.bcn.cl/leychile/navegar?idNorma=1211463) |
| Ley 21850 | Reconstrucción nacional y desarrollo económico y social | 2026-10-17 | 2026-10-17 | vigente | 58 | [1229250](https://www.bcn.cl/leychile/navegar?idNorma=1229250) |
| DS 6 de 2024 | Modifica DS 1 y DS 49 | 2024-04-08 | 2024-04-08 | vigente | 2 | [1202441](https://www.bcn.cl/leychile/navegar?idNorma=1202441) |
| DS 15 de 2024 | Modifica DS 1 y DS 19 | 2024-07-09 | 2024-07-09 | vigente | 2 | [1204797](https://www.bcn.cl/leychile/navegar?idNorma=1204797) |
| DS 51 de 2022 | Modifica DS 174 | 2024-06-06 | 2024-06-06 | vigente | 1 | [1204056](https://www.bcn.cl/leychile/navegar?idNorma=1204056) |
| DS 36 de 2024 | Modifica DS 27 (dos nuevos…) | 2025-01-25 | 2025-01-25 | vigente | 1 | [1210610](https://www.bcn.cl/leychile/navegar?idNorma=1210610) |
| DS 34 de 2024 | Modifica DS 332 | 2025-02-13 | 2025-02-13 | vigente | 1 | [1211088](https://www.bcn.cl/leychile/navegar?idNorma=1211088) |
| DS 42 de 2024 | Modifica DS 10 de 2024 (deudores) | 2025-08-26 | 2025-08-26 | vigente | 1 | [1216076](https://www.bcn.cl/leychile/navegar?idNorma=1216076) |
| DS 9 de 2025 | Modifica DS 1 y DS 19 (transitorios) | 2025-12-20 | 2025-12-20 | vigente | 2 | [1219665](https://www.bcn.cl/leychile/navegar?idNorma=1219665) |
| DS 8 de 2026 | Modifica DS 332 (incendios 2026) | 2026-03-12 | 2026-03-12 | vigente | 1 | [1222250](https://www.bcn.cl/leychile/navegar?idNorma=1222250) |
| DS 65 de 2026 | Modifica DS 1: crea tramo 4; RSH en línea | 2026-10-22 | 2026-10-22 | vigente | 2 | [1229339](https://www.bcn.cl/leychile/navegar?idNorma=1229339) |

Notas a la tabla:

- **DS 49 de 2011**: es el reglamento del subsidio sin deuda para familias vulnerables. Última versión de la BCN: 8-abr-2024 (DS 6 de 2024). [V]
- **DS 1 de 2011**: última versión 22-oct-2026 por el **DS 65 de 2026**, que agrega el tramo 4 ("tramos 2, 3 y 4"; "tramo 2, tramo 3 o tramo 4") y reemplaza la letra j) del artículo 16: el postulante "debe contar con el instrumento de caracterización socioeconómica y pertenecer a alguno de los porcentajes de vulnerabilidad de la población nacional definidos para cada tramo, cuando corresponda, lo que será consultado en línea al momento de la postulación". [V] `bcn/jsonl/ds_65_2026_modifica_ds1.jsonl`
- **DS 9 de 2025** (D.O. 20-dic-2025): en el DS 1 y el DS 19 cambia la condición transitoria "Siempre que el subsidio sea presentado a cobro hasta el 31 de diciembre de 2025" por "Siempre que la respectiva escritura de compraventa sea de fecha igual o anterior al 31 de diciembre de 2025". [V]
- **Ley 21.798** (D.O. 31-dic-2025): prorroga el Plan de Emergencia Habitacional de la Ley 21.450; sustituye "31 de diciembre de 2025" por "31 de diciembre de 2029" y obliga al MINVU a informar trimestralmente al Congreso viviendas terminadas, en construcción y gasto, por región. [V]
- **DS 8 de 2026** (D.O. 12-mar-2026): extiende el régimen de emergencia del DS 332 a los incendios de 2026 en Ñuble y en Concepción, Penco y Tomé. [V]
- **DS 255 de 2006** (Protección del Patrimonio Familiar): la BCN lo muestra no derogado, con última versión de 2010. En la práctica lo reemplazó el DS 27 de 2016 para llamados nuevos. [I] No confirmé con una fuente del MINVU si aún se hacen llamados por DS 255.
- **DS 174 de 2005** (Fondo Solidario de Vivienda): no derogado en la BCN y modificado el 6-jun-2024 (DS 51). Antecesor del DS 49; sigue rigiendo proyectos antiguos. [I]
- **DS 44 de 1988** y **Ley 19.537**: derogados. Se bajaron porque los dictámenes antiguos los citan. [V]
- **DS 120 de 1995**: vigente; reglamenta el leasing habitacional de la Ley 19.281. Última versión 11-may-2023. [V]
- **Ley 17.635**: es de cobro ejecutivo de créditos de vivienda, no de regularización. La regularización está en el **DL 2.695**, la **Ley 16.741**, la **Ley 20.234** (loteos) y la **Ley 20.898** (autoconstrucción; plazo ampliado por la Ley 21.725 de 1-mar-2025). [V]
- **Registro Social de Hogares**: el reglamento es el DS 22 de 2015 del Ministerio de Desarrollo Social (última versión 10-jul-2021). El cálculo de la calificación socioeconómica está en la **Resolución Exenta 82 de 2023** de la Subsecretaría de Evaluación Social, también bajada. [V]

### 2.1 Resoluciones bajadas (llamados y reglas operativas)

64 resoluciones, 44 publicadas en 2026. Se excluyeron a propósito las que aprueban nóminas de seleccionados u otorgan subsidios a personas (traen nombres). Lista completa en `bcn/indice_normas.csv`. Las más útiles para una familia:

| Resolución | Publicación | Título (recortado) | Enlace |
|---|---|---|---|
| Resolución 1650 EXENTA | 2026-10-29 | Llama a postulación al segundo llamado nacional 2026 del sistema integrado de subsidio habitacional regulado por el ds nº 1 (v. y u.), de 2011, en las modalidades de adqu | [1229515](https://www.bcn.cl/leychile/navegar?idNorma=1229515) |
| Resolución 1649 EXENTA | 2026-10-29 | Llama a postulación nacional en condiciones especiales 2026 del sistema integrado de subsidio habitacional regulado por el ds n° 1 (v. y u.), de 2011, en la modalidad de  | [1229511](https://www.bcn.cl/leychile/navegar?idNorma=1229511) |
| Resolución 669 EXENTA | 2026-05-15 | Llama a postulación al primer llamado nacional 2026 del sistema integrado de subsidio habitacional regulado por el ds n° 1 (v. y u.), de 2011, en las modalidades de adqui | [1224123](https://www.bcn.cl/leychile/navegar?idNorma=1224123) |
| Resolución 809 EXENTA | 2026-06-05 | Llama a postulación nacional del programa de subsidio de arriendo de vivienda, regulado por el ds nº 52 (v. y u.), de 2013, fija el número de personas a seleccionar por r | [1224787](https://www.bcn.cl/leychile/navegar?idNorma=1224787) |
| Resolución 808 EXENTA | 2026-06-05 | Llama a postulación en condiciones especiales del programa de subsidio de arriendo de vivienda, regulado por el ds n° 52 (v. y u.), de 2013, y fija la cantidad de recurso | [1224786](https://www.bcn.cl/leychile/navegar?idNorma=1224786) |
| Resolución 1729 EXENTA | 2026-11-17 | Llama a postulación nacional en condiciones especiales para el otorgamiento de subsidios correspondientes al capítulo segundo: “proyectos para la vivienda”, en modalidad  | [1230356](https://www.bcn.cl/leychile/navegar?idNorma=1230356) |
| Resolución 1258 EXENTA | 2026-08-18 | Llama a proceso de selección en condiciones especiales para el otorgamiento de subsidios del programa habitacional fondo solidario de elección de vivienda, regulado por e | [1227208](https://www.bcn.cl/leychile/navegar?idNorma=1227208) |
| Resolución 1150 EXENTA | 2026-08-07 | Llama a proceso de selección en condiciones especiales para el otorgamiento de subsidios del programa habitacional fondo solidario de elección de vivienda, regulado por e | [1226819](https://www.bcn.cl/leychile/navegar?idNorma=1226819) |
| Resolución 428 EXENTA | 2026-04-14 | Llama a grupos organizados a proceso de selección en condiciones especiales para el otorgamiento de subsidios del programa habitacional fondo solidario de elección de viv | [1223093](https://www.bcn.cl/leychile/navegar?idNorma=1223093) |
| Resolución 479 EXENTA | 2026-03-27 | Llamado a proceso de selección en condiciones especiales para proyectos del programa fondo solidario de elección de vivienda, regulado por el ds nº 49 (v. y u.), de 2011  | [1222714](https://www.bcn.cl/leychile/navegar?idNorma=1222714) |
| Resolución 1029 EXENTA | 2026-10-27 | Llama a postulación para el desarrollo de proyectos del programa de mejoramiento de viviendas y barrios, regulado por el ds n° 27 (v. y u.), de 2016, capítulos primero y  | [1229424](https://www.bcn.cl/leychile/navegar?idNorma=1229424) |
| Resolución 1029 EXENTA | 2026-07-21 | Llama a proceso de selección en condiciones especiales para el otorgamiento de subsidios habitacionales del título i, con proyecto desarrollado, del programa de habitabil | [1226205](https://www.bcn.cl/leychile/navegar?idNorma=1226205) |
| Resolución 982 EXENTA | 2026-11-23 | Llámase a postulación 2026 en condiciones especiales para el desarrollo de proyectos del programa de mejoramiento de viviendas y barrios, capítulo tercero, proyectos para | [1230537](https://www.bcn.cl/leychile/navegar?idNorma=1230537) |
| Resolución 237 EXENTA | 2026-02-19 | Establece condiciones, criterios, requisitos y restricciones especiales para llamados a postulación con proyecto de asociación territorial, del título i, del programa de  | [1221623](https://www.bcn.cl/leychile/navegar?idNorma=1221623) |
| Resolución 632 EXENTA | 2026-05-19 | Aprueba condiciones para el otorgamiento de préstamos por parte de los servicios de vivienda y urbanización, de conformidad a lo dispuesto en la glosa 06, asociada al sub | [1224306](https://www.bcn.cl/leychile/navegar?idNorma=1224306) |
| Resolución 513 EXENTA | 2023-03-03 | Regula sistema electrónico de inscripción y selección de familias, en cupos de vivienda destinados a familias vulnerables, en proyectos aprobados mediante el programa de  | [1189833](https://www.bcn.cl/leychile/navegar?idNorma=1189833) |
| Resolución 993 EXENTA | 2026-07-14 | Modifica resolución nº 513 exenta (v. y u.), de 2023, que regula sistema electrónico de inscripción y selección de familias, en cupos de vivienda destinados a familias vu | [1225982](https://www.bcn.cl/leychile/navegar?idNorma=1225982) |
| Resolución 82 EXENTA | 2023-11-16 | Determina procedimiento y metodología de cálculo de la calificación socioeconómica, del sistema de apoyo a la selección de usuarios de prestaciones sociales, y deroga res | [1198044](https://www.bcn.cl/leychile/navegar?idNorma=1198044) |

Límite: el buscador público de la BCN entrega 40 resultados por consulta; se hicieron 61 consultas. **No es el universo completo de llamados 2026**; faltan con seguridad llamados regionales. [V]

## 3. Los 15 criterios de Contraloría más útiles para una familia

Cada cita se verificó como subcadena exacta del texto descargado (`scripts/informe.py` falla si una cita de `scripts/criterios.json` no aparece). Los dictámenes resuelven casos concretos; el asistente debe presentarlos como "así resolvió Contraloría un caso parecido", no como garantía. Varios aplican el DS 174 o versiones antiguas del DS 1 y DS 49: se indica la norma vigente equivalente cuando la encontré.

**1. Si vence el certificado de subsidio (DS 1), se puede pedir por una vez un nuevo plazo de hasta 180 días**

- Dictamen **E166011 de 2021**, 2021-12-16. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/E166011N21/html
- Qué resolvió: Un beneficiario de construcción en sitio propio no alcanzó a cobrar dentro de los 60 meses. Contraloría concluyó que le era aplicable el inciso tercero del artículo 36, que permite pedir un nuevo plazo si la recepción definitiva se ingresó a la municipalidad antes del vencimiento.
- Cita: "al certificado de subsidio habitacional de que se trata le resulta aplicable el inciso tercero del referido artículo 36 del indicado reglamento, que permite solicitar un nuevo plazo de vigencia de hasta 180 días"
- Norma hoy: DS 1 de 2011, art. 36: el certificado puede cobrarse hasta 18 meses después del término de su vigencia y luego pedirse un nuevo plazo al SERVIU. [V] En el DS 49 la vigencia es de 21 meses (art. 28) y se prorroga automáticamente 12 meses si la familia está asociada a un proyecto con obras iniciadas (art. 64). [V]

**2. Si el subsidio no se cobró por demora del propio Estado, no se le puede cargar a la familia**

- Dictamen **6.860 de 2020**, 2020-03-25. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/006860N20/html
- Qué resolvió: El certificado no pudo cobrarse por inactividad del organismo público. Contraloría ordenó regularizar a la brevedad y terminar la investigación sumaria.
- Cita: "no procede que el COB requiera al recurrente la sustitución ni la regularización del monto que no pudo ser cobrado por dilación o inactividad de la Administración"
- Norma hoy: "COB" es la sigla que usa el dictamen para el organismo involucrado; no la desarrollé. [V]

**3. Prórroga del certificado: la pide el SERVIU a la SEREMI, y el Ministro puede dar una nueva en casos calificados**

- Dictamen **6.147 de 2016**, 2016-01-25. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/006147N16/html
- Qué resolvió: Subsidio de Protección del Patrimonio Familiar (DS 255) por vencer. Contraloría exigió al SERVIU Metropolitano informar en 5 días que presentó la solicitud de prórroga.
- Cita: "en casos calificados, si las disponibilidades presupuestarias lo permiten, el Ministro de Vivienda y Urbanismo podrá, mediante resoluciones fundadas, otorgar una nueva prórroga o un nuevo plazo de vigencia al Certificado de Subsidio"
- Norma hoy: Regla del DS 255 de 2006, art. 38. Para llamados nuevos rige el DS 27 de 2016; no verifiqué su artículo equivalente.

**4. Casarse después de obtener el subsidio no es causal para negar el pago**

- Dictamen **41.576 de 2015**, 2015-05-26. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/041576N15/html
- Qué resolvió: El SERVIU se negó a pagar porque los beneficiarios se casaron entre sí después del otorgamiento. Contraloría ordenó pagar si se cumplen los demás requisitos.
- Cita: "la sola circunstancia de que hubieren celebrado su matrimonio después del otorgamiento del beneficio de que se trata, no constituye, a la luz de lo preceptuado en el ordenamiento aplicable, una causal para denegar el pago del certificado requerido"
- Norma hoy: Mismo criterio en el dictamen 1.079 de 2012. [V, por materia]

**5. Las causales para no pagar un subsidio son taxativas; tener más de un sitio no impide por sí solo postular**

- Dictamen **OF85409 de 2026**, 2026-05-04. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/OF85409N26/html
- Qué resolvió: Oficio de mayo de 2026: el SERVIU del Biobío debe pagar un certificado de construcción en sitio propio. Si el servicio quiere otra causal de no pago, debe pedir al MINVU que cambie el reglamento.
- Cita: "la circunstancia de ser propietario de más de un sitio no constituye por sí solo un impedimento para postular al referido subsidio"
- Cita: "acorde al principio de la interpretación restrictiva de los preceptos de esa naturaleza"
- Norma hoy: DS 1 de 2011, art. 17 letra a). [V]

**6. Reclamo por puntaje: el SERVIU usa la calificación que informa Desarrollo Social; el error del RSH se corrige en el RSH**

- Dictamen **14.229 de 2017**, 2017-04-24. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/014229N17/html
- Qué resolvió: Una postulante reclamó el puntaje de caracterización socioeconómica en el paso de la Ficha de Protección Social al RSH. Contraloría no reprochó al SERVIU porque usó lo informado por el Ministerio de Desarrollo Social y el puntaje quedó bajo el corte.
- Cita: "no usa puntajes, sino que distribuye a las familias según tramos de calificación socioeconómica"
- Cita: "no se advierte reproche en la actuación del SERVIU, por lo que no procede acoger la reclamación de la especie"
- Norma hoy: Consecuencia práctica [I]: si el dato malo está en el RSH, hay que pedir actualización o rectificación en el RSH (municipio o ventanilla única) antes del cierre del llamado. Desde el DS 65 de 2026 la calificación se consulta en línea al postular. [V]

**7. Si falta un requisito del llamado, la exclusión es válida; eximir de requisitos es decisión del MINVU, no un derecho**

- Dictamen **OF142929 de 2026**, 2026-07-29. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/OF142929N26/html
- Qué resolvió: Oficio de julio de 2026: postulación a un llamado especial excluida por no contar con el convenio exigido. Contraloría no acogió el reclamo.
- Cita: "la decisión de eximir a los postulantes del cumplimiento de uno o más de los requisitos y/o liberarlos de uno o más impedimentos, constituye un asunto de mérito cuya determinación corresponde a la Administración activa"
- Norma hoy: Cada resolución de llamado fija sus requisitos; por eso hay que leer la resolución del llamado y no solo el decreto. [I]

**8. Comprar una propiedad entre la selección y el uso del subsidio hace perder el subsidio**

- Dictamen **86.004 de 2016**, 2016-11-28. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/086004N16/html
- Qué resolvió: El beneficiario del DS 49 adquirió un inmueble después del otorgamiento y antes de aplicar el subsidio. El SERVIU lo excluyó de la nómina y Contraloría lo validó.
- Cita: "la actuación del SERVIU en orden a excluir al beneficiario de la nómina del indicado subsidio habitacional, constituye la imposición de una medida prevista en el ordenamiento vigente"
- Norma hoy: Mismo criterio en los dictámenes 50.369, 74.554 y 27.992 de 2016. DS 49, art. 61 según el propio dictamen. [V]

**9. Divorcio: la vivienda que tuvo el matrimonio y se vendió antes del divorcio no inhabilita para postular**

- Dictamen **11.398 de 2018**, 2018-05-04. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/011398N18/html
- Qué resolvió: El SERVIU rechazó la postulación al DS 1 por una vivienda con subsidio adquirida durante el matrimonio. Contraloría declaró que ese rechazo no se ajustó a derecho.
- Cita: "la sola circunstancia de que el bien inmueble adquirido durante la vigencia de su matrimonio se hubiere enajenado antes del término de este, no constituye, a la luz de lo preceptuado en el ordenamiento aplicable, una causal para denegar la postulación en comento"
- Norma hoy: DS 1 de 2011, art. 17 letra e) y art. 18 letra c). [V]

**10. El comité puede reemplazar hasta el 20 % de sus integrantes; el excluido puede volver a postular**

- Dictamen **23.470 de 2016**, 2016-03-29. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/023470N16/html
- Qué resolvió: Un integrante fue excluido de la nómina por decisión de su comité y reemplazado. Contraloría validó el reemplazo: la decisión es privativa del comité.
- Cita: "se podrá reemplazar hasta el 20% del número total de beneficiados que integran el grupo postulante"
- Cita: "no pueda postular nuevamente a un subsidio que le permita obtener una solución habitacional definitiva"
- Norma hoy: DS 49 de 2011, art. 28 (texto vigente a la fecha del caso). Rechazada la reconsideración por dictamen 57.569 de 2016. [V, por materia]

**11. La entidad que asesora a las familias no puede cobrarles ni condicionar su servicio a pagos o préstamos**

- Dictamen **5.134 de 2011**, 2011-01-26. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/005134N11/html
- Qué resolvió: Una EGIS (antecesora de la entidad patrocinante) recibió dinero de postulantes a título de mutuo. Contraloría validó la sanción de la SEREMI.
- Cita: "la prohibición de formular cobro alguno a los postulantes dice relación con la imposibilidad que tienen las EGIS, de condicionar la prestación de sus servicios a la entrega de recursos, a cualquier título, de parte de los postulantes al subsidio"
- Norma hoy: DS 49 de 2011, art. 53: "estando prohibido formular cobro alguno a los postulantes por las referidas actividades, trámites y gestiones"; la entidad patrocinante solo puede pedir provisiones de fondos a rendir para derechos y aranceles no financiados, con cuenta documentada. [V] Ver también dictamen 45.430 de 2010.

**12. Si la constructora quiebra y el proyecto queda sin terminar, el MINVU debe resolver fundadamente los recursos adicionales**

- Dictamen **OF17713 de 2026**, 2026-01-27. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/OF17713N26/html
- Qué resolvió: Oficio de enero de 2026 sobre un proyecto DS 49 en que la constructora entró en liquidación y el contrato se cedió dos veces. Contraloría ordenó al MINVU resolver fundadamente la asignación directa adicional, determinar responsabilidades de la entidad patrocinante y de la fiscalización técnica, y abrió una investigación especial.
- Cita: "Ministerio de Vivienda y Urbanismo deberá resolver fundadamente sobre el otorgamiento de asignación directa adicional al proyecto habitacional que se indica"
- Cita: "en relación con la determinación de las responsabilidades civiles o penales derivadas de las actuaciones de la Entidad Patrocinante y de la Fiscalización Técnica de Obras"
- Norma hoy: La primera cita es la materia oficial del dictamen. Es el pronunciamiento más reciente sobre entidades patrocinantes en el corpus. [V]

**13. Postular con un impedimento es infracción: el SERVIU debe pedir la restitución del subsidio en UF**

- Dictamen **35.845 de 2012**, 2012-06-15. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/035845N12/html
- Qué resolvió: Un beneficiario del Fondo Solidario postuló pese a estar afecto a un impedimento. Contraloría ordenó al SERVIU gestionar la restitución.
- Cita: "corresponde que ese servicio adopte las medidas tendientes a obtener la restitución del monto del subsidio otorgado"
- Cita: "al valor de la Unidad de Fomento vigente a la fecha de la restitución"
- Norma hoy: Caso del DS 174 de 2005 (arts. 6 y 71). En el DS 49 las obligaciones y prohibiciones están en el art. 60: habitar la vivienda al menos cinco años desde la entrega. [V]

**14. La vivienda con subsidio debe ser habitada por el beneficiario o su núcleo familiar declarado**

- Dictamen **58.561 de 2016**, 2016-08-09. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/058561N16/html
- Qué resolvió: Contraloría ordenó al SERVIU de Valparaíso reevaluar un subsidio, recordando la obligación de habitar la vivienda.
- Cita: "por el beneficiario y/o su núcleo familiar declarado al momento de su postulación por el tiempo que ahí se establece, lo que deberá ser verificado por ese servicio"
- Norma hoy: DS 1 de 2011, art. 39; DS 49 de 2011, art. 60 (cinco años). [V] La Corte Suprema ha anulado revocaciones por no uso basadas en prueba débil (sección 4).

**15. Cuándo se abre un llamado, con qué condiciones y con cuánta plata no es reclamable ante Contraloría**

- Dictamen **OF225986 de 2026**, 2026-11-25. [V] https://www.contraloria.cl/pdfbuscador/dictamenes/OF225986N26/html
- Qué resolvió: Oficio de noviembre de 2026: Contraloría no acogió un reclamo contra el SERVIU del Biobío y la División de Política Habitacional.
- Cita: "tanto la oportunidad de los llamados a postulaciones para los distintos tipos de subsidios habitacionales, como sus condiciones y el monto de los recursos asignados a éstos, constituyen cuestiones de mérito cuya ponderación corresponde a la Administración Activa"
- Norma hoy: Límite útil para el asistente: Contraloría revisa legalidad, no la conveniencia de la política. En la misma línea, el oficio OF76013 de 2026 sobre damnificados exige que esa facultad se ejerza "de manera fundada" y sin discriminación arbitraria. [V]


### Otros dictámenes útiles (sin cita extensa)

| Dictamen | Fecha | Qué dice | URL |
|---|---|---|---|
| 49.538 de 2011 | 2011-08-08 | El subsidio no puede aplicarse a una compraventa entre parientes (DS 174, art. 60 bis). Hoy la regla está en el art. 62 del DS 49. [V] | https://www.contraloria.cl/pdfbuscador/dictamenes/049538N11/html |
| 56.722 de 2011 | 2011-09-07 | Extranjeros: la exigencia de 5 años de permanencia definitiva no regía para el Fondo Solidario de Vivienda I, sí para el sistema integrado. Revisar la regla actual en cada llamado. [V] | https://www.contraloria.cl/pdfbuscador/dictamenes/056722N11/html |
| 42.655 de 2010 | 2010-07-29 | El Ministro puede, en casos calificados y por resolución fundada, dar un nuevo plazo de hasta 180 días a un certificado vencido (DS 40 de 2004). [V] | https://www.contraloria.cl/pdfbuscador/dictamenes/042655N10/html |
| E129340 de 2021 | 2021-08-12 | Cómo se calcula en UF el giro del ahorro y del subsidio en proyectos DS 49. [V] | https://www.contraloria.cl/pdfbuscador/dictamenes/E129340N21/html |
| 30 de 2021 | 2021-01-07 | Fiscalización de viviendas con subsidio que no están ocupadas por sus beneficiarios; medidas exigidas al SERVIU. [V] | https://www.contraloria.cl/pdfbuscador/dictamenes/000030N21/html |
| E138844 de 2025 | 2025-08-18 | No se pueden sacar recursos del programa de asentamientos precarios (campamentos) para financiar otros proyectos. [V, solo materia] | https://www.contraloria.cl/pdfbuscador/dictamenes/E138844N25/html |

### Lo que NO encontré en Contraloría

- **Cambio del RSH entre la postulación y la selección**: no hay dictamen que lo resuelva de frente. Lo más cercano es el 14.229 de 2017 (criterio 6). La regla hoy está en la norma: consulta en línea al momento de postular (DS 65 de 2026). [V]
- **Abandono de obras por la entidad patrocinante con familias reclamando**: solo el oficio OF17713 de 2026 (criterio 12) y dictámenes de 2010-2011 sobre las antiguas EGIS. [V]
- **Subsidio de arriendo (DS 52)**: 22 resultados de búsqueda, ninguno resuelve un reclamo de una familia. [V]
- Las búsquedas de Croma no exigen en la práctica que todas las palabras estén en el texto: devuelven mucho ruido (licencias médicas, planes reguladores). Filtrar siempre por texto. [V]

## 4. Corte Suprema: recursos de protección por subsidios

672 fallos en el índice (desde 2012), 472 con texto. Solo **12** son recursos de protección con SERVIU y subsidio como asunto central; en 11 la Corte Suprema revocó la sentencia apelada, al menos 6 veces a favor de las personas y 4 para rechazar el recurso. El resto son juicios civiles de constructoras, expropiaciones y cobranzas. [V] `corte_suprema/indice_fallos.csv`

| Rol | Fecha | Qué resolvió | Cita |
|---|---|---|---|
| 217.583-2023 | 2024-08-30 | Acoge protección: el SERVIU Metropolitano debe pagar el subsidio que había negado. [V] | "deberá autorizar el pago inmediato del subsidio habitacional del recurrente" |
| 47.347-2024 | 2025-01-22 | Acoge protección: deja sin efecto la resolución del SERVIU de Arica y Parinacota que privó a la beneficiaria de la vivienda asignada. [V] | "al privarla del uso y goce del inmueble que le fue asignado en un supuesto de hecho que la ley no prevé" |
| 16.219-2022 | 2022-11-14 | Acoge protección: el SERVIU dio por no habitada la vivienda con antecedentes insuficientes. [V] | "el hecho de la no habitabilidad con antecedentes insuficientes y febles" |
| 29.678-2019 | 2020-11-17 | Acoge protección: el SERVIU ingresó al inmueble, cambió la cerradura y revocó el subsidio; se deja sin efecto la resolución. [V] | "no han sido despojadas de su vivienda ni del subsidio habitacional" |
| 5.893-2019 | 2019-06-24 | Rechaza protección: Contraloría ya había acogido el reclamo y solo faltaba que el SERVIU cumpliera. [V] | "no se divisa cautela urgente alguna que otorgar por esta vía" |

Patrón útil para el producto [I]: cuando el SERVIU quita un subsidio o una vivienda sin un supuesto previsto en el reglamento o con prueba débil, la Corte Suprema lo ha dejado sin efecto por igualdad ante la ley. El plazo del recurso de protección es de 30 días corridos (Auto Acordado de la Corte Suprema; no lo verifiqué en este corpus [I]).

Croma no entrega enlace oficial de los fallos (`document_url` vacío). Citar por rol y buscar en `https://juris.pjud.cl`. [V]

## 5. Cómo usar el corpus en el RAG

| Archivo | Registros | Campos | Uso |
|---|---|---|---|
| `bcn/articulos_todos.jsonl` | 2.291 | norma, titulo_norma, id_norma, parte, articulo, jerarquia, texto, fecha_version, derogado, transitorio, url | Base del RAG. Una fila por artículo |
| `bcn/jsonl/<norma>.jsonl` | uno por norma | igual | Cargar solo algunas normas |
| `contraloria/dictamenes.jsonl` | 2.717 | id, numero, anio, fecha, materia, descriptores, fuentes_legales, texto, url | Módulo "qué pasa si…" |
| `corte_suprema/fallos.jsonl` | 472 | id, rol, fecha, sala, tipo_recurso, resultado, texto | Secundario |
| `indice_general.csv` | 6.861 | tipo, id, identificador, fecha, titulo_o_materia, fuente, url_oficial, archivo_local, texto_completo | Índice de todo |

Recomendaciones:

- **Para la demo cargar solo**: DS 49, DS 1, DS 19, DS 52, DS 10, DS 27, DS 22 (RSH), Resolución 82 de 2023, Ley 21.450 y las resoluciones de llamados 2026. Son unas 600 partes. El resto mete ruido.
- **Trocear los artículos largos.** El DS 49 tiene un artículo de 27.507 caracteres y el DS 1 uno de 15.658. Cortar por inciso o letra y conservar `norma + articulo + jerarquia` en cada trozo.
- **Filtrar `derogado = true`** y avisar cuando el artículo sea transitorio.
- **Las resoluciones vienen como un solo bloque** (encabezado, cuerpo, promulgación). Sus tablas de cupos y montos pierden el formato en el XML; para cifras exactas, enlazar al original.
- **Mostrar siempre `fecha_version` y `url`.** Es la respuesta a "¿esto está vigente?".
- **No mostrar texto crudo de dictámenes ni de fallos**: traen nombres. Mostrar materia, cita corta y enlace.

## 6. Lo que no pude confirmar

- Que el DS 255 de 2006 y el DS 174 de 2005 no tengan llamados nuevos en 2026. La BCN los muestra vigentes.
- Qué norma dejó la versión 2026 en la Ley 16.391 y el DL 1.305 (versión 16-feb-2026) y en la Ley 20.530 (14-ago-2026). Probablemente la Ley 21.807 para las dos primeras. [I]
- El universo completo de llamados 2026: el buscador de la BCN corta en 40 resultados por consulta.
- Circulares de la División de Política Habitacional y resoluciones no publicadas en el Diario Oficial: no están en la BCN. La Circular 5 del programa habitacional 2026 ya está en `datos/`.
- La licencia de Croma para redistribuir sus copias. Los documentos son públicos en su fuente.
- Si los 28 fallos y los dictámenes anteriores a 2000 sin texto existen en la fuente original. En Contraloría sí hay PDF oficial (columna `url_pdf` del índice).

## 7. Archivos

- Informe: `docs/investigacion/vivienda/07-normativa-y-jurisprudencia.md`
- Datos: `datos/vivienda/normativa/` (`FUENTES.md`, `indice_general.csv`, `bcn/`, `contraloria/`, `corte_suprema/`, `leychile_croma/`, `scripts/`)
- Reproducir: `python3 scripts/bcn_bajar.py`, `python3 -I scripts/bcn_a_jsonl.py`, `python3 scripts/cosecha_contraloria.py --tope N`, `python3 scripts/cosecha_suprema.py --tope N`, `python3 -I scripts/indices.py`, `python3 -I scripts/informe.py`. Todo usa caché: repetir no gasta créditos.
