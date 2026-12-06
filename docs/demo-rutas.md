# Rutas: necesidad → 4 caminos → revisión humana → familia

El guion vigente (4 caminos, programas condicionales, llamados y guía para postular), el plan B y la lista de
comprobación están en [demo/README.md](../demo/README.md); el ensayo general automático es `demo/ensayo.sh`.
Usar exclusivamente casos ficticios: el ingreso municipal es simulado y la API no tiene autenticación real.

Este documento conserva los comportamientos que deben mantenerse y cómo verificarlos.

## Preparación

```sh
(cd web && npm run build)
.venv/bin/python server.py --revisar                              # qué está activo; código 0 = listo
DEMO_NO_ENV=1 HABITA_CASOS=/tmp/habita-demo-rutas.json .venv/bin/python server.py --puerto 8946
```

Abrir `http://127.0.0.1:8946/habita`. No se necesita un modelo de lenguaje ni enviar datos a terceros.

## Recorrido mínimo (sitio familiar)

1. **Familia:** Recoleta; vivienda independiente; terreno de un familiar; ciudad; prioridad de cuidados.
   Datos ficticios: 34 años, 3 personas, tramo 40, ahorro 12 UF, cuenta 14 meses, ingreso 14 UF, sin vivienda propia.
2. **Resultado:** se muestran los cuatro caminos, con «Construir en el terreno de tu familia» sugerido. Abrir
   «Qué falta revisar y dónde leer más». Explicar: «La preferencia hace que revisemos primero esta alternativa.
   Todavía debemos verificar ubicación, propiedad, factibilidad y modalidad; no estamos prometiendo un subsidio».
3. **Oficina:** enviar con nombre «Familia ficticia» y teléfono `900000000`, autorizar el contacto y guardar
   el código. Entrar mediante «Soy funcionario» → «Ingresar» (cuenta demo). La ficha muestra las mismas
   respuestas y evaluación. Seleccionar el camino, escribir motivo y revisar el siguiente paso antes de guardar.
4. **Familia:** cerrar sesión, abrir «Revisar mi caso» y consultar con el código y `0000`.
   Mostrar motivo, siguiente paso y pendientes.

Si se quiere mostrar trazabilidad: cambiar la orientación a arriendo con un motivo explícito y abrir el historial.
La evaluación original y la primera decisión permanecen guardadas. Esto acredita trazabilidad funcional,
no que el sistema haya entregado una vivienda ni mejorado una asignación real.

## Comportamientos que deben mantenerse

- Cambiar la necesidad a arriendo o mejoramiento oculta la pregunta de terreno y descarta su respuesta previa.
- «No lo sé» se guarda como desconocido. Los expedientes antiguos no reciben respuestas inventadas.
- Mejorar o ampliar es el cuarto camino (`mejorar`): quien lo pide recibe ese camino como sugerido y solo se le
  evalúan los programas de mejoramiento de su zona (DS 27 y Banco de Materiales en ciudad; DS 10 en zona rural).
- Los programas son condicionales: sin terreno declarado no se evalúa la construcción en sitio propio; sin vivienda
  propia ni necesidad de mejorar no se evalúa el mejoramiento.
- Los llamados abiertos van fuera de `evaluacion` y no cambian su `id`. Si `llamados.json` falta o está dañado, el
  resultado sigue sin llamados.
- La prioridad de cercanía modifica la sugerencia, nunca los requisitos básicos.
- No se calcula factibilidad a partir de haber declarado un terreno ni se presupone su ubicación.
- Guardar exige una ruta registrada, motivo, responsable y siguiente paso. No acepta rutas `no_aplica`.
- La revisión usa el ID de la evaluación que se vio y un número de revisión. Si otra persona guardó antes,
  se pide actualizar la bandeja; no se sobrescribe silenciosamente.
- Cada revisión conserva su evidencia; la consulta familiar no incluye contacto ni notas internas.
- Recargar la bandeja conserva respuestas, orientación e historial. Las respuestas antes del envío viven
  solamente en la pestaña; no se ha agregado almacenamiento de borradores.

## Verificación

```sh
demo/ensayo.sh                          # flujo completo con 3 familias; código ≠ 0 si algo falla
DEMO_NO_ENV=1 .venv/bin/python -m unittest discover -s tests
node --test web/src/habita/datos.test.js web/src/habita/guia.test.js
./probar.sh
(cd web && npm run build)
```

Las pruebas de API usan `fastapi.testclient` (necesita `httpx`, que llega con `langgraph`); no tocan `datos_locales/casos.json`.

Fuera del alcance: banco de suelo, scraping, mapa avanzado, asignación automática, comprobación documental,
elegibilidad completa de construcción en sitio familiar, cupos reales y autenticación de producción.
