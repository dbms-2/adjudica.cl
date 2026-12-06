# 02 · Programas habitacionales y postulación: cómo se postula hoy y dónde se traba una familia

Fecha de corte: 6 de diciembre de 2026. Todas las páginas se leyeron ese día.
Marcas: **[V]** leído en la fuente, **[R]** solo resumen de buscador o prensa, **[I]** inferido.
Corpus descargado: `datos/vivienda/programas/` (ver `FUENTES.md` y `manifest.csv` ahí).
Valor de la UF usado por el MINVU en noviembre de 2026: 30 UF ≈ $1.238.000, es decir, cerca de $41.270 por UF [V][L1].

## 0. Lo que cambia la decisión del equipo

1. **Las fuentes oficiales se contradicen entre sí.** Encontré siete contradicciones entre la página del MINVU, ChileAtiende, los folletos y las resoluciones (tabla 1.9). Un asistente que cite la fuente y la fecha de cada dato resuelve un problema real que hoy la familia no puede resolver sola.
2. **La regla vigente vive en la resolución de cada llamado, no en el decreto ni en la página del programa.** Ejemplo: la página del DS 1 exige preaprobación de crédito para el tramo 3; la resolución del llamado de noviembre de 2026 la exime [V][M5][R1650]. El corpus del RAG debe priorizar la resolución del llamado y fecharla.
3. **Las resoluciones son PDF escaneados.** Las de 2026 no traen texto; hubo que pasarles OCR (tesseract en español). Las tablas de cupos por región salen ilegibles. Esto es trabajo ya hecho en el corpus y una barrera real para cualquier familia.
4. **El llamado individual del DS 49 (compra sin deuda, el más masivo para el 40 %) no se hizo en 2026 en la fecha programada** [V][C-37960]. El camino abierto para las familias vulnerables en 2026 fue el colectivo, que depende de un comité y una entidad patrocinante.
5. **Hay un programa nuevo de 2026: el Tramo 4 del DS 1** (viviendas de hasta 4.000 UF, ahorro de 200 UF) [V][L2]. Está en el decreto desde la versión de octubre de 2026 [V][N1].
6. **La postulación en línea solo funciona para el caso simple.** Exige ClaveÚnica del postulante y de cada adulto del núcleo, ahorro en una de cuatro instituciones y ninguna situación especial que acreditar. El resto debe reservar hora en el SERVIU, con cupos limitados [V][L1]. Entre 21 % y 39 % postula presencialmente [V][F6][F7][F8].
7. **El mayor punto de fuga medido es después de ganar.** En arriendo, solo 43,6 % de los seleccionados activó alguna vez el subsidio (llamados 2014-2020) [V][F4]. Un asistente que acompañe la aplicación tiene evidencia de impacto: asistencia en línea de bajo costo subió el uso entre 4,5 y 6,8 puntos porcentuales [V][F4].
8. **Gana uno de cada ocho.** En el primer llamado DS 1 de 2026 postularon 56.956 personas y se seleccionó a 6.943: 12,2 % [V, noticia MINVU][B3]. La mayoría de quienes preguntan al asistente no va a ganar en ese llamado; orientar el segundo intento (puntaje, ahorro, propuesta automática) es el caso de uso más frecuente [I].
9. **El registro de entidades patrocinantes es un PDF mensual sin formato de datos.** 1.191 RUT distintos, 36 calificadas "Malo" de 609 [V, conteo del agente de apoyo][F28][F29]. Verificar una EP es un caso de uso concreto y demostrable.

## Claves de fuentes

| Clave | Fuente | URL |
|---|---|---|
| M1 | MINVU, DS 49 compra | https://www.minvu.gob.cl/beneficio/vivienda/subsidio-para-comprar-una-vivienda-construida-de-hasta-950-uf-ds49/ |
| M2 | MINVU, DS 49 construir | https://www.minvu.gob.cl/beneficio/vivienda/subsidio-para-construir-una-vivienda-de-hasta-950-uf-ds49/ |
| M3 | MINVU, DS 1 tramo 1 | https://www.minvu.gob.cl/beneficio/vivienda/subsidio-habitacional-comprar-una-vivienda-de-hasta-1100-uf-ds1/ |
| M4 | MINVU, DS 1 tramo 2 | https://www.minvu.gob.cl/beneficio/vivienda/subsidio-habitacional-para-comprar-una-vivienda-de-hasta-1600-uf-ds1/ |
| M5 | MINVU, DS 1 tramo 3 | https://www.minvu.gob.cl/beneficio/vivienda/subsidio-habitacional-para-comprar-una-vivienda-de-hasta-2200-uf-ds1/ |
| M6 | MINVU, DS 1 construir tramo 2 | https://www.minvu.gob.cl/beneficio/vivienda/subsidio-habitacional-para-construir-una-vivienda-de-hasta-1600-uf-ds1/ |
| M7 | MINVU, DS 19 familias | https://www.minvu.gob.cl/beneficio/vivienda/informacion-para-familias-con-o-sin-subsidio-interesadas-en-incorporarse-a-proyectos-ds-19/ |
| M8 | MINVU, DS 52 arriendo | https://www.minvu.gob.cl/beneficio/vivienda/arriendo-de-una-vivienda/ |
| M9 | MINVU, leasing | https://www.minvu.gob.cl/beneficio/vivienda/leasing-habitacional/ |
| M10 | MINVU, DS 27 capítulo II | https://www.minvu.gob.cl/beneficio/vivienda/programa-de-mejoramiento-de-viviendas-y-barrios-proyectos-para-la-vivienda/ |
| M11 | MINVU, DS 27 capítulo III | https://www.minvu.gob.cl/beneficio/vivienda/programa-de-mejoramiento-de-viviendas-y-barrios-proyectos-para-condomimios-de-vivienda/ |
| M12 | MINVU, DS 10 sitio del residente | https://www.minvu.gob.cl/beneficio/vivienda/programa-de-habitabilidad-rural-construccion-en-sitio-del-residente-localidades-de-hasta-5-000-habitantes/ |
| M13 | MINVU, DS 10 mejoramiento | https://www.minvu.gob.cl/beneficio/vivienda/programa-de-habitabilidad-rural-mejoramiento-y-ampliacion-de-vivienda-existente-localidades-de-hasta-5-000-habitantes/ |
| M14 | MINVU, preguntas frecuentes de subsidios | https://www.minvu.gob.cl/preguntas-frecuentes/informacion-general-de-subsidios/ |
| M15 | MINVU, preguntas frecuentes de otros trámites | https://www.minvu.gob.cl/preguntas-frecuentes/otros-tramites/ |
| M16 | MINVU, Plan de Emergencia Habitacional | https://www.minvu.gob.cl/plan-de-emergencia-habitacional/ |
| M17 | MINVU, listado de postulaciones | https://www.minvu.gob.cl/postulaciones |
| L1 | Segundo llamado DS 1 2026 | https://www.minvu.gob.cl/postulacion/segundo-llamado-nacional-2026-para-postular-al-subsidio-para-sectores-medios-d-s-1/ |
| L2 | Llamado tramo 4 DS 1 | https://www.minvu.gob.cl/postulacion/llamado-nacional-en-condiciones-especiales-para-el-tramo-4-subsidio-de-sectores-medios-d-s-1/ |
| L3 | Llamado regular de arriendo 2026 | https://www.minvu.gob.cl/postulacion/llamado-regular-subsidio-de-arriendo-2026/ |
| L4 | DS 49 suelo público 2026 | https://www.minvu.gob.cl/postulacion/llamado-en-condiciones-especiales-del-ds49-para-construccion-en-nuevos-terrenos-sobre-suelo-publico-en-las-regiones-que-indica/ |
| L5 | DS 49 sitio propio, densificación, pequeño condominio y autoconstrucción 2026 | https://www.minvu.gob.cl/postulacion/llamado-en-condiciones-especiales-del-ds49-para-construccion-en-sitio-propio-densificacion-predial-y-pequeno-condominio-incluyendo-el-procedimiento-de-autoconstruccion-asistida-2026/ |
| L6 | DS 49 nuevos terrenos en dos fases, autoconstrucción e industrialización 2026 | https://www.minvu.gob.cl/postulacion/llamado-en-condiciones-especiales-del-ds49-para-proyectos-de-construccion-en-nuevos-terrenos-con-autoconstruccion-asistida-e-industrializacion-2026/ |
| L7 | DS 49 nuevos terrenos nacional 2026 | https://www.minvu.gob.cl/postulacion/llamado-en-condiciones-especiales-del-ds49-para-construccion-en-nuevos-terrenos-para-todas-las-regiones-del-pais-2026/ |
| C-nnnn | ChileAtiende, ficha número nnnn | https://www.chileatiende.gob.cl/fichas/nnnn |
| N49 | DS 49 de 2011, texto en BCN (versión 08-04-2024) | https://www.bcn.cl/leychile/navegar?idNorma=1039424 |
| N1 | DS 1 de 2011, texto en BCN (versión 22-10-2026) | https://www.bcn.cl/leychile/navegar?idNorma=1026260 |
| N52 | DS 52 de 2013, texto en BCN (versión 08-01-2020) | https://www.bcn.cl/leychile/navegar?idNorma=1056499 |
| N19 | DS 19 de 2016, texto en BCN (versión 20-12-2025) | https://www.bcn.cl/leychile/navegar?idNorma=1092547 |
| N10 | DS 10 de 2015, texto en BCN (versión 21-06-2017) | https://www.bcn.cl/leychile/navegar?idNorma=1082987 |
| R1650 | Res. Ex. 1.650 de 22-10-2026, segundo llamado DS 1 | https://www.minvu.gob.cl/wp-content/uploads/2026/10/Res-1650-del-22-10-2026-Llamado-2-2026.pdf (enlace desde L1; OCR en el corpus) |
| R1649 | Res. Ex. 1.649 de 22-10-2026, tramo 4 | enlace desde L2; OCR en el corpus |
| R809 | Res. Ex. 809 de 29-05-2026, arriendo regular | enlace desde L3; OCR en el corpus |
| G1 | Guía de aplicación DS 1 compra, versión junio 2026 | https://www.minvu.gob.cl/wp-content/uploads/2019/05/DS1_guia_compra_VF_062026.pdf |
| G49 | Guía de aplicación DS 49 compra, versión noviembre 2019 | https://www.minvu.gob.cl/wp-content/uploads/2019/05/DS49-guia-aplicacion-compra-20.pdf |
| D49 | Díptico DS 49 construcción, versión diciembre 2022 | https://www.minvu.gob.cl/wp-content/uploads/2019/05/DS49-diptico-construccion.pdf |
| EP | Portal Proveedores Técnicos, entidades | https://proveedorestecnicos.minvu.gob.cl/entidades-patrocinantes/ |
| F1…F44 | Fuentes sobre fallas, comités y estafas | lista en el anexo A |

