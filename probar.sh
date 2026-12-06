#!/bin/sh
# Prueba de humo del flujo de demo: levanta el servidor, revisa los tres servicios y lo apaga.
cd "$(dirname "$0")" || exit 1
PY="${PY:-.venv/bin/python}"; P="${P:-8931}"; U="http://127.0.0.1:$P"
# Los casos de prueba van a un archivo temporal, para no ensuciar la bandeja de la demo.
CASOS_PRUEBA="$(mktemp)"; rm -f "$CASOS_PRUEBA"
# Si el puerto ya responde, las pruebas hablarían con otro servidor (y con su bandeja): mejor no partir.
if curl -s -o /dev/null --max-time 2 "$U/api/comunas"; then
  echo "FALLA el puerto $P ya está en uso (¿otro probar.sh o el servidor de la demo?). Usa otro: P=8932 ./probar.sh"; exit 1
fi
# Sin red hacia el proveedor de la UF y sin fecha fijada: la prueba no depende de internet ni del entorno.
REGISTRO="$(mktemp)"
HABITA_CASOS="$CASOS_PRUEBA" HABITA_HOY= UF_URL="${UF_URL:-http://127.0.0.1:9/uf}" DEMO_NO_ENV=1 "$PY" server.py --puerto $P >"$REGISTRO" 2>&1 & S=$!
trap 'kill $S 2>/dev/null; wait $S 2>/dev/null; rm -f "$CASOS_PRUEBA" "$CASOS_PRUEBA.tmp" "$REGISTRO"' EXIT
for _ in $(seq 1 60); do
  kill -0 $S 2>/dev/null || { echo "FALLA el servidor no arrancó:"; cat "$REGISTRO"; exit 1; }
  curl -s -o /dev/null "$U/api/comunas" && break; sleep 0.5
