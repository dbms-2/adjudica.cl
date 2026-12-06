# Rutas: necesidad → 4 caminos → revisión humana → familia

La demo usa el portal en la raíz (`/`) y la bandeja existente. Duración sugerida: 90 segundos dentro del pitch.
Usar exclusivamente casos ficticios: el ingreso municipal usa cuentas de demostración, una por comuna y sin clave (la bandeja y todos sus
cambios exigen esa sesión en el servidor), no una autenticación de producción.
El guion vigente, el plan B y la lista de comprobación están en [demo/README.md](../demo/README.md); el ensayo general automático es `demo/ensayo.sh`.

Este documento conserva los comportamientos que deben mantenerse y cómo verificarlos.

## Preparación

```sh
(cd web && npm run build)
.venv/bin/python server.py --revisar                              # qué está activo; código 0 = listo
env -u MISTRAL_API_KEY -u ELEVENLABS_API_KEY -u LLM_API_KEY -u INKLING_API_KEY -u VELUM_API_KEY \
  DEMO_NO_ENV=1 HABITA_CASOS=/tmp/habita-demo-rutas.json \
  .venv/bin/python server.py --puerto 8946
```

Abrir `http://127.0.0.1:8946/`. No se necesita un modelo de lenguaje ni enviar datos a terceros.

## Recorrido mínimo (sitio familiar)

1. **Familia, 20 s:** usar Recoleta; necesidad de independencia; posible sitio familiar; prioridad de cuidados.
   Datos ficticios: 34 años, 3 personas, RSH 40, ahorro 12 UF, cuenta 14 meses, ingreso 14 UF, sin vivienda propia.
   Para el pitch se puede llegar con estas respuestas ya completadas.
2. **Resultado, 20 s:** mostrar las alternativas destacadas y el desplegable «Ver otros caminos y para quién son». Abrir «Qué falta revisar y dónde leer más» de «Construir en el terreno de tu familia».
   Explicar: «La preferencia hace que revisemos primero esta alternativa. Todavía debemos verificar ubicación,
   propiedad, factibilidad y modalidad; no estamos prometiendo un subsidio».
3. **Oficina, 30 s:** enviar con nombre «Familia ficticia» y teléfono `900000000`, autorizar el contacto y guardar
   el código. Entrar mediante «Soy funcionario» → «Ingresar» (viene escrita `funcionario.recoleta`). El expediente muestra las mismas
   respuestas y evaluación. En «2 · Revisar una alternativa» confirmar un antecedente con su referencia; en
   «3 · Dejar un siguiente paso» elegir «Registrar orientación», usar un texto de partida para el motivo y guardar.
4. **Familia, 20 s:** cerrar sesión, abrir «Revisar mi caso» y consultar con el código y `0000`.
   Mostrar motivo, siguiente paso y pendientes.

Si se quiere mostrar trazabilidad: cambiar la orientación a arriendo con un motivo explícito y abrir el historial.
La evaluación original y la primera decisión permanecen guardadas. Esto acredita trazabilidad funcional,
no que el sistema haya entregado una vivienda ni mejorado una asignación real.

## Variante de demo: mejorar la vivienda actual

Usar Recoleta → «Reparar, ampliar o adaptar la vivienda donde vivo» → «Ampliar porque falta espacio» →
red de cuidados. Hogar ficticio: 34 años, 3 personas, RSH 40, 12 UF, cuenta 14 meses, ingreso 14 UF,
vivienda propia. El resultado destaca ampliación DS27, con el chequeo básico del DS 27 dentro de esa alternativa,
incluso si el chequeo de compra falla.
Abrir fuentes y pendientes: diagnóstico técnico, titularidad, factibilidad y próximo llamado aplicable.
Enviar el caso ficticio y guardar una orientación municipal con motivo y siguiente paso.
La familia recupera esa orientación con su código; no recibe una adjudicación automática.

Frase demostrable: «Esta familia necesita más espacio en su vivienda. HABITA+ identifica una vía de
ampliación que la oficina puede revisar, en vez de limitar su orientación a comprar, construir o arrendar».
No afirmar ahorro monetario, reducción de espera ni elegibilidad DS27 ya verificada.

## Comportamientos que deben mantenerse

