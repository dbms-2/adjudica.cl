# Caminos nuevos: requisitos verificados de cinco programas

Fecha de consulta de todas las fuentes: **6 de diciembre de 2026**.
Ficha para contrastar las reglas que se están programando. Los llamados y sus fechas están en `datos_demo/llamados.json`.

## Cómo leer esta ficha

Cada dato lleva una marca:

- **[confirmado hoy]**: leído hoy en la página oficial o en el Diario Oficial.
- **[investigación previa]**: consta solo en `docs/investigacion/vivienda/02-programas-y-postulacion.md` del equipo; no se releyó hoy.
- **[texto de la norma en chunks.jsonl]**: texto del decreto en `datos_demo/chunks.jsonl` (versión de BCN). Ojo: es la versión consolidada que descargó el equipo, y las tablas de ahorro vienen como imagen, sin cifras.

La columna «¿Regla fija?» dice si el dato puede codificarse como regla o si cambia en cada llamado. **«Por llamado» significa que no debe codificarse como regla fija**: debe mostrarse como «valor habitual, lo confirma la resolución del llamado».

Hallazgo principal: **en los cinco programas, el tramo máximo del Registro Social de Hogares (RSH) y el ahorro efectivo los fija la resolución de cada llamado**, y los llamados de 2026 se apartaron del decreto y de la página del programa en casi todos los casos (ver «Contradicciones»).

## Fuentes

| Clave | Fuente | URL |
|---|---|---|
| M2 | MINVU, programa DS 49 construir | https://www.minvu.gob.cl/beneficio/vivienda/subsidio-para-construir-una-vivienda-de-hasta-950-uf-ds49/ |
| L5 | MINVU, llamado DS 49 sitio propio, densificación y pequeño condominio 2026 (Res. Ex. 684) | https://www.minvu.gob.cl/postulacion/llamado-en-condiciones-especiales-del-ds49-para-construccion-en-sitio-propio-densificacion-predial-y-pequeno-condominio-incluyendo-el-procedimiento-de-autoconstruccion-asistida-2026/ |
| R1894 | Diario Oficial 02-12-2026, Res. Ex. 1.894 (modifica la 684 y selecciona el corte del 22 de octubre) | https://www.diariooficial.interior.gob.cl/publicaciones/2026/12/02/44614/01/2910974.pdf |
| C-82745 | ChileAtiende, DS 49 construir | https://www.chileatiende.gob.cl/fichas/82745 |
| M10 | MINVU, programa DS 27 capítulo II | https://www.minvu.gob.cl/beneficio/vivienda/programa-de-mejoramiento-de-viviendas-y-barrios-proyectos-para-la-vivienda/ |
| L27 | MINVU, llamado nacional DS 27 capítulo II 2026 (cerrado) | https://www.minvu.gob.cl/postulacion/llamado-nacional-en-condiciones-especiales-ano-2026-proyectos-para-la-vivienda-capitulo-ii-d-s-27/ |
| LPOL | MINVU, llamado Polígonos 2026 | https://www.minvu.gob.cl/postulacion/llamado-poligonos-2026-mejoramiento-de-viviendas-equipamiento-comunitario-y-condominios-en-territorios-priorizados/ |
| LBM | MINVU, llamado Banco de Materiales casas y departamentos 2026 | https://www.minvu.gob.cl/postulacion/llamado-nacional-en-condiciones-especiales-ano-2026-en-modalidad-banco-de-materiales-para-casas-y-departamentos-d-s-27/ |
| R1729 | Diario Oficial 17-11-2026, Res. Ex. 1.729 (llamado Banco de Materiales) | https://www.diariooficial.interior.gob.cl/publicaciones/2026/11/17/44601/01/2901856.pdf |
| LBM1 | MINVU, llamado Banco de Materiales anterior, septiembre-octubre 2026 (cerrado) | https://www.minvu.gob.cl/postulacion/llamado-nacional-en-condiciones-especiales-ano-2026-proyectos-para-la-vivienda-en-modalidad-banco-de-materiales-capitulo-ii-d-s-27/ |
| C-146973 | ChileAtiende, Banco de Materiales | https://www.chileatiende.gob.cl/fichas/146973 |
| M12 | MINVU, programa DS 10 sitio del residente | https://www.minvu.gob.cl/beneficio/vivienda/programa-de-habitabilidad-rural-construccion-en-sitio-del-residente-localidades-de-hasta-5-000-habitantes/ |
| M13 | MINVU, programa DS 10 mejoramiento y ampliación | https://www.minvu.gob.cl/beneficio/vivienda/programa-de-habitabilidad-rural-mejoramiento-y-ampliacion-de-vivienda-existente-localidades-de-hasta-5-000-habitantes/ |
| R1028 | Diario Oficial 17-07-2026, Res. Ex. 1.028 (DS 10 título II, ecobarrio rural) | https://www.diariooficial.interior.gob.cl/publicaciones/2026/07/17/44501/01/2838836.pdf |
| R1029 | Diario Oficial 21-07-2026, Res. Ex. 1.029 (DS 10 título I, asociación territorial) | https://www.diariooficial.interior.gob.cl/publicaciones/2026/07/21/44504/01/2842194.pdf |
| R71 | Diario Oficial 04-12-2026, Res. Ex. 71 SEREMI Los Lagos (DS 10 sitio del residente, San Juan de la Costa) | https://www.diariooficial.interior.gob.cl/publicaciones/2026/12/04/44616/01/2910686.pdf |
| N49 | DS 49 de 2011 en BCN | https://www.bcn.cl/leychile/navegar?idNorma=1039424 |
| N27 | DS 27 de 2016 en BCN | https://www.bcn.cl/leychile/navegar?idNorma=1114960 |
| N10 | DS 10 de 2015 en BCN | https://www.bcn.cl/leychile/navegar?idNorma=1082987 |