done
# La bandeja de la oficina exige la sesión del funcionario. El servidor de la prueba arranca sin OFICINA_CLAVE
# (modo demostración): hay una cuenta por comuna y se entra solo con el usuario.
TOKEN="$(curl -s -X POST $U/api/oficina/sesion -d '{"usuario":"funcionario.recoleta"}' | grep -o '"token": "[^"]*"' | cut -d'"' -f4)"
AUT="Authorization: Bearer $TOKEN"
ok() { if echo "$2" | grep -q "$3"; then echo "ok    $1"; else echo "FALLA $1"; F=1; fi; }
no() { if echo "$2" | grep -q "$3"; then echo "FALLA $1"; F=1; else echo "ok    $1"; fi; }
ok "comunas"  "$(curl -s $U/api/comunas)" '"Maipú"'
R="$(curl -s $U/api/salud)"
ok "salud: flujo de demo listo" "$R" '"listo": true'
ok "salud: llamados, corpus y casos" "$R" '"cargados": [1-9].*"fragmentos": [1-9].*"se_puede_guardar": true'
ok "salud: sin modelo se avisa" "$R" 'Sin llave de modelo'
ok "salud: avisa que la bandeja está en modo demostración, sin clave" "$R" 'modo demostración, sin clave: no usar con datos reales'
ok "comunas: la página sabe que no se pide clave" "$(curl -s $U/api/comunas)" '"oficina_con_clave": false'
ok "sesión: el token salió del servidor" "$TOKEN" '^[A-Za-z0-9_-]\{40,\}$'
ok "sesión: cuenta que no es de una comuna" "$(curl -s -X POST $U/api/oficina/sesion -d '{"usuario":"funcionario.atlantida"}')" 'No existe la cuenta'
MAIPU="$(curl -s -X POST $U/api/oficina/sesion -d '{"usuario":"Funcionario.Maipú"}' | grep -o '"token": "[^"]*"' | cut -d'"' -f4)"
ok "sesión: la cuenta de Maipú no lee la bandeja de Recoleta" "$(curl -s -H "Authorization: Bearer $MAIPU" "$U/api/casos?cut=13127")" 'solo puede ver los casos de su comuna'
ok "sesión: la cuenta de Maipú lee la suya" "$(curl -s -H "Authorization: Bearer $MAIPU" "$U/api/casos?cut=13119")" '"casos": \[\]'
ok "revisar por terminal" "$(HABITA_CASOS="$CASOS_PRUEBA" UF_URL=http://127.0.0.1:9/uf DEMO_NO_ENV=1 "$PY" server.py --revisar --puerto $P)" "Puerto $P *OCUPADO"
ok "puerto ocupado: mensaje claro" "$(HABITA_CASOS="$CASOS_PRUEBA" UF_URL=http://127.0.0.1:9/uf DEMO_NO_ENV=1 "$PY" server.py --puerto $P 2>&1)" "el puerto $P ya está en uso"
ok "chequeo"  "$(curl -s -X POST $U/api/chequeo -d '{"age":34,"family_size":3,"rsh_percent":40,"savings_uf":12,"savings_account_months":14,"monthly_income_uf":14,"owns_home":false,"cut":"13119"}')" 'le faltan 18 UF'
# Validación del hogar: lo imposible se rechaza en español; lo posible pero insuficiente se responde.
ok "chequeo edad negativa" "$(curl -s -X POST $U/api/chequeo -d '{"age":-5}')" 'la edad debe ser un número entero entre 1 y 120'
R="$(curl -s -X POST $U/api/chequeo -d '{"age":"abc"}')"
ok "chequeo edad con letras" "$R" 'la edad debe ser'
no "chequeo sin mensajes en inglés" "$R" 'invalid literal'
ok "chequeo ahorro imposible" "$(curl -s -X POST $U/api/chequeo -d '{"savings_uf":1000000000}')" 'el ahorro debe ser un número entre 0 y 10.000 UF'
ok "chequeo tramo inexistente" "$(curl -s -X POST $U/api/chequeo -d '{"rsh_percent":45}')" 'debe ser 40, 50, 60, 70, 80, 90 o 100'
ok "chequeo comuna desconocida" "$(curl -s -X POST $U/api/chequeo -d '{"age":34,"cut":"99999"}')" 'no tenemos datos de esa comuna'
ok "chequeo menor de edad responde" "$(curl -s -X POST $U/api/chequeo -d '{"age":17,"cut":"13119"}')" 'Edad mínima 18 años'
ok "caso con datos imposibles" "$(curl -s -X POST $U/api/casos -d '{"cut":"13127","hogar":{"age":130,"family_size":0},"contacto":{"nombre":"Prueba","telefono":"900000000"},"autoriza":true}')" 'la edad debe ser.*las personas del hogar'
ok "caso imposible no se guarda" "$(curl -s -H "$AUT" "$U/api/casos?cut=13127")" '"casos": \[\]'
# Caminos nuevos: mejorar (DS 27), rural (DS 10), terreno propio (DS 49 sitio propio) y llamados abiertos.
SEIS='{"age":34,"family_size":3,"rsh_percent":40,"savings_uf":12,"savings_account_months":14,"monthly_income_uf":14,"owns_home":false'
R="$(curl -s -X POST $U/api/chequeo -d "$SEIS}")"
ok "chequeo sin contexto: seis programas" "$R" '"total": 6'
ok "chequeo con el catálogo unificado" "$R" '"version": "rutas-4".*"id": "mejorar".*"id": "proyecto_nuevo".*"id": "diagnostico_reconstruccion"'
ok "chequeo trae llamados por ruta" "$R" '"llamados": {"sitio_familiar": \[.*"otra_vivienda": \[.*"arriendo": \[.*"mejorar": \['
no "chequeo sin contexto no evalúa mejoramiento" "$R" '"key": "ds27_\|"key": "ds10_\|"key": "ds49_sitio_propio"'
R="$(curl -s -X POST $U/api/chequeo -d '{"age":52,"family_size":3,"rsh_percent":50,"savings_uf":6,"owns_home":true,"situacion":{"necesidad":"mejorar","zona":"urbana"}}')"
ok "mejorar: sugiere la ruta mejorar" "$R" '"sugerida": "mejorar"'
ok "mejorar: cumple el DS 27" "$R" '"key": "ds27_mejoramiento", "ruta": "mejorar", "program": "[^"]*", "status": "cumple_requisitos_basicos"'
R="$(curl -s -X POST $U/api/chequeo -d '{"age":52,"family_size":3,"rsh_percent":50,"savings_uf":6,"owns_home":true,"situacion":{"necesidad":"mejorar","tipo_mejora":"ampliar","zona":"urbana"}}')"
ok "ampliar: sugiere la alternativa de ampliación, con el DS 27 evaluado en ella" "$R" '"id": "ampliacion".*"programas": \[{"key": "ds27_mejoramiento".*"sugerida": "ampliacion", "destacadas": \["ampliacion"\]'
ok "ampliar: llamados de mejoramiento en la alternativa" "$R" '"llamados": {.*"ampliacion": \['
R="$(curl -s -X POST $U/api/chequeo -d '{"age":72,"family_size":1,"rsh_percent":40,"savings_uf":0,"owns_home":true,"situacion":{"necesidad":"mejorar","zona":"rural"}}')"
ok "rural: DS 10 sin ahorro desde los 60" "$R" '"key": "ds10_mejoramiento", "ruta": "mejorar", "program": "[^"]*", "status": "cumple_requisitos_basicos"'
ok "rural: nombra la Entidad de Gestión Rural" "$R" '"zona": "rural".*Entidad de Gestión Rural'
no "rural: no evalúa el DS 27" "$R" '"key": "ds27_'
R="$(curl -s -X POST $U/api/chequeo -d "$SEIS"',"situacion":{"necesidad":"independencia","sitio_familiar":"propio","zona":"rural"}}')"
ok "terreno propio: DS 49 sitio propio y DS 10" "$R" '"key": "ds49_sitio_propio".*"key": "ds10_sitio_residente".*"sugerida": "sitio_familiar"'
ok "terreno propio: texto distinto al familiar" "$R" '"nombre": "Construir en tu terreno"'
ok "chequeo zona inventada" "$(curl -s -X POST $U/api/chequeo -d '{"age":34,"situacion":{"zona":"campo"}}')" 'valor no válido para zona'
ok "chequeo fecha de hoy mal escrita" "$(curl -s -X POST $U/api/chequeo -d '{"age":34,"hoy":"mañana"}')" 'la fecha de hoy debe tener la forma AAAA-MM-DD'
ok "llamados: lectura, orden y días" "$("$PY" motor/llamados.py)" '^ok  llamados'
ok "comuna"   "$(curl -s "$U/api/comuna?cut=13119")" '"sin_usar": 2042'
ok "pregunta" "$(curl -s -X POST $U/api/pregunta -d '{"q":"¿En cuántos años puedo vender la casa del DS49?"}')" 'plazo de cinco años'
ok "sin rut"  "$(curl -s -X POST $U/api/pregunta -d '{"q":"mi rut es 12.345.678-9"}')" 'RUT omitido'
ok "chat reglas" "$(curl -s -X POST $U/api/chat -d '{"q":"Tengo 34 años, dos hijos y 12 UF ahorradas, ¿a qué subsidio califico?","hilo":"t"}')" 'enrutar:elegibilidad'
ok "chat memoria" "$(curl -s -X POST $U/api/chat -d '{"q":"40","hilo":"t"}')" '"rsh_percent": 40'
ok "chat norma" "$(curl -s -X POST $U/api/chat -d '{"q":"¿En cuántos años puedo vender la casa del DS49?","hilo":"t"}')" 'plazo de cinco años'
ok "chat comuna" "$(curl -s -X POST $U/api/chat -d '{"q":"¿Cuántos proyectos hay en Maipú?","hilo":"t"}')" 'enrutar:comuna'
ok "panel municipal" "$(curl -s "$U/api/municipio?cut=13127")" '"comuna": "Recoleta"'
ok "catastro sintético" "$(curl -s "$U/api/catastro?cut=13131")" '"sintetico": true'
ok "catastro clasificado" "$(curl -s "$U/api/catastro?cut=13131")" '"lista": "falta_poco"'
ok "plazos: reglas y citas" "$("$PY" motor/plazos.py)" '^ok  plazos'
ok "plazo vigente" "$(curl -s -X POST $U/api/plazo -d '{"programa":"ds01","fecha":"2026-01-15","hoy":"2026-12-06"}')" '"vencimiento": "2027-10-15".*"estado": "vigente"'
ok "plazo por vencer" "$(curl -s -X POST $U/api/plazo -d '{"programa":"ds01","fecha":"2025-03-10","hoy":"2026-12-06"}')" '"dias_restantes": 4, "estado": "por_vencer"'
ok "plazo vencido" "$(curl -s -X POST $U/api/plazo -d '{"programa":"ds01","fecha":"2023-06-20","hoy":"2026-12-06"}')" '"estado": "vencido".*hasta 180 días corridos'
ok "plazo con cita" "$(curl -s -X POST $U/api/plazo -d '{"programa":"ds49","fecha":"2025-08-01"}')" 'será de 21 meses, contados desde la fecha de su emisión'
ok "plazo sin regla" "$(curl -s -X POST $U/api/plazo -d '{"programa":"ds19","fecha":"2025-08-01"}')" 'datos no válidos: El DS 19 no fija'
ok "chat seguimiento" "$(curl -s -X POST $U/api/chat -d '{"q":"Gané el DS1 en marzo de 2025, ¿cuándo se me vence?","hilo":"s"}')" '31 de diciembre de 2026.*enrutar:seguimiento'
ok "chat pide fecha" "$(curl -s -X POST $U/api/chat -d '{"q":"Me salió el DS49, ¿hasta cuándo tengo para usarlo?","hilo":"s2"}')" '¿en qué mes y año'
ok "chat recuerda programa" "$(curl -s -X POST $U/api/chat -d '{"q":"mayo de 2024","hilo":"s2"}')" '"vencimiento": "2026-02-01"'
ok "portal en la raíz" "$(curl -s $U/)" 'src/habita\|assets/habita'
ok "dirección antigua /habita lleva a la raíz" "$(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' $U/habita)" '308 .*/$'
ok "el prototipo antiguo ya no se publica" "$(curl -s -o /dev/null -w '%{http_code}' $U/municipio)" '308'
ok "api docs" "$(curl -s $U/openapi.json)" '/api/chequeo'
COD="$(curl -s -X POST $U/api/casos -d '{"cut":"13127","hogar":{"age":34,"family_size":3,"rsh_percent":40,"savings_uf":12,"savings_account_months":14,"monthly_income_uf":14,"owns_home":false},"situacion":{"necesidad":"independencia","sitio_familiar":"si","prioridad":"cuidados"},"contacto":{"nombre":"Prueba","telefono":"+56 9 0000 0000"},"autoriza":true}' | grep -o 'HAB-127-[0-9]*')"
ok "caso enviado" "$COD" '^HAB-127-[0-9]\{4\}$'
ok "caso contactado" "$(curl -s -H "$AUT" -X POST "$U/api/casos/$COD" -d '{"cut":"13127","estado":"contactado","nota":"Llamada de prueba"}')" '"estado": "contactado".*"texto": "Llamada de prueba"'
ok "caso con nota" "$(curl -s -H "$AUT" -X POST "$U/api/casos/$COD" -d '{"cut":"13127","nota":"Pide volver a llamar"}')" '"texto": "Pide volver a llamar"'
ok "estado no valido" "$(curl -s -H "$AUT" -X POST "$U/api/casos/$COD" -d '{"cut":"13127","estado":"aprobado"}')" 'el estado debe ser uno de'
ok "caso de otra comuna" "$(curl -s -H "$AUT" -X POST "$U/api/casos/$COD" -d '{"cut":"13101","nota":"x"}')" 'solo puede ver los casos de su comuna'
ok "caso sin autorizacion" "$(curl -s -X POST $U/api/casos -d '{"cut":"13127","hogar":{},"contacto":{"nombre":"Prueba","telefono":"900000000"}}')" 'falta tu autorizaci'
ok "caso sin telefono" "$(curl -s -X POST $U/api/casos -d '{"cut":"13127","hogar":{},"contacto":{"nombre":"Prueba"},"autoriza":true}')" 'debe tener entre 8 y 12'
ok "bandeja con el caso" "$(curl -s -H "$AUT" "$U/api/casos?cut=13127")" '"lista": "listo".*"telefono": "+56900000000"'
ok "bandeja de otra comuna" "$(curl -s -H "$AUT" "$U/api/casos?cut=13101")" 'solo puede ver los casos de su comuna'
ok "bandeja sin sesión" "$(curl -s "$U/api/casos?cut=13127")" 'Inicia sesión'
no "bandeja sin sesión no trae contactos" "$(curl -s "$U/api/casos?cut=13127")" '"telefono"'
ok "cabeceras de seguridad" "$(curl -s -D - -o /dev/null $U/)" "frame-ancestors 'none'"
ok "consulta sin revisar" "$(curl -s -X POST "$U/api/casos/$COD/consulta" -d '{"telefono4":"0000"}')" '"orientacion": null'
ok "consulta telefono incorrecto" "$(curl -s -X POST "$U/api/casos/$COD/consulta" -d '{"telefono4":"1234"}')" 'no encontramos un caso'
ok "orientacion sin motivo" "$(curl -s -H "$AUT" -X POST "$U/api/casos/$COD/orientacion" -d '{"cut":"13127","decision":"aprobada","ruta":"DS 49","motivo":"","siguiente_paso":"x","responsable":"Prueba"}')" 'falta el motivo'
EVAL="$(curl -s -H "$AUT" "$U/api/casos?cut=13127" | "$PY" -c 'import sys,json; print(json.load(sys.stdin)["casos"][0]["evaluacion"]["id"])')"
ORIENTACION="$("$PY" -c 'import json,sys; print(json.dumps({"cut":"13127","decision":"aprobada","ruta_id":"sitio_familiar","evaluacion_id":sys.argv[1],"revision":0,"motivo":"Revisar sitio declarado y red de cuidados","siguiente_paso":"Llamar a la oficina el lunes","responsable":"Prueba"}))' "$EVAL")"
ok "orientacion aprobada" "$(curl -s -H "$AUT" -X POST "$U/api/casos/$COD/orientacion" -d "$ORIENTACION")" '"tipo": "orientacion".*"decision": "aprobada"'
R="$(curl -s -X POST "$U/api/casos/$COD/consulta" -d '{"telefono4":"0000"}')"
ok "consulta con orientacion" "$R" '"siguiente_paso": "Llamar a la oficina el lunes"'
no "consulta sin datos de contacto" "$R" '"telefono"\|"notas"\|"Prueba"'
# Flujo municipal: antecedentes revisados y siguiente paso. Modifica el expediente: exige la sesión del funcionario.
CASO="$(curl -s -H "$AUT" "$U/api/casos?cut=13127" | "$PY" -c 'import sys,json; c=json.load(sys.stdin)["casos"][0]; t=c["trabajo"]; print(json.dumps({"cut":"13127","revision":c["revision"],"evaluacion_id":c["evaluacion"]["id"],"ruta_id":t["ruta_id"],"verificaciones":t["opciones"][t["ruta_id"]],"accion":"pedir_antecedentes","responsable":"Otra persona","asignado_a":"Oficina de Vivienda","siguiente_paso":"Lleva los documentos del terreno","motivo":"Falta revisar la propiedad"}))')"
ok "gestión sin sesión" "$(curl -s -X POST "$U/api/casos/$COD/gestion" -d "$CASO")" 'Inicia sesión'
ok "actualizar alternativas sin sesión" "$(curl -s -X POST "$U/api/casos/$COD/evaluacion" -d "$CASO")" 'Inicia sesión'
ok "gestión de otra comuna" "$(curl -s -H "$AUT" -X POST "$U/api/casos/$COD/gestion" -d "$(echo "$CASO" | sed 's/"cut": "13127"/"cut": "13101"/')")" 'solo puede ver los casos de su comuna'
R="$(curl -s -H "$AUT" -X POST "$U/api/casos/$COD/gestion" -d "$CASO")"
ok "gestión guardada: espera antecedentes y firma la sesión" "$R" '"responsable": "Funcionaria demo".*"estado": "esperando_antecedentes"'
ok "gestión repetida con revisión vieja" "$(curl -s -H "$AUT" -X POST "$U/api/casos/$COD/gestion" -d "$CASO")" 'El caso cambió'
R="$(curl -s -X POST "$U/api/casos/$COD/consulta" -d '{"telefono4":"0000"}')"
ok "consulta con el paso de la gestión" "$R" '"gestion": {"estado": "esperando_antecedentes".*"siguiente_paso": "Lleva los documentos del terreno"'
no "consulta sin evidencia interna" "$R" '"evidencia"\|"historial_gestion"\|"telefono"'
ok "render de la bandeja: expedientes nuevos y antiguos" "$("$PY" pruebas/render_bandeja.py 2>&1)" 'render de la bandeja: todo ok'
# Bandeja dañada: se aparta sin borrarla y el envío sigue funcionando; un error del servidor no queda sin registrar.
printf '{roto' > "$CASOS_PRUEBA"
ok "bandeja dañada: el envío sigue" "$(curl -s -X POST $U/api/casos -d '{"cut":"13127","hogar":{"age":34},"contacto":{"nombre":"Prueba","telefono":"900000000"},"autoriza":true}')" '"codigo": "HAB-127-'
ok "bandeja dañada: queda apartada" "$(ls "$CASOS_PRUEBA".ilegible-* 2>/dev/null)" 'ilegible-'
rm -f "$CASOS_PRUEBA".ilegible-*
no "servidor sin errores no previstos" "$(cat "$REGISTRO")" 'Traceback\|error interno en'
if [ ! -d ../../datos/vivienda ]; then echo "--    motor territorial: omitido, necesita los datos crudos (no están en este repositorio)"
elif "$PY" territorio/probar_motor.py >/dev/null 2>&1; then echo "ok    motor territorial"; else echo "FALLA motor territorial"; F=1; fi
exit ${F:-0}
