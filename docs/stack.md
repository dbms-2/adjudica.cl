# El stack, en preguntas y respuestas

Pensado para quien llega al repositorio y quiere entender las decisiones técnicas. Cada respuesta apunta al archivo donde se puede comprobar.

## ¿Dónde está la inteligencia artificial y qué decide?

El modelo de lenguaje **no decide** si una familia cumple un subsidio. Eso lo hace `motor/rules.py`, que es código determinista: 11 programas, cada uno con sus requisitos, la dirección de la ficha oficial y la fecha en que se leyó. El modelo se usa para tres cosas acotadas: redactar una respuesta a partir de fragmentos de la norma, leer un documento que la persona sube (OCR) y transcribir un dictado. Sin llave de modelo todo lo demás funciona igual.

## ¿Cómo se evita que el modelo invente?

- El asistente es un grafo de estados (`motor/grafo.py`, con LangGraph): primero pasa por un filtro de tema y de límites escrito en código (rechaza pedir claves, promesas, cobros, temas ajenos e intentos de cambiarle las instrucciones) sin gastar una llamada al modelo.
- Las preguntas sobre el hogar se responden con las reglas, no con el modelo.
- Para preguntas sobre la norma, se recuperan fragmentos y el modelo debe citar; la cita se verifica contra el texto recuperado. Si no calza, se muestran los fragmentos oficiales en vez de la redacción.
- `pruebas/chat_eval.py` mide esto con 40 preguntas y criterios comprobables por script; `pruebas/seguridad.py` incluye salidas manipuladas del modelo.

## ¿Por qué BM25 y no una base vectorial?

El corpus es chico (795 fragmentos de seis decretos y once fichas) y las preguntas usan las mismas palabras que la norma («ahorro mínimo», «tramo», «llamado»). BM25 con un glosario de sinónimos (`motor/retrieval.py`) alcanza, se instala con una dependencia y no hay un índice ni un servicio extra que mantener. La evaluación de recuperación está en `chat_eval.py`; si el corpus crece, el siguiente paso medido sería combinarlo con embeddings.

## ¿Por qué LangGraph?

Porque deja el flujo del asistente explícito y auditable: cada nodo (límites, extracción de datos, elegibilidad, plazos, llamados, norma) es una función, y la respuesta devuelve por dónde pasó. `grafo.mmd` es el dibujo generado del grafo.

## ¿Qué pasa cuando cambia un decreto o abre un llamado?

Las reglas están en un solo diccionario (`rules.PROGRAMS`) y cada una lleva `valid_as_of`. Los llamados viven en `datos_demo/llamados.json` con su fuente y fecha de consulta, y se calculan al leer: un expediente antiguo muestra los llamados de hoy. `tests/test_limites.py` compara el motor contra una tabla independiente de las fichas en más de 500.000 combinaciones de borde, así un cambio mal hecho se nota. La actualización hoy es manual; automatizarla con revisión humana está en el backlog (`docs/estrategia.md`).

## ¿Qué significa que un expediente sea trazable?

Cuando la familia envía su caso se guarda la evaluación tal como la vio, con la versión del catálogo de rutas (`rutas-4`) y un identificador que es el hash SHA-256 de su contenido. Los expedientes de versiones anteriores se siguen leyendo sin recalcular. Cada gestión de la oficina queda en el historial con fecha y responsable, y el responsable lo pone la sesión, no el formulario.

## ¿Por qué no hay base de datos?

Para un prototipo de 24 horas, un archivo JSON con candado de escritura es suficiente y se inspecciona a simple vista. Está probado: 30 envíos simultáneos, ninguno perdido (`tests/test_operacion.py`). Un archivo ilegible se aparta sin borrarlo y el servicio sigue. Para un uso real correspondería una base con cifrado en reposo.

## ¿Cómo se protege la información de las familias?

- La bandeja exige sesión en el servidor (token aleatorio, vence a las 8 horas, comparación en tiempo constante) y cada sesión solo ve su comuna. Hay una cuenta por comuna, `funcionario.<comuna>`. Con `OFICINA_CLAVE` definida el servidor exige la clave, con límite de intentos; sin ella queda en modo demostración, sin clave, y lo avisa: así corre la demo pública, que solo tiene casos ficticios.
- La consulta de un caso pide el código y cuatro dígitos del teléfono, con tope de intentos.
- Límites de frecuencia y de tamaño por conexión, y topes diarios para modelo y voz.
- Cabeceras de seguridad (CSP incluida) y `no-store` en la API.
- El RUT se borra de lo que se envía al modelo; las métricas no guardan textos, IP ni códigos de caso.

## ¿Cómo funciona la voz?

El dictado graba en el navegador, pide consentimiento y transcribe con Voxtral. La lectura en voz alta usa ElevenLabs, pero el endpoint solo acepta textos que el propio servidor firmó con HMAC: no se puede usar para sintetizar cualquier cosa ni para agotar el presupuesto.

## ¿Qué se pensó para personas mayores y teléfonos?

Una pregunta por pantalla, texto de 16 px o más, objetivos táctiles de 44 px, contraste AA comprobado por script (`pruebas/accesibilidad.mjs`), modo de alto contraste, foco visible, avance guardado al recargar, conversor de UF a pesos, glosario en simple, dictado, lectura en voz alta y una guía que se puede imprimir.

## ¿Cómo se despliega?

Un contenedor (`deploy/Dockerfile`): compila la página con Node y la sirve el mismo proceso de FastAPI. Detrás de nginx con HTTPS (`deploy/adjudica.conf`). `GET /api/salud` y `server.py --revisar` dicen qué está activo sin revelar secretos.

## ¿Qué se mide?

`motor/metricas.py` cuenta eventos de una lista cerrada: embudo (inicio, resultado, guía, envío, orientación), tasa de «No lo sé» por pregunta, rutas sugeridas, latencias. El panel «Uso en vivo» de la oficina lo muestra. Definiciones y umbrales en `docs/metricas.md`.

## ¿Qué falta para producción?

Integración con ClaveÚnica y el Registro Social de Hogares, cuentas por funcionario, cifrado de expedientes, política de retención, actualización auditada de reglas y validación de la exactitud con una Oficina de Vivienda real. Está priorizado en `docs/estrategia.md`.
