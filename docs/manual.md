# Manual de operación y notas técnicas

Plataforma de orientación y gestión de vivienda para municipalidades, con portal para vecinos. Prototipo del hackathon Hack Infra Futuro (track Sociedad, Ciudades y Territorio).

## Correr

Backend en **FastAPI** (`server.py`), frontend en **React + Vite** (`web/`), orquestación con LangGraph (`motor/grafo.py`).

Requisitos: Python 3.12 y Node 20 o superior. Desde la raíz del repositorio:

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
(cd web && npm install && npm run build)     # compila el frontend a web/dist (sin esto las páginas responden 503)
.venv/bin/python server.py --revisar         # una pantalla con lo que está activo; código 0 = la demo puede correr
.venv/bin/python server.py                   # http://localhost:8000/  (otro puerto: --puerto 8040)
./probar.sh                                  # prueba de humo del flujo de demo
```

Medido en un clon limpio (6-dic-2026, MacBook): instalar dependencias de Python 9 s, `npm install` + compilar 3 s,
primer arranque del servidor 4,4 s (los siguientes, 0,7 s).

Al arrancar, el servidor imprime qué está activo (modelo, voz, UF, llamados abiertos hoy, corpus, casos guardados,
páginas compiladas) con líneas `FALLA` para lo que impide la demo y `aviso` para lo opcional. Lo mismo, en JSON y
sin secretos ni datos de familias, en `GET /api/salud`. Si el puerto está ocupado lo dice y no arranca.

Pruebas (ninguna necesita llaves ni internet):

```sh
demo/ensayo.sh                                       # ensayo general de la demo con 3 familias; ver demo/README.md
./probar.sh                                          # prueba de humo de la API (P=8941 ./probar.sh para otro puerto)
DEMO_NO_ENV=1 .venv/bin/python -m unittest discover -s tests
node --test web/src/habita/datos.test.js web/src/habita/guia.test.js
DEMO_NO_ENV=1 .venv/bin/python pruebas/perfiles.py   # matriz de hogares tipo
DEMO_NO_ENV=1 .venv/bin/python pruebas/seguridad.py  # salidas de un modelo manipulado
```

Variables de operación, todas opcionales (las llaves van en `.env`; ver `.env.example`):

| Variable | Para qué |
|---|---|
| `HABITA_CASOS` | Archivo de la bandeja. Por defecto `datos_locales/casos.json` (no se sube). |
| `HABITA_LLAMADOS` | Archivo de llamados. Por defecto `datos_demo/llamados.json`. |
| `HABITA_HOY=AAAA-MM-DD` | Fija el «hoy» de los llamados, `/api/plazo` y el catastro, para ensayar o grabar la demo otro día. Vale también para la bandeja, la consulta de la familia y el asistente. Se avisa al arrancar y en `/api/salud`. Sin la variable se usa la fecha real. |
| `UF_URL` | Proveedor del valor de la UF (por defecto mindicador.cl). |
| `DEMO_NO_ENV=1` | Ignora el `.env`: corre sin modelo, voz ni lectura de documentos. |
| `PUERTO` | Puerto por defecto si no se pasa `--puerto`. |

**Si algo falta, el flujo vecino → resultado → guía → envío → bandeja sigue.** Comprobado el 6-dic-2026:

| Falta o falla | Qué pasa |
|---|---|
| Llave de modelo | Todo el flujo funciona. El asistente muestra los fragmentos oficiales; no hay voz ni lectura de documentos. |
| Red hacia el proveedor de la UF | Se usa el último valor guardado (`datos_locales/uf.json`, con su fecha) y se reintenta cada 10 minutos. Sin valor guardado, el portal oculta el conversor de pesos a UF. |
| `llamados.json` ausente o dañado | El resultado no muestra llamados; lo demás sigue. Aviso en la terminal. |
| `web/dist` sin compilar | La API responde; las páginas dan 503 con la instrucción para compilar. `--revisar` termina con código 1. |
| Puerto ocupado | No arranca: dice cuál puerto, cómo ver quién lo usa y cómo elegir otro. |
| Carpeta de casos inexistente | Se crea sola. |
| Carpeta de casos sin permiso de escritura | El resultado y la guía funcionan; enviar el caso responde 503 con un mensaje claro para la familia y `FALLA` en la terminal. |
| `casos.json` dañado | Se aparta como `casos.json.ilegible-FECHA` (no se borra) y la bandeja parte vacía. Aviso en la terminal. |
| Un expediente incompleto dentro de `casos.json` | Ese expediente no se muestra, pero no se borra; los demás siguen. |

La bandeja se guarda en un solo archivo con candado y escritura atómica: sirve para un proceso (no usar `--workers`).
Medido: 30 y 100 envíos simultáneos, 0 casos perdidos; los casos siguen ahí tras reiniciar.

Para desarrollar con recarga en caliente, en dos terminales:

```sh
.venv/bin/uvicorn server:app --reload --port 8000   # API; documentación interactiva en /docs
cd web && npm run dev                               # http://localhost:5173, reenvía /api al puerto 8000
```

El frontend es una sola página (`web/habita.html`, código en `web/src/habita/`) que vive en la raíz. Las direcciones antiguas (`/habita`, `/municipio`, `/index.html`) responden 308 hacia `/`.

| Ruta | Qué es |
|---|---|
| `/` | Portal del vecino (preguntas, 4 caminos, llamados abiertos, guía imprimible para postular, envío del caso, «Revisar mi caso») y cara del funcionario (bandeja y orientación), con asistente |

## Qué es real y qué no

- Reales: cifras por comuna y unidad vecinal (MINVU, Censo 2024, Registro Social de Hogares), reglas de programas (ChileAtiende) y plazos con cita literal (BCN).
- De ejemplo: los hogares del catastro (alimentan el escenario hipotético; ya no se listan en la bandeja) y los costos iniciales del simulador (sin verificar contra la Circular N° 5).
- Propios del sistema: los casos que los vecinos envían desde el portal, la orientación que la oficina aprueba o modifica (con motivo, responsable y versión de reglas) y el seguimiento que anota (estado y notas). La familia vuelve con su código y los 4 últimos dígitos del teléfono y ve la orientación revisada y su siguiente paso. El funcionario entra con la cuenta de su comuna, `funcionario.<comuna>` sin tildes ni espacios (`funcionario.recoleta`, ya escrita: basta Enter; `funcionario.maipu`, `funcionario.estacioncentral`). El servidor abre la sesión, la comuna viene con la cuenta y el nombre de la sesión firma las orientaciones. En modo demostración no hay clave; si el servidor define `OFICINA_CLAVE`, la pantalla la pide y el servidor la exige. No es una autenticación de producción. El vecino elige su comuna en la primera pregunta y su caso llega a esa oficina. Se guardan en `datos_locales/casos.json`, que no se sube; para vaciar la bandeja antes de una demo, borra ese archivo.
- Probado con Mistral real el 2026-12-06: el asistente (`mistral-medium-latest`, 7 de 8 preguntas de prueba con cita verificada) y la lectura de una cartola ficticia en PDF. Sin probar: cartolas reales ni fotos tomadas con celular. `pruebas/mistral_falso.py` simula el proveedor para probar sin llave.
- `preparar_datos.py`, `territorio/construir.py` y `territorio/catastro.py` regeneran `datos_demo/` desde datos crudos que no están en este repositorio.

## Modelo de lenguaje y lectura de documentos (Mistral)

Copia `.env.example` como `.env` (queda fuera de git) y pega tu `MISTRAL_API_KEY`. Con eso se activan dos cosas:

- **Redacción del asistente.** El prompt de sistema tiene dos partes: la personalidad, en `motor/prompts/asistente.md` (se edita sin tocar código; el nombre sale de `ASISTENTE_NOMBRE`), y las reglas de cita y formato, en `motor/answer.py`. Toda respuesta pasa por el verificador: sin cita literal, no se muestra.
- **Lectura de documentos** (`POST /api/documento`, Mistral Document AI). En las preguntas de tramo, ahorro y antigüedad de la cuenta, el vecino puede subir su cartola; el sistema transcribe el archivo, propone el dato con la frase donde lo leyó y el vecino decide si usarlo. Exige autorización explícita porque el archivo se envía a Mistral; no se guarda nada y el RUT se borra de la transcripción antes de pedir la extracción.

- **Dictado por voz** (`POST /api/voz`, Mistral Voxtral). En el chat del portal hay un botón de micrófono: la persona graba hasta un minuto, el servidor transcribe y el texto queda en el cuadro para que lo revise y lo envíe ella misma. Pide autorización antes de la primera grabación y no guarda el audio. El micrófono del navegador solo funciona en `localhost` o con HTTPS.
- **Lectura en voz alta** (`POST /api/habla`, ElevenLabs). Con `ELEVENLABS_API_KEY`, las respuestas con contenido del asistente traen un botón «Escuchar» (y, mientras suena, «Más lento»). Nunca suena solo. El servidor solo lee textos que él mismo entregó: firma con HMAC-SHA256 la respuesta de `/api/chat` (`firma_habla`) y la recomendación de `/api/chequeo` (`lectura`), y `/api/habla` exige `texto` + `firma`; sin firma válida responde 403 y no llama al proveedor. El saludo, los mensajes de espera, los errores y las explicaciones del glosario se arman en el navegador, no llevan firma y no muestran el botón. La llave de firma nace con el proceso (al reiniciar, los botones de mensajes viejos dicen «No se pudo leer en voz alta»); con más de un proceso hay que fijar `HABLA_SECRETO`. Se lee la respuesta, no las citas ni la coletilla legal, y las siglas se dicen en palabras («DS 49» → «decreto supremo 49», «UF» → «unidades de fomento»). Hay un tope de 900 caracteres por lectura (corta en un final de frase), un presupuesto diario global (`HABLA_PRESUPUESTO`) y caché en memoria para no pagar dos veces la misma lectura. Pruebas con un ElevenLabs falso local: `DEMO_NO_ENV=1 .venv/bin/python -m unittest tests.test_habla`.

**El modelo se trata como una entrada no confiable.** Lo que protege no es el prompt sino lo que se comprueba después:

- Chat (`answer.verify`): cada cita debe existir literal en su fragmento y cada cifra debe estar dentro de una cita. Además se rechaza toda respuesta con enlaces, montos en pesos, números largos (teléfonos, cuentas), pedidos de pago o promesas de resultado, o de más de 900 caracteres. El motivo del rechazo sale de una lista cerrada: nada que escriba el modelo llega al navegador por esa vía.
- Documentos (`modelo.validar_extraccion`): un dato se acepta solo si su cita existe en la transcripción y además contiene ese dato (el tramo, el monto en UF, el año y mes).
- `pruebas/seguridad.py` simula 27 salidas de un modelo manipulado y comprueba, sin red, que se rechacen.

Sin llave todo sigue funcionando: las reglas, los plazos y la bandeja no usan modelo. Toda la configuración vive en `motor/modelo.py`.

## Mapa del flujo y pruebas por perfil

`docs/flujo/index.html` explica cómo decide el sistema según las características del hogar (diagramas, tabla de requisitos por programa y hallazgos). `pruebas/perfiles.py` corre una matriz de hogares tipo contra el motor, la bandeja y el asistente, y falla si alguno deja de responder lo esperado.

Documentos de diseño e investigación en `docs/`.

## Orientación familiar y revisión humana

En el portal (`/`), el formulario pregunta necesidad y prioridad de cercanía. Solo al buscar independencia
pregunta por un terreno (propio o de un familiar); solo al pedir mejoras pregunta si necesita reparación,
ampliación, accesibilidad o evaluación de daños graves. A todos pregunta si viven en ciudad o en zona rural.
No se agregan pantallas.

`motor/rutas.py` (versión `rutas-4`) compara alternativas del catálogo `motor/rutas_catalogo.json`:
la ruta general de mejorar o ampliar (DS27, o DS10 en zona rural); reparación, ampliación y adecuación DS27; sitio familiar DS49 (sitio propio, densificación o pequeño
condominio); compra de vivienda existente; apoyo de arriendo; proyecto en terreno nuevo; y diagnóstico
técnico para daños graves, aún sin programa determinado. La industrialización se muestra como opción
constructiva condicionada al proyecto y llamado, no como subsidio independiente.

**Programas condicionales.** `motor/rules.py` tiene 11 programas y evalúa solo los que aplican al caso (de 6 a 9):
DS 49 compra, DS 1 tramos 1 a 3 y los dos DS 52 siempre; DS 49 sitio propio si declaró un terreno (y DS 10 sitio del
residente si además es rural); DS 27 capítulo II y Tarjeta Banco de Materiales si es dueño o quiere mejorar en ciudad,
o DS 10 mejoramiento si es rural.

**Llamados.** `motor/llamados.py` lee `datos_demo/llamados.json` (19 llamados, consultados el 6-dic-2026) y agrega al
resultado los que están abiertos hoy para cada camino, con los días que faltan. Al vecino solo se le muestran los de
su zona y de postulación individual. Dependen de la fecha: el 6-dic-2026 hay 3 visibles (Banco de Materiales cierra el
9; sitio propio, el 15; barrios priorizados, el 28) y desde el 29 de diciembre, ninguno. `server.py --revisar` lista
los abiertos y los próximos cambios.

**Guía para postular.** En el resultado, el botón «Guía para postular» abre una hoja imprimible con el camino sugerido,
el programa por el que partir, recomendaciones según las respuestas, documentos y el llamado abierto. Se arma en el
navegador (`web/src/habita/guia.js`); no se envía ni se guarda.

**UF.** `GET /api/uf` entrega el valor del día (una consulta diaria a mindicador.cl, con respaldo en
`datos_locales/uf.json`) para el conversor de pesos a UF de las preguntas de ahorro e ingreso.

El resultado muestra hasta tres alternativas pertinentes y pliega las demás. Cada alternativa trae su texto
técnico para la oficina y el mismo contenido en «tú» para la familia. Los requisitos básicos siguen separados de
la orientación: el chequeo de compra y arriendo no se reutiliza como elegibilidad de DS27 ni de construcción; los
programas de mejoramiento (DS27, DS10) y de sitio propio se evalúan solo cuando aplican al caso y se muestran
dentro de su alternativa como chequeo básico, no como elegibilidad. Los expedientes guardados con versiones
anteriores (`rutas-1` a `rutas-3`) se leen tal cual; actualizarlos es una acción explícita de la oficina.
El llamado nacional DS27 2026 consultado figura cerrado y con resultados; se muestra esta limitación.
No se prometen montos, cupos, plazos ni disponibilidad. Las fuentes oficiales describen las alternativas,
pero no certifican la política de orientación del prototipo. Los desconocidos permanecen pendientes.

La oficina selecciona una ruta evaluada y deja motivo y siguiente paso. Se conservan la evaluación,
fuentes, versión y revisiones; una revisión obsoleta devuelve 409. En expedientes con catálogo antiguo,
«Actualizar alternativas» recalcula explícitamente y conserva la evaluación anterior. Una orientación
previa queda pendiente de nueva revisión; la familia ve ese estado al consultar con su código.
Esto no adjudica subsidios ni demuestra ahorros de tiempo o mejores resultados habitacionales.
Banco de suelo, scraping, mapa avanzado e integraciones con registros oficiales quedan fuera del cambio.

La bandeja municipal organiza el trabajo por necesidad y estado de gestión: por revisar, esperando
antecedentes, evaluación técnica, listo para orientar, revisar alternativa, orientado o derivado.
Cada antecedente puede quedar pendiente, confirmado o desfavorable; resolverlo exige una referencia
escrita por quien revisa. La siguiente acción conserva responsable, instrucciones para la familia,
motivo y evidencia. No se envían solicitudes automáticamente a otras instituciones.

La ficha muestra un expediente a la vez. El contexto comunal incluye una distribución de las necesidades
de los casos recibidos, separada de las estimaciones poblacionales. El chequeo de compra/arriendo queda
como referencia complementaria; no clasifica ni ordena la nueva bandeja. La consulta familiar muestra
el siguiente paso actual sin exponer las referencias internas de verificación.

Guion de la demo, plan B y ensayo general automático: [demo/README.md](../demo/README.md). Comportamientos que deben mantenerse: [docs/demo-rutas.md](demo-rutas.md).

---

# Notas técnicas de la demo original


Orientador de subsidios de vivienda para una familia de la Región Metropolitana. Cuatro piezas separadas, más una ficha imprimible:

| Paso | Qué hace | Cómo | Archivo |
|---|---|---|---|
| 1. Tu hogar | Dice qué requisitos básicos cumple el hogar en cada programa y cuánto le falta | Reglas en código, con ficha oficial y fecha. Ningún modelo decide | `motor/rules.py` |
| 2. Tu comuna | Tasa de selección, cuántos logran usar el subsidio, proyectos y oficinas del SERVIU | Consulta a tablas del MINVU | `datos_demo/territorio.json` |
| 3. Ya gané el subsidio | Con el programa y la fecha del certificado: vencimiento, días restantes, estado (vigente, por vencer, vencido), qué se puede pedir y pasos, en una línea de tiempo | Plazos guardados como datos, cada uno con artículo, cita literal, enlace y fecha de versión. Ningún modelo calcula | `motor/plazos.json`, `motor/plazos.py` |
| 4. Tus dudas | Busca en decretos y fichas y muestra la cita con su enlace | Búsqueda por palabras con glosario coloquial; con modelo, un verificador exige cita literal | `motor/retrieval.py`, `motor/answer.py` |

**Ficha para el vecino.** El botón «Imprimir ficha para el vecino» abre una vista previa de una hoja A4 con los
datos del hogar declarados (nunca nombre ni RUT), el resultado por programa con lo que falta, los plazos si se
calcularon, las oficinas del SERVIU, las fuentes con su fecha y el aviso de que es orientación. Se arma en el
navegador con lo calculado en la atención, no se guarda en el servidor, y se reduce sola hasta caber en una hoja.

## Orquestación (LangGraph)

`motor/grafo.py` define el recorrido de cada mensaje; el diagrama está en `grafo.mmd` (Mermaid) y se regenera con
`DEMO_NO_ENV=1 .venv/bin/python motor/grafo.py > grafo.mmd`.

```
limpiar → enrutar ─┬→ elegibilidad   reglas; si falta un dato lo pregunta y lo recuerda en la conversación
                   ├→ seguimiento    subsidio ya ganado: extrae programa y fecha ("gané el DS1 en marzo de 2025"),
                   │                 pregunta lo que falte, lo recuerda y calcula con motor/plazos.py
                   ├→ comuna         cifras y proyectos desde tablas
                   └→ buscar → redactar → verificar ─┬→ listo
                                  ↑                  ├→ reformular (una vez) → redactar
                                                     └→ abstenerse ("no lo sé")
