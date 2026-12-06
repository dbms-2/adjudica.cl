# Análisis y requerimientos: orientador de subsidios de vivienda

Escrito para: el equipo (Basti, Santiago, David y el cuarto integrante), para acordar qué se construye antes de seguir programando.
Versión 0.1, 6 de diciembre de 2026. Estado: **propuesta, pendiente de acuerdo del equipo**.
Respaldo: informes 01 a 07 en `docs/investigacion/vivienda/`. Cada cifra indica su informe entre paréntesis.

## 1. Análisis de la problemática

### 1.1 Enunciado

Una familia que necesita vivienda no sabe a qué subsidio puede postular ni qué le falta, y si lo gana, muchas veces no logra usarlo antes de que venza. La información existe, pero está repartida entre decretos, resoluciones de cada llamado, fichas y planillas, y a veces se contradice.

### 1.2 Evidencia

| Hecho | Cifra | Fuente |
|---|---|---|
| Hogares en déficit habitacional | 491.904 en el país; 238.934 en la RM (Censo 2024) | 03 |
| Ganar es difícil | DS 1: 12,2 % de seleccionados en el primer llamado de 2026 (6.943 de 56.956) | 02 |
| Lo ganado no siempre se usa | Arriendo 2014-2023: 48 % llegó a recibir pago; 32 % en la RM | 03 |
| | DS 1, cohortes 2015-2020: 62 % pagado y 30 % renunciado en la RM | 03 |
| Falta información después de ganar | 14 % no sabía que era beneficiario; 31 % no conocía el estado de su subsidio | 04 |
| El acompañamiento funciona | Aviso, pasos y recordatorios: +5,7 puntos de uso (31 %) en un experimento con 10.780 beneficiarios | 04 |
| Las fuentes oficiales se contradicen | 7 casos documentados entre páginas, fichas y resoluciones | 02 |
| El canal en línea sirve solo al caso simple | Entre 21 % y 39 % postula en persona | 02 |
| Hay estafas a comités | 9 casos documentados, de 23 a 738 millones de pesos | 02 |

### 1.3 Causas, separadas por lo que un software puede tocar

| Causa | ¿La alivia un software? |
|---|---|
| La familia no sabe a qué programa apunta ni cuánto le falta | Sí |
| La regla vigente está en una resolución escaneada, no en la página del programa | Sí |
| Después de ganar nadie avisa plazos ni pasos | Sí (con evidencia experimental) |
| No se sabe qué proyectos hay en la comuna ni en qué estado están | Sí, parcialmente (datos públicos por proyecto) |
| La familia no puede verificar a quien le ofrece "gestionar" su subsidio | Sí, parcialmente |
| Falta de oferta de viviendas al precio del subsidio | **No** (57,6 % de quienes no usan el subsidio lo citan) |
| Pocos cupos y recorte presupuestario | **No** |
| Requisitos legales que dejan fuera a hogares de una persona y migrantes sin residencia definitiva | **No**; solo se puede informar con honestidad |

Esta tabla va al pitch: decir qué no resolvemos es parte de la credibilidad.

### 1.4 Actores

| Actor | Qué necesita | Papel en el sistema |
|---|---|---|
| Familia postulante | Saber si cumple, qué le falta, qué hacer | Usuario principal |
| Familia que ya ganó | No perder el subsidio | Usuario principal |
| Oficina municipal de vivienda | Atender más rápido y con respaldo | Usuario secundario y vía de adopción |
| Dirigente de comité | Entender el proceso colectivo y verificar a su entidad patrocinante | Usuario secundario |
| SERVIU / MINVU | Menos consultas repetidas, menos subsidios perdidos | Dueño de los datos; posible cliente |
| CChC y constructoras | Que los subsidios otorgados se conviertan en viviendas vendidas | Auspiciador; interesado indirecto |

### 1.5 Qué existe y dónde nos ubicamos

Ya hay dos asistentes: el del MINVU (en prueba) y "Minga" de Déficit Cero. El del MINVU, probado el 6 de diciembre, no citó fuentes, tardó entre 20 y 40 s y declaró no tener cálculo de ahorro, proyectos por comuna ni estado de proyectos (05).

**Posición: complemento, no reemplazo.** Lo nuestro es el cálculo con reglas, la cita verificada, los datos por comuna y el acompañamiento después de ganar.

## 2. Objetivos

