# Estrategia de producto, innovación y gestión: adjudica.cl / HABITA+

Escrito para: el equipo de 4. Fecha: 6 de diciembre de 2026. Rama `mejora/producto`.
Es un análisis, no un texto de venta. Todo lo marcado **[supuesto]** no tiene respaldo en un archivo del repositorio.
«Medido hoy» significa que lo ejecuté el 6-dic-2026 contra este código con un archivo de casos temporal y sin llaves de modelo.

Abreviaturas de las fuentes del equipo (en `(repositorio de investigación del equipo)/docs/`):
`inv-02` … `inv-07` = `investigacion/vivienda/0X-*.md`; `AyR` = `analisis-y-requerimientos.md`; `caminos` = `docs/caminos-requisitos.md` de este repositorio.

---

## 1. Diagnóstico

### 1.1 Qué hace hoy de verdad (verificado en el código)

| # | Capacidad | Dónde | Estado real |
|---|---|---|---|
| 1 | Cuestionario de 11 preguntas (12 con terreno), una a la vez, con «No lo sé todavía» | `web/src/habita/datos.js:58-97`, `vecino.jsx:120-207` | Funciona. No pide RUT ni nombre hasta el envío |
| 2 | Requisitos básicos de **11 programas** con reglas en código; tres salidas, nunca «elegible» | `motor/rules.py:43-117`, `:131-192` | Funciona. 8,7 ms por chequeo (medido hoy). Cada programa lleva ficha y fecha (`valid_as_of`) |
| 3 | Solo evalúa programas que aplican al caso (rural, terreno, mejorar) | `motor/rules.py:120-128` | Funciona |
| 4 | Cuatro rutas con estado, motivo, pendientes y fuentes, en versión oficina y versión «tú» | `motor/rutas.py:196-279` | Funciona. Es una política del prototipo, no del MINVU (`rutas.py:1-4`, `README.md:69`) |
| 5 | Identificador SHA-256 del contenido de la evaluación | `motor/rutas.py:275-278` | Funciona como huella de contenido (ver brecha B3) |
| 6 | Llamados abiertos hoy por ruta, filtrados por zona y por postulación individual | `motor/llamados.py:48-65`, `server.py:375-376`, 19 llamados en `datos_demo/llamados.json` | Funciona para el vecino |
| 7 | Guía imprimible con recomendaciones según lo que falta, documentos y pasos | `web/src/habita/guia.js:39-104`, `guia.jsx:29-133` | Funciona; se arma en el navegador, no se guarda |
| 8 | Envío del caso con contacto y autorización; código `HAB-…` | `server.py:505-548`, `vecino.jsx:237-289` | Funciona. Guarda en un archivo JSON local (`server.py:410`, `:434-439`) |
| 9 | Bandeja: clasificación en 4 listas, estados, notas con fecha y responsable | `server.py:455-474`, `:559-585`, `municipio.jsx:300-334` | Funciona |
| 10 | Revisión humana: aprobar o modificar con motivo obligatorio; historial completo; 409 si la evaluación o la revisión cambió | `server.py:588-646`, `municipio.jsx:151-222` | Funciona |
| 11 | La familia consulta con código + 4 dígitos; no ve contacto ni notas internas | `server.py:649-673`, `vecino.jsx:43-101` | Funciona |
| 12 | Asistente: el modelo solo redacta; un verificador exige cita literal y rechaza enlaces, pesos, números largos, pagos y promesas | `motor/answer.py:56-106`, `server.py:100-121` | Funciona; 27 de 27 salidas manipuladas rechazadas (medido hoy, `pruebas/seguridad.py`) |
| 13 | Lectura de cartola, dictado y lectura en voz alta, con autorización y firma HMAC de lo que se lee | `server.py:677-727`, `README.md:44-47` | Funciona con llaves; sin llaves responde 503 |
| 14 | Panel de comuna, catastro, simulador y proyectos | `municipio.jsx:51-83`, `:338-473` | Cifras públicas reales; catastro sintético y costos sin verificar (`municipio.jsx:367`, `:441`) |

Verificación de hoy: 87 pruebas de Python, 34 de Node, 21 de 21 perfiles y 27 de 27 casos de seguridad pasan.

### 1.2 Para quién sirve hoy

- **Vecino con teléfono y lectura básica** que parte de cero: obtiene caminos, lo que falta y una hoja para llevar.
- **Funcionaria de la Oficina de Vivienda**: recibe el caso ya clasificado y deja una orientación firmada.
- No sirve todavía a: quien ya ganó un subsidio dentro de `/habita` (los plazos viven en `/` y en el chat, no en el portal del vecino), comités, y comunas fuera de las 52 de la Región Metropolitana (`README.md:166`, `server.py:195-196`).

### 1.3 Brechas entre relato y código

No existe un pitch de vivienda escrito: `docs/pitch.md` es una plantilla genérica y `docs/decision.md` y `CLAUDE.md` describen otra idea (lo confirma `docs/traspaso-agente.md:10`). El relato se toma de `README.md`, `AyR` y los textos de la interfaz.