BCN no se abrió hoy: los artículos citados de N49, N27 y N10 se leyeron en `chunks.jsonl`.

---

## 1. DS 49: construcción en sitio propio y densificación predial (postulación individual)

| Requisito | Valor | Cita textual | Fuente y marca | ¿Regla fija? |
|---|---|---|---|---|
| Tramo máximo del RSH, sitio propio individual | Hasta el 50 % | «El postulante individual a la tipología de Construcción en Sitio Propio podrá pertenecer hasta el 50% más vulnerable de la población nacional.» | N49 art. 1 [texto de la norma en chunks.jsonl]; M2, L5 y C-82745 [confirmado hoy] | Fija en el decreto; el llamado 2026 la repite |
| Tramo máximo del RSH, densificación predial individual | Hasta el 40 % | «…podrán pertenecer al 50% más vulnerable según Registro Social de Hogares, y al 40% más vulnerable, en tipología Densificación Predial.» | L5 [confirmado hoy] | Por llamado (el decreto solo nombra el 50 % para sitio propio) |
| Ahorro mínimo, postulación individual | 10 UF | «Para Postulaciones individuales se exigirá 10 unidades de Fomento como ahorro mínimo.» | L5 [confirmado hoy]; M2 [confirmado hoy] | Por llamado. La tabla del art. 37 del decreto es una imagen sin texto |
| Ahorro mínimo, postulación en grupo | 10 UF hasta el 40 % del RSH; 15 UF sobre el 40 % y hasta el 90 % | «15 Unidades de Fomento para postulantes ubicados sobre el 40 y hasta el 90%…» | L5 [confirmado hoy] | Por llamado |
| Fecha en que debe estar el ahorro | Último día hábil del mes anterior al ingreso de antecedentes | «…el ahorro debe estar depositado a más tardar el último día hábil del mes anterior al ingreso de los antecedentes…» | M2 [confirmado hoy] | Fija |
| Edad mínima | 18 años | «a) Ser mayor de 18 años.» | N49 art. 3 [texto de la norma en chunks.jsonl]; M2 [confirmado hoy] | Fija |
| Exención de ahorro para personas de 60 años o más | **No consta.** Los 60 años solo permiten postular sin núcleo familiar y dan puntaje | «2. Los adultos mayores de 60 años de edad…» (lista de quienes pueden postular solos) | N49 art. 4 [texto de la norma en chunks.jsonl]; L5 no menciona exención [confirmado hoy] | No codificar exención de ahorro en DS 49 |
| Postular sin familia | Solo personas mayores, viudas, con discapacidad, indígenas o reconocidas en el Informe Valech | «No pueden postular personas solas (familias unipersonales) excepto los Adultos Mayores, viudos/as…» | M2 [confirmado hoy] | Fija |
| Ser o no dueño de una vivienda | No puede ser dueño ni asignatario de una vivienda (tampoco cónyuge, conviviente ni otro integrante del núcleo) | «Las que a la fecha de postular sean propietarias o asignatarias de una vivienda o de una caseta sanitaria…» | N49 art. 4 a) [texto de la norma en chunks.jsonl]; M2 [confirmado hoy] | Fija |
| Ser dueño de un sitio | Sí puede, pero solo para construir en ese sitio | «Los propietarios de uno o más sitios […] sólo podrán postular a este subsidio para efectos de construir en alguno de dichos sitios…» | N49 art. 4 b) [texto de la norma en chunks.jsonl] | Fija |
| Acreditación del terreno, sitio propio | 11 formas. Las principales: dominio inscrito a nombre del postulante o cónyuge; tierras indígenas con certificado de CONADI; **usufructo o derecho real de uso inscrito, otorgado por el dueño a un pariente hasta el cuarto grado**; comunidad agrícola; cooperativa; certificados de Bienes Nacionales | «…usufructo o derecho real de uso por el propietario del terreno sobre una determinada porción del mismo, a favor del postulante que sea ascendiente o descendiente de aquél, o pariente por consanguinidad o por afinidad, o colateral hasta el cuarto grado inclusive.» | N49 art. 3 j) [texto de la norma en chunks.jsonl] | Fija. Este es el dato clave para «terreno de un familiar» |
| Acreditación del terreno, densificación predial | Promesa de compraventa o de cesión de derechos por escritura pública, más dominio vigente del cedente | «1. Contrato de promesa de compraventa o promesa de cesión de derechos del predio en que se emplazará el proyecto, otorgado por escritura pública…» | N49 art. 3 k) [texto de la norma en chunks.jsonl] | Fija |
| Quién postula | Persona (individual) o grupo de 2 a 160 familias | «La postulación puede ser colectiva o individual.» | M2 [confirmado hoy]; N49 art. 7 [texto de la norma en chunks.jsonl] | Fija |
| Con qué entidad | Entidad patrocinante; en casos individuales también un profesional independiente | «Opcionalmente, puede ser asesorado por un Equipo Técnico Profesional, y en los casos individuales de un Profesional Independiente.» | L5 [confirmado hoy] | Entidad patrocinante: fija. Profesional independiente: por llamado |
| Cómo se selecciona | Por orden de calificación del proyecto, sin puntaje, hasta agotar los recursos de la región | «Los resultados se establecerán por orden de aprobación y hasta agotar la totalidad de los recursos…» | L5 [confirmado hoy] | Por llamado |
| Regiones con recursos | 15 regiones; Antofagasta no figura | Tabla «Alternativa Individual (UF)» por región | L5 y R1894 [confirmado hoy] | Por llamado |