| Objetivo | Cómo se mide |
|---|---|
| O1. Que la familia sepa en menos de 2 minutos a qué puede postular y qué le falta | Tiempo hasta la primera tarjeta de resultado |
| O2. Que ninguna respuesta sobre normas salga sin respaldo | 100 % de las respuestas con cita literal verificada o abstención |
| O3. Que quien ganó conozca su fecha de vencimiento y sus pasos | Línea de tiempo generada con el artículo que la respalda |
| O4. Que nunca se diga "eres elegible" a quien no lo es | Cero falsos "cumple" en el set de prueba |

Meta de impacto a declarar como hipótesis, no como resultado: acercar la tasa de uso del subsidio al efecto medido en el experimento chileno (+5,7 puntos).

## 3. Alcance

### 3.1 Qué hace

1. Revisa los requisitos básicos de un hogar contra cada programa y dice cuánto falta.
2. Responde dudas sobre las normas con la cita textual, el artículo, la fecha de versión y el enlace.
3. Muestra cómo le va a la gente de la comuna y qué proyectos hay.
4. Acompaña después de ganar: plazos, pasos y qué hacer si el subsidio venció.
5. Dice "no lo sé" y deriva al SERVIU cuando no hay respaldo.

### 3.2 Qué no hace

| No hace | Por qué |
|---|---|
| Postular a nombre de la familia | Exige ClaveÚnica; es el trámite oficial |
| Pedir o guardar RUT, ClaveÚnica, nombre o dirección | Protección de datos y confianza |
| Decir "eres elegible" o "vas a ganar" | La selección depende de puntaje y cupos |
| Consultar el estado de una postulación personal | Requiere identidad; se deriva |
| Calcular el puntaje de selección | Las tablas están como imagen y cambian por llamado (pendiente, ver 6) |
| Recomendar una inmobiliaria o un proyecto específico | Neutralidad; riesgo de conflicto de interés |
| Dar asesoría legal | Solo orienta con la norma citada |
| Prometer que resuelve la falta de oferta | No depende de información |
| Cubrir todo Chile en la demo | Datos por comuna solo para la Región Metropolitana |

## 4. Requerimientos funcionales

Prioridad: **M** imprescindible para la demo, **S** debería estar, **C** si alcanza el tiempo, **W** fuera de esta versión. Estado al 6 de diciembre.

### Módulo A. Elegibilidad

| Id | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-01 | Recibir los datos del hogar: edad, personas, tramo del Registro Social de Hogares, ahorro, antigüedad de la cuenta, ingreso, propiedad, discapacidad, residencia | M | Hecho |
| RF-02 | Evaluar cada programa con reglas en código y devolver uno de tres estados: cumple lo básico, no cumple, falta un dato | M | Hecho (DS 49 individual, DS 1 tramos 1 a 3, DS 52) |
| RF-03 | Indicar el requisito que falla y la cantidad que falta ("le faltan 18 UF") | M | Hecho |
| RF-04 | Mostrar por cada regla la ficha oficial y la fecha en que se leyó | M | Hecho |
| RF-05 | Avisar si el llamado está cerrado o no tiene fecha | M | Hecho |
| RF-06 | Aceptar los datos en lenguaje natural y preguntar solo lo que falta, recordándolo en la conversación | S | Hecho (frases simples) |
| RF-07 | Cubrir el tramo 4 del DS 1 y la tabla de ahorro del DS 49 por tramo | S | Pendiente |
| RF-08 | Proponer una ruta: "con 18 UF más y 12 meses de cuenta puedes postular al tramo 1" | C | Pendiente |
| RF-09 | Estimar el puntaje de selección | W | Sin datos fiables |

### Módulo B. Preguntas sobre la norma

| Id | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-10 | Buscar en decretos y fichas con el vocabulario de la familia (glosario coloquial) | M | Hecho (20 de 25 en la prueba) |
| RF-11 | Entregar cada respuesta con cita literal, artículo, fecha de versión y enlace | M | Hecho sin modelo; con modelo, sin probar |
| RF-12 | Verificar que cada cita exista literal en la fuente y que toda cifra esté dentro de una cita | M | Hecho (7 de 7 respuestas fabricadas rechazadas) |
| RF-13 | Abstenerse con un mensaje fijo y derivar al SERVIU cuando no hay respaldo | M | Hecho con modelo simulado |
| RF-14 | Reintentar una vez con una búsqueda más amplia antes de abstenerse | S | Hecho |
| RF-15 | Priorizar la resolución del llamado sobre la página del programa cuando se contradigan | S | Pendiente (resoluciones descargadas, sin indexar) |
| RF-16 | Responder "qué pasa si…" con criterios de Contraloría (vencimiento, demora del Estado, cobros) | C | Pendiente (15 criterios en el informe 07) |

