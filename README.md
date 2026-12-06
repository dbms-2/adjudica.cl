# adjudica.cl

Plataforma de orientación y gestión de vivienda para municipalidades, con portal para vecinos. Prototipo del hackathon Hack Infra Futuro (track Sociedad, Ciudades y Territorio).

## Correr

Backend en **FastAPI** (`server.py`), frontend en **React + Vite** (`web/`), orquestación con LangGraph (`motor/grafo.py`).

```sh
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
(cd web && npm install && npm run build)     # compila el frontend a web/dist
.venv/bin/python server.py --puerto 8040     # sirve la API y el frontend compilado
.venv/bin/python mcp_server.py               # servidor MCP para agentes de IA (ver «Para agentes de IA»)
./probar.sh                                  # prueba de humo, 40 chequeos
```

Para desarrollar con recarga en caliente, en dos terminales:

```sh
.venv/bin/uvicorn server:app --reload --port 8000   # API; documentación interactiva en /docs
cd web && npm run dev                               # http://localhost:5173, reenvía /api al puerto 8000
```

El frontend son tres páginas independientes, cada una con su carpeta en `web/src/` (`orientador`, `habita`, `municipio`).

| Ruta | Qué es |
|---|---|
| `/habita` | Prototipo de interfaces: cara vecino y cara funcionario, con asistente |
| `/municipio` | Panel municipal: comuna, comparar, catastro, región, informe |
| `/` | Atención en ventanilla: requisitos, plazos, conversación y ficha |

## Qué es real y qué no

- Reales: cifras por comuna y unidad vecinal (MINVU, Censo 2024, Registro Social de Hogares), reglas de programas (ChileAtiende) y plazos con cita literal (BCN).
- De ejemplo: los hogares del catastro (va plegado en la bandeja) y los costos iniciales del simulador (sin verificar contra la Circular N° 5).
- Propios del sistema: los casos que los vecinos envían desde `/habita`, la orientación que la oficina aprueba o modifica (con motivo, responsable y versión de reglas) y el seguimiento que anota (estado y notas). La familia vuelve con su código y los 4 últimos dígitos del teléfono y ve la orientación revisada y su siguiente paso. El funcionario entra con un ingreso simulado (usuario `funcionaria.recoleta`, clave `demo2026`, ya escritos: basta Enter); la comuna viene con la cuenta y su nombre firma las orientaciones. No hay autenticación real. El vecino elige su comuna en la primera pregunta y su caso llega a esa oficina. Se guardan en `datos_locales/casos.json`, que no se sube; para vaciar la bandeja antes de una demo, borra ese archivo.
- Probado con Mistral real el 2026-12-06: el asistente (`mistral-medium-latest`, 7 de 8 preguntas de prueba con cita verificada) y la lectura de una cartola ficticia en PDF. Sin probar: cartolas reales ni fotos tomadas con celular. `pruebas/mistral_falso.py` simula el proveedor para probar sin llave.
- `preparar_datos.py`, `territorio/construir.py` y `territorio/catastro.py` regeneran `datos_demo/` desde datos crudos que no están en este repositorio.

## Para agentes de IA (servidor MCP)

`mcp_server.py` expone lo mismo que usa la página como herramientas MCP, para que un agente (Claude Desktop,
Claude Code, un bot municipal) oriente a una familia y deje su caso en la bandeja de la oficina. No agrega reglas:
llama a la misma API, con las mismas reglas, rutas, plazos y casos. Ninguna herramienta afirma elegibilidad.

| Herramienta | Qué hace | Escribe |
|---|---|---|
| `revisar_requisitos_hogar` | Requisitos básicos por programa (cuánto falta, ficha y fecha) y alternativas según la necesidad | No |
| `datos_vivienda_comuna` | Déficit, selección y uso de subsidios, proyectos y oficinas SERVIU de una comuna de la RM | No |
| `buscar_en_normativa` | Pasajes literales de decretos y fichas, con artículo, enlace y versión | No |
| `calcular_vencimiento_subsidio` | Subsidio ya ganado: vencimiento, días restantes, prórroga y artículo citado | No |
| `consultar_caso` | Estado y siguiente paso de un caso, con su código y 4 dígitos del teléfono | No |
| `enviar_caso_a_oficina` | Envía el caso a la Oficina de Vivienda; exige `autoriza_contacto=true` | Sí |