Las URL exactas de los PDF de resoluciones están en `datos/vivienda/programas/manifest.csv`.

## 1. Programas vigentes a diciembre de 2026

### 1.1 Tabla comparativa

| Programa | Para quién (RSH) | Ahorro mínimo | Subsidio | Valor máximo de vivienda | ¿Crédito? | Quién postula | Canal |
|---|---|---|---|---|---|---|---|
| **DS 49 compra, individual** | Hasta 40 % | 10 UF | Base 314 UF más complementarios | 950 UF | No | Persona con su núcleo | En línea con ClaveÚnica o SERVIU |
| **DS 49 construcción, colectivo** (nuevos terrenos) | 70 % del grupo hasta 40 %; 30 % hasta 90 % | 10 UF (15 UF si está sobre el 40 %) | Base más complementarios por proyecto | Sin tope publicado en la página | No | Comité con entidad patrocinante | La entidad ingresa al sistema; SERVIU califica |
| **DS 49 sitio propio / densificación** | Individual hasta 50 %; colectivo: 50 % del grupo hasta 40 % | 10 o 15 UF | Por llamado | — | No | Persona o grupo, con entidad patrocinante | Ídem |
| **DS 49 pequeño condominio** | Ídem colectivo | 10 o 15 UF | Por llamado | — | No | Grupo de 2 a 12 familias con entidad | Ídem |
| **DS 1 tramo 1** | Hasta 60 % (90 % si tiene 60 años o más) | 30 UF, cuenta con 12 meses | 600 UF fijo (700 norte, 750 sur) | 1.100 UF (1.200 extremos) | Opcional | Persona | Automática, en línea o SERVIU |
| **DS 1 tramo 2** | Hasta 80 % (90 % si tiene 60 o más) | 40 UF compra; 30 UF construcción | 250 a 550 UF (hasta 650 norte, 700 sur) | 1.600 UF (1.800 extremos) | Opcional | Persona o grupo | Ídem |
| **DS 1 tramo 3** | Con RSH; sobre 90 % hay tope de ingreso | 80 UF compra; 50 UF construcción | 250 a 400 UF (hasta 500 norte, 550 sur) | 2.200 UF (2.600 extremos) | Preaprobación exigida por regla, eximida en los llamados 2026 | Persona o grupo | Ídem |
| **DS 1 tramo 4 (nuevo 2026)** | Con RSH; sobre 90 % hay tope de ingreso | 200 UF, sin antigüedad de cuenta | 400 UF (500 norte, 550 sur) | Más de 2.200 y hasta 4.000 UF (4.500 extremos) | Capacidad de crédito; preaprobación eximida en el llamado | Persona | En línea o SERVIU |
| **DS 19 integración** | Vulnerables con DS 49 o DS 1 tramo 1 ya obtenido; medios hasta 90 % | Según DS 1: 40 UF tramo 2, 80 UF tramo 3 | Vulnerable: hasta 1.100 a 1.300 UF; medios: 425 UF fijo o desde 350 UF | 1.400 a 3.000 UF según tipo y zona | Vulnerables no; medios sí o contado | Familia, en la sala de ventas del proyecto | Inmobiliaria; sistema de inscripción para proyectos desde 2022 |
| **DS 52 arriendo regular** | Hasta 70 % | 4 UF | 170 UF en total; tope mensual 4,2 UF (4,9 en regiones indicadas) | Arriendo hasta 11 UF (13 en regiones indicadas) | No | Persona con núcleo (sola si tiene más de 60) | arriendoenlinea.minvu.cl o SERVIU |
| **DS 52 personas mayores y con discapacidad** | Hasta 70 % | Ninguno | Hasta 213 UF; cubre hasta 90 % del arriendo | Arriendo hasta 11 o 13 UF | No | Persona, sola o con núcleo; puede ir un representante con poder simple | En línea o SERVIU |
| **DS 10 habitabilidad rural** | Según llamado | 10 UF (40 %), 30 UF (50-60 %), 50 UF (70 % o más); sin ahorro si tiene 60 o más | Varía por RSH y aislamiento | — | No | Persona o grupo con Entidad de Gestión Rural | Vía entidad y SERVIU |
| **DS 27 capítulo II** (mejoramiento y ampliación) | Individual hasta 60 %; grupal: 60 % del grupo hasta 60 % | 3 UF mejoramiento, 5 UF ampliación, 7 UF adecuación | 55 a 100 UF mejoramiento; 300 UF adecuación; 110 a 504 UF ampliación | Vivienda de hasta 950 UF de avalúo o construida con subsidio | No | Propietario, con entidad patrocinante | La entidad ingresa la postulación |
| **DS 27 Banco de Materiales** (llamado 2026) | Entre 40 % y 90 % | 1 o 2 UF | 15 a 40 UF en materiales | Avalúo hasta 2.000 UF, 10 años de antigüedad | No | Jefa o jefe de hogar propietario | En línea con ClaveÚnica |
| **Leasing habitacional (DS 120)** | No exige RSH en la página | No exige ahorro previo | Varía por precio y zona | 2.000 UF (2.200 extremos) | Contrato de arriendo con promesa de compraventa | Persona | Inscripción todo el año en SERVIU |

Fuentes por fila: DS 49 [V][M1][M2][D49]; DS 1 [V][M3][M4][M5][M6][L1][G1]; tramo 4 [V][L2][C-147994][N1 art. 67 bis]; DS 19 [V][M7]; DS 52 [V][M8][L3][R809][C-53223]; DS 10 [V][M12][M13]; DS 27 [V][M10][C-146973]; leasing [V][M9][C-5176].

### 1.2 DS 49, Fondo Solidario de Elección de Vivienda

**Modalidad individual (compra de vivienda construida, "AVC")** [V][M1][C-37960]
- Requisitos: 18 años; cédula vigente; RSH hasta el 40 %; núcleo familiar acreditado en el RSH; 10 UF en cuenta de ahorro para la vivienda al último día hábil del mes anterior.
- No pueden postular personas solas, salvo personas mayores, viudas, con discapacidad acreditada ante la COMPIN, indígenas o reconocidas en el Informe Valech.
- Extranjeros: cédula para extranjeros con permanencia definitiva y certificado de permanencia definitiva.
- No ser propietario: se declara en el formulario DJ49-1 (núcleo familiar y no propiedad).
- Subsidio: base de 314 UF. Complementarios: localización 200 UF; factibilización rural 120 UF; densificación en altura 110 UF; discapacidad 20 u 80 UF; superficie adicional hasta 50 UF; premio al ahorro hasta 30 UF (1,5 UF por cada UF extra) [V][C-37960][G49].
- Valor máximo de la vivienda: 950 UF. Sin crédito hipotecario.
- Documentos obligatorios: DJ49-1, DJ49-2 (declaración jurada de postulación) y DJ49-3 (mandato de ahorro) [V][M1].
- Estado 2026: "El llamado individual del DS49, agendado según el calendario ministerial, no se realizará en la fecha programada" [V][C-37960, ficha actualizada el 16-11-2026].

**Modalidad colectiva (construcción)** [V][M2][D49][L7]
- Cuatro tipologías: construcción en nuevos terrenos (10 a 160 viviendas), pequeño condominio, construcción en sitio propio y densificación predial.
- Composición del comité en nuevos terrenos: al menos 70 % en el 40 % del RSH; el resto hasta el 90 %.
- Ahorro: 10 UF, o 15 UF para quien esté sobre el 40 %. En terrenos del SERVIU puede sumarse ahorro por el valor del terreno [V][L4].
- Impedimentos: tener propiedad, estar postulando a otro programa o haber recibido antes un beneficio habitacional.
- Postula la entidad patrocinante, con un proyecto aprobado por todas las familias. El SERVIU lo califica (condicional o definitiva) y el proyecto compite en los cierres del llamado.
- En 2026 la selección es por orden de prelación entre proyectos calificados, hasta agotar los recursos por región [V][L7].
- Cada familia suma 20 UF para equipamiento y áreas verdes; los conjuntos de 70 o más viviendas llevan sede social [V][M2].

**Puntaje (artículo 24 del DS 49)** [V][N49]

| Factor | Puntos |
|---|---|
| Cada integrante del núcleo, sin contar al postulante | 50 |
| Cada menor de hasta 5 años | 50 adicionales |
| Cada menor de 6 a 18 años | 40 adicionales |
| Cada integrante de 60 años o más | 100 adicionales |
| Bombero voluntario | 40 |
| Servicio militar cumplido | 20 |
| Funcionario de Gendarmería | 40 |
| Tope del factor núcleo familiar | 600 |
| Vulnerabilidad habitacional: hacinamiento, tipo de vivienda, agua, baño | Tablas publicadas como imagen; no transcritas |
| Cada postulación individual anterior sin selección | 40, tope 160 |
| Cada postulación colectiva anterior sin selección | 80, tope 160 |
| Antigüedad del ahorro | 1 por mes, tope 40 |
| Permanencia del ahorro | 10 |
| Integrante en el Registro Nacional de la Discapacidad | 300, más 50 % de bonificación sobre los demás factores |
| Informe Valech | 600, más 50 % de bonificación |
| Madre o padre solo con hijos a cargo de hasta 24 años | 150 |

**Vigencia** [V][N49][M14]
- El certificado de subsidio dura 21 meses desde su emisión.
- Prórroga: la otorga el director del SERVIU por resolución fundada (artículo 64).
- Prórroga automática de 12 meses si la familia está asociada a un proyecto que inició obras, o si su proyecto fue eliminado y le quedan menos de 12 meses.

### 1.3 Pequeño condominio, micro radicación y autoconstrucción asistida

No son programas aparte. Son tipologías o procedimientos del DS 49 que se abren por llamados en condiciones especiales.