Lo que depende del llamado y no debe ser regla fija: fechas de corte, ahorro, tramo de densificación, recursos por región, asesoría por profesional independiente, forma de selección.

### Lo que no se pudo confirmar

- La tabla de ahorro mínimo del art. 37 del DS 49: en BCN es una imagen. El valor de 10 UF sale de la página del programa y del llamado.
- Cuántos recursos quedan en la alternativa individual para el corte del 15 de diciembre. R1894 redistribuyó los montos (alternativa individual: 199.208,47 UF en total), pero no se calculó el saldo.
- Si el art. 3 j) del decreto fue modificado después de la versión de `chunks.jsonl` (versión 21-06-2017 de ese artículo).
- El anexo técnico de micro radicación.

### Contradicciones entre fuentes

- **Composición de un grupo en sitio propio, densificación y pequeño condominio**: M2 dice 70 % del grupo en el 40 % del RSH; L5 dice «A lo menos el 50%». Manda el llamado. No afecta a la postulación individual.
- **Tamaño del pequeño condominio**: M2 dice «entre 2 y 9 viviendas»; la investigación previa recogió 2 a 12 en el díptico y en el llamado [investigación previa].
- **Recursos por región**: la tabla de la página L5 (individual: 170.421 UF) ya no coincide con la del Diario Oficial del 2 de diciembre (R1894: 199.208,47 UF). La página está desactualizada en montos; las fechas de corte sí coinciden.

---

## 2. DS 27, capítulo II: mejoramiento y ampliación de la vivienda