Las comunas se aceptan por nombre, con o sin tildes. Los errores vuelven en frases que el agente puede repetir
(«No tengo datos de la comuna «Viña del Mar». Cubro las 52 comunas de la Región Metropolitana: …»).

```sh
.venv/bin/pip install -r requirements.txt                         # incluye el SDK oficial de MCP
npx @modelcontextprotocol/inspector .venv/bin/python mcp_server.py  # probarlo a mano en el navegador
.venv/bin/python -m unittest tests.test_mcp -v                    # un cliente MCP real recorre las 6 herramientas
```

Por defecto corre la API dentro del mismo proceso: no hace falta levantar `server.py`. Para la demo conviene
`ADJUDICA_URL=http://localhost:8040` (el servidor web ya corriendo): el caso que envía el agente aparece en la
bandeja de `/habita` → «Soy funcionario». Configuración de Claude Desktop (`claude_desktop_config.json`; en
Windows la ruta del Python es `...\\.venv\\Scripts\\python.exe`):

```json
{
  "mcpServers": {
    "adjudica": {
      "command": "/ruta/a/habita-plus/.venv/bin/python",
      "args": ["/ruta/a/habita-plus/mcp_server.py"],
      "env": { "ADJUDICA_URL": "http://localhost:8040" }
    }
  }
}
```

Guion de 60 segundos: en Claude Desktop, «Soy Rosa, tengo 68 años, vivo sola en Recoleta, la casa es mía pero ya
no puedo con la escalera. Tramo 40, tengo 5 UF ahorradas. ¿Qué puedo hacer?». El agente revisa requisitos y
cifras de la comuna y cita las fuentes. «Sí, que me llame la oficina, mi teléfono es +56 9 1111 2222»: el agente
pide la autorización, envía el caso y entrega el código. En la pantalla de la funcionaria, «Actualizar bandeja»
muestra el caso recién llegado. Usar solo datos ficticios.

## Modelo de lenguaje y lectura de documentos (Mistral)

Copia `.env.example` como `.env` (queda fuera de git) y pega tu `MISTRAL_API_KEY`. Con eso se activan dos cosas:

- **Redacción del asistente.** El prompt de sistema tiene dos partes: la personalidad, en `motor/prompts/asistente.md` (se edita sin tocar código; el nombre sale de `ASISTENTE_NOMBRE`), y las reglas de cita y formato, en `motor/answer.py`. Toda respuesta pasa por el verificador: sin cita literal, no se muestra.
- **Lectura de documentos** (`POST /api/documento`, Mistral Document AI). En las preguntas de tramo, ahorro y antigüedad de la cuenta, el vecino puede subir su cartola; el sistema transcribe el archivo, propone el dato con la frase donde lo leyó y el vecino decide si usarlo. Exige autorización explícita porque el archivo se envía a Mistral; no se guarda nada y el RUT se borra de la transcripción antes de pedir la extracción.

- **Dictado por voz** (`POST /api/voz`, Mistral Voxtral). En el chat del portal hay un botón de micrófono: la persona graba hasta un minuto, el servidor transcribe y el texto queda en el cuadro para que lo revise y lo envíe ella misma. Pide autorización antes de la primera grabación y no guarda el audio. El micrófono del navegador solo funciona en `localhost` o con HTTPS.
- **Lectura en voz alta** (`POST /api/habla`, ElevenLabs). Con `ELEVENLABS_API_KEY`, cada mensaje del asistente trae un botón «Escuchar». Nunca suena solo. Hay un tope de 900 caracteres por lectura, un presupuesto diario global (`HABLA_PRESUPUESTO`) y caché en memoria para no pagar dos veces la misma lectura.

**El modelo se trata como una entrada no confiable.** Lo que protege no es el prompt sino lo que se comprueba después:

- Chat (`answer.verify`): cada cita debe existir literal en su fragmento y cada cifra debe estar dentro de una cita. Además se rechaza toda respuesta con enlaces, montos en pesos, números largos (teléfonos, cuentas), pedidos de pago o promesas de resultado, o de más de 900 caracteres. El motivo del rechazo sale de una lista cerrada: nada que escriba el modelo llega al navegador por esa vía.
- Documentos (`modelo.validar_extraccion`): un dato se acepta solo si su cita existe en la transcripción y además contiene ese dato (el tramo, el monto en UF, el año y mes).
- `pruebas/seguridad.py` simula 27 salidas de un modelo manipulado y comprueba, sin red, que se rechacen.