| # | Lo que se dice | Lo que hay | Severidad |
|---|---|---|---|
| B1 | «La oficina te avisa cuándo abre» (`rutas.jsx:14`); «te llaman cuando abra el próximo llamado» (`adi.jsx:55`); «Llamar para orientar sobre el próximo llamado» (`server.py:416`) | No existe ningún mecanismo de aviso, ni lista de interesados por programa, ni consentimiento para avisos (la autorización es «contactarme por este caso», `vecino.jsx:279`) | **Alta**: es una promesa al vecino |
| B2 | La bandeja muestra el llamado abierto de la ruta antes de comprometer un paso (`municipio.jsx:163-164`, `:205-206`, `:259`) y el comentario de `server.py:530` dice que se conservan «las notas sobre los llamados» | El caso guardado no trae `llamados` (`server.py:540-545`) y `GET /api/casos` no los agrega (`server.py:556`). Medido hoy: ni la bandeja ni la consulta de la familia los reciben. La oficina nunca ve el plazo | **Alta**: rompe el traspaso justo donde hay urgencia |
| B3 | «Expediente con hash» | El hash identifica contenido y sirve para el 409 (`server.py:615`). No se recalcula al leer (`server.py:446-449`): alteré el archivo y el `id` siguió igual (medido hoy). Las respuestas del hogar no entran al hash (`rutas.py:272`). No hay cadena ni firma | **Alta** para el ángulo de auditoría |
| B4 | «Cada oficina ve solo sus casos» (`datos.js:17-18`) | El ingreso se compara en el navegador (`App.jsx:91`). `GET /api/casos?cut=` entrega nombre y teléfono sin sesión (`server.py:551-556`; medido hoy). El `README.md:35` lo admite | **Alta** si se usa con personas reales; aceptable en demo con casos ficticios |
| B5 | «Cumples lo básico en N» (`vecino.jsx:318`) | Cuenta programas cuyo llamado cerró o no se hará (`rules.py:48`, `:52`, `:61`). Caso de la demo: 3 «cumple», 1 con llamado abierto (medido hoy). Los llamados traen `programa_key` (`llamados.py:17`) pero la pantalla no lo cruza | **Alta**: crea expectativa falsa |
| B6 | Reglas «con fuente y fecha» y versión de reglas por expediente | `VERSION_REGLAS` es la fecha de ficha más reciente (`server.py:426`): cambiar un valor sin tocar la fecha no cambia la versión. Las 11 fichas van del 2026-10-09 al 2026-12-03 (medido hoy) | Media |
| B7 | Requisitos fijos | `caminos:14` y `:246-250` advierten que tramo y ahorro los fija cada llamado y que no deben codificarse fijos. Están fijos con nota de aviso (`rules.py:69`, `:90`, `:99`) | Media: mitigado con texto, no con datos |
| B8 | Impacto: «acompañar sube el uso +5,7 puntos» (`AyR` 1.2) | Esa evidencia es de **después de ganar** en arriendo (`inv-04`, lo esencial 2). El portal `/habita` no tiene esa etapa. El `README.md:78` es honesto: «no demuestra ahorros de tiempo o mejores resultados» | Media: no citar la cifra como efecto del portal |
| B9 | «Un asistente honesto debe decir la probabilidad real» (`inv-04` (d)) | `chequear` devuelve los datos de la comuna (`server.py:224`), incluida la tasa de selección, y `vecino.jsx` no los muestra | Media |
| B10 | «Verificación de identidad» de la familia | Código + 4 dígitos, sin límite de intentos: 30 de 30 intentos seguidos aceptados (medido hoy). El código tiene 9.000 valores por comuna (`server.py:537`) | Media |
| B11 | Documentación | `README.md:13` dice 40 chequeos (hoy 63); `README.md:66` y `docs/demo-rutas.md:23` dicen tres rutas (son 4, `rutas.py:18`); `README.md:170` lista 3 programas (son 11); `README.md:36` y `:177` se contradicen sobre la prueba con modelo real | Baja, pero un jurado técnico lee el README |
| B12 | Medición | No hay registro de eventos ni métricas en el servidor. Lo único medible sale de `datos_locales/casos.json` | Media: sin esto no hay sección 5 |

---

## 2. Usuarios y trabajos por hacer

| Usuario | Trabajo por hacer | Dolor | Alternativa actual | Evidencia |
|---|---|---|---|---|
| **Allegado** | Saber si puede salir de la casa de sus padres y por dónde partir | Cruza siete variables sin herramienta; su RSH puede no reflejar su hogar | Preguntar en la municipalidad, YouTube, vecinos | `inv-02` §3 pasos 2 y 4; `inv-03` §4 (100.091 hogares allegados en la RM). El producto lo trata en `guia.js:78` |
| **Arrendatario** | Bajar el peso del arriendo | Gana y no logra usar el subsidio: 48 % lo usa en el país, 32 % en la RM | Ficha de ChileAtiende; buscar vivienda solo | `inv-03` §0.1; `inv-04` barrera 1. Límite: la causa principal es la oferta (57,6 %), no la información |
| **Dueño** que necesita mejorar | Saber si su casa califica y qué obra pide qué ahorro | Requisitos por llamado, entidad patrocinante obligatoria | Entidad patrocinante, oficina | `caminos` §2 y §3. Tamaño de la demanda por comuna: **[supuesto]** (solo hay una estimación «con perfil» en el panel) |
| **Rural** | Construir o mejorar en su sitio | En 2026 solo un llamado regional abrió postulación individual; 13 formas de acreditar terreno | Entidad de Gestión Rural, SERVIU | `caminos` §4, §5 y `:250`. El producto solo cubre comunas de la RM (`README.md:166`): desajuste |
| **Persona mayor** | Entender sin jerga y sin correo electrónico | Postula al programa equivocado; brecha digital; «muchos carecen de correo» | Atención presencial, familiares | `inv-05` §1.2 (reconocido por el MINVU). No hay estudio que mida la brecha digital al postular (`inv-04`, lo esencial 4) |
| **Migrante** sin residencia definitiva | Saber qué sí puede pedir | Barrera legal, no de información | Ninguna clara | `inv-04` barrera 3 y (d) 9. El producto solo informa (`rules.py:187-188`) |
| **Funcionaria de la Oficina de Vivienda** | Atender más casos con respuesta uniforme y respaldo | Versiones distintas según la oficina; sin manuales; capacidad desigual | Planilla, memoria, Minvu Conecta (20 de 52 municipios de la RM) | `inv-05` §1.2 y §1.4; `inv-04` barrera 6. Afuera, las herramientas para el intermediario son las que tienen resultado medido (`inv-05` §4: Nava, Caddy) |
| **Jefatura municipal / SECPLA** | Decidir dónde poner gestión y presupuesto | Déficit alto en comunas donde casi no llegan subsidios DS 49 | Informes anuales, planillas | `inv-03` §0.5. Que SECPLA sea quien compra: **[supuesto]** |
| **SERVIU** | Menos consultas repetidas y menos subsidios perdidos; trazabilidad | Contraloría pide trazabilidad y motivo escrito del rechazo | Minvu Conecta, OIRS, 600 901 11 11 | `inv-04` (c); `AyR` 1.4. Interés real del SERVIU en un tercero: **[supuesto]** |