| Requisito | Valor | Cita textual | Fuente y marca | ¿Regla fija? |
|---|---|---|---|---|
| Tramo máximo del RSH, individual | 60 % según el programa y el llamado nacional 2026; **70 % en el llamado Polígonos 2026** | «En el caso de las postulaciones individuales, las personas no deben superar el tramo del 60% del RSH.» | M10 y L27 [confirmado hoy]; LPOL [confirmado hoy] | **Por llamado.** El decreto no fija tramo en el texto que tenemos |
| Tramo del RSH, grupo | Al menos 60 % del grupo hasta el 60 %; el resto hasta el 80 % (hasta 100 % en asbesto cemento y termitas) | «…al menos el 60% del grupo deberá pertenecer hasta el tramo del 60% […]. Las demás personas integrantes no podrán superar el tramo del 80%…» | L27 [confirmado hoy] | Por llamado. M10 dice que el resto «puede superar los tramos» |
| Ahorro mínimo | 3 UF mejoramiento, 5 UF ampliación, 7 UF adecuación; **1 UF en el llamado Polígonos 2026** | «Las personas postulantes deberán acreditar un ahorro mínimo de 1 UF…» (Polígonos) | M10 [confirmado hoy]; LPOL [confirmado hoy] | **Por llamado.** La tabla del art. 76 es una imagen sin texto |
| Fecha en que debe estar el ahorro | Último día del mes anterior a la postulación; en Polígonos, hasta el último día de la digitación | «…al último día del mes anterior a la digitación de la postulación.» | N27 art. 15 [texto de la norma en chunks.jsonl]; LPOL [confirmado hoy] | Por llamado |
| Edad mínima | 18 años | «2. Ser mayores de 18 años.» | N27 art. 79 [texto de la norma en chunks.jsonl]; M10 [confirmado hoy] | Fija |
| Personas de 60 años o más | **No hay exención: hay rebaja de 2 UF en el ahorro** | «…cuya edad sea igual o mayor a 60 años […] el monto del ahorro exigido será rebajado en 2 UF…» | N27 art. 76 [texto de la norma en chunks.jsonl] | Fija en el decreto. Las páginas M10, L27 y LPOL no la mencionan |
| Ser dueño de la vivienda | Debe ser propietario o asignatario de la vivienda del proyecto | «6. Ser propietario o asignatario de la vivienda que integra el proyecto, lo que se acreditará mediante una Declaración Jurada Simple.» | N27 art. 79 [texto de la norma en chunks.jsonl]; M10 [confirmado hoy] | Fija |
| Otras formas de tenencia admitidas | Tierras indígenas, derechos en comunidad, usufructo otorgado por un pariente, comunidad agrícola, Bienes Nacionales, **sucesión hereditaria** | «k. Si se trata de inmuebles pertenecientes a una sucesión hereditaria, con copia de la inscripción especial de herencia…» | N27 art. 79 n.º 6 [texto de la norma en chunks.jsonl] | Fija |
| No tener otra vivienda | Ni el postulante ni su cónyuge o conviviente pueden ser dueños de otra vivienda, salvo autorización de la SEREMI | «7. No ser ni el postulante, ni su cónyuge, conviviente civil o conviviente, propietarios o asignatarios de otra vivienda…» | N27 art. 79 [texto de la norma en chunks.jsonl] | Fija |
| Qué vivienda califica | Vivienda social, construida por el SERVIU, o con avalúo fiscal de hasta 950 UF; **hasta 1.375 UF en los llamados 2026** (1.500 UF en un polígono) | «…viviendas que tengan un avalúo fiscal máximo de 1.375 UF para todo el país.» | N27 art. 4 [texto de la norma en chunks.jsonl]; M10, L27 y LPOL [confirmado hoy] | **Por llamado** |
| Vivienda habitada por quien postula | Debe ser su residencia y coincidir con la dirección del RSH | «Ser la vivienda de residencia del postulante, coincidiendo con la dirección registrada en el RSH y en el DTC.» | L27 [confirmado hoy] | Por llamado |
| Ubicación | Localidades urbanas de más de 5.000 habitantes | «Estar emplazadas en localidades urbanas de más de 5.000 habitantes, de acuerdo con el Censo 2024…» | L27 y M10 [confirmado hoy] | Fija (bajo ese umbral aplica el DS 10) |
| Quién postula | Persona o grupo de 10 a 70 | «Postulación Grupal: deberán cumplir con un mínimo de 10 y un máximo de 70 postulantes.» | L27 [confirmado hoy] | Mínimo por llamado; máximo de 70 en N27 art. 4 |
| Con qué entidad | Entidad patrocinante con convenio vigente, más constructora. La entidad ingresa la postulación | «Las postulaciones son realizadas por las Entidades Patrocinantes en el sistema informático del MINVU.» | L27 y M10 [confirmado hoy] | Fija |
| Diagnóstico técnico | Diagnóstico Técnico Constructivo ingresado en Survey123 | «Contar con Diagnóstico Técnico Constructivo.» | L27 [confirmado hoy] | Por llamado |
| Vigencia | 18 meses | «…tendrán un plazo máximo de 18 meses para aplicarlo.» | M10 [confirmado hoy] | Fija |

Lo que depende del llamado y no debe ser regla fija: tramo del RSH (60 % o 70 %), ahorro (3-7 UF o 1 UF), tope de avalúo (950, 1.375 o 1.500 UF), tipos de obra, tamaño mínimo del grupo, barrios habilitados.

### Lo que no se pudo confirmar

- La tabla de ahorro del art. 76 del DS 27 (imagen). Los 3, 5 y 7 UF salen de la página M10.
- Si la rebaja de 2 UF para personas de 60 años o más se aplicó en los llamados 2026: las páginas no lo dicen y no se leyó la resolución del llamado nacional (Res. Ex. 1.001, citada en los archivos de resultados de L27).
- Dónde fija el decreto el tramo del 60 % del RSH para el capítulo II: no aparece en el texto de `chunks.jsonl`; consta en M10 y L27.
- La fecha en que termina el ingreso de postulaciones del llamado Polígonos: la página solo da el inicio (28-09-2026) y el cierre de la revisión (28-12-2026).

### Contradicciones entre fuentes

- **Tope de avalúo**: 950 UF en M10 y en el decreto; 1.375 UF en L27 y LPOL; 2.000 UF en Banco de Materiales.
- **Tramo del RSH individual**: 60 % (M10, L27) contra 70 % (LPOL).
- **Resto del grupo**: M10 dice que el 40 % restante «puede superar los tramos del RSH»; L27 lo limita al 80 %.
- **Ahorro**: 3 UF en M10 contra 1 UF en LPOL.

---

## 3. DS 27: Banco de Materiales (llamado de casas y departamentos, abierto hasta el 9 de diciembre de 2026)

No es un programa con reglas propias en el decreto: es una **modalidad** del capítulo II. Casi todo lo que sigue es del llamado (Res. Ex. 1.729) y **no debe codificarse como regla fija**. La prueba está en el llamado anterior de 2026 (LBM1, septiembre-octubre): pedía ser mujer jefa de hogar, RSH del 70 % al 100 % y vivienda de 5 años.

