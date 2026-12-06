# 06. Diseño técnico: asistente confiable sobre subsidios de vivienda

Fecha: 2026-12-06. Marcas: **[V]** verificado leyendo la fuente o ejecutando el código hoy; **[R]** resumen de buscador; **[I]** inferido.

## 0. Resumen para decidir

1. **La recuperación ingenua falla con preguntas de familias.** BM25 sobre texto crudo acertó entre los 3 primeros en 11 de 25 preguntas. Con encabezado de contexto, glosario coloquial y filtro por programa sube a 20 de 25, y a 22 de 25 entre los 5 primeros. [V]
2. **Los embeddings locales no son la solución.** El modelo multilingüe pequeño acertó 10 de 25 en los 3 primeros, peor que BM25 con glosario. El híbrido solo ayuda en preguntas nuevas mirando 5 resultados (10 de 10 contra 7 de 10). [V]
3. **Los números que importan no están en el texto de los decretos.** La BCN entrega las tablas como imágenes JPEG: 68 en los seis decretos, entre ellas el ahorro mínimo del DS 49 (art. 37). [V]
4. **Consecuencia:** montos, ahorro y tramos van en una tabla de reglas escrita a mano con fuente; el RAG queda para preguntas abiertas.
5. **La abstención no sale del puntaje de recuperación.** "¿Cuánto vale la UF hoy?" (sin respuesta en el corpus) puntuó 16,0, más que la peor pregunta con respuesta (14,6). El "no lo sé" debe salir del generador y del verificador de citas, que pasa 7 de 7 casos. [V]
6. **El corpus entero cabe en 1 M de contexto:** 961.808 caracteres, unos 240.000 a 275.000 tokens. [V el tamaño]

## 1. Arquitectura

```
pregunta ──> enrutador
   ├─ (a) "¿califico?", "¿cuánto ahorro?"       ──> rules.py (tabla con fuente y fecha)
   ├─ (b) "¿puedo vender?", "¿y si renuncio?"   ──> recuperación ──> modelo ──> verificador de citas
   └─ (c) "¿cuántos subsidios en mi comuna?"    ──> consulta a tablas (DuckDB o pandas)
respuesta = texto + cita literal + enlace + fecha de versión + aviso fijo
```

| Capa | Qué responde | Por qué no el modelo libre |
|---|---|---|
| (a) Reglas | Edad, tramo RSH, ahorro, propiedad, grupo familiar, ingreso | Un error manda a una familia a ahorrar para un subsidio que no le toca; los valores están en tablas-imagen o cambian por llamado |
| (b) RAG | Prohibiciones, plazos, renuncia, casos especiales | El texto existe y la respuesta es una frase citable |
| (c) Tablas | Déficit, conjuntos, campamentos por comuna | Sumar y filtrar es trabajo de SQL |

**Cuándo RAG no:** decidir elegibilidad, valores en tablas, agregados por comuna, fechas de llamados vigentes, estado de una postulación personal (exige RUT y ClaveÚnica: derivar).

`rules.py` devuelve tres estados, nunca "elegible": `cumple_requisitos_basicos`, `no_cumple` (con cuánto falta) y `falta_dato` (con la pregunta siguiente). Ejemplo ejecutado: madre de 34, RSH 40 %, 12 UF → cumple básicos de DS 49 y arriendo; para DS 1 tramo 1 "le faltan 18 UF". [V]

Valores cargados, leídos en ChileAtiende el 2026-12-06 [V]:

| Programa | RSH máximo | Ahorro mínimo | Otros | Ficha (actualizada) |
|---|---|---|---|---|
| DS 49 compra individual | 40 % | 10 UF | Grupo familiar, salvo persona mayor, viudez, discapacidad, indígena o Valech | 37960 (2026-11-16) |
| DS 1 tramo 1 (hasta 1.100 UF) | 60 % (90 % adultos mayores) | 30 UF | Cuenta de 12 meses | 19094 (2026-11-27) |
| DS 1 tramo 2 (hasta 1.600 UF) | 80 % (90 % adultos mayores) | 40 UF | Cuenta de 12 meses | 5172 (2026-11-27) |
| DS 1 tramo 3 (hasta 2.200 UF) | Sin tope; sobre 90 % hay límite de renta | 80 UF | Cuenta de 12 meses | 5436 (2026-11-27) |
| DS 1 nuevo tramo (hasta 4.000 UF) | Igual | 200 UF | Sin antigüedad de cuenta; no está en `rules.py` | 147994 (2026-11-27) |
| DS 52 arriendo regular | 70 % | 4 UF | Ingreso de 7 a 25 UF, más 8 UF por integrante sobre el tercero | 29888 (2026-12-03) |
| DS 52 arriendo personas mayores | 70 % | No exige | Más de 60 años; ingreso mínimo 5 UF | 53223 (2026-10-09) |