Lectura: el usuario con mejor evidencia es la **funcionaria** (humano que revisa, resultados medidos en otros países). El vecino es la puerta de entrada y la demo emotiva. El comprador más probable es el municipio **[supuesto]**; hay señal de que los municipios pagan licencias anuales de software (`docs/validacion.md`, SOSAFE), pero es otra categoría.

---

## 3. Dónde está la innovación real y dónde no

### 3.1 Frente a lo que existe (`inv-05`)

| Existe | Qué hace | Qué no hace | Nuestra diferencia real |
|---|---|---|---|
| Asistente Virtual MINVU | Información general con IA | Sin citas, 20 a 40 s, declara no calcular ahorro ni tener nóminas (`inv-05` §1.1) | Cálculo por reglas en 9 ms y cita verificada |
| Minga (Déficit Cero, entorno CChC) | Dudas de subsidios, con registro | No probado | No competir: complemento (`inv-05` §6) |
| ChileAtiende | Fichas por programa | No personaliza | Cruzamos 11 fichas con el hogar |
| Ventanilla Única Social | Beneficios potenciales con ClaveÚnica | Vivienda casi no integrada; no explica | Sin ClaveÚnica, con explicación |
| Minvu Conecta | Registro de demanda para funcionarios | Vista ciudadana prometida, no visible | Vista de la familia con código |
| Oficina municipal | Atención humana | Respuesta dispar, sin trazabilidad | Expediente con motivo y versión |

No decir «primer asistente de subsidios de Chile»: es falso (`inv-05` §6).

### 3.2 Qué es defendible y qué se copia en una semana

| Pieza | ¿Defendible? | Por qué |
|---|---|---|
| Chat con RAG | **No** | Sería el tercero (`inv-05`, lo esencial 2) |
| Calculadora por reglas | Poco | Existe afuera (Turn2us). El código se copia; lo difícil es **mantener** las reglas al día |
| Reglas con fuente y fecha, contrastadas con resoluciones | **Sí, si hay proceso** | El activo es la ficha de contraste (`caminos`), no el diccionario. Hoy el proceso es manual y sin versión real (B6, B7) |
| Rutas en vez de un sí o no | Medio | Buena experiencia y coincide con lo que el MINVU dice que falta («caminos más realistas», `inv-05` §1.2). Fácil de copiar; es política propia sin validar con una oficina |
| Llamados vigentes cruzados con el caso | **Sí** | Nadie lo entrega; el asistente del MINVU dio fechas de llamados cerrados (`inv-05` §1.1). Requiere curaduría constante: es foso y es costo |
| Traspaso a la oficina con revisión humana trazable | **Sí** | Es donde hay evidencia y es lo que pide Contraloría (`inv-04` (c)). El foso es la adopción municipal, no el código |
| Expediente con hash | Aún no | Hoy es huella de contenido, no evidencia (B3) |
| Guía imprimible | Poco | Útil para brecha digital; se copia en un día |
| Voz | Poco | «Voz sobre un RAG sigue siendo otro chatbot» (`inv-05`, canal) |

Conclusión: el foso no es técnico. Es **(a)** el proceso auditado de mantención de reglas y llamados, y **(b)** estar instalado en el flujo de la oficina.

### 3.3 Encaje con el foco del hackathon (gobernanza de agentes con sistemas reales)

El track elegido es Sociedad, Ciudades y Territorio, pero `CLAUDE.md` pide infraestructura y gobernanza de agentes. Lo que **ya se puede demostrar en terminal**:

| Control | Demostración de 20 s | Dónde |
|---|---|---|
| El modelo es una entrada no confiable | `pruebas/seguridad.py`: 27 salidas manipuladas, 27 bloqueadas, sin red | `motor/answer.py:71-106` |
| El modelo no decide elegibilidad | Mismo resultado con y sin llave | `motor/rules.py:1`, `README.md:55` |
| Un humano aprueba lo que llega a la familia, con motivo | Aprobar, luego modificar; el historial conserva ambas con su evidencia | `server.py:625-638`, `municipio.jsx:263-274` |
| Dos revisores no se pisan | Segunda escritura con revisión vieja: 409 | `server.py:615-619` |
| El servidor solo lee en voz alta lo que él firmó | `/api/habla` sin firma: 403 | `server.py:721-722` |
| Traza de cada respuesta del asistente | El recorrido bajo cada respuesta | `motor/grafo.py:113-117` |

Es el «momento de bloqueo visible» que pide `docs/pitch.md:5`. Falta para que el relato de auditoría sea verdadero: verificación de integridad al leer (B3) y versión real de reglas (B6). Ambas caben en la demo (apuestas A1 y A2).

---

## 4. Apuestas de innovación

Esfuerzo en horas de una persona técnica. Las métricas de éxito son propuestas del autor.

### Para la demo (≤ 3 h cada una)

