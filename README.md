# adjudica.cl · HABITA+

**Orientación de subsidios de vivienda en simple, con reglas trazables y una persona que firma.**

Una familia responde 11 preguntas y recibe los caminos que le conviene revisar (comprar, construir en su terreno, arrendar, mejorar o ampliar, vivienda rural), qué le falta para cada subsidio, qué llamados están abiertos hoy y una guía imprimible para postular. Si quiere, envía su caso a la Oficina de Vivienda municipal, donde una funcionaria lo revisa, lo orienta y deja registro.

> **Demo en vivo:** https://adjudica.basti.cl/ · Prototipo construido en ~24 horas para el hackathon **Hack Infra Futuro** (track Sociedad, Ciudades y Territorio). No reemplaza la postulación oficial ni la evaluación del SERVIU.

![Vista previa](web/public/assets/og-v1.png)

## El problema, en tres láminas

| | | |
|---|---|---|
| [![492 mil viviendas nuevas necesarias y 909 mil por mejorar (Censo 2024)](docs/presentacion/lamina-1.jpg)](docs/presentacion/adjudica-presentacion.pdf) | [![12 de 100 postulantes al DS 1 fueron seleccionados en el primer llamado 2026](docs/presentacion/lamina-2.jpg)](docs/presentacion/adjudica-presentacion.pdf) | [![Con Adi, Carolina sabe cómo preparar su postulación](docs/presentacion/lamina-3.jpg)](docs/presentacion/adjudica-presentacion.pdf) |

Una vivienda adecuada sigue siendo un desafío, conseguir un subsidio también es difícil, y adjudica.cl acompaña a la familia a preparar su postulación. **[Ver la presentación completa (PDF)](docs/presentacion/adjudica-presentacion.pdf)** · Fuentes de las cifras: MINVU y Censo 2024, citadas en cada lámina.

## La idea en una línea

**El modelo de lenguaje no decide.** Quién cumple qué lo resuelve un motor de reglas determinista, con la fuente y la fecha de cada requisito. El modelo solo redacta respuestas a partir de fragmentos de la norma, y cada cita se verifica contra el texto antes de mostrarla. La decisión final la toma y la firma una persona de la oficina.

## Qué hace

| Para quién | Qué obtiene |
|---|---|
| **Familia** | Diagnóstico en 5 minutos, sin RUT ni claves · caminos sugeridos en lenguaje simple · subsidio por subsidio, qué falta · llamados abiertos con su fecha de cierre · conversor UF a pesos · guía imprimible con tareas y pasos · dictado y lectura en voz alta · seguimiento de su caso con un código |
| **Oficina de Vivienda** | Bandeja ordenada por urgencia (llamado que cierra pronto, tiempo de espera) · expediente con la evaluación que vio la familia · orientación con plantillas, historial y responsable · panel de uso en vivo |
| **Quien audita** | Cada requisito con su ficha oficial y fecha de lectura · evaluación con identificador derivado de su contenido · versión de reglas guardada con cada caso · registro de quién orientó y por qué |

## Stack

| Capa | Tecnología | Por qué |
|---|---|---|
| API | **Python 3.12 + FastAPI + Uvicorn** | Un solo proceso sirve la API y la página ya compilada: se despliega con un contenedor |
| Reglas | **Python puro** (`motor/rules.py`, `motor/rutas.py`) | Deterministas, sin modelo: 11 programas y un catálogo de 9 rutas, probados en sus bordes |
| Asistente | **LangGraph** (grafo de estados) | Cada pregunta pasa por nodos explícitos: límites, datos del hogar, reglas, plazos, llamados, norma |
| Recuperación | **BM25** (`rank_bm25`) sobre 795 fragmentos de decretos y fichas | Sin base vectorial que mantener; suficiente para un corpus chico y citable |
| Modelo | **Mistral** (redacción, Document AI para leer documentos, Voxtral para dictado) | Opcional: sin llave, el sistema funciona igual y muestra los fragmentos oficiales |
| Voz | **ElevenLabs** (lectura en voz alta) | Opcional; solo lee textos que el servidor firmó (HMAC) |
| Página | **React 18 + Vite**, CSS propio | Sin librería de componentes: tipografía y colores del kit de Gobierno Digital |
| Datos | Archivos JSON y JSONL en el repo | Sin base de datos: los expedientes viven en `datos_locales/casos.json` |
| Pruebas | `unittest`, `node --test`, scripts propios | Ver más abajo |
| Despliegue | **Docker** detrás de **nginx** | `deploy/` |

Las preguntas frecuentes sobre estas decisiones (¿por qué no una base vectorial?, ¿cómo se evita que el modelo invente?, ¿qué pasa si cambia un decreto?) están en **[docs/stack.md](docs/stack.md)**.

## Arquitectura

```mermaid
flowchart LR
  V[Familia<br/>navegador] -->|respuestas| API
  F[Funcionaria<br/>con sesión] -->|bandeja, orientación| API
  subgraph Servidor [FastAPI · server.py]
    API[API /api/*] --> R[Reglas<br/>rules.py]
    API --> RU[Rutas<br/>rutas.py + catálogo]
    API --> LL[Llamados abiertos<br/>llamados.py]
    API --> G[Asistente<br/>LangGraph]
    G --> R
    G --> BM[BM25<br/>795 fragmentos]
    API --> C[(casos.json)]
    API --> M[Métricas anónimas]
  end
  G -.opcional.-> MI[Mistral]
  API -.opcional.-> EL[ElevenLabs]
```

