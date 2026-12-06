# Demo: necesidad → rutas → revisión humana → familia

La demo usa `/habita` y la bandeja existente. Duración sugerida: 90 segundos dentro del pitch.
Usar exclusivamente casos ficticios: el ingreso municipal es simulado y la API no tiene autenticación real.

## Preparación

Compilar con `cd web && npm run build`. Desde la raíz, iniciar un archivo de prueba independiente:

```sh
env -u LLM_API_KEY -u INKLING_API_KEY -u VELUM_API_KEY \
  DEMO_NO_ENV=1 HABITA_CASOS=/tmp/habita-demo-rutas.json \
  .venv/bin/python server.py --puerto 8946
```

Abrir `http://127.0.0.1:8946/habita`. No se necesita un modelo de lenguaje ni enviar datos a terceros.

## Guion

1. **Familia, 20 s:** usar Recoleta; necesidad de independencia; posible sitio familiar; prioridad de cuidados.
   Datos ficticios: 34 años, 3 personas, RSH 40, ahorro 12 UF, cuenta 14 meses, ingreso 14 UF, sin vivienda propia.
   Para el pitch se puede llegar con estas respuestas ya completadas.
2. **Resultado, 20 s:** mostrar las tres rutas. Abrir «Qué falta revisar y dónde leer más» de «Construir en el terreno de tu familia».
   Explicar: «La preferencia hace que revisemos primero esta alternativa. Todavía debemos verificar ubicación,
   propiedad, factibilidad y modalidad; no estamos prometiendo un subsidio».
3. **Oficina, 30 s:** enviar con nombre «Familia ficticia» y teléfono `900000000`, autorizar el contacto y guardar
   el código. Entrar mediante «Soy funcionario» → «Ingresar» (cuenta demo). La ficha muestra las mismas
   respuestas y evaluación. Seleccionar la ruta, escribir motivo y revisar el siguiente paso antes de guardar.
4. **Familia, 20 s:** cerrar sesión, abrir «Revisar mi caso» y consultar con el código y `0000`.
   Mostrar motivo, siguiente paso y pendientes.

Si se quiere mostrar trazabilidad: cambiar la orientación a arriendo con un motivo explícito y abrir el historial.
La evaluación original y la primera decisión permanecen guardadas. Esto acredita trazabilidad funcional,
no que el sistema haya entregado una vivienda ni mejorado una asignación real.

## Comportamientos que deben mantenerse

- Cambiar la necesidad a arriendo o mejoramiento oculta la pregunta de terreno y descarta su respuesta previa.
- «No lo sé» se guarda como desconocido. Los expedientes antiguos no reciben respuestas inventadas.
- Mejoramiento no se fuerza a una de las tres rutas. Se pide atención municipal y se puede registrar seguimiento.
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
.venv/bin/python -m unittest discover -s tests -v
node --test web/src/habita/datos.test.js
env -u LLM_API_KEY -u INKLING_API_KEY -u VELUM_API_KEY sh probar.sh
(cd web && npm run build)
```

Pruebas de API con `fastapi.testclient` (requiere `httpx`); no tocan `datos_locales/casos.json`.
Para medir cobertura del nuevo evaluador, instalar `coverage` en el entorno de desarrollo y ejecutar:

```sh
COVERAGE_FILE=/tmp/habita-cobertura .venv/bin/python -m coverage run --branch --include='motor/rutas.py' -m unittest discover -s tests
COVERAGE_FILE=/tmp/habita-cobertura .venv/bin/python -m coverage report -m
```

Fuera del alcance: banco de suelo, scraping, mapa avanzado, asignación automática, comprobación documental,
elegibilidad completa de construcción en sitio familiar, cupos reales y autenticación de producción.
