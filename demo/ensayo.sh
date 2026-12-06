#!/bin/sh
# Ensayo general aislado: levanta un servidor de prueba, corre demo/flujo.py con las tres familias y lo apaga.
# No toca la bandeja real (usa un archivo temporal) y termina con código distinto de 0 si algo falla.
#
#   demo/ensayo.sh                       con las llaves del .env si existen (como en la demo)
#   SIN_MODELO=1 demo/ensayo.sh          plan B: sin modelo
#   SIN_RED=1 demo/ensayo.sh             plan B: sin modelo y sin red hacia el proveedor de la UF
#   HOY=2026-12-06 demo/ensayo.sh        fija la fecha de la demo (por defecto: la fecha real)
#   P=8990 demo/ensayo.sh                otro puerto (por defecto 8990)
cd "$(dirname "$0")/.." || exit 1
PY="${PY:-.venv/bin/python}"; P="${P:-8990}"; U="http://127.0.0.1:$P"
[ -x "$PY" ] || { echo "Falta el entorno de Python: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt"; exit 1; }
if curl -s -o /dev/null --max-time 2 "$U/api/comunas"; then
  echo "El puerto $P ya está en uso: ciérralo o elige otro con P=8991 demo/ensayo.sh"; exit 1
fi
[ -n "$SIN_RED" ] && SIN_MODELO=1 && export UF_URL="http://127.0.0.1:9/uf"
[ -n "$SIN_MODELO" ] && export DEMO_NO_ENV=1 && unset MISTRAL_API_KEY LLM_API_KEY INKLING_API_KEY VELUM_API_KEY ELEVENLABS_API_KEY
[ -n "$HOY" ] && export HABITA_HOY="$HOY"
TMP="$(mktemp -d)"; export HABITA_CASOS="$TMP/casos.json"
"$PY" server.py --puerto "$P" >"$TMP/servidor.log" 2>&1 & S=$!
trap 'kill $S 2>/dev/null; wait $S 2>/dev/null; rm -rf "$TMP"' EXIT
T0=$(date +%s)
for _ in $(seq 1 60); do
  kill -0 $S 2>/dev/null || { echo "El servidor no arrancó:"; cat "$TMP/servidor.log"; exit 1; }
  curl -s -o /dev/null "$U/api/comunas" && break; sleep 0.5
done
echo "Servidor de ensayo en $U (arrancó en ~$(( $(date +%s) - T0 )) s; bandeja temporal)"
"$PY" demo/flujo.py --url "$U" "$@"; R=$?
if grep -q "Traceback\|error interno en" "$TMP/servidor.log"; then echo "FALLA: el servidor registró un error durante el ensayo:"; grep -A3 "Traceback\|error interno en" "$TMP/servidor.log" | tail -8; R=1; fi
exit $R
