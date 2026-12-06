# Demo de HABITA+: guion, plan B y lista de comprobación

Un solo flujo, que no depende de internet ni del modelo:

**vecino responde → resultado (hasta tres alternativas destacadas, programas, llamado abierto) → guía para postular → envía su caso → la oficina lo revisa → la familia consulta con su código**

Todo lo que se muestra tiene su script aquí:

| Qué | Comando | Qué hace |
|---|---|---|
| Estado en una pantalla | `.venv/bin/python server.py --revisar` | Modelo, voz, UF, llamados abiertos hoy, corpus, casos y páginas. Código 0 = la demo puede correr. |
| Ensayo general | `demo/ensayo.sh` | Levanta un servidor de prueba (bandeja temporal), recorre el flujo con 3 familias, imprime qué decir y mostrar, y termina con código ≠ 0 si algo no sale como promete el guion. |
| Ensayo del plan B | `SIN_RED=1 demo/ensayo.sh` | Lo mismo sin modelo y sin red hacia el proveedor de la UF. |
| Ensayo contra el servidor de la demo | `demo/flujo.py --url http://127.0.0.1:8000` | Igual, pero deja los 3 casos ficticios en la bandeja real (sirve para no presentar con la bandeja vacía). Con `--no-guardar` no envía nada. |

## Las tres familias (ficticias)

| | Quién | Qué responde | Qué debe verse |
|---|---|---|---|
| 1 | **Camila**, allegada urbana que quiere independizarse | Recoleta · vivienda independiente · no hay terreno · ciudad · 34 años · 3 personas · tramo 40 % · 12 UF · cuenta de 14 meses · ingreso 14 UF · sin vivienda | Camino sugerido «Buscar otra vivienda para tu familia». Cumple lo básico en DS 49 compra y arriendo. Sin llamado abierto en su camino. |
| 2 | **Rosa**, dueña que quiere ampliar | Recoleta · mejorar o ampliar · ciudad · 52 años · 3 personas · tramo 50 % · 6 UF · con vivienda | Camino «Mejorar o ampliar tu vivienda». Cumple DS 27 y Banco de Materiales. **Llamado abierto: Tarjeta Banco de Materiales, cierra el 9-dic-2026.** |
| 3 | **Juan**, familia rural con terreno propio | Paine · vivienda independiente · terreno a mi nombre · campo o pueblo chico · 45 años · 4 personas · tramo 40 % · 12 UF · sin vivienda | Camino «Construir en tu terreno». Aparecen DS 49 sitio propio y DS 10 (rural). Llamado de sitio propio abierto hasta el 15-dic-2026. |

Cada comuna tiene su cuenta de funcionario, `funcionario.<comuna>` sin tildes ni espacios. Camila y Rosa se revisan con
`funcionario.recoleta` (viene escrita) y Juan con `funcionario.paine`: cada oficina ve solo los casos de su comuna.
En modo demostración no hay clave; si el servidor define `OFICINA_CLAVE`, la pantalla de ingreso la pide.

## Guion (4 minutos)

Antes de subir: servidor encendido, el portal (`/`) abierto, zoom del navegador al 125 %.

1. **El problema (20 s).** «Los subsidios existen, pero cada uno tiene su decreto, sus requisitos y un llamado que
   abre pocos días. La familia no sabe por dónde partir y la oficina municipal atiende caso a caso.»
2. **Rosa responde (50 s).** Portal (`/`) → «Comenzar». Responder como Rosa (tabla). Decir mientras tanto: «Preguntas
   cortas, en tú, sin RUT ni claves. Si no sabe su tramo, puede decir "no lo sé" y seguimos».
3. **Resultado (50 s).** Mostrar el camino sugerido, el aviso **«Llamado abierto: Banco de Materiales, cierra el 9 de
   diciembre»** y los programas con su estado. Decir: «Ningún modelo decide: son reglas escritas, con la ficha oficial
   y su fecha. Como Rosa ya tiene casa, el sistema ni le muestra los subsidios de construcción. Y no promete nada:
   cumplir lo básico no asegura el subsidio».
4. **Guía para postular (30 s).** Botón «Guía para postular»: hoja imprimible con pasos, documentos y el llamado.
   «Esto es lo que Rosa se lleva en la mano. Se arma en su navegador; no guardamos nada.»