| Figura | Qué es | Dato 2026 | Fuente |
|---|---|---|---|
| Pequeño condominio | Condominio de 2 a 12 viviendas en terreno urbano, en copropiedad | Llamado por Res. Ex. 684 de 05-05-2026; cierres el 4 de junio, 27 de agosto, 22 de octubre y 15 de diciembre | [V][L5] |
| Micro radicación | "Intervenciones" que combinan sitio propio, densificación y pequeño condominio para un mismo grupo | Se admite en el mismo llamado de la Res. Ex. 684; tiene anexo técnico propio que no leí | [V][L5] |
| Autoconstrucción asistida | La familia construye con asistencia técnica; regulada por la Res. Ex. 7.115 de 2015 | Incluida en el llamado de la Res. Ex. 684 y en el de dos fases | [V][L5][L6] |
| Nuevos terrenos en dos fases, con industrialización | Primero loteo y urbanización, luego viviendas; proyectos de hasta 300 viviendas | Res. Ex. 682 de 05-05-2026; 1.067.967 UF para todo el país; subsidio de 920 UF (1.020 en zonas extremas) hasta el 70 % del RSH y de 620 UF (720) para 80 % y 90 % | [V][L6] |
| Suelo público | Comités con proyecto en terreno fiscal, municipal o del SERVIU; permite calificación condicional sin permiso de loteo | Res. Ex. 959 de 30-06-2026; 3.182.218 UF; cierres el 1 de septiembre, 29 de octubre y 10 de diciembre | [V][L4] |

En el llamado de dos fases el grupo puede formarse "incluso sin personalidad jurídica" y entrar con 30 % de familias adscritas [V][L6].

### 1.4 DS 1, sectores medios (tramos 1 a 4)

**Requisitos comunes** [V][M3][M4][M5][L1]
- 18 años y cédula vigente.
- Extranjeros: cédula para extranjeros vigente donde conste la residencia definitiva; la vigencia la verifica el Servicio Nacional de Migraciones.
- Cuenta de ahorro para la vivienda con 12 meses de antigüedad, contados desde el primer día del mes siguiente a la apertura. El tramo 4 no exige antigüedad [V][L2].
- Ahorro depositado al último día del mes anterior a la postulación. Para noviembre de 2026: saldo disponible al viernes 30 de octubre a las 14:00 [V][L1].
- La cuenta puede estar a nombre del postulante, su cónyuge o conviviente civil.
- No tener vivienda ni sitio con destino habitacional [V][C-19094].

**Topes de ingreso del tramo 3 para quienes superan el 90 % del RSH** (llamado de noviembre de 2026) [V][L1]

| Zona | 1 integrante | 2 | 3 | 4 o más |
|---|---|---|---|---|
| Coquimbo a Los Lagos y Metropolitana | $2.056.547 | $2.879.166 | $3.208.214 | $3.537.261 |
| Extremos norte y sur, Chiloé, Palena, Isla de Pascua, Juan Fernández | $2.673.511 | $3.496.130 | $3.825.177 | $4.154.225 |

Para el tramo 4 los topes son $2.673.511 a $4.154.225 en la zona regular y $3.290.475 a $4.771.189 en los extremos [V][L2].

**Postulación colectiva** [V][M5][L1]: mínimo 10 integrantes para compra y 2 para construcción; a través de entidad patrocinante; con proyecto aprobado por el SERVIU en compra.

**Construcción en sitio propio o densificación (tramos 2 y 3)** [V][M6]
- Vivienda de hasta 140 m², con al menos cuatro recintos.
- Subsidio fijo en tramo 2: 600 UF (700 norte, 750 sur).
- Se acredita el terreno: inscripción a nombre del postulante, cónyuge o grupo; certificado de CONADI; usufructo; derechos en comunidad agrícola; cooperativa; cesión de derechos; certificado de Bienes Nacionales.
- Exige certificado de informaciones previas y factibilidad de servicios.

**Tres vías de postulación en 2026** [V][L1]
1. Automática: quien postuló al primer llamado 2026 y no fue seleccionado recibe una propuesta por correo o en minvuconecta.cl. Debe aceptarla para participar.
2. En línea: con ClaveÚnica propia y de cada integrante mayor de 18 años (salvo cónyuge o conviviente civil); ahorro en BancoEstado, Scotiabank, Coopeuch o Caja Los Andes; sin situaciones especiales que acreditar.
3. Presencial: con hora reservada en el Portal Ciudadano; cupos limitados.

**Puntaje de los tramos 1 y 2 (artículo 65 del DS 1)** [V][N1]

| Factor | Puntos |
|---|---|
| Cada integrante del núcleo, sin contar al postulante | 40 |
| Madre o padre solo con hijos de hasta 24 años | 35 |
| Cada menor de hasta 5 años | 30 |
| Cada menor de 6 a 18 años | 20 |
| Cada integrante en el Registro Nacional de la Discapacidad | 30 |
| Postulante de 60 años o más | 150 |
| Otros integrantes de 60 años o más | 30 cada uno |
| Informe Valech | 300 |
| Servicio militar | 20 |
| Vivienda anterior destruida o inhabitable | 50 |
| Bombero voluntario | 40 |
| Gendarmería | 40 |
| Hacinamiento | Tabla publicada como imagen; no transcrita |
| Monto de ahorro sobre el mínimo | Tabla publicada como imagen; no transcrita |
| Permanencia del ahorro | 25 por cada semestre que cumpla la regla, hasta 4 semestres |
| Antigüedad de la postulación | 25 por cada llamado sin selección |
| Copago en el programa de arriendo | 80 por cada 12 meses, tope 240 |

**Vigencia** [V][N1 arts. 28 y 36][G1]
- Certificado: 21 meses desde la emisión.
- Plazo adicional automático de 18 meses para presentarlo a cobro.
- Después, la SEREMI puede dar un nuevo plazo de hasta 180 días. El total no puede pasar de 60 meses.
- Excepcionalmente, 180 días más si la escritura ya se firmó.

**Beneficios asociados** [V][G1][C-40406]
- Tramo 1: hasta 15 UF (vivienda usada) o 10 UF (nueva) para gastos de escritura, notaría, tasación y Conservador.
- Subvención al dividendo pagado al día: 20 % hasta 500 UF de crédito, 15 % hasta 900 UF, 10 % hasta 1.200 UF.
- 60 UF adicionales con 24 meses de copago en el subsidio de arriendo.
- Un beneficiario de tramo 1, 2 o 3 puede pedir al SERVIU aplicar su subsidio al tramo 4 con 200 UF de ahorro y promesa de compraventa [V][C-147994][N1].

### 1.5 DS 19, integración social y territorial

- No hay llamado a familias. El MINVU concursa proyectos de inmobiliarias; las familias se incorporan a un proyecto ya seleccionado [V][M7].
- Familias vulnerables (al menos 25 % del proyecto): deben tener ya un subsidio DS 49, DS 1 tramo 1, Segunda Oportunidad o de damnificados. La vivienda queda pagada con ahorro, subsidio y bonos. No se les puede cobrar gastos operacionales; el subsidio incluye hasta 10 UF para eso.
- Casas de hasta 1.400 UF con subsidio máximo de 1.100 UF; departamentos de hasta 1.500 UF con 1.200 UF. Más alto en el norte, Gran Santiago, Chiloé y zonas extremas.
- Sectores medios: postulan desde el proyecto, sin subsidio previo, cumpliendo los requisitos del DS 1; RSH hasta el 90 %; no tener propiedad. Viviendas de 1.600 a 1.800 UF con 425 UF fijos; de 1.800 a 2.600 UF con subsidio mínimo de 350 UF.
- Pasos: contactar a la inmobiliaria, visitar la sala de ventas, verificar cupo, reservar.
- Para proyectos seleccionados desde 2022, las familias de menores ingresos deben inscribirse en el "Nuevo sistema de inscripción" del programa [V][M7].
- Puntaje: no aplica a familias; la asignación es por cupo disponible [I, a partir de M7].
- Buscador de proyectos: la página "Portales de proyectos" del MINVU [V, no revisé su contenido en detalle].

### 1.6 DS 52, subsidio de arriendo

- Requisitos: 18 años; cédula vigente (extranjeros: cédula para extranjeros, sin exigencia de residencia definitiva en la página); postular con cónyuge, conviviente o hijo; RSH hasta el 70 %; 4 UF de ahorro; ingreso familiar entre 7 y 25 UF, más 8 UF por cada integrante sobre el tercero [V][M8][L3].
- Ingresos: cotizaciones en línea de la Superintendencia de Pensiones. Sin contrato de trabajo: boletas de honorarios de 6 meses, liquidaciones o comprobante de pensión [V][C-29888].
- Monto: 170 UF en total; tope mensual de 4,2 UF; arriendo de hasta 11 UF. En las regiones indicadas, 4,9 UF y 13 UF [V][M8][R809].
- Plazos: 24 meses desde la publicación de la selección para firmar el primer contrato; 12 meses para firmar uno nuevo si termina el anterior; 8 años como máximo [V][M8][N52 art. 32].
- Prórroga: la da el director del SERVIU, pedida dentro de los 30 días previos al vencimiento [V][N52 art. 33].
- Cupos 2026: 8.474 familias en el llamado regular; 1.440.580 UF [V][R809].
- Compatibilidad: se puede postular a la vez al DS 1; un beneficiario de arriendo regular puede postular al DS 49 [V][C-29888].
- Puntaje (artículo 25): 40 por integrante; 35 madre o padre solo; 30 por menor de hasta 5 años; 20 por menor de 6 a 18; 30 por persona de 60 o más; 30 por discapacidad; 100 Valech; 20 servicio militar; 40 Gendarmería; 20 por postulación anterior; más fórmulas de vulnerabilidad social y habitacional [V][N52].
- Llamado de personas mayores y con discapacidad: sin ahorro; ingreso mínimo de 5 UF; puntos extra por edad (20 a 100) y por persona cuidadora [V][C-53223].

**Aplicación en seis pasos** [V][M8]
1. Buscar vivienda: rol de avalúo habitacional, recepción final, al menos 3 recintos, sin prohibición ni embargo. El arrendador debe ser dueño y no pariente.
2. Reunir: dominio vigente y certificado de hipotecas y gravámenes (menos de 6 meses de antigüedad), recepción definitiva, avalúo fiscal, formularios A-05 bis, A-06 y A-07.
3. Emitir el contrato tipo en arriendoenlinea.minvu.cl o en el SERVIU.
4. Firmar tres copias en notaría.
5. Presentar el contrato en el SERVIU para su validación.
6. Pagar el primer copago antes del día 5, en CajaVecina, ServiEstado o en línea en BancoEstado.

### 1.7 DS 10, habitabilidad rural

