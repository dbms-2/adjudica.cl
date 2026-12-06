# Métricas de adjudica.cl / HABITA+

Qué medimos, cómo se calcula cada número, cuándo preocuparse y qué decisión habilita. Todo sale de
`GET /api/metricas` (panel «Uso en vivo» de la bandeja) y se implementa en `motor/metricas.py`.

## Cómo funciona, en corto

- **En memoria.** Los contadores parten de cero cada vez que se reinicia el servidor. No hay base de datos.
- **Lista cerrada.** Un evento es un nombre más etiquetas, y cada etiqueta solo admite valores de una lista
  fija (`EVENTOS` en `motor/metricas.py`). Lo que no calza exacto se rechaza entero; no se «limpia» nada.
- **Dos fuentes.** El servidor cuenta lo que ocurre en él (diagnóstico calculado, caso enviado, caso orientado,
  chat, errores de validación, UF sin valor, voz y lectura). El navegador avisa por `POST /api/evento` los pasos
  que solo él ve (inicio, pregunta respondida, resultado visto, guía abierta o impresa, envío abierto, conversor
  UF, glosario). El navegador **no puede** enviar los eventos del servidor.
- **Unidad: la visita.** `web/src/habita/medir.js` envía cada paso una sola vez por carga de la página. Una
  recarga cuenta como otra visita; no hay cookies ni identificadores, así que no se distinguen personas.
- **Latencia.** Un middleware mide cada petición y la guarda bajo la plantilla de la ruta
  (`POST /api/casos/{codigo}`), nunca la dirección real. Se recuerdan las últimas 1.000 por ruta.
- **Volcado opcional.** `HABITA_METRICAS_JSONL=1` agrega cada evento a `datos_locales/metricas.jsonl` (fuera de
  git), con la hora truncada al minuto. Sirve para analizar después de la demo; por defecto está apagado.
- **Límite contra el inflado.** `/api/evento` acepta cuerpos de hasta 200 bytes y, en total, 50 eventos por
  segundo (ráfaga de 200). Lo que sobra se descarta y se cuenta en `navegador_rechazados`. No evita que alguien
  infle dentro de ese tope: por eso las métricas que deciden algo se apoyan en eventos del servidor.

Para ver el panel moverse: `python demo/trafico.py --url http://127.0.0.1:<puerto>` (ver su ayuda).

## Métrica norte

**Casos orientados por la oficina por cada 100 diagnósticos iniciados.**

`casos.orientados / embudo[inicio].n × 100` · eventos `caso_orientado{primera=si}` (servidor) e `inicio` (navegador).

Es la única cifra que exige que funcionen las dos mitades del producto: que la familia termine y envíe, y que
la oficina responda. Un diagnóstico que nadie orienta no cambió nada. El denominador lo cuenta el navegador,
así que es aproximado; el numerador es exacto.

## Métricas

| # | Métrica | Fórmula (campos de `/api/metricas`) | Evento fuente | Alerta | Decisión que habilita |
|---|---|---|---|---|---|
| 1 | Finalización del diagnóstico | `embudo[resultado].n / embudo[inicio].n` | `resultado_visto`, `inicio` | bajo 50 % | Acortar o reordenar preguntas |
| 2 | Pregunta donde más se pierde gente | mayor caída de `preguntas[i].respondidas` respecto de la anterior | `pregunta_respondida{pregunta}` | una pregunta pierde más de 10 % de los que llegaron | Reescribir esa pregunta, su ayuda o moverla al final |
| 3 | Tasa de «No lo sé» por pregunta | `preguntas[k].tasa_ns` = `ns / respondidas` | `pregunta_respondida{pregunta, ns}` | sobre 30 % en el tramo del registro social | Explicar dónde se consigue el dato, o dejar de pedirlo antes del resultado |
| 4 | Diagnósticos con algún programa que cumple | `chequeos.tasa_con_programa` | `chequeo_hecho{cumple}` | bajo 25 % o sobre 90 % | Revisar si las reglas están muy estrictas o muy laxas frente a quienes llegan |
| 5 | Distribución de caminos sugeridos | `chequeos.rutas[r] / chequeos.total` | `chequeo_hecho{ruta}` | «ninguna» sobre 15 % | Qué programa difundir; si falta un camino para un perfil frecuente |
| 6 | Envío del caso | `casos.enviados / embudo[resultado].n` y `casos.enviados / embudo[envio_abierto].n` | `caso_enviado`, `envio_abierto` | menos de la mitad de quienes abren el formulario lo envían | Simplificar el formulario de contacto o explicar mejor para qué sirve |
| 7 | Casos orientados | `casos.orientados / casos.enviados`; `casos.decision.modificada / casos.revisiones` | `caso_orientado{primera, decision}` | bajo 80 % orientados; sobre 40 % modificados | Carga de la oficina; si la sugerencia automática sirve o hay que cambiar la política de rutas |
| 8 | El asistente se abstiene | `chat.tasa_abstenido` = (`sin_respaldo` + `rechazada`) / `respondido` | `chat_respondido{modo}` | sobre 30 % | Agregar documentos al corpus o entradas al glosario |
| 9 | Latencia p95 | `http.p95_ms` y `http.rutas[].p95_ms` | middleware | `/api/chequeo` sobre 300 ms; total sobre 1 s | Revisar la ruta lenta antes de la demo o de sumar comunas |
| 10 | Fallas y datos rechazados | `http.tasa_5xx`; `validacion[campo]`; `uf.sin_valor` | middleware, `validacion_error{campo}`, `uf_sin_valor` | cualquier 5xx; un campo concentra los rechazos; UF sin valor mayor que 0 | Corregir el error; mejorar la validación en pantalla de ese campo; revisar la fuente de la UF |