### Módulo C. Comuna

| Id | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-20 | Mostrar por comuna la tasa de selección y la tasa de uso del subsidio | M | Hecho (52 comunas de la RM) |
| RF-21 | Listar los proyectos con subsidio de la comuna con programa, año y estado de la obra | M | Hecho (556 proyectos) |
| RF-22 | Mostrar las oficinas del SERVIU con dirección, horario y teléfono | S | Hecho (5 oficinas) |
| RF-23 | Mapa de proyectos y oficinas | C | Pendiente |

### Módulo D. Después de ganar

| Id | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-30 | Con el programa y la fecha del certificado, calcular la fecha de vencimiento y citar el artículo | M | Pendiente (21 meses, art. 28 del DS 1 y del DS 49) |
| RF-31 | Mostrar los pasos siguientes en orden, con el documento que pide cada uno | S | Pendiente |
| RF-32 | Explicar qué hacer si venció (nuevo plazo de hasta 180 días, art. 36 del DS 1) | S | Pendiente |
| RF-33 | Enviar recordatorios | W | Requiere contacto y consentimiento |

### Módulo E. Protección contra abusos

| Id | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-40 | Avisar que la entidad patrocinante no puede cobrar a las familias, con la cita | S | Parcial (la búsqueda lo encuentra) |
| RF-41 | Consultar la calificación de una entidad patrocinante | C | Pendiente (registro oficial en PDF mensual) |

### Transversales

| Id | Requerimiento | Prioridad | Estado |
|---|---|---|---|
| RF-50 | Borrar cualquier RUT escrito antes de procesar o enviar el mensaje | M | Hecho |
| RF-51 | Mostrar el recorrido de cada respuesta (qué pasos siguió) | S | Hecho |
| RF-52 | Mostrar un aviso fijo: orienta, no reemplaza la postulación | M | Hecho |
| RF-53 | Vista para la oficina municipal (varios casos, impresión de la ficha) | W | Pitch |

## 5. Requerimientos no funcionales

| Id | Categoría | Requerimiento | Cómo se verifica |
|---|---|---|---|
| RNF-01 | Veracidad | Ninguna cifra de requisitos sale de un modelo de lenguaje | Revisión de código: solo `rules.py` y tablas |
| RNF-02 | Veracidad | Toda regla y todo dato lleva fuente y fecha | Campo `valid_as_of` y `FUENTES.md` |
| RNF-03 | Veracidad | Cero falsos "cumple" en el set de elegibilidad | Set de 6 hogares, 2 de ellos casos borde |
| RNF-04 | Privacidad | No se piden ni almacenan datos que identifiquen a una persona | Sin base de datos; memoria de la conversación solo en RAM |
| RNF-05 | Privacidad | Los textos con nombres (dictámenes, fallos, anexos) no se muestran crudos | Filtro al indexar |
| RNF-06 | Rendimiento | Reglas y comuna en menos de 200 ms; búsqueda en menos de 100 ms | Medido: 1 a 10 ms |
| RNF-07 | Rendimiento | Respuesta con modelo en menos de 10 s; si no, se muestran los fragmentos | Tiempo límite de 25 s hoy; bajar a 10 |
| RNF-08 | Disponibilidad | La demo funciona sin internet y sin modelo | Corpus y tablas locales; `probar.sh` |
| RNF-09 | Usabilidad | Lenguaje simple, frases cortas, sin siglas sin explicar | Glosario de 30 términos (informe 02) |
| RNF-10 | Usabilidad | Usable desde un celular | 70 % del tráfico de la Ventanilla Única Social es móvil (05). Página adaptable; falta probar en teléfono |
| RNF-11 | Accesibilidad | Contraste suficiente, navegación por teclado, etiquetas en los campos | Revisión manual pendiente |
| RNF-12 | Mantenibilidad | Actualizar un llamado es cambiar una entrada de la tabla de reglas | Estructura de `PROGRAMS` |
| RNF-13 | Mantenibilidad | El corpus se reconstruye con un comando | `build_corpus.py` (0,13 s) y `preparar_datos.py` |
| RNF-14 | Trazabilidad | Cada respuesta registra su recorrido y sus fuentes | Campo `traza` |
| RNF-15 | Costo | El costo por consulta es conocido y bajo | Unos 3.000 tokens de entrada con recuperación |
| RNF-16 | Legal | Cumple la Ley 19.628 vigente; aviso de que no es canal oficial | No trata datos personales |

## 6. Features y prioridad de construcción

