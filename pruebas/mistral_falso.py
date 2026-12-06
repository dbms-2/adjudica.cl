"""Mistral de mentira para probar la integración sin llave ni internet.

Responde /v1/ocr y /v1/chat/completions con la misma forma que la API real, y deja en `ULTIMO` lo que recibió
para poder comprobar qué sale del servidor (por ejemplo, que el RUT no llegue al modelo de chat).

Uso:  .venv/bin/python pruebas/mistral_falso.py 8950
      MISTRAL_API_KEY=prueba LLM_BASE_URL=http://127.0.0.1:8950/v1 .venv/bin/python server.py --puerto 8951
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CARTOLA = """# Cartola Hogar - Registro Social de Hogares
Jefa de hogar: PERSONA DE PRUEBA, RUN 12.345.678-9
Su hogar se encuentra en el tramo del 40% de menores ingresos o mayor vulnerabilidad.

# Cuenta de ahorro para la vivienda
Fecha de apertura de la cuenta: 2025-10-06
Saldo total ahorrado: 12,5 UF al cierre del periodo."""
ULTIMO = {}


class Falso(BaseHTTPRequestHandler):
    def do_GET(self):
        self._json(ULTIMO)

    def do_POST(self):
        cuerpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        if self.headers.get("Authorization") != "Bearer prueba":
            return self._json({"message": "Unauthorized"}, 401)
        if self.path == "/v1/ocr":
            d = cuerpo["document"]
            ULTIMO["ocr"] = {"model": cuerpo["model"], "type": d["type"], "inicio": d[d["type"]][:40]}
            ULTIMO["ocr"]["con_esquema"] = "document_annotation_format" in cuerpo
            anotacion = {"tipo": "cartola_rsh", "tramo_rsh": 40, "cita_tramo": "tramo del 40% de menores ingresos",
                         "ahorro_uf": 12.5, "cita_ahorro": "Saldo total ahorrado: 12,5 UF",
                         "fecha_apertura": "2025-10-06", "cita_apertura": "esta frase no existe en el documento"}
            return self._json({"pages": [{"index": 0, "markdown": CARTOLA}], "model": cuerpo["model"],
                               "document_annotation": json.dumps(anotacion, ensure_ascii=False),
                               "usage_info": {"pages_processed": 1}})
        sistema, usuario = cuerpo["messages"][0]["content"], cuerpo["messages"][1]["content"]
        ULTIMO["chat"] = {"model": cuerpo["model"], "response_format": cuerpo.get("response_format"),
                          "sistema_inicio": sistema[:60], "usuario": usuario[:400]}
        if "transcripción de un documento" in sistema:
            salida = {"tipo": "cartola_rsh", "tramo_rsh": 40, "cita_tramo": "tramo del 40% de menores ingresos",
                      "ahorro_uf": 12.5, "cita_ahorro": "Saldo total ahorrado: 12,5 UF",
                      "fecha_apertura": "2025-10-06", "cita_apertura": "esta frase no existe en el documento"}
        else:
            salida = {"respuesta": "", "citas": [], "sin_respaldo": True}
        self._json({"choices": [{"message": {"role": "assistant", "content": json.dumps(salida, ensure_ascii=False)}}]})

    def _json(self, obj, estado=200):
        datos = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(estado)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(datos)))
        self.end_headers()
        self.wfile.write(datos)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8950), Falso).serve_forever()