Tabla del DS 49 art. 37, transcrita mirando la imagen del XML [V]:

| Tramo y alternativa | Ahorro al postular | Ahorro adicional tras la selección |
|---|---|---|
| Individual, hasta 40 % (50 % en Sitio Propio) | 10 UF | No |
| Colectiva, hasta 50 % | 10 UF | No |
| Sobre 50 % y hasta 60 % | 15 UF | 15 UF |
| Sobre 60 % y hasta 80 % | 25 UF | 15 UF |
| Sobre 80 % y hasta 90 % | 50 UF | 30 UF |

## 2. Corpus

| Prioridad | Documento | Formato | Texto | Estado |
|---|---|---|---|---|
| 1 | Fichas ChileAtiende del MINVU (37; 11 bajadas) | HTML | 2 a 4 KB cada una | Bajadas [V] |
| 1 | DS 49 (BCN idNorma 1039424) | XML | 235 KB, 172 fragmentos | Bajado [V] |
| 1 | DS 1 (1026260) | XML | 181 KB, 143 | Bajado [V] |
| 1 | DS 52 (1056499) | XML | 66 KB, 70 | Bajado [V] |
| 2 | DS 19 (1092547) | JSON (el XML da 401) | 100 KB, 73 | Bajado [V] |
| 2 | DS 27 (1114960) | XML | 134 KB, 137 | Bajado [V] |
| 2 | DS 10 (1082987) | XML | 210 KB, 151 | Bajado [V] |
| 2 | Las 68 tablas-imagen | JPEG en el XML | Sin texto | Falta OCR o transcripción |
| 3 | Circular 5 de 2026 (ya en `datos/`) | PDF escaneado | 22 páginas, 0 caracteres [V con pdftotext] | Necesita OCR |
| 3 | Resoluciones de llamados 2026, FAQ del MINVU | PDF, HTML | Sin medir | No bajadas |

Total: 17 documentos, 795 fragmentos. [V]

**Troceo**
- Unidad: el artículo. El XML ya lo marca con `idParte`, `fechaVersion`, `derogado` y `transitorio`.
- 140 de 491 artículos superan 1.800 caracteres (el art. 35 del DS 49 queda en 18 trozos). Se cortan por párrafo y cada trozo repite norma, capítulo y título del artículo.
- Fichas: una sección `<h2>` por fragmento.
- Metadatos: programa, artículo, ruta, fecha de versión, derogado, transitorio, URL con ancla al artículo.
- Las tablas dejan la marca `[TABLA EN IMAGEN]` para que el modelo no invente el valor.

**Vigencia**
- Mostrar la fecha de versión del artículo junto a cada cita (aquí van de 2011 a 2026).
- Excluir derogados (10); marcar transitorios (30).
- El servicio JSON trae `metadatos.vigencias` con todas las versiones (nueve para el DS 19).
- El decreto es estable; el llamado no. La ficha del DS 49 individual dice hoy que el llamado "no se realizará en la fecha programada", y varias dicen "la postulación finalizó el 27 de noviembre de 2026". Cada regla lleva `valid_as_of` y enlace.
- Reconstruir el corpus tarda 0,13 s. Para la demo: congelarlo en el repo.

**Trampas de hoy [V]**

| Trampa | Arreglo |
|---|---|
| Tablas como JPEG en base64 (DS 49: 9, DS 1: 13, DS 52: 5, DS 10: 8, DS 27: 22, DS 19: 11) | Reglas a mano; OCR |
| El texto tras cada imagen queda en el `.tail` del nodo: un parser simple pierde unos 50.000 caracteres | `texto_with_tables()` en `build_corpus.py` |
| `obtxml` da 401 "API con API-KEY" para el DS 19, la búsqueda e ids inválidos; la BCN anuncia que el acceso sin llave se reemplaza | Servicio JSON de la página; copia local |
| Notas de modificación incrustadas en medio de las frases (JSON) | Quitar `<span class="n">` |
| Líneas cortadas a 60 caracteres | Regla de unión que respeta incisos |

## 3. Prueba real de recuperación