| # | Apuesta | Hipótesis | Experimento más barato | Éxito si | h | Riesgo | Depende de |
|---|---|---|---|---|---|---|---|
| A1 | **Expediente verificable**: recalcular el hash al leer y marcar «íntegro / alterado»; registro de eventos solo-agregar con hash encadenado | Un jurado técnico cree en la auditoría cuando ve fallar una manipulación | Editar a mano el archivo de casos en la demo y recargar la bandeja | La alteración se detecta el 100 % de las veces en una prueba automática | 3 | Exactitud: expedientes `rutas-1/2` deben seguir abriendo. No sube `VERSION` | Nada |
| A2 | **Versión real de reglas**: huella de `PROGRAMS` + `llamados.json` guardada en cada caso | Sin versión por contenido no se puede auditar un cambio de regla | Cambiar un ahorro mínimo y ver que la versión cambia y los casos viejos conservan la suya | Cualquier cambio de valor cambia la huella (prueba unitaria) | 1,5 | Bajo. Campo nuevo fuera de `evaluacion` | Nada |
| A3 | **Cumple × llamado**: cada subsidio dice «abierto, cierra en N días», «cerrado» o «sin fecha» | Separar «cumples» de «puedes postular hoy» baja la falsa expectativa (B5) | Cruce por `programa_key`; prueba con 5 personas: «¿a cuál puedes postular esta semana?» | 5 de 5 responden bien; cero «cumple» sin estado de llamado | 2 | Exactitud de fechas de llamados | `llamados.json` al día |
| A4 | **Llamados en la bandeja** (B2) y orden por urgencia | La oficina prioriza mejor si ve el cierre | Guardar la foto de llamados con el caso y calcular los vigentes al listar | La bandeja muestra el cierre en el 100 % de los casos con llamado abierto | 2 | Bajo | A3 |
| A5 | **Cartera de casos por comuna**: conteo por lista, ruta, brecha de ahorro mediana y «cierran en ≤ 7 días» | La jefatura decide con 4 números, no con el catastro sintético | Agregado sobre `casos.json` con 30 casos ficticios | La vista se calcula solo con casos enviados, sin datos de ejemplo | 3 | Privacidad: solo agregados, sin celdas menores a 5 | Auth antes de producción |

### Semana 1

| # | Apuesta | Hipótesis | Experimento más barato | Éxito si | h | Riesgo | Depende de |
|---|---|---|---|---|---|---|---|
| A6 | **Actualización auditada de reglas**: guardar la huella del texto de cada ficha; si cambia, abrir una «propuesta de cambio» con el diff, que una persona aprueba con motivo | Un cambio de ficha se detecta en menos de 24 h y nunca entra sin revisión | Correr el detector sobre las 7 contradicciones y cambios ya documentados (`inv-02` §0.1, `caminos` «Contradicciones») | Detecta 7 de 7; cero cambios aplicados sin aprobación | 12 | Legal: una regla mal aprobada. Exactitud: la ficha puede cambiar sin que cambie la resolución | A2; lectura periódica de fichas (red) |
| A7 | **Alertas de apertura de llamados** (cierra B1) | Quien «cumple pero no hay llamado» vuelve si se le avisa | Sin envíos: lista «a quién avisar» por programa en la bandeja; la funcionaria llama a 10 | ≥ 50 % de los avisados retoma su caso en 14 días **[supuesto de umbral]** | 8 (+8 con envío) | Privacidad: consentimiento específico para avisos; sobre-promesa si el aviso llega tarde | A3, A4; proveedor de mensajes |
| A8 | **Acompañamiento del ahorro**: plan «X UF al mes → fecha», con la regla de antigüedad | Un «no cumples» con fecha se convierte en tarea | Hoja de la guía con el plan; llamada a 30 y 60 días | ≥ 30 % declara haber depositado **[supuesto de umbral]** | 6 | Exactitud: fecha de corte del ahorro la fija cada llamado (`inv-02` §3 paso 3). No dar consejo financiero | Guía (`guia.js:59-66`) |
| A9 | **Conjunto dorado etiquetado por una funcionaria** y tablero de exactitud | La exactitud medida por una funcionaria es el argumento de venta | 60 casos, dos funcionarias, a ciegas (sección 5.3) | Cero falsos «cumple»; acuerdo de ruta ≥ 85 % | 10 + 4 h de cada funcionaria | Bajo | Acceso a una oficina |
| A10 | **Después de ganar dentro del portal**: «ya gané» → vencimiento y pasos | Es el único tramo con evidencia causal (`inv-04`) | Enlazar `motor/plazos.py` (ya existe) desde `/habita` y guardarlo en el caso | La familia ve su fecha de vencimiento con el artículo citado | 6 | Exactitud: prórrogas y decretos transitorios no considerados (`README.md:173`) | Nada |
| A11 | **Uso por organizaciones**: un comité carga la nómina y ve cuántos cumplen lo básico y qué llamados de grupo hay | El dirigente es multiplicador | Importar 20 hogares ficticios; mostrar los llamados `solo_grupos` (ya marcados, `llamados.py:59`) | Resumen del grupo en menos de 1 min | 12 | Privacidad: datos de terceros cargados por un dirigente; estafas a comités (`inv-02` §4.4) | Auth por rol |

### Después

| # | Apuesta | Hipótesis | Experimento más barato | Éxito si | h | Riesgo | Depende de |
|---|---|---|---|---|---|---|---|
| A12 | **Interoperabilidad** (ClaveÚnica, RSH, SERVIU) | Datos verificados eliminan el «falta un dato» | Antes de integrar: medir con 20 cartolas reales y consentimiento cuánto acierta la lectura de documentos que ya existe (`server.py:677-691`) | ≥ 95 % de tramos bien leídos | 6 la medición; meses la integración | Legal y privacidad altos. Barreras: ClaveÚnica es para organismos del Estado y «un equipo externo no puede usarla en 24 horas» (`inv-05` §3); el RSH es dato sensible (`inv-05` §3, [I]); el estado por familia está tras ClaveÚnica (`inv-05`, hueco 1) | Convenio con un municipio que ya tenga acceso **[supuesto]** |
| A13 | **Voz y accesibilidad para personas mayores**: línea telefónica o quiosco en la oficina | La web deja fuera a quien no lee pantallas | Prueba de tarea con 5 personas mayores usando dictado y «Escuchar» (ya existen) | 4 de 5 terminan sin ayuda | 4 la prueba; 30 una línea | Exactitud del dictado con cifras; audio enviado a un tercero | Proveedor de voz |
| A14 | **Verificador de entidad patrocinante** | Reduce estafas | Tabla agregada desde el PDF mensual (`inv-02` §4.3) | Responde «vigente / no figura» con fecha de la nómina | 10 | Privacidad: la nómina trae RUT de personas naturales (`inv-02` §4.3). Legal: decir «Malo» de una entidad | Formato del PDF |
| A15 | **Probabilidad honesta**: tasa de selección de la comuna junto al resultado | Baja la sobre-promesa sin bajar el envío de casos | Prueba A/B de texto con 20 personas | Comprensión ≥ 80 %; envío no cae más de 10 puntos **[supuesto]** | 3 | Desánimo; dato con corte a octubre de 2026 | `territorio.json` |