- Para localidades rurales o urbanas de hasta 5.000 habitantes [V][M12].
- Cuatro modalidades: construcción en sitio del residente, construcción de conjunto habitacional, mejoramiento y ampliación, y entorno y equipamiento comunitario.
- Ahorro para vivienda nueva: 10 UF (40 %), 30 UF (50-60 %), 50 UF (70 % o más). Obras adicionales: 5 o 7 UF cada una.
- Ahorro para mejoramiento: 3, 5 o 7 UF según tramo [V][M13].
- Personas de 60 años o más dentro del tramo del llamado no necesitan ahorro.
- Terreno: hay 13 formas de acreditarlo; la lista no está en la página, hay que pedirla al SERVIU.
- Postula con una Entidad de Gestión Rural, financiada por el MINVU.
- Extranjeros: cédula para extranjeros y certificado de permanencia definitiva.
- Montos de subsidio: publicados como gráfico; no los pude extraer.

### 1.8 DS 27, mejoramiento de viviendas y barrios

| Capítulo | Para qué | Datos clave | Fuente |
|---|---|---|---|
| I | Equipamiento comunitario | Postulan organizaciones; llamado 2026 del 20 de agosto al 21 de septiembre | [V][M17] |
| II | Mejoramiento y ampliación de la vivienda | Propietario o asignatario; RSH hasta 60 %; ahorro de 3 a 7 UF; vigencia de 18 meses | [V][M10] |
| III | Condominios | Postulación colectiva; condominio certificado por la SEREMI; ahorro de 3 a 6 UF por unidad en condominios económicos; vigencia de 12 o 24 meses | [V][M11] |
| IV | Eficiencia energética e hídrica | Llamado 2026 del 10 al 31 de agosto | [V][M17] |
| Banco de Materiales | Tarjeta para materiales, sin mano de obra | RSH entre 40 % y 90 %; 15 a 40 UF; postulación del 9 de noviembre al 9 de diciembre de 2026 | [V][C-146973] |

Proceso del capítulo II: la familia elige entidad patrocinante y firma contrato; la entidad diseña e ingresa la postulación; el SERVIU califica; el MINVU asigna [V][M10].

### 1.9 Contradicciones entre fuentes oficiales

| Tema | Fuente A | Fuente B | Efecto para la familia |
|---|---|---|---|
| Tamaño del pequeño condominio | 2 a 9 viviendas [M2] | 2 a 12 viviendas [D49][L5] | No sabe si su grupo califica |
| Preaprobación de crédito en tramo 3 | Exigida [M5] | Eximida "de forma excepcional" [L1][R1650] | Puede desistir sin motivo |
| Tope de ingreso tramo 3, zona regular, una persona | $1.992.086 [M5] | $2.056.547 [L1] | Página desactualizada |
| Regiones con arriendo de hasta 13 UF | Arica, Tarapacá, Antofagasta, Aysén, Magallanes y RM [M8] | Suma Atacama [R809]; ChileAtiende omite Tarapacá [C-29888] | Tres listas distintas |
| Composición del comité en sitio propio y pequeño condominio | 70 % en el 40 % [M2] | 50 % en el 40 % [D49] | Regla del grupo incierta |
| Vigencia del certificado | "21 meses" para todos [M14] | Arriendo usa 24 meses y 8 años [M8] | La respuesta general no sirve para arriendo |
| Extranjeros | DS 49 pide además certificado de permanencia definitiva [M1] | DS 1 dice que la verifica Migraciones [M3]; arriendo no la exige [M8] | Documento distinto por programa |

### 1.10 Programas nuevos o cambios de 2026

- **Tramo 4 del DS 1** ("tramo 4.000"). Llamado del 17 al 27 de noviembre de 2026 por Res. Ex. 1.649 [V][L2]. Se anunció el 05-06-2026 con 5.000 cupos; el llamado salió con 2.500 "en su primera etapa" [V, noticias MINVU][B4]. El ministro habló de una segunda convocatoria en 2027 con "al menos 10.000 cupos" [V, solo prensa][B6].
- **Subsidio a la tasa hipotecaria y garantía FOGAES** (Ley 21.748, extendida por la Ley 21.836 de 17-08-2026). No es del MINVU. La ley subiría el cupo de 50.000 a 80.000 subsidios y el plazo hasta mayo de 2028 [R]. ChileAtiende lo enlaza desde la ficha del tramo 4 [V][C-147994].
- **Llamado de dos fases con industrialización** y **llamado sobre suelo público** del DS 49 [V][L6][L4].
- **Banco de Materiales para casas y departamentos** [V][C-146973].
- **Dos leyes despachadas el 30-11-2026**: administradores de condominios podrán emitir certificados de residencia, y se extiende la regularización de ampliaciones ("Ley del Mono") [V, noticia MINVU de 01-12-2026].
- **Otros anuncios del gobierno que asumió en marzo de 2026**: Ley de Reconstrucción Nacional, meta de 400.000 soluciones y Plan 42K de vivienda industrializada (23-11-2026) [V, noticias MINVU, vía agente de apoyo][B5].
- **Plan de Emergencia Habitacional**: meta de 260.000 viviendas en el período 2022-2026; el MINVU publicó informe final el 10-03-2026 [V][M16]. No encontré en la página un plan sucesor con ese nombre.

## 2. Calendario de llamados 2026 y anuncios 2027

### 2.1 Llamados 2026 verificados en minvu.gob.cl

| Programa | Llamado | Apertura | Cierre | Cupos o recursos | Resolución | Fuente |
|---|---|---|---|---|---|---|
| DS 1 | Primer llamado nacional | 16-06-2026 | 30-06-2026 | 6.943 seleccionados de 56.956 postulantes (12,2 %): tramo 1, 2.114; tramo 2, 2.587; tramo 3, 2.242. Resultados el 30-09-2026 | Res. Ex. 669 de 2026; selección por Res. Ex. 1.483 | [V][B3] |
| DS 1 | Segundo llamado nacional, tramos 1 a 3 | 17-11-2026 | 27-11-2026, 16:00 | Montos promedio: 600, 450 y 270 UF por tramo; tabla regional ilegible | Res. Ex. 1.650 de 22-10-2026 | [V][L1] |
| DS 1 | Tramo 4 | 17-11-2026 | 27-11-2026 | 2.500 cupos; promedio de 410 UF por subsidio | Res. Ex. 1.649 de 22-10-2026 | [V][L2][B4] |
| DS 52 | Regular | 07-07-2026 | 07-08-2026 | 8.474 familias; RM 2.126; Valparaíso 1.260 | Res. Ex. 809 de 29-05-2026; selección por Res. Ex. 1.893 | [V][L3][R809] |
| DS 52 | Personas mayores y con discapacidad | 08-09-2026 | 08-10-2026 | 3.270 subsidios; 696.510 UF | Res. Ex. 808 de 2026 | [V][M17][C-53223] |
| DS 49 | Individual (compra) | No se realizó en la fecha programada | — | La Circular 5 programaba 2.570 unidades | — | [V][C-37960][B1] |
| DS 49 | Nuevos terrenos, nacional | Cierres: 28-05, 01-09, 08-10 y 10-12 | — | 6.364.440 UF | Res. Ex. 685 de 05-05-2026 | [V][L7] |
| DS 49 | Sitio propio, densificación, pequeño condominio, autoconstrucción | Cierres: 04-06, 27-08, 22-10 y 15-12 | — | Por región, colectiva e individual | Res. Ex. 684 de 05-05-2026 | [V][L5] |
| DS 49 | Dos fases, autoconstrucción e industrialización | Cierres: 28-05, 27-08, 22-10 y 15-12 | — | 1.067.967 UF | Res. Ex. 682 de 05-05-2026 | [V][L6] |
| DS 49 | Suelo público | Cierres: 01-09, 29-10 y 10-12 | — | 3.182.218 UF; RM 384.185 | Res. Ex. 959 de 30-06-2026 | [V][L4] |
| DS 19 | Concurso especial regional Antofagasta, terrenos SERVIU | 30-09-2026 | 30-11-2026 | — | — | [V][M17] |
| DS 27 | Capítulo I | 20-08-2026 | 21-09-2026 | — | — | [V][M17] |
| DS 27 | Capítulo II | 07-08-2026 | 02-09-2026 | — | — | [V][M17] |
| DS 27 | Capítulo II, Banco de Materiales para jefas de hogar | 10-09-2026 | 09-10-2026 | 600.000 UF | Res. Ex. 1.314 de 2026 | [V][M17] |
| DS 27 | Capítulo III, condominios sociales | 01-08-2026 | 28-09-2026 | — | — | [V][M17] |
| DS 27 | Capítulo IV | 10-08-2026 | 31-08-2026 | — | — | [V][M17] |
| DS 27 | Polígonos 2026 | 28-09-2026 | 28-12-2026 | — | — | [V][M17] |
| DS 27 | Banco de Materiales, casas y departamentos | 09-11-2026 | 09-12-2026 | 19.433 subsidios; 400.025 UF | No indicada en la ficha | [V][M17][C-146973] |
| Leasing | Inscripción continua | Todo el año | — | — | — | [V][C-5176] |

Abiertos al 6 de diciembre de 2026: Banco de Materiales (hasta el 9), cierres de diciembre de los llamados colectivos DS 49 (10 y 15), DS 10 en Los Lagos (14), DS 10 título I (21), y Ecobarrio rural y polígonos DS 27 (28) [V][M17][B2]. Ninguno es un llamado individual para comprar vivienda.

En los llamados colectivos las fechas son cortes de selección: el proyecto debe estar calificado por el SERVIU a esa fecha.

### 2.2 Otros llamados 2026 (rastreo de las 25 fichas de minvu.gob.cl/postulaciones y del Diario Oficial)