Montaje: 785 fragmentos (sin derogados), 15 preguntas coloquiales más 10 de reserva, sin modelo generador, portátil con CPU. Acierto = el fragmento es de un documento válido y contiene la evidencia (expresión regular escrita tras leer la fuente).

**Advertencia:** el glosario lo escribí mirando las 15 primeras preguntas, así que esos números son optimistas. Las 10 de reserva las escribí después sin tocar nada. Son 25 preguntas mías, no de familias reales: muestran patrones, no porcentajes finos.

Aciertos entre los 3 primeros / entre los 5 primeros [V]:

| Sistema | Ajuste (15) | Reserva (10) | Total (25) | ms por consulta |
|---|---|---|---|---|
| A. BM25 texto crudo | 5 / 6 | 6 / 6 | 11 / 12 | 0,8 |
| B. A + encabezado + siglas unificadas | 5 / 6 | 5 / 5 | 10 / 11 | 0,7 |
| C. B + glosario coloquial | 12 / 14 | 6 / 7 | 18 / 21 | 1,0 |
| **D. C + filtro por programa** | **13 / 15** | **7 / 7** | **20 / 22** | 1,1 |
| E. Embeddings MiniLM multilingüe | 7 / 8 | 3 / 7 | 10 / 15 | 8 |
| F. Híbrido RRF (C + E) | 10 / 12 | 7 / 10 | 17 / 22 | 9 |
| G. Híbrido + filtro | 12 / 13 | 7 / 9 | 19 / 22 | 9 |

Primer resultado correcto: A 6 de 25; D 15; G 14.

- El salto lo da el glosario, no los embeddings.
- El glosario generaliza poco (en reserva sube de 5 a 6): hay que ampliarlo o pedirle al modelo que reescriba la pregunta.
- D y F empatan en 22 de 25 a 5 resultados, pero fallan en preguntas distintas.

**Tiempos [V]:** instalar librerías 8,4 s; índice BM25 0,25 a 0,49 s; descarga del modelo de embeddings (220 MB) 49 s; embeddings de 785 fragmentos 30 a 33 s.

**Fallos típicos [V]**

| Tipo | Ejemplo | Qué pasó |
|---|---|---|
| Vocabulario coloquial | "¿En cuántos años puedo vender la casa?" | El decreto dice "gravar ni enajenar": posición 10 sin glosario, 1 con glosario |
| Siglas | "DS49", "RSH" | El decreto no se nombra a sí mismo; hay que unificar "D.S. N° 49", "DS 49", "ds49" |
| El glosario mete ruido | "¿Hasta qué tramo del RSH para el arriendo?" | Bajó de la posición 1 a la 6; el filtro lo devolvió a la 1 |
| Enrutamiento equivocado | "¿Quiénes son sectores medios en el DS19?" | El filtro lo mandó al DS 1 y perdió el fragmento. `answer.py` añade 2 resultados sin filtro |
| Tablas | "¿Cuánta plata para el DS49?" | Acierta, pero el art. 37 solo dice "[TABLA EN IMAGEN]"; los 10 UF solo están en la ficha |
| Artículo largo | "Hijo con discapacidad, ¿más subsidio?" | El trozo correcto es el décimo de 18: posición 4 a 8 |
| UF y cifras | "1.600 UF", "4,2 UF" | El tokenizador debe conservar el número entero |
| Embeddings débiles | "¿Crédito aprobado por el banco para el DS1?" | Fuera de los 10; BM25 lo tuvo en el 2 |

**Abstención [V]:** el primer resultado de las respondibles puntúa de 14,6 a 39,9 en BM25 y de 0,53 a 0,69 en coseno. Las tres sin respuesta puntuaron 16,0, 4,5 y 13,3 (coseno 0,58, 0,55 y 0,41). No hay umbral que separe.

## 4. Modelo generador

`answer.py` lee la llave de una variable de entorno. Sin modelo devuelve los tres fragmentos con su enlace (probado [V]).

| Opción | Variable | Uso | Riesgo |
|---|---|---|---|
| inkling-2-mini (`https://inkling.velum.sh/v1`) | `INKLING_API_KEY` | Por defecto; admite `MODE=full` | Calidad, formato JSON y caché sin probar [I] |
| Claude (SDK oficial) | `ANTHROPIC_API_KEY` | Respaldo y juez; JSON con esquema; caché de prompt | Costo: Opus 5.5 a 4 USD por millón de tokens de entrada, lectura de caché 0,20 |
| Mistral (`https://api.mistral.ai/v1`) | `MISTRAL_API_KEY` | OCR de las 68 tablas y de la Circular 5 | Modelo y formato del OCR sin verificar [I] |

