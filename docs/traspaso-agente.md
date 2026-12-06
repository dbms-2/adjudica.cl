# Traspaso para otro agente

Escrito para: un agente de IA que retoma este trabajo sin haber visto la conversación anterior.
Fecha: 6 de diciembre de 2026. Rama: `basti/prueba-linea7`. Autor del trabajo: sesión de Claude Code con Basti (usuario git `22bco`).

## 1. En qué está el proyecto

Hackathon "Hack Infra Futuro" de 24 h, track "Sociedad, Ciudades y Territorio", auspicia la Cámara Chilena de la Construcción (CChC). Equipo de 4. Rúbrica: Impacto 35 %, Creatividad 25 %, Funcionalidad 25 %, Complejidad técnica 15 %. Se juzga por demo en vivo.

**Idea vigente (decidida por el equipo en persona): un sistema que ayude a las familias a obtener y usar subsidios de vivienda social.** Las ideas anteriores (riesgo por punto, Línea 7 del Metro, iluminación y seguridad) quedaron descartadas; su material está archivado, no borrado.

`docs/decision.md` y `CLAUDE.md` todavía describen la idea anterior ("El riesgo que el plan no ve"). No están actualizados.

## 2. Lo que concluyó la investigación

Siete informes en `docs/investigacion/vivienda/` (01 a 07). Lo esencial:

1. **Un asistente que explica subsidios ya existe dos veces en Chile**: uno del MINVU (en prueba, sin citas, 20 a 40 s por respuesta) y "Minga" de Déficit Cero (entorno de la CChC). No presentar el proyecto como "el primer asistente". (informe 05)
2. **El asistente del MINVU declaró no tener**: estado de un comité o proyecto, proyectos con cupos por comuna, cálculo de ahorro y puntaje, nómina de entidades patrocinantes. Esos son los huecos. (05)
3. **La brecha medible está en usar el subsidio ganado, no en postular.** Arriendo (DS 52) 2014-2023: 48 % de las seleccionadas llegó a recibir pago; en la RM, 32 %. DS 1 cohortes 2015-2020: 70 % pagado en el país, 62 % en la RM. (03)
4. **Hay un experimento chileno a favor del acompañamiento**: Celhay y Selman (2023, con el MINVU, 10.780 beneficiarios de arriendo): aviso, pasos y recordatorios subieron el uso en 5,7 puntos (31 %). La versión más simple rindió más. En Santiago no tuvo efecto; el 57,6 % de quienes no usan el subsidio cita falta de oferta. (04)
5. **Ganar es cada vez más difícil**: DS 1 seleccionó al 12,2 % en el primer llamado de 2026 (6.943 de 56.956). El llamado individual del DS 49 no se hizo en 2026. (02, 03)
6. **Las fuentes oficiales se contradicen**; la regla vigente está en la resolución de cada llamado, no en la página del programa. (02)
7. **Los decretos traen sus tablas como imagen** en la BCN (68 en seis decretos): los montos no están en el texto. Por eso elegibilidad y montos van como reglas escritas a mano. (06)
8. **En la prueba de recuperación, la búsqueda por palabras con glosario coloquial acertó 20 de 25** entre los 3 primeros; los embeddings locales, 10 de 25. Las 25 preguntas las escribió un agente, no familias reales. (06)

Decisiones tomadas con el usuario: **no usar Milvus; sí LangGraph**. Recomendación mía aún no confirmada por el equipo: usuario principal la familia (oficina municipal como vía de adopción), cubrir antes de postular y después de ganar, programas DS 49, DS 1 y DS 52, canal web.

Cifras sin confirmar que no deben afirmarse: 44.243 subsidios sin aplicar; salida del ministro de Vivienda el 4-dic-2026; si la caída de subsidios otorgados en 2026 (26.626 a octubre contra 140.513 en 2025) es real o rezago de registro.

## 3. La demo

`pruebas-basti/vivienda-demo/` (nombre provisorio "Del subsidio a la llave"). Léase su `README.md`.

| Archivo | Qué es |
|---|---|
| `server.py` | Servidor HTTP con la biblioteca estándar. Endpoints: `/api/chequeo`, `/api/comuna`, `/api/pregunta`, `/api/chat`, `/api/comunas` |
| `motor/rules.py` | Reglas de elegibilidad con ficha oficial y fecha. Devuelve `cumple_requisitos_basicos`, `no_cumple` o `falta_dato`; nunca "elegible" |
| `motor/retrieval.py` | BM25 con glosario coloquial y filtro por programa |
| `motor/answer.py` | Prompt del modelo y `verify()`: exige cita literal, cifras dentro de citas y ninguna promesa de elegibilidad |
| `motor/grafo.py` | Grafo LangGraph: limpiar → enrutar → (elegibilidad \| comuna \| buscar → redactar → verificar → listo, reformular una vez o abstenerse). Memoria por `thread_id` |
| `index.html` | Página única con tres pasos: tu hogar, tu comuna, tus dudas |
| `datos_demo/` | 1,5 MB: `chunks.jsonl` (785 fragmentos de 6 decretos y 11 fichas) y `territorio.json` (52 comunas, 556 proyectos, 5 oficinas SERVIU) |
| `preparar_datos.py` | Regenera `datos_demo/` desde `datos/vivienda/` |
| `probar.sh` | Prueba de humo, 9 chequeos; todos pasan al 6-dic |
| `grafo.mmd` | Diagrama Mermaid del grafo |

Correr: `cd pruebas-basti/vivienda-demo && .venv/bin/python server.py` (puerto 8000) y `./probar.sh`. El entorno `.venv` ya existe (Python 3.12, `rank_bm25`, `numpy`, `langgraph` 1.2.25). El puerto 8765 está ocupado por otro proceso del usuario.