Sin llave todo sigue funcionando: las reglas, los plazos y la bandeja no usan modelo. Toda la configuración vive en `motor/modelo.py`.

## Mapa del flujo y pruebas por perfil

`docs/flujo/index.html` explica cómo decide el sistema según las características del hogar (diagramas, tabla de requisitos por programa y hallazgos). `pruebas/perfiles.py` corre una matriz de hogares tipo contra el motor, la bandeja y el asistente, y falla si alguno deja de responder lo esperado.

Documentos de diseño e investigación en `docs/`.

## Orientación familiar y revisión humana

En `/habita`, el formulario pregunta necesidad y prioridad de cercanía. Solo al buscar independencia
pregunta por sitio familiar; solo al pedir mejoras pregunta si necesita reparación, ampliación,
accesibilidad o evaluación de daños graves. No se agregan pantallas.

`motor/rutas.py` (versión `rutas-2`) compara alternativas del catálogo `motor/rutas_catalogo.json`:
reparación, ampliación y adecuación DS27; sitio familiar DS49 (sitio propio, densificación o pequeño
condominio); compra de vivienda existente; apoyo de arriendo; proyecto en terreno nuevo; y diagnóstico
técnico para daños graves, aún sin programa determinado. La industrialización se muestra como opción
constructiva condicionada al proyecto y llamado, no como subsidio independiente.

El resultado muestra hasta tres alternativas pertinentes y pliega las demás. Los requisitos básicos de
compra y arriendo siguen separados: no se reutilizan como elegibilidad de DS27 ni de construcción.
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

Guion y verificación reproducible: [demo de rutas](docs/demo-rutas.md).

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
./probar.sh                           # prueba de humo: 40 chequeos (P=8941 ./probar.sh para otro puerto)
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
`POST /api/casos` acepta además `situacion: {necesidad, sitio_familiar, prioridad}`; el servidor calcula su evaluación.
`POST /api/chequeo` admite esa misma `situacion` junto a los campos del hogar y devuelve `evaluacion` separada de `programas`.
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

- Las reglas cubren DS 49 individual, DS 1 tramos 1 a 3 y arriendo (DS 52). Valores leídos el 6-dic-2026; cambian con cada llamado.
- Plazos de un subsidio ganado: DS 1 (arts. 28 y 36), DS 49 (arts. 28 y 64), DS 52 (arts. 32 y 33) y DS 10 (arts. 46 y 63). Sin regla, y el sistema lo dice en vez de inventar: DS 19, DS 27 (la vigencia depende del tipo de proyecto) y leasing.
- En el DS 52 el plazo corre desde la publicación de la nómina de seleccionados, no desde un certificado. El corpus no trae un plazo específico para presentar el contrato de arriendo: solo los 24 meses para el primer pago y el tope de 8 años.
- Los plazos se cuentan en meses calendario desde la fecha indicada. Con solo mes y año se cuenta desde el día 1 y no se afirma que venció si el mes de vencimiento aún corre. No se consideran prórrogas ya otorgadas ni decretos transitorios: el estado real lo confirma el SERVIU.
- El aviso de «por vencer» a menos de 90 días es un criterio de la herramienta, no de la norma. Si se actualiza `chunks.jsonl` y un artículo cambió, `motor/plazos.py` falla hasta corregir `plazos.json`.
- La ficha lista las oficinas del SERVIU Metropolitano; no trae cifras de la comuna ni las citas completas (remite a las fuentes numeradas). Probada en Chrome; el ajuste a una hoja usa `zoom` de CSS.
- "Cumple lo básico" no es "elegible": la selección depende del puntaje y los cupos.
- La respuesta redactada por modelo no se ha probado con un modelo real (sin llave); el ciclo rechazar, reformular y abstenerse se probó con un modelo simulado. Sin modelo no hay forma fiable de detectar una pregunta sin respuesta.
- Las tablas de los decretos vienen como imagen en la BCN; esos valores no están en el corpus.
- "Subsidios sin usar" es una estimación a partir de cohortes del MINVU.
- No pide ni guarda RUT; si alguien lo escribe en una pregunta, se borra antes de procesarla.