```

El modelo solo actúa en `redactar`. `verificar` rechaza toda respuesta cuya cita no esté literal en el fragmento
oficial, que traiga una cifra sin cita o que prometa elegibilidad. La página muestra el recorrido bajo cada respuesta.

## Correr

```sh
uv venv -p 3.12 .venv && uv pip install -p .venv -r requirements.txt
.venv/bin/python server.py            # http://localhost:8000 (requiere web/dist: cd web && npm install && npm run build)
./probar.sh                           # prueba de humo del flujo de demo (P=8941 ./probar.sh para otro puerto)
.venv/bin/pip install -r requirements-dev.txt    # dependencias adicionales para pruebas
.venv/bin/python -m unittest discover -s tests -v  # contratos de rutas, persistencia y revisión
npm test --prefix web                          # preguntas condicionales y bandeja municipal
.venv/bin/python motor/plazos.py      # plazos: citas literales contra el corpus y casos vigente, por vencer, vencido
.venv/bin/python motor/plazos.py ds01 2025-03-10   # un cálculo suelto por terminal
```

La plantilla `docs/ci-github-actions.yml` está preparada, pero el CI de GitHub todavía no está activo. Para activarlo, una persona con permiso para administrar workflows debe copiarla a `.github/workflows/ci.yml`. Verifica cada push y pull request a `main`: pruebas de Python y JavaScript, compilación del frontend, cobertura mínima del 80% para rutas y gestión municipal, y prueba de integración HTTP. Usa casos temporales y funciona sin credenciales de proveedores IA. El chequeo territorial que requiere datos crudos externos se omite cuando estos no están disponibles.

Plazos por API: `curl -X POST localhost:8000/api/plazo -d '{"programa":"ds01","fecha":"2025-03-10"}'`
(`fecha` acepta `AAAA-MM-DD` o `AAAA-MM`; `hoy` es opcional y solo sirve para pruebas reproducibles).
`GET /api/plazos` lista los programas con regla y los que no la tienen, con el motivo.

Bandeja por API: `POST /api/casos` recibe el caso del vecino (contacto y autorización) y devuelve un código `HAB-…`;
`GET /api/casos?cut=13127` lista los de la comuna; `POST /api/casos/{codigo}` con `{"cut", "estado", "nota"}` registra el avance
(estados: recibido, contactado, derivado, cerrado; acepta `responsable`).
`POST /api/casos` acepta además `situacion: {necesidad, sitio_familiar, zona, prioridad}`; el servidor calcula su evaluación.
`POST /api/chequeo` admite esa misma `situacion` junto a los campos del hogar y devuelve `evaluacion` separada de `programas`, más `llamados` (abiertos hoy, por camino).
`POST /api/casos/{codigo}/orientacion` recibe `cut`, `decision` (`aprobada` o `modificada`), `ruta_id`,
`evaluacion_id`, `revision`, `motivo`, `siguiente_paso` y `responsable`. Los identificadores y la revisión se toman
de la bandeja. `aprobada` solo acepta la ruta sugerida; elegir otra requiere `modificada`. Rutas inexistentes o
marcadas `no_aplica` se rechazan. Guarda una copia de la evaluación y agrega la decisión completa a `revisiones`.
`POST /api/casos/{codigo}/consulta` con `{"telefono4"}` es la vista
de la familia: estado, diagnóstico preliminar y orientación, sin datos de contacto ni notas internas.
Una orientación no es una adjudicación: la postulación y la selección las hace el SERVIU.

Para dejar la demo armada al abrir: `http://localhost:8000/?ej=maria&q=¿Puedo vender la casa del DS49?`.
También `plazo=ds01:2025-03-10` (calcula el paso 3) y `ficha=1` (abre la ficha). La ficha en PDF, sin tocar nada:

```sh
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer \
  --window-size=1300,1000 --virtual-time-budget=8000 --print-to-pdf=ficha.pdf \
  "http://localhost:8000/?ej=maria&plazo=ds01:2023-06-20&ficha=1"
```

Con modelo (opcional): `INKLING_API_KEY` en el entorno o en el `.env` de la raíz. Sin llave, el paso 3 muestra los
fragmentos oficiales más cercanos en vez de una respuesta redactada. Otro proveedor compatible con OpenAI:
`LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`.

## Datos

`python preparar_datos.py` regenera `datos_demo/` (1,5 MB) desde `datos/vivienda/`:
- `chunks.jsonl`: 6 decretos (BCN) y 11 fichas de ChileAtiende, por artículo, con fecha de versión y enlace.
- `territorio.json`: 52 comunas, 556 proyectos DS 19 y DS 49, 5 oficinas del SERVIU. Corte: octubre de 2026.

## Límites conocidos

- Las reglas cubren 11 programas: DS 49 (compra individual y sitio propio), DS 1 tramos 1 a 3, DS 52 (regular y personas mayores), DS 27 (capítulo II y Banco de Materiales) y DS 10 (sitio del residente y mejoramiento). Fichas con fecha entre el 9-oct y el 3-dic-2026; cambian con cada llamado.
- Plazos de un subsidio ganado: DS 1 (arts. 28 y 36), DS 49 (arts. 28 y 64), DS 52 (arts. 32 y 33) y DS 10 (arts. 46 y 63). Sin regla, y el sistema lo dice en vez de inventar: DS 19, DS 27 (la vigencia depende del tipo de proyecto) y leasing.
- En el DS 52 el plazo corre desde la publicación de la nómina de seleccionados, no desde un certificado. El corpus no trae un plazo específico para presentar el contrato de arriendo: solo los 24 meses para el primer pago y el tope de 8 años.
- Los plazos se cuentan en meses calendario desde la fecha indicada. Con solo mes y año se cuenta desde el día 1 y no se afirma que venció si el mes de vencimiento aún corre. No se consideran prórrogas ya otorgadas ni decretos transitorios: el estado real lo confirma el SERVIU.
- El aviso de «por vencer» a menos de 90 días es un criterio de la herramienta, no de la norma. Si se actualiza `chunks.jsonl` y un artículo cambió, `motor/plazos.py` falla hasta corregir `plazos.json`.
- La ficha lista las oficinas del SERVIU Metropolitano; no trae cifras de la comuna ni las citas completas (remite a las fuentes numeradas). Probada en Chrome; el ajuste a una hoja usa `zoom` de CSS.
- "Cumple lo básico" no es "elegible": la selección depende del puntaje y los cupos.
- La respuesta redactada se probó con Mistral real el 6-dic-2026 (7 de 8 preguntas con cita verificada; ver arriba); el ciclo rechazar, reformular y abstenerse se probó con un modelo simulado. Sin modelo no hay forma fiable de detectar una pregunta sin respuesta.
- Las tablas de los decretos vienen como imagen en la BCN; esos valores no están en el corpus.
- "Subsidios sin usar" es una estimación a partir de cohortes del MINVU.
- No pide ni guarda RUT; si alguien lo escribe en una pregunta, se borra antes de procesarla.