Los umbrales son puntos de partida elegidos por el equipo, no cifras medidas con usuarios reales: hay que
ajustarlos con las primeras semanas de uso.

Notas de lectura:

- En el embudo, la guía es opcional: se puede enviar el caso sin abrirla. Cada paso se lee contra «inicio», no
  contra el paso anterior.
- `preguntas[k].respondidas` suma las respuestas con dato y los «No lo sé». Si una visita cambia una respuesta
  de «No lo sé» a un dato, cuenta dos veces en esa pregunta.
- La pregunta del terreno solo se hace a quien busca vivienda independiente: su número es menor por diseño.
- `chequeo_hecho` cuenta cada cálculo (también al cambiar una respuesta); `resultado_visto`, una vez por visita.
- `validacion_error{campo=otro}` agrupa todo rechazo que no es de un campo del hogar (contacto, JSON ilegible).

## Qué NO se mide, por privacidad

- RUT, nombre, teléfono, correo ni ningún dato de contacto.
- Textos libres: preguntas al asistente, notas de la oficina, motivos de la orientación.
- Los valores que responde la familia (edad, ahorro, ingreso, tramo). Solo si respondió o eligió «No lo sé».
- La comuna. Con pocos casos, comuna más perfil puede apuntar a una familia.
- Dirección IP, navegador, cookies, identificadores de visita o de sesión.
- Códigos de caso: las rutas se registran por su plantilla.
- La hora exacta de un evento en el volcado (va al minuto).
- A quien activa «No rastrear» en su navegador no se le envía ningún evento.

Consecuencia aceptada: no se puede seguir a una misma persona entre visitas ni segmentar por comuna o edad.

`tests/test_metricas.py` mete RUT, teléfono, nombre, correo y un código de caso por todas las entradas y
comprueba que ninguno aparece en el volcado ni en `/api/metricas`.

## Cómo se evaluaría impacto real (después del hackathon)

Lo que mide este panel es uso, no impacto. Para saber si el producto sirve haría falta:

1. **Resultado final.** Cuántos casos orientados terminan en una postulación presentada y cuántos en un
   subsidio asignado. Ese dato está en el SERVIU y la oficina; requiere un convenio y registrarlo en la bandeja.
2. **Comparación.** Postulaciones válidas por funcionario y por mes en la oficina antes y después, o entre
   comunas con y sin el portal en el mismo llamado. Sin grupo de comparación no se puede atribuir el cambio.
3. **Calidad de la orientación.** Muestra mensual de casos revisada por una persona experta: ¿la ruta sugerida
   era la correcta? La tasa de orientaciones «modificadas» (métrica 7) es la primera señal.
4. **Tiempo de la oficina.** Minutos por atención con y sin el diagnóstico previo, medidos por la oficina.
5. **Quién queda fuera.** El portal solo ve a quien llega con un teléfono. Hay que comparar el perfil de los
   casos con el de la demanda de la comuna, y contar las atenciones presenciales asistidas.
6. **Comprensión.** Pruebas con personas mayores: ¿pueden decir con sus palabras cuál es su siguiente paso?

Nada de esto se debe construir sin acordar antes con la municipalidad qué datos se guardan y por cuánto tiempo.