| Programa | Llamado | Fechas | Recursos | Regiones | Resolución |
|---|---|---|---|---|---|
| DS 1 tramo 2 | Damnificados de incendios de enero de 2026, sitio propio o densificación | Desde 04-03-2026 hasta 30-11-2026; selección mensual | 810.000 UF | Biobío: Concepción, Penco, Tomé | Res. Ex. 305 de 24-02-2026 |
| DS 49 | Sitio propio con autoconstrucción asistida, damnificados | 09-04-2026 a 30-11-2026; selección mensual | No indicado | Biobío: Concepción, Penco, Tomé | Res. Ex. 479 de 18-03-2026 |
| DS 49 | Pequeño condominio, densificación y sitio propio, damnificados | 22-04-2026 a 30-11-2026 | No indicado | Biobío | Res. Ex. 603 de 13-04-2026 |
| DS 49 | Nuevos terrenos en comunas con vocación rural | Cierres: 25-06, 01-09, 08-10 y 10-12 | No indicado | RM, O'Higgins, Maule | Res. Ex. 831 de 03-06-2026 |
| DS 49 | Grupos organizados: adquisición de suelo (Glosa 26) | 16-04-2026; segundo cierre el 10-12-2026 | No leído | Comunas y polígonos definidos | Res. Ex. 428 de 10-03-2026 |
| DS 49 | Adscripción de familias a viviendas en nómina de oferta | 19-08-2026 a 03-12-2026 | No indicado | Según proyecto | Res. Ex. 1.258 de 12-08-2026 |
| DS 49 | Comités autogestionados, hasta 40 viviendas | 07-08-2026 a 12-11-2026 | 100.000 UF | RM, comunas indicadas | Res. Ex. 1.150 de 28-07-2026 |
| DS 49 | Micro radicación (mismo llamado de la Res. Ex. 684) | Cierres: 04-06, 27-08, 22-10 y 15-12 | 571.546 UF: colectiva 401.125; individual 170.421 | 15 regiones; Antofagasta sin recursos | Res. Ex. 684 de 05-05-2026 |
| DS 19 | Concurso nacional de proyectos (para inmobiliarias) | 12-05-2026 a 28-08-2026 | Marco de 22.000 unidades | Todas | Res. Ex. 700 de mayo de 2026 |
| DS 10 título II | "Ecobarrio rural", conjunto habitacional, colectiva | Desde julio; cierre el 28-12-2026 | 2.000.000 UF | Valparaíso a La Araucanía; Los Ríos y Los Lagos agregadas | Res. Ex. 1.028 de 10-07-2026 |
| DS 10 título I | Asociación territorial, colectiva | Cierres: 21-09, 20-10 y 21-12 | 2.000.000 UF | Todas | Res. Ex. 1.029 de 10-07-2026 |
| DS 10 | Sitio del residente, familias indígenas | Cierre el 14-12-2026 | 100.000 UF | Los Lagos: San Juan de la Costa | Res. Ex. 1.820 de 2026 |
| DS 27 capítulo III | Condominios sociales | 01-08-2026 a 17-08-2026 según la ficha (el listado dice 28-09) | No leído | Coquimbo, Maule, Ñuble, Los Ríos, Los Lagos, Magallanes | Res. Ex. 1.000 de 07-07-2026 |

Fuente: fichas de llamado y Diario Oficial, leídas por el agente de apoyo [V][B2]; textos en `datos/vivienda/programas/llamados_2026/`. No se encontraron llamados de reconstrucción 2026 para Valparaíso ni Ñuble.

### 2.3 Programa habitacional 2026 según la Circular 5

Circular 5 de la Subsecretaría, febrero de 2026, leída por OCR [V][B1]. Marco inicial: 161.233 subsidios y 72.108.751 UF.

| Programa | Unidades programadas 2026 | Desglose |
|---|---|---|
| DS 49 | 19.587 | Colectivo 16.825 (nuevos terrenos 13.420; micro radicación 462; industrializada y autoconstrucción 963; cooperativas 78). Individual 2.762 (línea regular 2.570) |
| DS 1 | 16.717 | Tramo 1, 4.173; tramo 2, 5.964; tramo 3, 5.580; Arriendo a Precio Justo, 1.000 |
| DS 19 | 22.000 | — |
| DS 52 | 20.000 | Regular 10.000; personas mayores 3.500; otros 6.500 |
| DS 27 | 70.565 | Capítulo I, 279; II, 22.884; III, 21.727; IV, 25.675 |
| DS 10 | 4.864 | — |
| Leasing DS 120 | 5.000 | — |
| DS 140 | 2.500 | No investigado |

- Región Metropolitana: DS 49, 3.110; DS 1, 4.663; DS 19, 6.500; DS 52, 3.849; DS 27, 14.005.
- Lo planificado no se cumplió en fechas: DS 1 estaba previsto para mayo y noviembre (fue en junio y noviembre); arriendo regular para mayo-junio (fue julio-agosto).
- Llamados que la circular planificaba y no aparecen en el sitio: DS 10 vivienda nueva nacional, cooperativas, Arriendo a Precio Justo, entre otros.
- Algunos dígitos del OCR conviene revisarlos contra la imagen.

### 2.4 Anunciado para 2027

- **No hay ningún llamado 2027 con fecha oficial** (DS 1, DS 52, DS 49, DS 19) [V, por ausencia en el sitio].
- Proyecto de Ley de Presupuestos 2027: 166.233 subsidios y 77.914.675 UF. DS 49, 25.000; DS 1, 18.804; DS 19, 22.000; DS 52, 20.000; DS 10, 4.864; DS 120, 5.000; DS 27, 70.565 [V, fuentes secundarias: minuta de Libertad y Desarrollo y BioBío de 04-10-2026][B7]. No confirmé el texto oficial ni si la ley ya se despachó.
- El proyecto recorta el subsidio de arriendo entre 17,1 % y 18,2 % según la fuente, y asentamientos precarios en 48,5 % [V, mismas fuentes][B7].
- Tramo 4: segunda convocatoria "prevista para 2027" con "al menos 10.000 cupos" [V, solo prensa][B6].
- Por patrón 2025-2026, el DS 1 abriría en mayo o junio y en noviembre [I].

## 3. El recorrido de una familia, paso a paso

| # | Paso | Organismo | Cuánto demora | Documento | Falla documentada |
|---|---|---|---|---|---|
| 1 | Enterarse | MINVU (web, Minvu Aló 600 901 1111), SERVIU, municipio, ChileAtiende | — | Ninguno | Comités acusan "falta de información oficial, clara y oportuna" [V][F1]. El Estado no ve la demanda antes de la postulación y aparecen asesores que cobran [V][F2]. Fuentes oficiales contradictorias (tabla 1.9) [V] |
| 2 | Tener Registro Social de Hogares | Ministerio de Desarrollo Social; municipio | Cambios visibles al mes siguiente; recalcular tramo, 15 a 30 días hábiles [V prensa][F11][F12] | Cédula; ClaveÚnica para el trámite en línea | El registro no refleja el hogar real: 53 % de hogares unipersonales contra 22 % en el Censo 2024 [V nota de prensa, estudio presentado en la CChC][F10]. Un cambio de tramo deja fuera sin aviso [I] |
| 3 | Abrir cuenta y ahorrar | BancoEstado, Scotiabank, Coopeuch, Caja Los Andes (con consulta en línea); otras entidades sin ella | 12 meses de antigüedad para DS 1 tramos 1 a 3 | Cédula | Ahorro depositado tarde o con cheque no cuenta [V][L1]. Giros después de la fecha de corte invalidan [V][M3]. Inconsistencias entre datos bancarios y postulación [V][F9]. Ahorro inmovilizado por años en comités [V][F13] |
| 4 | Elegir programa | La familia; orienta SERVIU o minvuconecta.cl | — | Tramo del RSH, monto ahorrado | Siete variables cruzadas (tramo, ahorro, edad, núcleo, propiedad, zona, residencia). Sin herramienta oficial que las cruce, salvo minvuconecta.cl, que no evalué [I] |
| 5 | Postular | MINVU (sistema en línea), SERVIU (OIRS con hora reservada), entidad patrocinante en lo colectivo | Ventana de 10 días hábiles en DS 1; un mes en arriendo [V][L1][L3] | ClaveÚnica; declaración de núcleo (D-1 o DJ49-1); declaración jurada (D-2 o DJ49-2); mandato de ahorro (D-3 o DJ49-3); cédula; residencia definitiva si es extranjero | La vía en línea excluye a quien tiene ahorro en otro banco, un adulto del núcleo sin ClaveÚnica o una situación especial [V][L1]. Entre 21 % y 39 % postula presencial [V][F6][F7][F8]. Horas limitadas [V][L1]. La resolución de arriendo prevé "problemas de la Plataforma" [V][R809]. El llamado individual DS 49 de 2026 no se realizó [V][C-37960] |
| 6 | Esperar el resultado | MINVU publica nómina y resolución | Arriendo 2026: cierre el 7 de agosto; resultados ya publicados en diciembre [V][L3] | — | En 2026 el DS 1 seleccionó a 12,2 % de los postulantes [V][B3]. En 2025 el MINVU informó solo seleccionados [V][F6][F7][F8]. Resultados del primer llamado DS 1: tres meses después del cierre [V][B3]. Desconocimiento de haber sido beneficiado [V][F3]. El puntaje premia postular varias veces: tope de cuatro intentos puntuables en DS 49 [V][N49] |
| 7 | Apelar | SERVIU | — | Formulario de apelación (A-04 en arriendo) | Plazo no publicado en la página del programa [V][M8] |
| 8 | Buscar vivienda o proyecto | La familia; inmobiliarias (DS 19); entidad de asistencia técnico legal en DS 49 compra | Hasta 21 meses (compra) o 24 meses (arriendo) | Certificado de subsidio | Arriendo: 35,7 % no activa; razones: no encontrar vivienda al precio o calidad exigidos [V][F3]. Solo 43,6 % activó alguna vez [V][F4]. Precios de vivienda +110 % desde 2010 contra +34 % de remuneraciones [V, estudio CEP junio 2026] |
| 9 | Proyecto colectivo: comité, entidad, terreno, calificación | Comité; entidad patrocinante; SERVIU; municipio (DOM) | "Excedería los 10 años"; de 12 a 15 según dirigentes [V][F2][F1]. Del subsidio a la entrega: 23,1 meses promedio 2016-2019 [V][F2] | Personalidad jurídica, proyecto, promesa de terreno | Quiebras y abandono de obra [V][F16][F17]. Deuda del SERVIU con constructoras [V, gremio][F18]. El MINVU reconoce paralizaciones y desistimiento de entidades [V][F19]. Estafas (sección 4.4) |
| 10 | Aplicar el subsidio | SERVIU; banco si hay crédito; notaría | — | Promesa de compraventa; tasación; estudio de títulos; en arriendo, contrato tipo y seis documentos del arrendador | El arrendador debe aceptar un trámite con Conservador, notaría y SERVIU [V][M8]. Más de 680 familias esperaban el pago de subsidios ya aplicados en el SERVIU Metropolitano [V][F14] |
| 11 | Escriturar e inscribir | Notaría; Conservador de Bienes Raíces; SERVIU paga al vendedor | Hasta 18 meses extra para cobrar en DS 1 [V][N1] | Escritura inscrita; prohibición de vender por 5 años inscrita; recepción municipal [V][G1] | Proyecto en Antofagasta: recepción en 2019 y la Corte debió ordenar las escrituras en 2025 [V][F20]. 106 proyectos entregados con daños [V prensa][F21] |
| 12 | Después | SERVIU; Conservador | Prohibición de 5 años (15 con subsidio de localización) [V][C-7147] | Escritura | Venta anticipada solo con "movilidad habitacional" autorizada por el SERVIU [V][C-7147]. Divorcio: hay que "borrar la marca" de beneficio anterior para volver a postular [V][C-80547] |