5. **Envío y oficina (60 s).** «Enviar mi caso» → nombre «Rosa (ficticia)», teléfono `900000202`, autorizar → anotar el
   código. «Soy funcionario» → Enter (viene escrita `funcionario.recoleta`, sin clave). Abrir el caso: mismas respuestas, misma evaluación. Aprobar la
   orientación con un motivo y un siguiente paso. «La decisión es de una persona, queda con responsable, fecha y
   versión de las reglas.»
6. **La familia vuelve (20 s).** Salir → «Revisar mi caso» → código y `0202`. Mostrar el siguiente paso.
7. **Cierre (10 s).** «Otra familia, otro camino»: mostrar en la terminal `demo/ensayo.sh` ya corrido, con Camila y
   Juan en verde. «Tres familias, tres caminos, 0 fallas, sin internet.»

Si sobra tiempo: preguntarle al asistente «¿En cuántos años puedo vender la casa del DS 49?» (responde con la cita
oficial). Si falta tiempo: se corta el paso 6 y después el asistente; nunca el 3 ni el 5.

## Plan B

| Si pasa esto | Qué se ve | Qué hacer |
|---|---|---|
| Se cae internet | El flujo completo sigue: reglas, caminos, llamados, guía, envío y bandeja son locales. El conversor a UF usa el último valor guardado o se oculta. El asistente con modelo, la voz y la lectura de documentos dejan de responder. | No mostrar asistente, micrófono ni «Escuchar». Seguir el guion tal cual. |
| Falla el modelo (o no hay llave) | El asistente muestra el fragmento oficial más cercano en vez de redactar. | Decir: «Sin modelo, muestra la cita oficial tal cual». O saltarse el asistente. Para forzarlo: `DEMO_NO_ENV=1 .venv/bin/python server.py`. |
| El servidor no arranca: puerto ocupado | Mensaje «el puerto 8000 ya está en uso». | Probablemente ya está corriendo: abrir `http://localhost:8000/`. Si no: `--puerto 8001`. |
| La página responde «falta compilar el frontend» | Error 503. | `(cd web && npm install && npm run build)` y recargar. |
| Enviar el caso dice «no podemos guardar ni abrir los casos» | La terminal muestra `FALLA … no se puede escribir`. | Reiniciar con `HABITA_CASOS=/tmp/casos-demo.json`. |
| La demo se corre otro día y no aparece el llamado | El resultado dice «Hoy no hay un llamado abierto» (desde el 10-dic no está el Banco de Materiales; desde el 29-dic, ninguno). | Encender con `HABITA_HOY=2026-12-06` **y decirlo**: «la fecha está fijada al día de la demo». La terminal y `/api/salud` lo avisan. |
| Se cae el computador | — | Tener `demo/ensayo.sh` corrido en una segunda terminal o una captura: muestra el flujo completo en verde. |

## Lista de comprobación (15 minutos antes)

1. `git status` limpio y en la rama de la demo. `(cd web && npm run build)`.
2. `.venv/bin/python server.py --revisar` → última línea `LISTO`, sin líneas `FALLA`. Mirar:
   - **Hoy**: la fecha real (sin `HABITA_HOY`, salvo que se haya decidido fijarla).
   - **Llamados**: aparece «Tarjeta Banco de Materiales» (hasta el 9-dic-2026).
   - **UF**: con valor. Correr este paso con internet deja el valor guardado para el resto del día.
   - **Modelo / voz**: lo que se piensa mostrar está «activo».
3. `demo/ensayo.sh` → `ENSAYO OK`. Después `SIN_RED=1 demo/ensayo.sh` → `ENSAYO OK` (plan B).
4. Vaciar la bandeja: `rm -f datos_locales/casos.json`. Para no partir vacía: encender el servidor y
   `demo/flujo.py --url http://127.0.0.1:8000`.
5. Encender: `.venv/bin/python server.py` y dejar la terminal a la vista (ahí salen los avisos).
6. En el navegador: `http://localhost:8000/` en una pestaña nueva (el avance se guarda por pestaña), zoom 125 %, sin otras pestañas.
7. Hacer una vez el recorrido de Rosa a mano, completo. Borrar ese caso si molesta (paso 4).

## Límites que conviene decir antes de que los pregunten

- El funcionario entra con la cuenta de su comuna y, en la demo, sin clave (la bandeja exige esa sesión en el servidor y cada cuenta ve solo su comuna); no es una autenticación de producción: solo datos ficticios. Con `OFICINA_CLAVE` definida el servidor exige clave.
- Los llamados se cargaron a mano el 6-dic-2026 desde minvu.gob.cl; no se actualizan solos.
- El camino sugerido es una política del prototipo, no una regla del MINVU, y nada aquí adjudica un subsidio.