| Requisito | Valor en este llamado | Cita textual | Fuente y marca | ¿Regla fija? |
|---|---|---|---|---|
| Tramo del RSH | Del 40 % al 90 % | «Pertenecer a los tramos de Calificación Socioeconómica (C.S.E) del 40%, 50 %, 60% 70%, 80% o 90%.» | LBM y R1729 [confirmado hoy] | Por llamado (el anterior: 70 % a 100 %) |
| Ahorro | 1 UF (techo, baño o piso) o 2 UF (cierre perimetral). Es una **caución**: queda bloqueada hasta el cierre del proyecto | «…mantener un monto de ahorro en UF, calculado al 1° de enero del 2026, que servirá como caución del cumplimiento de las obras» | LBM y R1729 [confirmado hoy] | Por llamado |
| Dónde debe estar el ahorro | BancoEstado, Scotiabank, Coopeuch o Caja Los Andes | «Banco Estado, Scotiabank, Coopeuch y Caja Los Andes» | LBM [confirmado hoy] | Por llamado |
| Hasta cuándo depositar | Día anterior al cierre según la resolución; 9 de diciembre a las 14:00 según ChileAtiende | «…deberá ser depositado en la cuenta de ahorro para la vivienda hasta el día anterior al cierre de la etapa de digitación…» | R1729 y C-146973 [confirmado hoy] | Por llamado. Ver contradicción |
| Edad | Tener cédula vigente y ClaveÚnica; la página no fija edad | «Tener Clave Única y cédula de identidad vigente.» | LBM [confirmado hoy] | 18 años por el art. 79 del decreto |
| Personas de 60 años o más | **Sin exención ni rebaja de ahorro en el llamado.** Dan puntaje si integran el hogar | Cuadro de puntaje: grupo familiar integrado por personas «mayores de 60 años y/o en situación de discapacidad» | R1729 [confirmado hoy] | Por llamado |
| Ser dueño de la vivienda | El titular debe ser el propietario, aunque no sea jefe de hogar en el RSH, y vivir en ella | «La vivienda deberá ser de propiedad del titular de la postulación, aunque este no sea el jefe de hogar según el Registro Social de Hogares, y constituir el lugar de su residencia.» | LBM y R1729 [confirmado hoy] | Por llamado (el anterior admitía que el dueño fuera otro integrante del núcleo) |
| Vivienda única | Los materiales solo se usan en la vivienda del RSH, «única propiedad de la familia» | «…que es, a su vez, la única propiedad de la familia.» | LBM [confirmado hoy] | Por llamado |
| Tope de avalúo fiscal | 2.000 UF, terreno más construcciones | «El avalúo fiscal de la vivienda sea igual o inferior a 2.000 UF…» | LBM y R1729 [confirmado hoy] | Por llamado |
| Antigüedad de la vivienda | 10 años: construida hasta 2016 | «La vivienda debe tener una antigüedad mínima de 10 años (construida hasta 2016).» | LBM [confirmado hoy] | Por llamado (el anterior: 5 años) |
| Ubicación | Localidad urbana de más de 5.000 habitantes; destino habitacional según el SII | «La vivienda debe estar emplazada en una Localidad Urbana de más de 5.000 habitantes (según CENSO 2024).» | LBM [confirmado hoy] | Fija |
| Beneficios anteriores | Sin subsidio DS 255 o DS 27 en los últimos diez años | «No haber sido beneficiado, en los últimos diez años, con subsidios D.S. N°255 o D.S. N°27 del MINVU.» | LBM [confirmado hoy] | Por llamado |
| Otras postulaciones | No estar postulando a otro programa del MINVU | «El titular de la postulación no deberá encontrarse postulando a otro beneficio…» | LBM y R1729 [confirmado hoy] | Por llamado |
| Quién postula | La persona, sola y en línea con ClaveÚnica. Una postulación por vivienda y un solo tipo de obra | «Postulación Individual» | LBM [confirmado hoy] | Por llamado |
| Con qué entidad | Ninguna | «Acceder al Formulario de Postulación, mediante Clave Única.» | LBM [confirmado hoy] | Por llamado |
| Monto | 15 UF (baño o piso), 25 UF (techo), 40 UF (cierre). Solo materiales | «No financia mano de obra, servicios de construcción.» | LBM [confirmado hoy] | Por llamado |
| Cupos | 19.433 subsidios; 400.025 UF | Tabla «Recursos disponibles» | LBM y R1729 [confirmado hoy] | Por llamado |
| Plazos de uso | 18 meses de vigencia; comprar en los primeros 12 | «Los materiales deben comprarse dentro de los primeros 12 meses.» | LBM [confirmado hoy] | Por llamado |

### Lo que no se pudo confirmar

- Si el plazo se amplió: la resolución permite ampliarlo por oficio y avisarlo en la web. Hoy la página dice 9 de diciembre.
- Si habrá un nuevo llamado de Banco de Materiales y con qué requisitos.

### Contradicciones entre fuentes

- **Último día para depositar el ahorro**: R1729 dice «hasta el día anterior al cierre»; C-146973 dice «hasta el 9 de diciembre a las 14:00 horas». Recomendación para la demo: decir «a más tardar el 8 de diciembre».
- **Beneficio anterior**: la página dice «en los últimos diez años»; la resolución dice «con posterioridad al año 2016». Equivalen en 2026, pero no son la misma regla.
- **Quién postula**: la investigación previa decía «jefa o jefe de hogar propietario». El llamado vigente dice que el titular propietario puede no ser el jefe de hogar. El requisito de jefa de hogar era del llamado anterior (LBM1).
- **Fecha de la resolución**: la Res. Ex. 1.729 es del 4 de noviembre y se publicó en el Diario Oficial el 17 de noviembre, ocho días después de abrir la postulación (9 de noviembre).