**Pagos al final del camino en DS 1** [V][G1]: certificado endosado, escritura inscrita, inscripción de la prohibición por 5 años, permiso de edificación y recepción municipal; en vivienda usada, tasación e informe de habitabilidad.

**Compra con DS 49** [V][G49]: una entidad de asistencia técnico legal hace el informe técnico, el estudio de títulos, la tasación, la escritura y los trámites notariales; la paga el MINVU. El vendedor de una vivienda usada puede recibir un bono de 50 UF si compra otra vivienda.

## 4. Comités de vivienda y entidades patrocinantes

### 4.1 Comité de vivienda

- Es una organización comunitaria funcional de la Ley 19.418, con personalidad jurídica y sin fines de lucro [V][F24, texto original de 1997].
- Mínimo: 15 personas en zona urbana y 10 en rural [V][F24]. No verifiqué si la versión vigente de la ley mantiene esos números.
- Se constituye en asamblea ante funcionario municipal, oficial del Registro Civil o notario. El acta se deposita en la secretaría municipal dentro de 30 días y con eso obtiene personalidad jurídica [V][F24].
- El DS 49 exige "un grupo organizado que cuente con personalidad jurídica" (artículo 7). Con menos de 10 familias no se exige [V][N49][F23].
- Tamaño: 10 a 160 postulantes hábiles en nuevos terrenos; 2 a 160 en las demás tipologías [V][N49].
- La postulación colectiva va "vinculada a un proyecto habitacional y a una Entidad Patrocinante, quien efectuará dicha postulación" [V][N49].
- El MINVU publicó en enero de 2026 un cuadernillo para comités [V][F1].

### 4.2 Entidad patrocinante

- Persona natural o jurídica, pública o privada, con o sin fines de lucro. Asesora la postulación, elabora los proyectos, da asesoría legal y acompaña hasta el término [V][EP].
- Tiene tres nombres según el programa: entidad patrocinante (DS 49), prestador de servicios de asistencia técnica (ex DS 255) y entidad de gestión rural (DS 10) [V][EP].
- Para operar firma un Convenio Regional de Asistencia Técnica con la SEREMI de cada región [V][EP][C-5388].
- Los municipios y el SERVIU pueden ser entidad patrocinante [V][L6].
- Organiza la demanda, contrata las obras y tramita la recepción y la inscripción en el Conservador (DS 49, artículo 53) [V][F23].
- **No puede cobrar a las familias.** El portal lo dice en mayúsculas [V][EP]. El artículo 53 del DS 49 lo prohíbe y la Res. Ex. 1.875 de 2015 lo repite; la única excepción son "provisiones de fondos a rendir", con autorización previa del SERVIU [V][F23][F25].
- Los honorarios los paga el SERVIU, en UF por familia [V][F25].
- Una entidad no puede ser a la vez constructora del mismo proyecto (Contraloría, dictamen E44913N25 de 21-03-2025) [V][F34].

### 4.3 Registros públicos

| Registro | Dónde | Formato | Dato |
|---|---|---|---|
| Entidades habilitadas por región | https://proveedores-tecnicos.minvu.gob.cl/entidades-patrocinantes/ | PDF mensual impreso desde una planilla; el nombre del archivo cambia cada mes | 1.327 filas región-entidad; 1.191 RUT distintos; 216 municipalidades; RM 240, Biobío 186 [V, conteo del agente de apoyo sobre la nómina de diciembre de 2026][F28] |
| Calificaciones de entidades | Mismo portal | PDF | 609 calificaciones: 225 "Bueno", 348 "Aceptable", 36 "Malo" [V, conteo del agente de apoyo][F29] |
| Consulta de vigencia | https://appregistrostecnicos.minvu.cl/CONSULTAESTADOVIGENCIA/BUSQUEDA.aspx | Formulario web | No probado |
| Contratistas, constructores de vivienda social, consultores | Mismo portal | Consulta en línea; sin nómina descargable encontrada | [V][F30] |

No guardé las nóminas en el repo porque traen RUT, teléfonos y correos, y hay personas naturales entre las entidades. Solo quedaron los agregados.

### 4.4 Problemas conocidos

| Caso | Dónde y cuándo | Familias | Monto | Modalidad | Fuente |
|---|---|---|---|---|---|
| Falsa funcionaria y "presidenta de comités" | Alto Hospicio e Iquique, 2023 a 2026 | Cerca de 200 | $259 millones a $400 millones según la fuente | Cupos falsos | [V][F35] |
| Falsos cupos SERVIU | Antofagasta, 2026 | Al menos 13 denuncias | Más de $23 millones | Documentos falsos | [V][F36] |
| Falsos miembros de comité | Tomé, febrero de 2026, damnificados de incendios | No cuantificado | $385.000 a $480.000 por familia | Suplantan un comité real | [V][F37] |
| Dirigentas de comité | Chalinga (Illapel), 2011-2019 | 119 | $130 millones | Apropiación desde la cuenta del comité | [V][F38] |
| Dirigenta, compra de terreno | Palmilla, desde 2020 | 56 | $738 millones recaudados | Autogestión de terreno fuera del sistema | [V][F39] |
| Pagos "para adelantar" la casa | Curicó, agosto de 2025 | Más de 400 | $200.000 a $3 millones por familia | Cobros por agilizar | [V][F40] |
| Comités creados para recaudar | Iquique, 2022-2023 | Cerca de 120 | $145 millones | Proyecto en terreno inviable | [V][F41] |
| Entidad que desaparece | La Pintana, informado en 2019 | Más de 30 | Más de $2 millones | "Boletas a rendir" | [V][F31] |
| Comité nunca inscrito en SERVIU | Coquimbo | Más de 700 | No informado | Tesorera | [R] |

- El MINVU reconoce "estafas y prácticas lucrativas en algunos dirigentes, favorecidas por vacíos normativos" [V][F1].
- Proyectos paralizados: casos en Renca (2021) y San Ignacio (2025) [V][F16][F17]. No existe un catastro nacional público.
- No encontré una lista pública de entidades eliminadas del convenio.

**Frases oficiales útiles para el asistente** [V][F31][F32]
- "La postulación a los subsidios habitacionales es gratis, nadie te puede cobrar."
- "El subsidio no se vende ni se consigue, para obtenerlo es necesario postular."
- "Solo te pueden asesorar Entidades Patrocinantes que tengan convenio vigente con Minvu."
- "Ningún trámite que realiza Serviu tiene costo." Canal de denuncia: denuncia.minvu.cl y 600 901 1111.

## 5. Glosario de 30 términos

| # | Término | Definición simple | Fuente |
|---|---|---|---|
| 1 | Subsidio habitacional | Dinero que entrega el Estado para comprar, construir, arrendar o mejorar una vivienda. No se devuelve | [M14] |
| 2 | MINVU | Ministerio de Vivienda y Urbanismo. Define los programas y hace los llamados | [M14] |
| 3 | SERVIU | Servicio de Vivienda y Urbanización de cada región. Recibe postulaciones, revisa proyectos y paga los subsidios | [M14] |
| 4 | SEREMI | Secretaría regional del ministerio. Firma los convenios con las entidades y otorga algunos plazos | [EP][N1] |
| 5 | OIRS | Oficina de Informaciones, Reclamos y Sugerencias del SERVIU. Ahí se postula presencialmente, con hora | [L1] |
| 6 | RSH (Registro Social de Hogares) | Registro del Ministerio de Desarrollo Social que califica a cada hogar según sus ingresos y condiciones | [M14] |
| 7 | Tramo o CSE (calificación socioeconómica) | Porcentaje del RSH: 40 % es el grupo de menores ingresos. Cada subsidio fija un tramo máximo | [M1][M3] |
| 8 | Tramo del DS 1 | Otra cosa distinta: los tramos 1 a 4 del DS 1 son rangos de precio de vivienda, no el tramo del RSH | [M3][L2] |
| 9 | UF (Unidad de Fomento) | Unidad que se reajusta con la inflación. En noviembre de 2026, cerca de $41.270 | [L1] |
| 10 | Cuenta de ahorro para la vivienda | Cuenta bancaria especial (la "libreta"). El ahorro mínimo debe estar ahí antes de postular | [M14] |
| 11 | Ahorro mínimo | Monto en UF que exige cada programa, depositado al último día del mes anterior | [M14] |
| 12 | Mandato de ahorro | Formulario que autoriza al MINVU a consultar y retener el ahorro | [M1] |
| 13 | Núcleo familiar | Las personas con las que se postula. Deben figurar en el RSH del postulante | [M1][N1] |
| 14 | Postulante unipersonal | Quien postula solo. Permitido solo en casos definidos por cada programa | [M1] |
| 15 | Llamado | Período en que se abre la postulación. Cada llamado tiene su resolución con fechas, cupos y reglas | [M14][R1650] |
| 16 | Llamado en condiciones especiales | Llamado que cambia algunas reglas del decreto para un grupo o zona | [L4] |
| 17 | Resolución exenta | Documento del ministerio que abre un llamado o aprueba una selección | [R809] |
| 18 | Puntaje | Suma de puntos por familia, vulnerabilidad, ahorro y antigüedad. Ordena a los postulantes | [N49][N1] |
| 19 | Puntaje de corte | El puntaje del último seleccionado en una región. Cambia en cada llamado | [N52][F9] |
| 20 | Nómina | Lista oficial de seleccionados que publica el MINVU | [L3] |
| 21 | Certificado de subsidio | Documento que acredita que se ganó el subsidio. Tiene fecha de vencimiento | [M14] |
| 22 | Vigencia y prórroga | Plazo para usar el subsidio (21 meses en compra) y su extensión | [M14][N1] |
| 23 | Entidad patrocinante (EP) | Organización con convenio con el MINVU que arma el proyecto y postula al grupo. No puede cobrar a las familias | [EP] |
| 24 | Comité de vivienda | Grupo de familias con personalidad jurídica que postula en conjunto | [N49] |
| 25 | Proyecto calificado | Proyecto que el SERVIU revisó y aprobó, de forma condicional o definitiva | [L4] |
| 26 | Construcción en nuevos terrenos (CNT) | Conjunto de 10 a 160 viviendas con urbanización y áreas verdes | [M2] |
| 27 | Sitio propio y densificación predial | Construir en el terreno del postulante, o una vivienda más donde ya hay otra | [M2] |
| 28 | Copago | La parte del arriendo que paga la familia cada mes en el subsidio de arriendo | [M8] |
| 29 | Conservador de Bienes Raíces (CBR) | Oficina donde se inscribe la propiedad. Sin inscripción no hay dueño legal | [G1] |
| 30 | Prohibición de enajenar | Impedimento de vender o arrendar la vivienda subsidiada por 5 años | [G1][C-7147] |