---

## 5. Métricas

### 5.1 Métrica norte

**Casos con siguiente paso verificado**: casos en que la oficina dejó una orientación y la familia confirmó haber hecho el siguiente paso (postuló, abrió la cuenta, actualizó su registro) dentro de 60 días.
Fórmula: casos con orientación y paso confirmado ÷ casos enviados. Hoy no se puede medir completa: falta registrar el paso confirmado (backlog 14).
No es «subsidios obtenidos» porque eso depende de cupos (12,2 % de selección, `inv-02` §0.8).

### 5.2 Árbol de métricas

Los umbrales son propuestas del autor, no hay línea base real. «Hoy» indica si el dato ya existe.

| Rama | Métrica | Fórmula | Fuente del dato | Umbral | ¿Hoy? |
|---|---|---|---|---|---|
| Adquisición | Diagnósticos iniciados por semana y comuna | conteo de primeros `POST /api/chequeo` por sesión | Registro de eventos (no existe) | — | No |
| Activación | Tasa de término | resultados vistos ÷ diagnósticos iniciados | Registro de eventos | ≥ 60 % | No |
| Activación | Tiempo hasta el resultado | mediana entre primera respuesta y resultado | Registro de eventos | ≤ 5 min (promesa de `vecino.jsx:27`) | No |
| Activación | Tasa de «No lo sé» en tramo RSH | casos con `hogar.rsh_percent` nulo ÷ casos | `casos.json` | ≤ 30 % | **Sí** |
| Calidad | Falsos «cumple» | «cumple» del motor que la funcionaria marca «no cumple» ÷ «cumple» | Conjunto dorado (5.3) | **0** (`AyR` O4) | No |
| Calidad | Acuerdo de ruta | orientaciones `aprobada` ÷ orientaciones | `casos[].orientacion.decision` | ≥ 85 % | **Sí** |
| Calidad | Antigüedad de reglas | hoy − `valid_as_of` más antiguo | `rules.PROGRAMS` | ≤ 30 días (hoy 58: ficha del 2026-10-09) | **Sí** |
| Calidad | Llamados vencidos mostrados | llamados con `cierra` < hoy en pantalla | Prueba automática | 0 | **Sí** (`llamados.py:61`) |
| Traspaso | Tasa de envío | casos enviados ÷ resultados vistos | Eventos + `casos.json` | ≥ 25 % | Parcial |
| Traspaso | Tiempo hasta el primer contacto | primera nota con `estado: contactado` − `recibido` | `casos[].notas`, `recibido` | mediana ≤ 3 días hábiles | **Sí** |
| Traspaso | Tiempo hasta la orientación | `orientacion.fecha` − `recibido` | `casos.json` | mediana ≤ 5 días hábiles | **Sí** |
| Traspaso | Casos sin tocar a 7 días | casos en `recibido` con más de 7 días ÷ casos | `casos.json` | ≤ 10 % | **Sí** |
| Traspaso | Familias que vuelven a consultar | casos con ≥ 1 consulta ÷ casos orientados | Registro de eventos | ≥ 40 % | No |
| Resultado | Paso confirmado | ver 5.1 | Campo nuevo en el seguimiento | ≥ 30 % | No |
| Resultado | Postulación efectiva | casos con comprobante de postulación declarado ÷ casos con llamado abierto | Seguimiento de la oficina | — | No |
| Operación | Casos por funcionaria por semana | conteo por `responsable` | `notas[].responsable` | — | **Sí** |
| Operación | Latencia del chequeo | p95 de `/api/chequeo` | Registro de eventos | ≤ 200 ms (`AyR` RNF-06; hoy 8,7 ms en una medición) | Parcial |
| Confianza | Rechazos del verificador | respuestas `sin_respaldo` ÷ respuestas del modelo, por motivo | `motivo` en `/api/pregunta` (`server.py:115`), sin guardar | vigilar tendencia | No |
| Confianza | Suite de seguridad | casos bloqueados ÷ casos | `pruebas/seguridad.py` | 27 de 27 | **Sí** |
| Confianza | Accesos a la bandeja sin sesión | peticiones a `/api/casos` sin credencial aceptadas | Prueba automática | 0 (hoy: todas) | **Sí** |
| Confianza | Expedientes íntegros | expedientes cuyo hash recalculado coincide ÷ expedientes | Verificador (A1) | 100 % | No |

Siete métricas se pueden calcular hoy con un script de lectura sobre `casos.json`; ninguna requiere dependencias nuevas.

### 5.3 Protocolo para validar la exactitud contra una funcionaria

1. **Conjunto**: 60 hogares ficticios, 10 por segmento (allegado, arrendatario, dueño, rural, persona mayor, migrante), con al menos 15 casos borde (justo en el umbral de tramo, ahorro o edad; dato faltante; persona sola). Los escribe alguien que no programó las reglas. Hoy hay 21 perfiles (`pruebas/perfiles.py`), escritos por el equipo: sirven de regresión, no de validación.
2. **Etiquetado a ciegas**: dos funcionarias de oficinas distintas responden por caso, sin ver la salida del sistema: (a) por programa: cumple lo básico / no cumple / falta dato / no aplica; (b) camino por el que partirían; (c) siguiente paso.
3. **Regla de oro**: donde las dos coinciden. Los desacuerdos se resuelven con la ficha oficial a la vista y se guardan: son hallazgos sobre ambigüedad de la norma.
4. **Medidas**: falsos «cumple» (tolerancia 0); falsos «no cumple» (≤ 5 %, también dañan: desalientan); acuerdo de ruta con κ de Cohen (≥ 0,6); proporción de pasos siguientes que la funcionaria califica «correcto y suficiente» (≥ 80 %); acuerdo entre funcionarias, como techo de lo alcanzable.
5. **Uso**: el conjunto queda en el repositorio como prueba automática; cada cambio de regla debe pasarlo. Se re-etiqueta lo afectado cuando cambia una ficha.
6. **Límite**: mide concordancia con el criterio de dos personas, no con la decisión del SERVIU. Las propias oficinas dan versiones distintas (`inv-05` §1.4).