---

## 4. DS 10: construcción en sitio del residente (habitabilidad rural)

| Requisito | Valor | Cita textual | Fuente y marca | ¿Regla fija? |
|---|---|---|---|---|
| Ubicación | Cualquier lugar salvo localidades urbanas de 5.000 o más habitantes | «…excluidas las localidades urbanas de 5.000 o más habitantes…» | N10 art. 1 [texto de la norma en chunks.jsonl]; M12 [confirmado hoy] | Fija |
| Tramo máximo del RSH | **No hay un tramo único.** El decreto lo ata al «déficit de habitabilidad»: alto, sin tope; medio, hasta 60 % individual; bajo, hasta 40 % individual. Cada llamado fija el suyo: 70 % en San Juan de la Costa (R71), 90 % en ecobarrio rural (R1028) | «…encontrarse en el tramo socioeconómica que corresponda para la postulación.» | N10 art. 1 [texto de la norma en chunks.jsonl]; M12, R71 y R1028 [confirmado hoy] | **Por llamado** |
| Ahorro mínimo por tramo | 10 UF (40 %), 30 UF (50 %-60 %), 50 UF (70 % o más). Obras adicionales: 5, 5 y 7 UF cada una | Tabla «Ahorro mínimo Subsidio Base»: «40% 10 UF», «50% – 60% 30 UF», «70% ó más 50 UF» | M12 [confirmado hoy] | Valor base de la página; los llamados 2026 eximen a varios grupos. La tabla del art. 11 es una imagen |
| Exención de ahorro para personas de 60 años o más | Sí, pero con tres versiones: decreto, solo dentro del 40 %; página, dentro del tramo máximo del llamado; llamados 2026, en cualquier tramo | «Las personas que tengan 60 años o más, o que cumplan 60 años durante el año calendario […] y que se encuentren en cualquier tramo de Calificación Socioeconómica…» | N10 art. 11 [texto de la norma en chunks.jsonl]; M12 [confirmado hoy]; R1028 y R1029 [confirmado hoy] | **Por llamado.** Regla segura para la demo: «60 años o más: normalmente sin ahorro; el alcance lo fija el llamado» |
| Otras exenciones de ahorro | Subsistema Seguridades y Oportunidades y damnificados (llamados nacionales 2026); todas las familias del llamado de San Juan de la Costa | «Exímase a las familias postulantes […] en lo referido a cumplir con el ahorro mínimo exigido…» | R1028, R1029 y R71 [confirmado hoy] | Por llamado |
| Edad mínima | 18 años | «b) Ser mayores de 18 años.» | N10 art. 23 [texto de la norma en chunks.jsonl]; M12 [confirmado hoy] | Fija |
| Ser o no dueño de una vivienda | No puede ser dueño ni asignatario de una vivienda o caseta sanitaria, ni haber recibido antes un subsidio aplicado a una vivienda | «ii. Las que sean propietarias o asignatarias de una o más viviendas o de una caseta sanitaria…» | N10 art. 27 c) [texto de la norma en chunks.jsonl] | Fija, con excepciones por llamado (R71 la levanta para terrenos de comunidades indígenas) |
| Acreditación del terreno | 13 formas. Entre ellas: dominio inscrito; tierras indígenas; derechos en comunidad con autorización de los comuneros; usufructo o derecho real de uso otorgado por un pariente; comunidad agrícola; cooperativa; Bienes Nacionales; **autorización notarial del dueño del sitio con compromiso de usufructo por al menos 15 años** | «13. Autorización notarial del propietario del sitio para construir una vivienda en él, en que conste además el compromiso de entregar en usufructo por a lo menos 15 años al postulante o su cónyuge…» | N10 art. 24 b) [texto de la norma en chunks.jsonl]; M12 («existen 13 alternativas») [confirmado hoy] | Fija |
| Terreno de un familiar | Usufructo inscrito a favor de un pariente «hasta el segundo grado inclusive» | «…a favor del postulante que sea ascendiente o descendiente de aquel, o pariente por consanguinidad o por afinidad, o colateral hasta el segundo grado inclusive.» | N10 art. 24 b) n.º 7 [texto de la norma en chunks.jsonl] | Fija. En el DS 49 es hasta el cuarto grado |
| Quién postula | Persona o grupo | «…se puede postular de manera individual o colectiva.» | M12 [confirmado hoy] | La modalidad lo permite; **cada llamado decide**. Los dos llamados nacionales de 2026 son solo colectivos |
| Con qué entidad | Entidad de Gestión Rural, financiada por el MINVU | «Contar con una Entidad de Gestión Rural, financiada por el Ministerio de Vivienda y Urbanismo…» | M12 [confirmado hoy]; N10 art. 2 [texto de la norma en chunks.jsonl] | Fija. Algunos llamados admiten equipos técnicos o profesionales con convenio con el SERVIU (R71) |
| Extranjeros | Cédula para extranjeros y certificado de permanencia definitiva | «Las personas extranjeras deben presentar Cédula de Identidad para Extranjeros, además de su Certificado de Permanencia Definitiva.» | M12 [confirmado hoy] | Fija |
| Vivienda resultante | Al menos dos dormitorios, cocina, baño y estar-comedor | «…dos dormitorios, cocina, baño y estar-comedor.» | M12 [confirmado hoy] | Fija |