Términos de reserva: DOM (Dirección de Obras Municipales), recepción final, ClaveÚnica, movilidad habitacional, residencia definitiva, ATL (asistencia técnico legal), leasing, densificación en altura.

## 6. Las 40 preguntas frecuentes, con respuesta oficial

La sección de preguntas frecuentes del MINVU sobre subsidios tiene solo 11 preguntas [V][M14]. El resto de las respuestas sale de las páginas de programa, las fichas de ChileAtiende, las guías y las resoluciones. No pude leer comentarios de redes sociales del MINVU (requieren sesión). Las preguntas 29 a 40 son las que la prensa de servicio repite en cada llamado [I].

| # | Pregunta | Respuesta oficial | Fuente |
|---|---|---|---|
| 1 | ¿Qué es un subsidio habitacional? | Un aporte del Estado que no se restituye. Hay que postular en las fechas de cada programa | [M14] |
| 2 | ¿Qué tipos de subsidios hay? | Para comprar, construir, arrendar, mejorar el entorno o ampliar | [M14] |
| 3 | ¿Qué es el Registro Social de Hogares? | El sistema del Ministerio de Desarrollo Social que califica a las familias para definir a qué beneficios acceden | [M14] |
| 4 | ¿Cómo sé mi tramo? | En registrosocial.gob.cl, en el 800 104 777 o en el municipio; también en Mi ChileAtiende con ClaveÚnica | [M3][C-19094] |
| 5 | ¿Cuánto ahorro necesito? | Depende del programa: 10 UF (DS 49), 30, 40, 80 o 200 UF (DS 1), 4 UF (arriendo) | [M1][L1][L2][M8] |
| 6 | ¿Hasta cuándo puedo depositar? | Hasta el último día del mes anterior a la postulación. Desde ahí no se debe girar | [M14] |
| 7 | ¿Qué antigüedad debe tener la cuenta? | Solo el subsidio de sectores medios exige 12 meses. El tramo 4 no | [M14][L2] |
| 8 | ¿Dónde abro la cuenta? | En un banco o entidad financiera. Para postular en línea: BancoEstado, Scotiabank, Coopeuch o Caja Los Andes | [M14][L1] |
| 9 | ¿La cuenta puede estar a nombre de mi pareja? | Sí: del postulante, su cónyuge o conviviente civil | [L1] |
| 10 | Deposité el último día después de las 14:00, ¿sirve? | No. Se considera disponible el día hábil siguiente y queda fuera | [L1] |
| 11 | Saqué plata después de la fecha de corte, ¿quedo fuera? | En el llamado de noviembre de 2026, no, si repone el monto antes de postular | [L1] |
| 12 | ¿Puedo postular solo? | DS 49: solo personas mayores, viudas, con discapacidad, indígenas o Valech. Arriendo: solo mayores de 60. DS 1: sí | [M1][M8][N1] |
| 13 | Soy extranjero, ¿puedo postular? | DS 49 y DS 1: con residencia definitiva. Arriendo: con cédula para extranjeros vigente | [M1][M3][M8] |
| 14 | ¿Puedo postular si tengo una propiedad? | No. Tampoco si la tiene el cónyuge, conviviente civil u otro integrante declarado | [M7][C-19094] |
| 15 | Tengo derechos de herencia sobre una casa, ¿puedo? | Sí, presentando dominio vigente o escritura. En DS 49 incluso puede comprar esa vivienda | [R1650][G49] |
| 16 | ¿Necesito crédito hipotecario? | DS 49: no. DS 1: recursos propios o crédito por la diferencia | [M1][G1] |
| 17 | ¿Debo llevar preaprobación del banco? | La regla la exige en tramo 3. Los llamados de 2026 la eximieron | [M5][L1] |
| 18 | ¿Cómo postulo? | En línea con ClaveÚnica, por propuesta automática o presencial con hora reservada en el SERVIU | [L1] |
| 19 | ¿Los demás adultos de mi familia necesitan ClaveÚnica? | Sí, para postular en línea, salvo cónyuge o conviviente civil | [L1] |
| 20 | No quedé seleccionado, ¿debo postular de nuevo? | En DS 1 recibe una propuesta automática, pero debe aceptarla para participar | [L1] |
| 21 | ¿Postular varias veces suma puntos? | Sí: 40 por intento en DS 49 (tope 160), 25 en DS 1, 20 en arriendo | [N49][N1][N52] |
| 22 | ¿Qué da más puntaje? | Integrantes del núcleo, niños, personas mayores, discapacidad, hacinamiento, ahorro y su antigüedad | [N49][N1] |
| 23 | ¿Dónde veo los resultados? | En el sitio del MINVU, en la página del llamado | [C-29888][L3] |
| 24 | ¿Cuánto dura el subsidio una vez ganado? | 21 meses el certificado de compra; 24 meses para el primer contrato de arriendo | [M14][M8] |
| 25 | ¿Puedo pedir prórroga? | Sí; los requisitos dependen del programa | [M14] |
| 26 | Se me venció el certificado del DS 1, ¿lo perdí? | Hay 18 meses adicionales para presentarlo a cobro; luego puede pedirse un nuevo plazo de hasta 180 días | [N1][G1] |
| 27 | Perdí el certificado, ¿qué hago? | Declaración jurada de pérdida con ClaveÚnica y presentarse en el SERVIU con cédula | [M1] |
| 28 | ¿Dónde cobro el subsidio? | Lo gestiona el SERVIU, tras revisar la documentación; se paga al vendedor | [M14][G49] |
| 29 | ¿Puedo comprarle la casa a un familiar? | No, en vivienda usada con DS 1: excluye padres, hijos, abuelos, nietos, hermanos, sobrinos, tíos, primos y cuñados | [G1] |
| 30 | ¿Puedo arrendarle a un pariente con el subsidio de arriendo? | No. El arrendador no puede tener parentesco con el beneficiario ni con su grupo | [M8] |
| 31 | ¿Puedo vender o arrendar la casa que compré con subsidio? | No durante 5 años. Antes, solo con autorización de movilidad habitacional | [G1][C-7147] |
| 32 | ¿Cómo levanto la prohibición después de los 5 años? | En el Conservador de Bienes Raíces donde está inscrita, a petición del interesado | [M15] |
| 33 | ¿Puedo tener subsidio de arriendo y postular a compra? | Sí. Y 24 meses de copago dan 60 UF extra y hasta 240 puntos en DS 1 | [C-29888][G1][N1] |
| 34 | Me divorcié y el subsidio quedó a nombre de mi ex, ¿puedo postular? | Sí, pidiendo "borrar la marca de beneficio anterior" con la sentencia de divorcio | [C-80547] |
| 35 | ¿Alguien me puede cobrar por postular o por un cupo? | No. Postular es gratis y las entidades no pueden cobrar a las familias | [EP][F31] |
| 36 | ¿Cómo sé si una entidad patrocinante es real? | Debe figurar en la nómina regional del portal Proveedores Técnicos y tener convenio vigente | [EP][F32] |
| 37 | ¿Cuántas personas necesito para un comité? | Entre 10 y 160 familias en nuevos terrenos; desde 2 en pequeño condominio o sitio propio | [M2][N49] |
| 38 | ¿Qué hago si tengo subsidio y no encuentro vivienda? | Vivienda nueva o usada de libre elección; proyectos DS 19 con cupo; con DS 1, pedir cambio al tramo 4 | [G49][M7][C-147994] |
| 39 | ¿Cómo uso el subsidio de arriendo? | Seis pasos: buscar vivienda, reunir documentos del dueño, emitir contrato, notaría, validar en SERVIU, primer copago | [M8] |
| 40 | ¿Quién responde por fallas de la vivienda nueva? | Hay preguntas oficiales sobre garantía y responsabilidad en la sección "Calidad de la construcción" | [V, texto guardado en el corpus] |

Preguntas trampa para probar al asistente: la 17 (regla contra llamado), la 13 (cambia por programa), la 24 (cambia por programa), la 37 (fuentes contradictorias) y "¿cuándo abre el DS 49 individual?" (no hay fecha oficial).

## 7. Lo que no pude confirmar

- Fecha de un nuevo llamado individual del DS 49. ChileAtiende solo dice que no se hizo en la fecha programada.
- Cupos regionales del DS 1 de noviembre de 2026 y cupos del tramo 4: las tablas de las resoluciones escaneadas no se leen con OCR.
- Tablas de puntaje por hacinamiento, tipo de vivienda y ahorro: en BCN están como imagen.
- Montos de subsidio del DS 10 y del leasing: publicados como gráfico o sin cifra.
- Texto consolidado del DS 27 y del DS 120 en BCN: no di con el identificador de norma; el buscador de BCN bloqueó las consultas repetidas.
- Anexo técnico de micro radicación.
- Número de postulantes y tasa de selección de los llamados de arriendo y del DS 49. Solo la tengo para el primer llamado DS 1 de 2026.
- Resultados del segundo llamado DS 1 y del tramo 4: no publicados al 6 de diciembre.
- Texto oficial del presupuesto 2027 del MINVU y estado de su tramitación.
- Plazos de apelación por programa.
- Comentarios de redes sociales del MINVU y foros: no accesibles sin sesión.
- Versión vigente de la Ley 19.418 (usé el texto de 1997 obtenido por el agente de apoyo).
- Si minvuconecta.cl ya ofrece un orientador de programas equivalente a lo que el equipo quiere construir. Conviene revisarlo antes de la demo.

## Anexo A. Fuentes sobre fallas, comités y estafas (F1 a F44)