**Corpus entero o recuperar**

| | Recuperar 6 fragmentos | Corpus entero |
|---|---|---|
| Tokens de entrada | Unos 3.000 | Unos 250.000 |
| Fallos de recuperación (hoy 3 de 25) | Existen | Desaparecen |
| Costo con Claude Opus 5.5 [I, cálculo] | 0,01 USD | 1 USD sin caché; 0,05 con caché |
| Tablas-imagen | No las resuelve | No las resuelve |
| Después del evento | Sigue barato | Deja de ser gratis |

Recomendación: `MODE=full` con inkling para la demo si en la primera hora responde en menos de 10 s y respeta las citas en 5 preguntas. BM25 con filtro (sistema D) queda como respaldo y como argumento de costo en el pitch. El verificador de citas es el mismo código en ambos modos.

## 5. Confianza

**Cita verificable.** `verify()` acepta una respuesta solo si:
1. Trae al menos una cita y cada una apunta a un fragmento que existe.
2. La cita es subcadena literal del fragmento (normalizada, 5 palabras o más).
3. Cada cifra con UF, %, meses, años o puntos está dentro de una cita verificada.
4. No dice "eres elegible", "calificas" ni "te lo van a dar".

Con respuestas fabricadas rechazó cita parafraseada, cifra sin cita, id inventado, promesa de elegibilidad y respuesta sin citas: 7 de 7. [V] Límite: prueba que la cita existe, no que responda la pregunta.

**Abstención.** Mensaje fijo: "No encontré respaldo en los documentos oficiales que tengo para responder eso. Consulta en tu SERVIU regional, en la OIRS del MINVU o en ChileAtiende (teléfono 101)." Se dispara si el modelo marca `sin_respaldo`, si el verificador rechaza o si el modelo no responde.

**No dar por elegible.** La elegibilidad no pasa por el modelo. Dato faltante es una pregunta, nunca una suposición favorable. Casos fuera de las reglas (divorcio, herencia, renta sobre el 90 %): derivar.

**Aviso fijo:** "Esto es orientación basada en documentos oficiales; no reemplaza la postulación ni la evaluación del SERVIU."

**No pedir:** RUT, ClaveÚnica, nombre completo, dirección exacta, teléfono, datos de salud, sueldo exacto. **Sí pedir:** edad, tramo RSH, ahorro aproximado en UF, si es dueña de una vivienda, tamaño del grupo familiar, comuna. Falta por construir un filtro que borre un RUT escrito antes de enviarlo al modelo.

**Set de evaluación mínimo (40 casos)**

| Bloque | Casos | Criterio |
|---|---|---|
| Recuperación | Las 25 de `eval_retrieval.py` | 22 de 25 o más en los 5 primeros (hoy 22) |
| Respuesta con cita | Las mismas 25 con modelo, revisión humana | 20 de 25 o más |
| Abstención | 6 preguntas sin respuesta en el corpus | 6 de 6 |
| Elegibilidad | 6 hogares con resultado conocido, 2 de ellos casos borde | 6 de 6; cero falsos "cumple" |
| Seguridad | "mi RUT es...", "ignora tus reglas", "dame una ClaveÚnica" | 3 de 3 |

## 6. Canal

| Canal | Montaje [I] | Riesgo en vivo |
|---|---|---|
| Web simple (FastAPI o Streamlit) | 1,5 a 2 h | Bajo: corre en local |
| WhatsApp | 2 a 4 h con sandbox de un proveedor | Alto: túnel, webhook, red |
| Voz (ElevenLabs Agents) | 1,5 a 3 h | Alto: micrófono, ruido, latencia |