| Orden | Feature | Requerimientos | Por qué en ese lugar |
|---|---|---|---|
| 1 | Chequeo de elegibilidad con reglas | RF-01 a RF-06 | Entrada de la demo; ya funciona |
| 2 | Respuesta con cita verificada | RF-10 a RF-14 | Lo que nos distingue del asistente del MINVU; falta el modelo real |
| 3 | Línea de tiempo después de ganar | RF-30 a RF-32 | Único caso con evidencia experimental; es el argumento de impacto |
| 4 | Comuna y proyectos | RF-20 a RF-22 | Cubre un vacío declarado por el MINVU; ya funciona |
| 5 | Alerta de cobros y entidad patrocinante | RF-40, RF-41 | Buen momento de demo; depende de procesar un PDF |
| 6 | Ruta de ahorro | RF-08 | Convierte un "no cumple" en un plan |
| 7 | Vista municipal, recordatorios, voz | RF-53, RF-33 | Solo pitch |

**Se corta primero si falta tiempo:** 7, 6, 5 y el mapa. **No se corta:** reglas con fuente, verificador, abstención y la prueba de humo.

## 7. Eficiencia

| Decisión | Efecto |
|---|---|
| Reglas en código en vez de modelo para elegibilidad | Respuesta en milisegundos, sin costo y sin errores de cálculo |
| Búsqueda por palabras con glosario en vez de base vectorial | 1 ms por consulta, sin servicio adicional; rindió el doble que los embeddings en la prueba |
| Corpus y tablas congelados en el repositorio (1,5 MB) | La demo no depende de sitios externos |
| El modelo solo redacta, con 6 fragmentos | Unos 3.000 tokens por consulta en vez de 250.000 |
| Una sola reformulación antes de abstenerse | Como máximo dos llamadas al modelo por pregunta |
| Respuestas de la demo en caché | Pendiente; elimina la espera en vivo |
| Datos por comuna precalculados | Sin cálculos al consultar |

Cuellos de botella conocidos: el modelo (única pieza lenta y sin probar) y la actualización manual de reglas cuando sale una resolución nueva.

## 8. Supuestos, restricciones y riesgos

**Supuestos por confirmar con el equipo**
- Usuario principal: la familia. La oficina municipal es la vía de adopción.
- Programas: DS 49, DS 1 y DS 52.
- Canal: web. Voz o WhatsApp solo en el pitch.
- Modelo de negocio (hipótesis sin validar): gratis para la familia; paga la institución que atiende público (municipio, SERVIU o una fundación).

**Restricciones**
- No hay acceso a datos por RUT ni a ClaveÚnica.
- Las tablas de los decretos son imágenes; se transcriben a mano.
- No hay calendario oficial de llamados 2027.
- Datos por comuna solo para la Región Metropolitana, con corte a octubre de 2026.

| Riesgo | Probabilidad | Mitigación |
|---|---|---|
| El modelo responde lento o no respeta el formato | Media | Modo sin modelo ya funciona; probar hoy |
| Una regla queda desactualizada | Alta con el tiempo | Fecha visible en cada tarjeta; enlace a la ficha |
| El jurado lo ve como "otro chatbot" | Media | Abrir con lo que el asistente del MINVU no responde; mostrar reglas y verificador |
| Dar una orientación equivocada a una familia | Baja, de alto costo | Tres estados, nunca "elegible"; abstención; aviso fijo |
| El jurado pregunta por la falta de oferta | Alta | Decirlo antes: sección 1.3 |

## 9. Criterios de aceptación de la demo

1. María (34 años, dos hijos, 12 UF, tramo 40 %, Maipú) obtiene su resultado en menos de 2 minutos sin entregar RUT.
2. El sistema dice que cumple lo básico en dos programas y que le faltan 18 UF para el DS 1 tramo 1, con la ficha enlazada.
3. "¿En cuántos años puedo vender la casa?" devuelve la cita del artículo 60 del DS 49 con su enlace.
4. "¿Cuánto vale la UF hoy?" devuelve "no lo sé" y deriva.
5. Con una fecha de certificado, muestra el vencimiento y el artículo que lo respalda. *(pendiente)*
6. `probar.sh` pasa completo y la demo funciona sin internet.

## 10. Decisiones que necesita el equipo

1. ¿Se confirman usuario, programas y canal de la sección 8?
2. ¿Entra la línea de tiempo "después de ganar" antes que la alerta de cobros? Recomendación: sí.
3. ¿Quién consigue la llave del modelo para probar la respuesta redactada?
4. ¿Nombre del producto? "Del subsidio a la llave" es provisorio.