Los textos están en `datos/vivienda/programas/fallas_y_comites/`. Cada archivo parte con su URL.

| Clave | Qué es | URL |
|---|---|---|
| F1 | MINVU, cuadernillo para comités, enero de 2026 | https://www.minvu.gob.cl/wp-content/uploads/2026/01/Cuadernillo-Comites-enero-2026.pdf |
| F2 | DIPRES, evaluación del DS 49, informe final, junio de 2020 | https://www.dipres.gob.cl/597/articles-205713_informe_final.pdf |
| F3 | DIPRES, evaluación focalizada del DS 52, 2019 | https://www.dipres.gob.cl/597/articles-189331_r_ejecutivo_institucional.pdf |
| F4 | Evaluación de impacto del subsidio de arriendo, abril de 2023 | https://www.dipres.gob.cl/597/articles-341576_informe_final.pdf |
| F5 | DIPRES, evaluación del DS 1, agosto de 2014 | https://www.dipres.gob.cl/597/articles-141234_informe_final.pdf |
| F6 | MINVU, resultados del primer llamado DS 1 de 2025 | https://www.minvu.gob.cl/noticia/minvu-informa-que-mas-de-6-900-familias-fueron-beneficiadas-en-el-primer-llamado-nacional-de-2025-al-subsidio-para-sectores-medios/ |
| F7 | MINVU, resultados del segundo llamado DS 1 de 2025 | https://www.minvu.gob.cl/noticia/minvu-anuncia-que-cerca-de-7-800-familias-fueron-beneficiadas-en-el-segundo-llamado-nacional-de-2025-al-subsidio-para-sectores-medios/ |
| F8 | MINVU, resultados de arriendo 2025 | https://www.minvu.gob.cl/noticia/minvu-informa-que-ya-estan-disponibles-los-resultados-del-llamado-de-2025-al-subsidio-de-arriendo-regular/ |
| F9 | MINVU, llamado individual DS 49 (página sin fecha) | https://www.minvu.gob.cl/llamado-individual-fondo-solidario-eleccion-de-vivienda/ |
| F10 | Radio Agricultura, estudio sobre brechas del RSH, 01-12-2026 | https://www.radioagricultura.cl/noticias/nacional/estudio-advierte-brechas-en-el-registro-social-de-hogares-que-podrian-afectar-la-focalizacion-de-los-subsidios-habitacionales_20261201/ |
| F11 | Meganoticias, fechas de actualización del RSH, 12-08-2024 | https://www.meganoticias.cl/dato-util/455663-registro-social-de-hogares-cuando-cierre-modificaciones-pdp-12-8-2024.html |
| F12 | El Mostrador, actualización del RSH, 09-08-2026 | https://www.elmostrador.cl/datos-utiles/2026/08/09/registro-social-de-hogares-actualizacion-de-datos/ |
| F13 | La Tercera, 1.507 familias de San Antonio, 16-03-2025 | https://www.latercera.com/la-tercera-domingo/noticia/las-1507-familias-de-san-antonio-que-el-gobierno-olvido/ |
| F14 | CIPER, pagos atrasados del SERVIU Metropolitano, 01-09-2025 | https://www.ciperchile.cl/2025/09/01/mas-de-680-familias-esperan-el-pago-de-subsidios-serviu-metropolitano-acumula-retrasos-pese-a-tener-la-mitad-del-presupuesto-sin-ejecutar/ |
| F16 | Meganoticias, quiebra de constructora en Renca, 19-10-2021 | https://www.meganoticias.cl/nacional/355647-quiebre-de-empresa-constructora-familias-afectadas-casa-propia-renca-19-10-2021.html |
| F17 | Meganoticias, abandono de obra en San Ignacio, 11-10-2025 | https://www.meganoticias.cl/nacional/502269-denuncian-constructora-abandono-viviendas-sociales-san-ignacio-region-nuble-asi-quedaron-hogares-11-10-2025.html |
| F18 | Cooperativa, desarrolladores advierten quiebras, 03-10-2025 | https://cooperativa.cl/noticias/pais/vivienda/viviendas-sociales/crisis-en-minvu-desarrolladores-advierten-de-ola-de-quiebras-si-deficit/2025-10-03/085225.html |
| F19 | MINVU, informe final del Plan de Emergencia Habitacional, marzo de 2026 | https://www.minvu.gob.cl/wp-content/uploads/2026/03/INFORME-PEH.pdf |
| F20 | Diario Constitucional, Corte ordena escrituras, 04-05-2025 | https://www.diarioconstitucional.cl/2025/05/04/corte-ordena-a-serviu-otorgar-escrituras-para-inscribir-viviendas-entregadas-en-2019-con-subsidio-habitacional/ |
| F21 | Emol, viviendas entregadas con daños, 30-07-2026 | https://www.emol.com/noticias/Nacional/2026/07/30/1207056/viviendas-entregadas-gobierno-boric-danos.html |
| F23 | DS 49 en BCN | https://www.bcn.cl/leychile/navegar?idNorma=1039424 |
| F24 | Ley 19.418 en BCN | https://www.bcn.cl/leychile/navegar?idNorma=70040 |
| F25 | Res. Ex. 1.875 de 2015, asistencia técnica | https://www.minvu.gob.cl/wp-content/uploads/2026/08/Res.-Ex.-1.875-de-2015-Asistencia-Tecnica.pdf |
| F28 | Nómina de entidades habilitadas, diciembre de 2026 (no guardada) | https://proveedores-tecnicos.minvu.gob.cl/wp-content/uploads/2017/04/Nomina-de-entidades-habilitadas-a-operar-por-region-Diciembre-2026.pdf |
| F29 | Calificaciones de entidades (no guardada) | https://proveedores-tecnicos.minvu.gob.cl/wp-content/uploads/2023/04/LISTADO-DE-CALIFICACIONES-DE-ENTIDADES-PATROCINANTES-PROCESO-2026-2.pdf |
| F30 | Registros de contratistas, constructores y consultores | https://proveedores-tecnicos.minvu.gob.cl/registro-de-contratistas-2/ |
| F31 | MINVU, campaña contra estafas, 19-07-2019 | https://www.minvu.gob.cl/noticia/noticias/ministro-cristian-monckeberg-lanza-campana-para-evitar-estafas-con-subsidios-habitacionales/ |
| F32 | MINVU, folleto de buenas prácticas, abril de 2025 | https://www.minvu.gob.cl/wp-content/uploads/2025/04/Folleto-buenas-practicas.pdf |
| F34 | Contraloría, dictamen E44913N25 | https://www.contraloria.cl/pdfbuscador/dictamenes/E44913N25/html |
| F35 | 24 Horas y BioBío, estafa en Tarapacá, 2026 | https://www.biobiochile.cl/noticias/nacional/region-de-tarapaca/2026/08/04/prision-preventiva-para-imputada-de-obtener-mas-de-250-millones-mediante-estafa-habitacional.shtml |
| F36 | BioBío, falsos cupos en Antofagasta, 06-08-2026 | https://www.biobiochile.cl/noticias/nacional/region-de-antofagasta/2026/08/06/antofagasta-mujer-habria-estafado-por-23-millones-a-familias-vulnerables-con-falsos-cupos-serviu.shtml |
| F37 | BioBío, estafa a damnificados en Tomé, 06-02-2026 | https://www.biobiochile.cl/noticias/nacional/region-del-bio-bio/2026/02/06/cruel-estafa-a-damnificados-familia-deposito-mas-de-400-a-falsos-miembros-de-comite-de-vivienda.shtml |
| F38 | Meganoticias, comité de Illapel, 02-12-2024 | https://www.meganoticias.cl/nacional/468365-se-habrian-quedado-con-130-millones-acusadas-apropiarse-dinero-comite-de-vivienda-arresto-brk-02-12-2024.html |
| F39 | Meganoticias, Palmilla, 15-07-2024 | https://www.meganoticias.cl/nacional/452933-estafa-terrenos-palmilla-dirigenta-se-quedo-con-ahorros-brk-15-07-2024.html |
| F40 | 24 Horas, más de 400 familias en Curicó | https://www.24horas.cl/regiones/el-sueno-de-la-casa-propia-se-derrumbo-mas-de-400-familias-acusan-estafas |
| F41 | Diario Financiero, comités en Iquique | https://www.df.cl/regiones/tarapaca/hijo-de-ex-senador-fulvio-rossi-es-formalizado-por-estafa-por-145-millones |

Las cifras de F1, F6 a F9, F19 y F31 son del MINVU (parte interesada). F18 es de un gremio. F2 a F5 son evaluaciones encargadas por DIPRES a paneles externos. F14 es periodismo independiente.

## Anexo B. Fuentes del calendario (B1 a B7)

Textos en `datos/vivienda/programas/llamados_2026/`.

| Clave | Qué es | URL o archivo |
|---|---|---|
| B1 | Circular 5, Programa Habitacional 2026 (OCR) | `datos/2026_MINVU_circular-5-programa-habitacional-2026.pdf`; OCR en `llamados_2026/circular5_programa_habitacional_2026_OCR.txt` |
| B2 | Las 25 fichas de llamado del MINVU | https://www.minvu.gob.cl/postulaciones/ (archivos `minvu_post_00` a `minvu_post_24`) |
| B3 | MINVU, resultados del primer llamado DS 1 de 2026 | `llamados_2026/news_ds1_llamado1_resultados.txt` (URL en la primera línea) |
| B4 | MINVU, noticias del tramo 4 (05-06-2026 y 06-11-2026) | `llamados_2026/news_tramo4_expo_vivienda.txt` y `news_4500uf_17nov.txt` |
| B5 | MINVU, cuenta pública y Plan 42K | `llamados_2026/news_cuenta_publica_2026.txt` y `news_plan_42k.txt` |
| B6 | 24 Horas, tramo 4 | https://www.24horas.cl/te-sirve/bonos/subsidio-ds1-tramo-4-requisitos-monto-postulacion |
| B7 | Presupuesto 2027 del MINVU | https://lyd.org/wp-content/uploads/2026/10/Minuta-Presupuesto-2027-Ministerio-de-Vivienda-y-Urbanismo-1.pdf y https://www.biobiochile.cl/noticias/nacional/chile/2026/10/04/presupuesto-2027-del-minvu-sube-58-pero-recorta-casi-a-la-mitad-fondos-para-campamentos.shtml |

B7 son fuentes secundarias: un centro de estudios y un medio. B3 a B5 son del MINVU (parte interesada).