Estado de los llamados: **hoy no hay ningún llamado nacional de DS 10 con postulación individual**. El único con postulación individual es el regional de San Juan de la Costa (familias indígenas, cierra el 14 de diciembre de 2026).

### Lo que no se pudo confirmar

- La tabla de ahorro del art. 11 del DS 10 (imagen). Las cifras salen de M12 y coinciden con C-83930.
- Los montos de subsidio: en la página son un gráfico. R71 da 710 UF de subsidio base para el tramo 40 %-70 % solo en ese llamado.
- El texto completo del art. 27 (impedimentos): el fragmento de `chunks.jsonl` está cortado.
- Si el llamado de asociación territorial (R1029) admite la tipología «sitio del residente» dentro de la modalidad de vivienda nueva: la resolución nombra la modalidad, no la tipología.
- Si el decreto fue modificado después de la versión de `chunks.jsonl` (21-06-2017 en los artículos citados).

### Contradicciones entre fuentes

- **Exención de ahorro para 60 años o más**: tres alcances distintos (decreto: solo en el 40 %; página: en el tramo del llamado; resoluciones 2026: cualquier tramo).
- **Postulación individual**: M12 dice «individual o colectiva»; los llamados nacionales 2026 (R1028, R1029) son solo colectivos.
- **Grado de parentesco para usufructo**: segundo grado en el DS 10, cuarto grado en el DS 49. No es contradicción dentro del programa, pero es fácil confundirlos al programar.

---

## 5. DS 10: mejoramiento y ampliación de la vivienda existente (habitabilidad rural)

| Requisito | Valor | Cita textual | Fuente y marca | ¿Regla fija? |
|---|---|---|---|---|
| Ubicación | Cualquier lugar salvo localidades urbanas de 5.000 o más habitantes | «…viven en zonas rurales o urbanas de hasta 5.000 habitantes.» | M13 [confirmado hoy]; N10 art. 1 [texto de la norma en chunks.jsonl] | Fija |
| Tramo máximo del RSH | Sin tramo único: depende del déficit de habitabilidad y del llamado. En el llamado de asociación territorial 2026: hasta 60 %, con casos hasta 90 % | «c) Calificación Socioeconómica en un tramo de hasta el 60% del Registro Social de…» | N10 art. 1 [texto de la norma en chunks.jsonl]; M13 y R1029 [confirmado hoy] | **Por llamado** |
| Ahorro mínimo por tramo, mejoramiento | 3 UF (40 %), 5 UF (50 %-60 %), 7 UF (70 % o más) | Tabla «Ahorro mínimo Subsidio de Mejoramiento»: «40% 3 UF», «50% – 60% 5 UF», «70% ó más 7 UF» | M13 [confirmado hoy] | Valor base; exenciones por llamado |
| Ahorro mínimo por tramo, ampliación | 5 UF (40 %), 5 UF (50 %-60 %), 7 UF (70 % o más) | Tabla «Ahorro mínimo Subsidio de Ampliación» | M13 [confirmado hoy] | Valor base; exenciones por llamado |
| Ahorro reducido en ampliación | 3 UF por ampliación para quien está en el 40 %, tiene caseta sanitaria o baño y no tiene vivienda habitable | «…podrán acreditar un ahorro mínimo de 3 Unidades de Fomento por cada proyecto de ampliación considerado.» | N10 art. 11 [texto de la norma en chunks.jsonl] | Fija en el decreto |
| Exención de ahorro para personas de 60 años o más | Sí; mismo problema de alcance que en la sección 4 | «Personas que al momento de postular tengan 60 años o más y cumplan con el tramo de calificación socioeconómica máximo establecido en el llamado a postulación, no se les exigirá ahorro mínimo.» | M13 [confirmado hoy]; N10 art. 11 [texto de la norma en chunks.jsonl]; R1029 [confirmado hoy] | **Por llamado** |
| Edad mínima | 18 años | «Tener mínimo 18 años de edad.» | M13 [confirmado hoy]; N10 art. 23 [texto de la norma en chunks.jsonl] | Fija |
| Disponibilidad de la vivienda | El postulante o su cónyuge acredita la vivienda o el terreno con cualquiera de las 13 formas del art. 24 b). **No exige ser dueño inscrito** | «a) El postulante o su cónyuge deberá acreditar la disponibilidad de vivienda y/o del terreno, mediante alguno de los documentos establecidos en el literal b) del artículo precedente.» | N10 art. 25 [texto de la norma en chunks.jsonl] | Fija |
| Vivienda habitada por quien postula | El domicilio del RSH debe ser el de la vivienda del proyecto | «b) El domicilio informado en el Instrumento de Caracterización Socioeconómica […] deberá corresponder al de la vivienda en que se ejecutará el proyecto.» | N10 art. 25 [texto de la norma en chunks.jsonl] | Fija |
| Qué vivienda califica | Vivienda social con avalúo fiscal de hasta **500 UF**; o construida o comprada con subsidio; o construida por el SERVIU; o patrimonial; o anterior a 1931 | «Vivienda social cuyo valor (avalúo fiscal) no supere las 500 UF.» | M13 [confirmado hoy] | Solo página: la definición del decreto (art. 2, punto 2.26) no se encontró en `chunks.jsonl` |
| Recepción municipal | Certificado de recepción definitiva; la entidad puede regularizar | «d) Certificado Municipal de Recepción Definitiva de Obras de Edificación correspondiente a la vivienda a intervenir.» | N10 art. 25 [texto de la norma en chunks.jsonl] | Fija |
| Quién postula | Persona o grupo | «…se puede postular de manera individual o colectiva.» | M13 [confirmado hoy] | La modalidad lo permite; **cada llamado decide**. En 2026 solo hay llamado colectivo (R1029) |
| Con qué entidad | Entidad de Gestión Rural | «Contar con una Entidad de Gestión Rural, financiada por el Ministerio de Vivienda y Urbanismo…» | M13 [confirmado hoy] | Fija |