### 5.4 Impacto real y límites de atribución

| Qué se quiere saber | Cómo | Límite honesto |
|---|---|---|
| ¿Más postulaciones válidas? | La oficina registra a 30 y 60 días si la familia postuló (comprobante declarado) | Autodeclarado; sesgo de quien contesta |
| ¿Más subsidios asignados? | Cruce con nóminas de seleccionados | Exige RUT y consentimiento; hoy no se pide RUT (`vecino.jsx:262`). La selección depende de cupos, no de la orientación |
| ¿Es causal? | Entrada escalonada por comunas u oficinas, comparando antes y después con oficinas aún sin el sistema | Con una o dos comunas no hay potencia estadística; llamados y presupuesto cambian cada año (`inv-03` §0.6) |
| ¿Sirve en Santiago? | — | El experimento que respalda el acompañamiento no tuvo efecto en Santiago (`inv-04` (d) 2). El producto solo cubre la RM |

Qué decir afuera: «medimos concordancia con funcionarias y tiempos de atención; no medimos todavía subsidios obtenidos».

---

## 6. Riesgos y gobernanza

| Riesgo | Cómo se manifiesta | Mitigación | Dueño |
|---|---|---|---|
| **Error en una regla** | Un «cumple» falso con apariencia oficial (`inv-05`, hueco 2) | Conjunto dorado como prueba obligatoria (A9); dos personas para cambiar `rules.py`; tres estados y revisión humana ya existen | Reglas y fuentes |
| **Desactualización** | Ficha de hace 58 días; llamado que cambió por resolución | Fecha visible (ya está); alerta interna si una ficha supera 30 días; detector de cambios (A6); versión por contenido (A2) | Reglas y fuentes |
| **Sobre-promesa** | «La oficina te avisa»; «cumples» sin llamado (B1, B5) | Quitar o cumplir el aviso; A3; no citar +5,7 puntos como efecto propio (B8) | Portal vecino + pitch |
| **Sesgo: quién queda fuera** | Sin ClaveÚnica (la guía la pide, `guia.js:111`); sin teléfono (obligatorio, `server.py:518`); migrantes sin residencia definitiva (todo «no cumple», `rules.py:187`); fuera de la RM; quien no lee | Camino presencial explícito en la guía; contacto alternativo (dirección o vecino de confianza) **[supuesto de diseño]**; para migrantes, decir qué sí existe en vez de solo «no cumples»; medir por segmento | Portal vecino |
| **Privacidad** | Nombre, teléfono, tramo e ingreso en un archivo JSON sin cifrar y una API sin sesión (B4) | Principios de la Ley 19.628 y de la nueva ley de datos personales (postergada a octubre de 2027 según `inv-05` §3, [R]): consentimiento informado y específico, finalidad acotada, mínimo de datos, plazo de conservación, seguridad, derecho a ver y borrar. Concretamente: autenticación real, cifrado en reposo, plazo de borrado, registro de accesos. Hasta entonces, **solo casos ficticios** (`docs/demo-rutas.md:4`). La situación socioeconómica debe tratarse como sensible (`inv-05` §3, [I]) | Seguridad |
| **Datos a terceros** | Cartola y audio van al proveedor del modelo | Ya hay autorización explícita y borrado de RUT (`server.py:684`, `README.md:44`). Falta: acuerdo de tratamiento con el proveedor y decir en pantalla a qué país van **[supuesto]** | Asistente |
| **Responsabilidad municipal** | La orientación lleva firma de una funcionaria (`server.py:633`) | Aviso «no es adjudicación» ya presente (`server.py:672`); definir con la asesoría jurídica del municipio quién responde por una orientación errada **[supuesto: no investigado]**; conservar evidencia íntegra (A1) | Jefatura de la oficina (cliente) + Seguridad |
| **Suplantación de la familia** | Código + 4 dígitos sin límite (B10) | Límite de intentos y bloqueo temporal; código más largo | Seguridad |
| **Dependencia del proveedor de modelo** | Caída, cambio de precio o de comportamiento | El núcleo funciona sin modelo (`README.md:55`); proveedor configurable (`README.md:158-160`); el verificador no depende del proveedor. Mantener la regla: nada crítico pasa por el modelo | Asistente |
| **Manipulación del asistente** | Inyección por la pregunta | Verificador de salida y lista cerrada de motivos (`answer.py:56-70`); 27 casos; sumar cada ataque nuevo a la suite | Asistente |
| **Política de rutas propia** | La sugerencia parece criterio oficial | Ya se declara (`rutas.py:1-4`); validarla con una oficina (A9) antes de mostrarla como recomendación | Reglas y fuentes |
| **Mal uso por terceros** | Alguien cobra por «hacer el diagnóstico» (`inv-02` §4.4) | Mensaje «es gratuito» ya presente (`datos.js:35`); no ofrecer cuentas a gestores privados sin verificación | Portal vecino |

---

## 7. Forma de trabajo

### 7.1 Áreas y responsables (equipo de 4, según `docs/contexto.md`)

| Área | Responsable | Apoyo |
|---|---|---|
| Reglas y fuentes (`rules.py`, `llamados.json`, `caminos`) | Comercial 1 (problema y validación): dueña del contenido y de la relación con la oficina | Técnica 2 implementa |
| Portal vecino (`vecino.jsx`, `guia.*`, `datos.js`) | Técnica 2 (Bas) | Comercial 2 revisa textos |
| Bandeja y expediente (`server.py` casos, `municipio.jsx`) | Técnica 2 (Bas) | Comercial 1 |
| Asistente y verificador (`answer.py`, `grafo.py`, `modelo.py`) | Técnica 1 (agentes) | — |
| Datos y métricas | Técnica 1 | Comercial 1 define umbrales |
| Seguridad y privacidad | Técnica 1 | Técnica 2 |
| Demo y relato | Comercial 2 | Todos ensayan |