**Estado de verificación**
- Probado de verdad: reglas, enrutamiento, memoria entre turnos, consulta por comuna, búsqueda con cita, borrado de RUT.
- Probado solo con un modelo simulado: el ciclo rechazar → reformular → abstenerse.
- Sin probar: cualquier modelo real. No hay `INKLING_API_KEY` en el `.env`. Con la llave puesta, `server.py` la lee solo.

**Pendientes, en orden de valor**
1. Probar el modelo de Velum (`inkling-2-mini`, `https://inkling.velum.sh/v1`, compatible con OpenAI, 1 M de contexto) con 5 preguntas: tiempo de respuesta, formato JSON, respeto de las citas.
2. Línea de tiempo "después de ganar": fecha de selección, vencimiento (21 meses, art. 28 del DS 1 y del DS 49; nuevo plazo de hasta 180 días, art. 36 del DS 1) y pasos.
3. Verificador de entidad patrocinante y alerta de cobros (art. 53 del DS 49 prohíbe cobrar). El registro oficial es un PDF mensual con RUT; solo agregados.
4. Ampliar reglas: tramo 4 del DS 1 (hasta 4.000 UF, 200 UF de ahorro; DS 65 de octubre de 2026), tabla del art. 37 del DS 49.
5. Usar las 40 preguntas frecuentes del informe 02 (sección 6) como set de evaluación.
6. Script reproducible en `demo/` (lo exige `CLAUDE.md`); hoy la demo vive en `pruebas-basti/`.

`pruebas-basti/vivienda-rag/` es la copia del código original del agente de diseño (incluye `build_corpus.py` y `eval_retrieval.py`).

## 4. Datos

| Ruta | Tamaño | Contenido |
|---|---|---|
| `datos/vivienda/documentos/` | 24 MB | Los tres documentos del equipo (en `originales/`) y su texto: Circular 5 de 2026 con OCR, catálogo de programas, estudio CEP |
| `datos/vivienda/programas/` | 46 MB | Páginas oficiales, fichas, llamados 2026, casos de estafas a comités |
| `datos/vivienda/estadisticas/` | 95 MB | Planillas MINVU, RSH, CASEN, proyectos, oficinas. Empezar por `derivados/indicadores_vivienda_rm_comunal.csv` |
| `datos/vivienda/estudios/` | 223 MB | 70 PDF de centros de estudios, DIPRES, Contraloría |
| `datos/vivienda/normativa/` | 226 MB | 49 normas y 64 resoluciones por artículo (`bcn/articulos_todos.jsonl`), 2.717 dictámenes y 472 fallos con texto |
| `datos/vivienda/rag/` | 9 MB | Fuentes del corpus de la demo |
| `datos/poblacion/` | 251 MB | Censo 2024 por manzana, déficit, RSH por unidad vecinal |
| `datos/construccion/` | 9 MB | Campamentos y viviendas sociales |
| `datos/_archivo/` | 2,0 GB | Ideas anteriores (terreno, riesgo, servicios, normativa de urbanismo, Red Movilidad, SII). Ver `LEEME.md` |

Cada carpeta tiene `FUENTES.md` con origen, fecha y trampas.

**Cuidados con datos personales**
- `datos/vivienda/estudios/`: el informe 788/2022 de Contraloría trae nombres de beneficiarios en las páginas 34 a 40. Cortar antes de indexar.
- Los textos de dictámenes y fallos nombran a reclamantes. No mostrarlos crudos ni subirlos a un repositorio público.
- Las notas de prensa en `programas/` tienen nombres borrados de forma automática; puede quedar alguno.

## 5. Servicios externos

- **Croma** (`https://api.croma.run`): cliente en `pruebas-basti/croma/croma.py` y `cosecha_util.py` (caché en disco y tope de créditos). La llave está en `.env` como `CROMA_API_KEY`; quedan unos 14.000 créditos de 20.000. Una segunda llave se puede usar con `CROMA_LLAVE=CROMA_API_KEY_2`. Croma no trae texto de dictámenes anteriores a 2000 y cobra igual; las normas salen gratis de la BCN.
- **BCN**: `https://www.leychile.cl/Consulta/obtxml?opt=7&idNorma=<id>`; para algunas normas responde 401 y hay que usar el servicio JSON (ver informe 06).
- **Velum**: cliente en `pruebas-basti/velum/velum.py`, nunca ejecutado con llave real. El usuario lo conectó por su cuenta a otro harness; no tocar esa configuración.

## 6. Reglas de trabajo con este usuario

- Responder siempre en español con ortografía completa; código e identificadores en inglés o como ya están.
- No hacer commit ni push sin que lo pida. Conventional Commits.
- Secretos solo en `.env`. Hay una regla que impide leer `.env` con comandos; no rodearla. Los scripts cargan las llaves por sí solos y nunca las imprimen.
- No enviar nombres, correos ni datos del equipo a servicios externos.
- No descargar ni guardar datos personales (RUT, nóminas con nombre).
- El espacio de pruebas del usuario es `pruebas-basti/` en la rama `basti/prueba-linea7`.

## 7. Estado de git

Nada de lo de vivienda tiene commit. Sin seguimiento: `datos/`, `docs/investigacion/vivienda/`, `pruebas-basti/{croma,velum,vivienda-demo,vivienda-rag,luminarias}`, este archivo y varios documentos antiguos en `docs/`. La rama tiene un commit local sin subir (`bc18d83`, análisis de la Línea 7).

Propuesta hecha al usuario y sin respuesta: subir solo lo liviano (informes, código, `datos_demo/`, CSV derivados, `FUENTES.md` y scripts) y excluir con `.gitignore` los PDF, planillas originales, `datos/_archivo/` y `.venv`.