## Correr en tu máquina

Necesitas Python 3.12 y Node 20.

```bash
git clone https://github.com/dbms-2/adjudica.cl.git && cd adjudica.cl
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
(cd web && npm install && npm run build)
.venv/bin/python server.py            # abre http://127.0.0.1:8000/
```

Funciona **sin ninguna llave**. Para activar la redacción del asistente, la lectura de documentos y la voz, copia `.env.example` como `.env` y pega tus llaves (el archivo queda fuera de git).

Comandos útiles:

```bash
.venv/bin/python server.py --revisar   # una pantalla con qué está activo y qué falta
demo/ensayo.sh                         # ensayo general del flujo de demo, de punta a punta
.venv/bin/python demo/trafico.py       # tráfico sintético para ver moverse el panel «Uso en vivo»
```

La oficina entra con una cuenta por comuna, `funcionario.<comuna>` sin tildes ni espacios (`funcionario.recoleta`, que viene escrita en la pantalla de ingreso; `funcionario.maipu`, `funcionario.estacioncentral`). El servidor abre la sesión y cada cuenta ve solo los casos de su comuna. Sin `OFICINA_CLAVE` el servidor queda en **modo demostración, sin clave**: sirve para mostrar el flujo, no para datos reales, y lo avisa al arrancar, en `--revisar` y en `/api/salud`. Si defines `OFICINA_CLAVE` en el entorno o en el `.env`, la clave se exige (la misma para todas las cuentas, con límite de intentos) y la pantalla de ingreso muestra el campo «Clave».

## Pruebas

```bash
.venv/bin/pip install -r requirements-dev.txt
DEMO_NO_ENV=1 .venv/bin/python -m unittest discover -s tests   # 156 pruebas de API y motor
(cd web && npm test)                                           # 61 pruebas de la lógica de la página
DEMO_NO_ENV=1 .venv/bin/python pruebas/perfiles.py             # 21 hogares tipo, de punta a punta
DEMO_NO_ENV=1 .venv/bin/python pruebas/seguridad.py            # 71 casos de abuso y privacidad
DEMO_NO_ENV=1 .venv/bin/python pruebas/chat_eval.py            # 40 preguntas al asistente
node pruebas/accesibilidad.mjs                                 # contraste, semántica, peso de la página
./probar.sh                                                    # 90 chequeos contra un servidor real
```

`tests/test_limites.py` recorre más de 500.000 combinaciones de valores de borde y compara el motor contra una tabla independiente de las fichas oficiales.

## Estructura

```
server.py            API, sesión de la oficina, límites, expedientes
motor/               reglas, rutas, llamados, asistente (LangGraph), recuperación, métricas
datos_demo/          corpus de normas, llamados vigentes, datos comunales públicos
web/src/habita/      la página (vecino y oficina), con sus pruebas *.test.js
tests/  pruebas/     pruebas automáticas y evaluaciones
demo/                guion, ensayo general y tráfico sintético
deploy/              Dockerfile, docker-compose y configuración de nginx
docs/                manual, stack, estrategia, métricas, investigación y diagramas
```

## Documentación

- **[docs/presentacion/](docs/presentacion/adjudica-presentacion.pdf)** — la presentación del proyecto (PDF)
- **[docs/stack.md](docs/stack.md)** — decisiones técnicas, en formato de preguntas y respuestas
- **[docs/manual.md](docs/manual.md)** — manual de operación y notas técnicas detalladas
- **[demo/README.md](demo/README.md)** — guion de la demo y plan B
- **[docs/caminos-requisitos.md](docs/caminos-requisitos.md)** — requisitos de cada programa con cita y fuente
- **[docs/estrategia.md](docs/estrategia.md)** y **[docs/metricas.md](docs/metricas.md)** — producto, riesgos, backlog y métricas
- **[docs/flujo/](docs/flujo/)** — diagramas del flujo de decisión

## Qué es real y qué no

- **Real:** los requisitos (leídos de ChileAtiende, MINVU y los decretos entre octubre y diciembre de 2026), los llamados (verificados el 6 de diciembre de 2026) y las cifras comunales.
- **De ejemplo:** los casos y hogares de la demo.
- **Límites conocidos:** varios requisitos dependen de cada llamado y no se codifican como regla fija (se dicen en la nota de cada programa); no hay integración con ClaveÚnica, el Registro Social de Hogares ni el SERVIU; los expedientes se guardan en un archivo, sin cifrado; hay una sola cuenta de oficina.

## Contribuir y licencia

Las contribuciones son bienvenidas: lee **[CONTRIBUTING.md](CONTRIBUTING.md)**. Para reportar un problema de seguridad, **[SECURITY.md](SECURITY.md)**.

Código bajo licencia **[MIT](LICENSE)**. Los textos de normas y fichas en `datos_demo/` son información pública del Estado de Chile y conservan su fuente.