Regla: cada cambio de `rules.py` o `llamados.json` lo aprueba una segunda persona con la ficha oficial abierta.

### 7.2 Ritmo

- **Durante el hackathon**: bloques de 2 h; al cierre de cada bloque, 5 minutos de pie: qué pasó la verificación, qué entra a la demo, qué se corta. Congelar código 1 h antes (`docs/plan-24h.md`).
- **Después**: ciclo semanal. Lunes: revisar fichas y llamados (30 min). Miércoles: revisar métricas de 5.2. Viernes: demostración interna con el guion.

### 7.3 Definición de «hecho»

1. Tiene una medida antes y después, o una prueba automática que falla sin el cambio.
2. Pasan las seis verificaciones del proyecto (`unittest` 87, `node --test` 34, perfiles 21 de 21, seguridad 27 de 27, compilación del frontend y `probar.sh`).
3. Si toca un texto para el vecino: «tú», sin sigla sin explicar, sin promesa.
4. Si toca una regla o un llamado: fuente, fecha y segunda revisión.
5. Si se muestra en la demo: está en el guion (`docs/demo-rutas.md`) y se puede reproducir sin red.
6. README actualizado si cambia lo que es real y lo que no.

### 7.4 Backlog priorizado

Puntaje = Alcance (1-5) × Impacto (1-3) × Confianza (0,5-1) ÷ Esfuerzo (h). El número de ítem es el orden de ejecución sugerido: sigue el puntaje, salvo donde un ítem depende de otro.

**Para la demo**

| # | Ítem | Área | A | I | C | h | Pts | Criterio de aceptación |
|---|---|---|---|---|---|---|---|---|
| 1 | Quitar o reescribir «la oficina te avisa cuándo abre» y «te llaman cuando abra» (B1) | Portal | 5 | 3 | 1 | 0,5 | 30 | Ningún texto promete un aviso que el sistema no hace; búsqueda de «te avisa» en `web/src` da 0 |
| 2 | README al día (B11) | Demo | 3 | 2 | 1 | 0,5 | 12 | Cuenta de chequeos, rutas y programas coincide con el código; sin contradicción sobre el modelo |
| 3 | Estado del llamado por subsidio (A3, B5) | Portal | 5 | 3 | 0,9 | 2 | 6,8 | Cada tarjeta dice abierto con días, cerrado o sin fecha; prueba Node con los tres casos |
| 4 | Llamados en la bandeja y en la consulta (A4, B2) | Bandeja | 4 | 3 | 0,9 | 2 | 5,4 | `GET /api/casos` y la consulta traen llamados vigentes por ruta; prueba de API |
| 5 | Versión de reglas por contenido (A2, B6) | Reglas | 4 | 2 | 1 | 1,5 | 5,3 | Cambiar un valor de `PROGRAMS` cambia la versión; casos viejos conservan la suya |
| 6 | Límite de intentos en la consulta (B10) | Seguridad | 3 | 2 | 1 | 1,5 | 4 | Tras 5 fallos por código, 429 por 15 min; prueba unitaria |
| 7 | Verificación de integridad al leer (A1, B3) | Bandeja | 4 | 3 | 0,8 | 3 | 3,2 | Un expediente alterado aparece marcado; prueba que edita el archivo; expedientes antiguos siguen abriendo |
| 8 | Guion con momento de bloqueo: suite de seguridad + 409 + expediente alterado | Demo | 3 | 3 | 0,9 | 2 | 4 | Script en `demo/` que corre sin red en menos de 90 s |
| 9 | Script de métricas sobre `casos.json` (7 métricas de 5.2) | Datos | 3 | 2 | 1 | 2 | 3 | Imprime las 7 métricas con 30 casos ficticios; sin dependencias nuevas |
| 10 | Cartera por comuna con casos enviados (A5) | Bandeja | 3 | 2 | 0,8 | 3 | 1,6 | Vista con conteos por lista, ruta y cierres en ≤ 7 días; no usa el catastro sintético |

**Semana 1**

| # | Ítem | Área | A | I | C | h | Pts | Criterio de aceptación |
|---|---|---|---|---|---|---|---|---|
| 11 | Autenticación real de la bandeja (B4) | Seguridad | 5 | 3 | 1 | 8 | 1,9 | `/api/casos*` sin sesión responde 401; la comuna sale de la sesión, no del parámetro |
| 12 | Tasa de selección de la comuna junto al resultado (A15, B9) | Portal | 5 | 2 | 0,7 | 3 | 2,3 | Texto probado con 5 personas; 4 de 5 lo explican bien |
| 13 | «Ya gané» en el portal del vecino (A10) | Portal | 3 | 3 | 0,8 | 6 | 1,2 | Con programa y fecha muestra vencimiento y artículo; se guarda en el caso |
| 14 | Campo «paso confirmado» en el seguimiento (métrica norte) | Bandeja | 4 | 3 | 0,8 | 4 | 2,4 | La oficina marca paso hecho con fecha; el script de métricas lo cuenta |
| 15 | Registro de eventos sin datos personales | Datos | 4 | 2 | 0,9 | 6 | 1,2 | Inicio, resultado, envío y consulta quedan con fecha y comuna; sin nombre ni teléfono |
| 16 | Conjunto dorado de 60 casos con dos funcionarias (A9) | Reglas | 5 | 3 | 0,8 | 18 | 0,7 | Informe con falsos «cumple», κ y desacuerdos; queda como prueba automática |
| 17 | Lista «a quién avisar» por programa, con consentimiento propio (A7) | Bandeja | 4 | 3 | 0,7 | 8 | 1,1 | Casilla de consentimiento separada; lista filtrable por `programa_key`; sin envíos automáticos |
| 18 | Plan de ahorro con fecha en la guía (A8) | Portal | 4 | 2 | 0,7 | 6 | 0,9 | La guía muestra meses y fecha estimada; aviso de que la fecha de corte la fija el llamado |
| 19 | Tramo y ahorro «por llamado» como dato del llamado y no de la regla (B7) | Reglas | 4 | 3 | 0,7 | 10 | 0,8 | Los valores que `caminos:246-250` pide no fijar se leen de `llamados.json`; perfiles siguen 21 de 21 o se re-etiquetan |
| 20 | Alerta interna de ficha con más de 30 días | Reglas | 3 | 2 | 1 | 2 | 3 | `probar.sh` avisa (sin fallar) qué fichas superan el plazo |
| 21 | Detector de cambios en fichas con propuesta y aprobación (A6) | Reglas | 4 | 3 | 0,6 | 12 | 0,6 | Detecta 7 de 7 cambios históricos; nada se aplica sin aprobación con motivo |
| 22 | Prueba de uso con 5 personas mayores (A13) | Portal | 4 | 3 | 0,8 | 6 | 1,6 | Informe con tasa de término y los 3 tropiezos principales |
| 23 | Camino sin teléfono o sin ClaveÚnica en la guía | Portal | 3 | 2 | 0,7 | 3 | 1,4 | La guía ofrece la vía presencial completa; revisada por una funcionaria |

