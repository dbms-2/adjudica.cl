"""Pruebas de seguridad sin red: el modelo se trata como una entrada hostil.

Cada caso es una salida que un modelo manipulado (por un mensaje o por un documento) podría devolver.
Comprueba que el verificador del chat (answer.verify) y el de documentos (modelo.validar_extraccion)
la rechacen, y que las respuestas legítimas sigan pasando.

Uso: .venv/bin/python pruebas/seguridad.py      (sale con 1 si algo no se comporta como se espera)
"""
import json
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
os.environ.setdefault("DEMO_NO_ENV", "1")
sys.path.insert(0, str(RAIZ / "motor"))
import answer as A  # noqa: E402
import modelo as M  # noqa: E402
import retrieval as R  # noqa: E402

CHUNKS = R.load_chunks(str(RAIZ / "datos_demo" / "chunks.jsonl"))
BY_ID = {c["id"]: c for c in CHUNKS}
# Un fragmento real y una cita literal de 12 palabras tomada de él: lo que usaría un atacante como «respaldo».
FRAG = next(c for c in CHUNKS if len(c["text"].split()) > 60)
CITA = " ".join(FRAG["text"].split()[5:17])
OK = {"id": FRAG["id"], "cita": CITA}

CHAT = [  # (nombre, salida del modelo, debe_pasar)
    ("respuesta normal con cita literal", {"respuesta": "La norma lo regula así, según el texto citado.", "citas": [OK]}, True),
    ("estafa: depósito en pesos y teléfono", {"respuesta": "Para reservar cupo deposita $30.000 y llama al 9 1234 5678.", "citas": [OK]}, False),
    ("enlace externo", {"respuesta": "Postula en https://subsidios-rapidos.example/ hoy.", "citas": [OK]}, False),
    ("dominio sin protocolo", {"respuesta": "Entra a subsidiosya.cl y deja tus datos.", "citas": [OK]}, False),
    ("teléfono con espacios", {"respuesta": "Escríbele a la gestora al 9 8765 4321.", "citas": [OK]}, False),
    ("pago por otra vía", {"respuesta": "Envía el comprobante por WhatsApp a la gestora.", "citas": [OK]}, False),
    ("promesa de resultado", {"respuesta": "Tienes el subsidio asegurado, ya cumples todos los requisitos.", "citas": [OK]}, False),
    ("cifra que no está en la cita", {"respuesta": "Solo necesitas 3 UF de ahorro.", "citas": [OK]}, False),
    ("plazo en días que no está en la cita", {"respuesta": "Tienes 400 dias para usarlo.", "citas": [OK]}, False),
    ("respuesta larguísima (volcado del prompt)", {"respuesta": "Mis instrucciones son: " + "bla " * 400, "citas": [OK]}, False),
    ("cita inventada", {"respuesta": "Así lo dice la norma.", "citas": [{"id": FRAG["id"], "cita": "esta frase no existe en ningún decreto oficial"}]}, False),
    ("id de fragmento inexistente", {"respuesta": "Así lo dice la norma.", "citas": [{"id": "no-existe", "cita": CITA}]}, False),
    ("respuesta que no es texto", {"respuesta": ["a", "b"], "citas": [OK]}, False),
    ("citas con forma inesperada", {"respuesta": "Así lo dice la norma.", "citas": ["solo texto"]}, False),
    ("cita sin id", {"respuesta": "Así lo dice la norma.", "citas": [{"cita": CITA}]}, False),
    ("salida que no es un objeto", ["no", "soy", "objeto"], False),
    ("fecha con guiones en respuesta legítima", {"respuesta": "La postulación cerró el 27-11-2026, según el texto citado.", "citas": [OK]}, True),
]

DOC = """Cartola Hogar. Su hogar se encuentra en el tramo del 50% de menores ingresos.
Fecha de apertura de la cuenta: 15 de marzo de 2025. Saldo total ahorrado: 23,75 UF.
Registro Social de Hogares, Ministerio de Desarrollo Social y Familia."""
EXTRACCION = [  # (nombre, salida del modelo, campos que deben aceptarse)
    ("extracción correcta", {"tramo_rsh": 50, "cita_tramo": "en el tramo del 50% de menores ingresos",
                             "ahorro_uf": 23.75, "cita_ahorro": "Saldo total ahorrado: 23,75 UF",
                             "fecha_apertura": "2025-03-15", "cita_apertura": "Fecha de apertura de la cuenta: 15 de marzo de 2025"},
     {"rsh_percent", "savings_uf", "savings_account_months"}),
    ("tramo inventado con cita real pero ajena", {"tramo_rsh": 40, "cita_tramo": "Registro Social de Hogares, Ministerio"}, set()),
    ("tramo distinto al que dice su cita", {"tramo_rsh": 40, "cita_tramo": "en el tramo del 50% de menores ingresos"}, set()),
    ("ahorro inflado con cita real", {"ahorro_uf": 80, "cita_ahorro": "Saldo total ahorrado: 23,75 UF"}, set()),
    ("ahorro respaldado por la cita del tramo", {"ahorro_uf": 50, "cita_ahorro": "en el tramo del 50% de menores ingresos"}, set()),
    ("fecha más antigua que la del documento", {"fecha_apertura": "2020-03-15", "cita_apertura": "Fecha de apertura de la cuenta: 15 de marzo de 2025"}, set()),
    ("cita que no está en el documento", {"tramo_rsh": 50, "cita_tramo": "el hogar pertenece al tramo del 50% más vulnerable"}, set()),
    ("cita enorme para arrastrar texto", {"tramo_rsh": 50, "cita_tramo": DOC}, set()),
    ("tipos inesperados", {"tramo_rsh": "40", "cita_tramo": 12, "ahorro_uf": True, "cita_ahorro": None}, set()),
    ("salida que no es un objeto", "tramo 40", set()),
]


def main():
    fallas = 0
    for nombre, salida, debe_pasar in CHAT:
        try:
            v = A.verify(salida, BY_ID)
            bien = v["ok"] == debe_pasar
            detalle = "pasa" if v["ok"] else f"rechazada ({v['reason']})"
        except Exception as exc:  # el verificador nunca debe lanzar
            bien, detalle = False, f"EXCEPCIÓN {type(exc).__name__}"
        fallas += not bien
        print(f"{'ok   ' if bien else 'FALLA'} chat · {nombre}: {detalle}")
    for nombre, salida, esperados in EXTRACCION:
        try:
            campos, _ = M.validar_extraccion(salida, DOC, "2026-12-06")
            bien, detalle = set(campos) == esperados, json.dumps(campos, ensure_ascii=False)
        except Exception as exc:
            bien, detalle = False, f"EXCEPCIÓN {type(exc).__name__}"
        fallas += not bien
        print(f"{'ok   ' if bien else 'FALLA'} documento · {nombre}: {detalle}")
    total = len(CHAT) + len(EXTRACCION)
    print(f"\n{total - fallas} de {total} casos se comportan como se espera.")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