Estado de los llamados: el único llamado 2026 que incluye esta modalidad es el de asociación territorial (R1029), **solo colectivo** y solo en territorios definidos por cada SEREMI; último cierre el 21 de diciembre de 2026.

### Lo que no se pudo confirmar

- La definición de «Vivienda Objeto de Mejoramiento» del decreto y si el tope de 500 UF es del decreto o solo de la página.
- Los impedimentos específicos de esta modalidad (art. 27, fragmento cortado): no se pudo confirmar si impide tener otra vivienda.
- Los montos de subsidio (gráfico en la página).
- Qué territorios definió cada SEREMI para el llamado de asociación territorial.

### Contradicciones entre fuentes

- **Tope de avalúo**: 500 UF en el DS 10 rural (M13) contra 950 UF en el DS 27 urbano (M10) y 1.375 UF en los llamados DS 27 de 2026. Son programas distintos, separados por el umbral de 5.000 habitantes; conviene que la regla pregunte primero por el tamaño de la localidad.
- **Postulación individual**: la página la ofrece; en 2026 no existe llamado individual.
- **Exención de ahorro para 60 años o más**: igual que en la sección 4.

---

## Resumen para quien programa las reglas

| Programa | RSH máximo | Ahorro base | 60 años o más | Dueño de vivienda | Postula | Entidad |
|---|---|---|---|---|---|---|
| DS 49 sitio propio, individual | 50 % (decreto) | 10 UF (llamado) | Sin exención de ahorro | No puede ser dueño de vivienda; sí del sitio | Persona o grupo | Entidad patrocinante |
| DS 49 densificación, individual | 40 % (llamado) | 10 UF (llamado) | Sin exención de ahorro | No puede ser dueño de vivienda | Persona o grupo | Entidad patrocinante |
| DS 27 capítulo II | 60 % o 70 % (llamado) | 3, 5 o 7 UF; 1 UF en Polígonos (llamado) | Rebaja de 2 UF (decreto), no exención | Debe ser dueño o asignatario; sin otra vivienda | Persona o grupo | Entidad patrocinante |
| DS 27 Banco de Materiales | 40 % a 90 % (llamado) | 1 o 2 UF como caución (llamado) | Sin exención; da puntaje | Debe ser dueño y vivir ahí | Persona, en línea | Ninguna |
| DS 10 sitio del residente | Por llamado (70 % o 90 % en 2026) | 10, 30 o 50 UF | Sin ahorro; alcance por llamado | No puede ser dueño de vivienda; terreno con 13 formas | Persona o grupo según llamado | Entidad de Gestión Rural |
| DS 10 mejoramiento y ampliación | Por llamado (60 % en 2026) | 3, 5 o 7 UF (mejoramiento); 5, 5 o 7 UF (ampliación) | Sin ahorro; alcance por llamado | Debe acreditar disponibilidad de la vivienda | Persona o grupo según llamado | Entidad de Gestión Rural |

Tres reglas que conviene **no** codificar como fijas, porque cambiaron dentro del mismo año 2026:

1. El tramo máximo del RSH en DS 27 y DS 10.
2. El ahorro mínimo en DS 27 (1 UF en Polígonos; caución en Banco de Materiales) y las exenciones de ahorro en DS 10.
3. Si existe postulación individual: en DS 10 la modalidad la permite, pero en 2026 solo un llamado regional la abrió.

## Páginas que no se abrieron hoy

- BCN (bcn.cl/leychile): no se consultó en línea; se usó `chunks.jsonl`.
- Resoluciones exentas 684, 1.001 y 237 de 2026: no se leyeron sus textos completos. La 684 se conoce por la página L5 y por sus modificaciones (Res. Ex. 1.212, leída con OCR, y Res. Ex. 1.894).
- Sitios regionales del SERVIU: no se consultaron.
