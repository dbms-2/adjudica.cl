# Diagramas del panel municipal de vivienda

Copias editables (draw.io, XML de mxGraph sin comprimir) de los diagramas de diseño del sistema.
Se abren en <https://app.diagrams.net> con *Archivo > Abrir desde > Dispositivo*.

| Archivo | Qué muestra | Cajas | Flechas |
|---|---|---|---|
| `01-contexto.drawio` | Contexto | 23 | 17 |
| `02-componentes.drawio` | Componentes | 43 | 28 |
| `03-grafo-conversacion.drawio` | Grafo de conversación | 17 | 17 |
| `04-motor-territorial.drawio` | Motor territorial | 25 | 19 |
| `05-secuencia-a-atencion.drawio` | Secuencia A: atención de María | 13 | 20 |
| `06-secuencia-b-norma.drawio` | Secuencia B: pregunta sobre la norma con modelo | 16 | 16 |
| `07-secuencia-c-panel.drawio` | Secuencia C: el encargado abre el panel | 14 | 19 |
| `08-modelo-de-datos.drawio` | Modelo de datos | 16 | 8 |
| `casos-de-uso.drawio` | Casos de uso (15 casos, 4 funciones internas) | 35 | 25 |

## Cómo leerlos

- Línea continua: existe en el código de `pruebas-basti/vivienda-demo/`.
- Línea punteada: diseño de la siguiente versión; no existe todavía.
- Celeste: archivo de datos. Ámbar: modelo de lenguaje o supuesto. Gris: servicio externo.
- En las secuencias, flecha llena es llamada y flecha abierta es respuesta.

## Origen

Los genera un script a partir del mismo modelo que dibuja la página HTML de diseño. Los números de línea que
aparecen dentro de las cajas se buscaron en el código al generar (6 de diciembre de 2026): si el código cambia,
hay que regenerar. `casos-de-uso.drawio` sale de la lista de casos CU-01 a CU-15 del diagrama de casos de uso.

Los colores están fijos en tema claro; la página HTML sí tiene tema oscuro.