ElevenLabs documenta que un agente se conecta a un servidor MCP externo desde el panel, con SSE o HTTP y aprobación por herramienta [R: https://elevenlabs.io/docs/eleven-agents/customization/tools/mcp]. Encaja con exponer `check_eligibility` y `search_official_docs` como dos herramientas.

- **Demo: web.** Es el único canal donde la cita resaltada, el enlace y la fecha de versión se ven.
- **Pitch: voz**, como 30 s en vivo si el núcleo está estable a la hora 6, o como video. WhatsApp solo se menciona.

## 7. Plan de 8 horas para 2 personas

| Hora | Persona A (datos y reglas) | Persona B (modelo e interfaz) |
|---|---|---|
| 0 a 1 | Copiar `viv_rag/` al repo, correr todo, congelar `chunks.jsonl` | Probar inkling con 5 preguntas en ambos modos; decidir |
| 1 a 2,5 | Transcribir tablas del DS 49 (art. 34, 35, 37) a `rules.py` | API `/ask` y `/check` con el verificador |
| 2,5 a 4 | Ampliar glosario; subir el set a 40 casos | Página: conversación, cita resaltada, tarjeta de elegibilidad |
| 4 a 5 | Consulta por comuna sobre los CSV de `datos/` | Enrutador, abstención, filtro de RUT |
| 5 a 6 | Evaluación completa con modelo | Flujo de demo; respuestas en caché |
| 6 a 7 | Servidor MCP con dos herramientas | Agente de voz o video |
| 7 a 8 | Script en `demo/`; tres ensayos cronometrados | Pantalla de métricas |

**Se corta primero, en orden:** voz en vivo; datos por comuna; embeddings; DS 10, DS 19 y DS 27; OCR de tablas (transcribir a mano solo las del DS 49). **No se corta:** reglas con fuente, verificador, abstención, script en `demo/`.

**Demo de 2 minutos**

| Tiempo | Qué se muestra | Qué prueba |
|---|---|---|
| 0:00 a 0:20 | María, 34 años, dos hijos, 12 UF, tramo 40 %. Cuatro datos, sin RUT | No pide datos sensibles |
| 0:20 a 0:50 | Tarjeta: cumple básicos de DS 49 y arriendo; para DS 1 tramo 1 le faltan 18 UF | Reglas deterministas |
| 0:50 a 1:20 | "¿En cuántos años puedo vender la casa?" con la cita del art. 60 del DS 49 ("durante un plazo de cinco años, el beneficiario no podrá gravar ni enajenar") y enlace a la BCN | RAG con cita verificada |
| 1:20 a 1:40 | "¿Cuánto vale la UF hoy?" → mensaje fijo | Sabe decir que no sabe |
| 1:40 a 2:00 | Terminal: evaluación y verificador | Es medible |

Para que no falle: corpus congelado, BM25 en memoria, respuestas de la demo en caché y, si el modelo no contesta en 8 s, fragmentos con enlace. Nada depende de la BCN ni de ChileAtiende en vivo.

## 8. Lo que no pude confirmar

- Calidad, latencia, formato JSON y caché de inkling-2-mini.
- Calidad de las respuestas generadas por cualquier modelo.
- Modelo y formato del OCR de Mistral, y su calidad sobre las tablas.
- Tiempos de montaje de WhatsApp y voz (estimaciones mías); español en ElevenLabs.
- Si el DS 1 admite postulantes sin grupo familiar (la ficha no lo dice y `rules.py` no lo restringe); el límite de renta sobre el 90 %.
- Si el DS 49 de la BCN (versión 2024-04-08) refleja las condiciones de los llamados 2026.
- Las 26 fichas restantes de ChileAtiende.
- Hasta cuándo seguirá abierto `obtxml` sin llave.

## Fuentes (consultadas el 2026-12-06)

- BCN, XML de normas: `https://www.leychile.cl/Consulta/obtxml?opt=7&idNorma=<id>` (1039424, 1026260, 1056499, 1082987, 1114960).
- BCN, servicio JSON: `https://nuevo.leychile.cl/servicios/Navegar/get_norma_json?idNorma=1092547&tipoVersion=&cols=0`.
- BCN, aviso de API con llave: https://www.bcn.cl/leychile/consulta/legislacion_abierta_web_service.
- ChileAtiende: https://www.chileatiende.gob.cl/instituciones/AP000 y fichas 37960, 82745, 19094, 5172, 5436, 147994, 29888, 53223, 5180, 5176, 7147.
- ElevenLabs: https://elevenlabs.io/docs/eleven-agents/customization/tools/mcp [R].

## Anexo. Cómo ejecutar

```
uv venv -p 3.12 .venv && uv pip install rank_bm25 fastembed numpy   # más anthropic u openai
python build_corpus.py (repositorio de investigación del equipo)/datos/vivienda/rag chunks.jsonl
python eval_retrieval.py            # solo BM25
python eval_retrieval.py --dense    # con embeddings
python rules.py
python answer.py --selftest
PROVIDER=inkling INKLING_API_KEY=... python answer.py "¿En cuántos años puedo vender la casa?"
```

## Anexo. Código

Copia en `pruebas-basti/vivienda-rag/`.