**Después**

| # | Ítem | Área | A | I | C | h | Pts | Criterio de aceptación |
|---|---|---|---|---|---|---|---|---|
| 24 | Modo comité con nómina (A11) | Portal | 3 | 3 | 0,5 | 12 | 0,4 | 20 hogares cargados, resumen en menos de 1 min, consentimiento por integrante |
| 25 | Medir la lectura de cartolas con 20 documentos reales (A12) | Asistente | 3 | 2 | 0,6 | 6 | 0,6 | ≥ 95 % de tramos correctos; consentimiento por escrito |
| 26 | Cifrado en reposo y plazo de borrado | Seguridad | 5 | 3 | 0,9 | 12 | 1,1 | Archivo ilegible sin llave; casos cerrados se borran al plazo definido |
| 27 | Envío real de avisos (A7) | Bandeja | 4 | 3 | 0,5 | 8 | 0,8 | Aviso a quien consintió, con baja en un paso |
| 28 | Verificador de entidad patrocinante (A14) | Reglas | 3 | 2 | 0,5 | 10 | 0,3 | Solo agregados; sin RUT de personas naturales |
| 29 | Cobertura fuera de la RM | Datos | 4 | 2 | 0,5 | 20 | 0,2 | Lista de comunas ampliada o diagnóstico sin datos de comuna |
| 30 | Convenio de interoperabilidad con un municipio (A12) | Seguridad | 4 | 3 | 0,3 | — | — | Carta de intención firmada |

---

## 8. Decisiones abiertas

| # | Decisión | Recomendación | Por qué |
|---|---|---|---|
| 1 | ¿Quién es el usuario principal del relato: vecino o funcionaria? | **Funcionaria como cliente, vecino como entrada** | Es donde hay resultado medido afuera y revisión humana (`inv-05` §4 y variante transversal); evita ser «el tercer chatbot» |
| 2 | ¿Qué ángulo se presenta al jurado? | **Gobernanza: «el modelo no decide, una persona firma, y todo queda auditable»**, con el vecino como caso | Es lo que el código ya demuestra (3.3) y lo que pide `CLAUDE.md`; el impacto habitacional no está medido (B8) |
| 3 | ¿Se promete avisar cuando abra un llamado? | **No hasta tener A7**. Hoy, quitar el texto (backlog 1) | Promesa incumplible a población vulnerable |
| 4 | ¿Se cita el +5,7 puntos? | **Solo como evidencia de que acompañar después de ganar funciona**, no como efecto del producto, y con el matiz de Santiago | `inv-04`, lo esencial 2 y 3 |
| 5 | ¿Se muestra la probabilidad de selección? | **Sí, probando el texto antes** (backlog 12) | La investigación lo pide (`inv-04` (d)); el dato ya llega al navegador |
| 6 | ¿Se mantienen el catastro sintético y el simulador en la demo? | **Sacarlos del flujo principal**; reemplazar por la cartera de casos reales del sistema (A5) | Datos inventados y costos sin verificar restan credibilidad (`inv-05`, hueco 1: «el jurado lo nota») |
| 7 | ¿La política de rutas se presenta como recomendación? | **Como «primera opción para revisar»** hasta validarla con una oficina (A9) | Es política propia (`rutas.py:1-4`) |
| 8 | ¿Se usa con personas reales antes de tener autenticación? | **No** | B4: nombre y teléfono accesibles sin sesión |
| 9 | ¿Quién es dueña de las reglas? | **Una persona con nombre, con segunda revisión obligatoria** | Es el foso (3.2) y el mayor riesgo (sección 6) |
| 10 | ¿Se actualizan `CLAUDE.md` y `docs/decision.md` a la idea de vivienda? | **Sí, hoy** | Describen otra idea; cualquier agente o persona nueva parte mal (`docs/traspaso-agente.md:10`) |

---

## Anexo: qué se ejecutó para este documento

- `unittest`: 87 OK. `node --test`: 34 pasan. `pruebas/perfiles.py`: 21 de 21. `pruebas/seguridad.py`: 27 de 27.
- Con `HABITA_CASOS` temporal y `fastapi.testclient`: un chequeo del caso de la demo (8,7 ms; 7 programas; 3 «cumple»; llamados abiertos solo en 1 de esos 3 programas); envío de un caso ficticio; lectura de la bandeja sin sesión; consulta de la familia; alteración manual del expediente; 30 consultas seguidas con dígitos distintos.
- No se ejecutó: `npm run build` ni `probar.sh` (esta carpeta no tiene `web/node_modules` ni `web/dist`; el cambio es solo este documento).
- No se abrió nada bajo `Hack-infra-futuro/demo/` ni ningún `.env`. No se usó la web.