- Cambiar la necesidad a arriendo o mejoramiento oculta la pregunta de terreno y descarta su respuesta previa.
- «No lo sé» se guarda como desconocido. Los expedientes antiguos no reciben respuestas inventadas.
- Reparar, ampliar y adaptar tienen alternativas DS27 diferenciadas, pendientes técnicos y fuentes.
- Sin detalle de mejora («No lo sé todavía»), se parte por la ruta general «mejorar o ampliar» (con el chequeo del DS 27
  o del DS 10 según la zona) y aparecen las tres opciones específicas como «falta información»: la oficina debe
  precisar la obra; ninguna de las tres se preselecciona.
- Daños graves propone diagnóstico, no un DS49 automático para una vivienda ya poseída.
- Un propietario puede recibir orientación de ampliación aunque no cumpla las reglas de compra.
- En zona rural, reparar, ampliar y adaptar remiten al DS 10 (habitabilidad rural) en vez del DS 27.
- Cada alternativa trae su texto técnico (oficina) y el mismo contenido en «tú» (familia, bloque `vecino`).
- La industrialización es una opción constructiva, no un programa independiente.
- Los expedientes guardados con `rutas-1`, `rutas-2` o `rutas-3` se leen y se orientan tal cual, sin recalcular.
  Actualizar alternativas es explícito: conserva la evaluación y orientación anteriores y exige nueva revisión de esta última.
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
.venv/bin/python -m unittest discover -s tests -v
node --test web/src/habita/*.test.js
DEMO_NO_ENV=1 .venv/bin/python pruebas/render_bandeja.py
env -u MISTRAL_API_KEY -u ELEVENLABS_API_KEY -u LLM_API_KEY -u INKLING_API_KEY -u VELUM_API_KEY sh probar.sh
(cd web && npm run build)
```

Las pruebas de API usan `fastapi.testclient` (necesita `httpx`, que llega con `langgraph`); no tocan `datos_locales/casos.json`.

Fuera del alcance: banco de suelo, scraping, mapa avanzado, asignación automática, comprobación documental,
elegibilidad completa de DS27 y construcción en sitio familiar, cupos reales y autenticación de producción.

## Mesa de trabajo municipal

La bandeja del funcionario ahora organiza los expedientes por necesidad y tarea, no por los requisitos
básicos de compra/arriendo. Usa casos recibidos, ordenados por urgencia (primero los que tienen un llamado que
cierra pronto, luego quien más espera; el orden se puede cambiar), con búsqueda por nombre, teléfono o código y
filtros por tarea y necesidad. Cada fila muestra el llamado que corre y el tiempo de espera. Las cifras
públicas de la comuna permanecen separadas; el escenario de presupuesto es secundario e hipotético.

Demo alternativa de 90 segundos:

1. Abrir un expediente ficticio de ampliación: identificar necesidad y motivo de la alternativa.
2. Registrar una verificación de titularidad con un antecedente ficticio claramente rotulado. Los demás
   controles siguen pendientes. Una verificación resuelta exige una referencia escrita por la oficina.
3. Elegir «Solicitar evaluación técnica», indicar unidad responsable, instrucciones y motivo. Guardar.
4. Mostrar que el contador cambia a «Evaluación técnica» y que el expediente conserva los antecedentes.
5. La familia consulta con su código y ve el siguiente paso y la unidad a cargo, sin notas internas.

Los estados provienen de la gestión registrada, no del SERVIU. Guardar no envía correos ni solicitudes.
Completar verificaciones habilita revisar la orientación; no acredita elegibilidad ni adjudica subsidios.
Un antecedente desfavorable exige revisar o aclarar la alternativa antes de orientar o derivar.
La actualización del catálogo conserva el historial e invalida las verificaciones para volver a revisarlas.

`POST /api/casos/{codigo}/gestion` y `POST /api/casos/{codigo}/evaluacion` exigen la sesión del funcionario de esa
comuna (401 sin sesión, 403 para otra comuna); quien firma es la cuenta, no el formulario.
`/gestion` exige además ID de evaluación y revisión coincidentes. Devuelve 409
ante un expediente obsoleto; conserva cada gestión y su evidencia. La consulta familiar recibe solamente
estado, instrucciones y motivo público, unidad a cargo y orientación, nunca las referencias internas.

Validación adicional: `node --test web/src/habita/*.test.js` y pruebas API en `tests/test_gestion.py`.
