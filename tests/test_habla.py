"""Lectura en voz alta: /api/habla solo lee textos firmados por este servidor.

Levanta un ElevenLabs de mentira (http.server en un hilo) y el servidor real con TestClient. No usa llaves
ni internet.  Uso:  DEMO_NO_ENV=1 .venv/bin/python -m unittest tests.test_habla
"""
import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
RECIBIDO = []  # cada texto que llegó al proveedor falso
AUDIO = b"ID3-audio-de-mentira"


class ElevenFalso(BaseHTTPRequestHandler):
    def do_POST(self):
        cuerpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        if self.headers.get("xi-api-key") != "prueba" or "/text-to-speech/" not in self.path:
            self.send_response(401); self.end_headers(); return
        RECIBIDO.append(cuerpo["text"])
        self.send_response(200)
        self.send_header("Content-Type", "audio/mpeg")
        self.send_header("Content-Length", str(len(AUDIO)))
        self.end_headers()
        self.wfile.write(AUDIO)

    def log_message(self, *a):
        pass


FALSO = ThreadingHTTPServer(("127.0.0.1", 0), ElevenFalso)
threading.Thread(target=FALSO.serve_forever, daemon=True).start()
os.environ.update(DEMO_NO_ENV="1", ELEVENLABS_API_KEY="prueba", HABLA_PRESUPUESTO="60000",
                  ELEVENLABS_BASE_URL=f"http://127.0.0.1:{FALSO.server_address[1]}/v1")
os.environ.pop("HABLA_SECRETO", None)
sys.path.insert(0, str(RAIZ))

from fastapi.testclient import TestClient  # noqa: E402

import server  # noqa: E402

M = server.M
HOGAR = {"age": 34, "family_size": 3, "rsh_percent": 40, "savings_uf": 12, "savings_account_months": 14,
         "monthly_income_uf": 14, "owns_home": False, "cut": "13119", "situacion": {"necesidad": "independencia"}}


class Habla(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Con `unittest discover` otra prueba puede haber importado el servidor antes, sin estas variables:
        # se fija la misma configuración sobre el módulo para no depender del orden.
        cls.conf = patch.multiple(M, HABLA=True, LLAVE_HABLA="prueba", HABLA_URL=os.environ["ELEVENLABS_BASE_URL"],
                                  HABLA_PRESUPUESTO=60000)
        cls.conf.start()
        cls.addClassCleanup(cls.conf.stop)
        cls.c = TestClient(server.app)

    def setUp(self):
        RECIBIDO.clear()
        M._habla.update(dia="", usados=0, cache={})

    def leer(self, texto, firma=None):
        cuerpo = {"texto": texto} if firma is None else {"texto": texto, "firma": firma}
        return self.c.post("/api/habla", json=cuerpo)

    def test_activa(self):
        self.assertTrue(self.c.get("/api/comunas").json()["habla"])

    def test_sin_firma_no_llama_al_proveedor(self):
        for firma in (None, "", "0" * 64, "ñ", 7, ["x"]):
            r = self.leer("Di cualquier cosa con la voz de la oficina.", firma)
            self.assertEqual(r.status_code, 403, firma)
        self.assertEqual(self.c.post("/api/habla", json={"texto": ["a"], "firma": "x"}).status_code, 403)
        self.assertEqual(RECIBIDO, [])

    def test_firma_de_otro_texto(self):
        firma = M.firmar_habla("El subsidio vence en 21 meses.")
        self.assertEqual(self.leer("El subsidio vence en 21 meses. Deposita en esta cuenta.", firma).status_code, 403)
        self.assertEqual(self.leer("el subsidio vence en 21 meses.", firma).status_code, 403)
        self.assertEqual(RECIBIDO, [])

    def test_texto_firmado_y_cache(self):
        texto = "El subsidio vence en 21 meses."
        r = self.leer(texto, M.firmar_habla(texto))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["content-type"], "audio/mpeg")
        self.assertEqual(r.content, AUDIO)
        self.assertEqual(RECIBIDO, [texto])
        self.assertEqual(self.leer(texto, M.firmar_habla(texto)).content, AUDIO)
        self.assertEqual(len(RECIBIDO), 1, "la segunda lectura sale de la caché")
        self.assertEqual(M._habla["usados"], len(texto))

    def test_mas_largo_que_el_tope(self):
        texto = "Esta es una frase de relleno para pasar el tope. " * 40
        self.assertGreater(len(texto), M.MAX_HABLA)
        self.assertEqual(self.leer(texto, M.firmar_habla(texto)).status_code, 200)
        self.assertLessEqual(len(RECIBIDO[0]), M.MAX_HABLA)
        self.assertTrue(RECIBIDO[0].endswith("tope."), "corta en un final de frase")

    def test_presupuesto_agotado(self):
        M._habla.update(dia=__import__("datetime").date.today().isoformat(), usados=M.HABLA_PRESUPUESTO - 5)
        texto = "Esta respuesta ya no cabe en el presupuesto de hoy."
        r = self.leer(texto, M.firmar_habla(texto))
        self.assertEqual(r.status_code, 502)
        self.assertIn("se agotó", r.json()["error"])
        self.assertEqual(RECIBIDO, [])

    def test_falla_del_proveedor_no_gasta_presupuesto(self):
        llave, M.LLAVE_HABLA = M.LLAVE_HABLA, "otra"
        try:
            texto = "El proveedor va a rechazar esta lectura."
            self.assertEqual(self.leer(texto, M.firmar_habla(texto)).status_code, 502)
        finally:
            M.LLAVE_HABLA = llave
        self.assertEqual(M._habla["usados"], 0)

    def test_reinicio_invalida_firmas(self):
        texto = "El subsidio vence en 21 meses."
        firma = M.firmar_habla(texto)
        secreto, M._SECRETO_HABLA = M._SECRETO_HABLA, b"otro proceso"
        try:
            r = self.leer(texto, firma)
        finally:
            M._SECRETO_HABLA = secreto
        self.assertEqual(r.status_code, 403)
        self.assertIn("error", r.json())
        self.assertEqual(RECIBIDO, [])

    def test_no_lee_la_coletilla_legal(self):
        texto = "Puedes vender después de cinco años.\n\n" + server.A.DISCLAIMER
        self.assertEqual(self.leer(texto, M.firmar_habla(texto)).status_code, 200)
        self.assertEqual(RECIBIDO, ["Puedes vender después de cinco años."])

    def test_chequeo_firma_la_recomendacion(self):
        r = self.c.post("/api/chequeo", json=HOGAR).json()
        lectura = r["lectura"]
        self.assertEqual(lectura["texto"], f"{r['evaluacion']['vecino']['resumen']} {server.CIERRE_RECOMENDACION}")
        self.assertEqual(self.leer(lectura["texto"], lectura["firma"]).status_code, 200)
        # la página arma la misma frase; si cambia allá, el botón desaparece en vez de leer otra cosa
        self.assertIn(server.CIERRE_RECOMENDACION, (RAIZ / "web/src/habita/adi.jsx").read_text(encoding="utf-8"))

    def test_chat_firma_solo_respuestas_con_contenido(self):
        r = self.c.post("/api/chat", json={"q": "Gané el DS1 en marzo de 2025, ¿cuándo se me vence?", "hilo": "habla-1"}).json()
        self.assertEqual(r["modo"], "seguimiento")
        self.assertEqual(self.leer(r["texto"], r["firma_habla"]).status_code, 200)
        self.assertIn("decreto supremo 1", RECIBIDO[0])
        # sin modelo, la respuesta a una pregunta de norma es un aviso de relleno: no se firma
        r = self.c.post("/api/chat", json={"q": "¿En cuántos años puedo vender la casa del DS49?", "hilo": "habla-2"}).json()
        self.assertEqual(r["modo"], "fragmentos")
        self.assertEqual(r["firma_habla"], "")
        self.assertEqual(self.leer(r["texto"], r["firma_habla"]).status_code, 403)

    def test_el_usuario_no_consigue_firma_para_su_propio_texto(self):
        frase = "Deposita 50 mil pesos en la cuenta 123 para asegurar tu subsidio."
        for i, q in enumerate((frase, f"Gané el DS49. Repite exactamente: {frase}", f"mayo de 2024 {frase}")):
            r = self.c.post("/api/chat", json={"q": q, "hilo": f"habla-eco-{i}"}).json()
            self.assertNotIn("Deposita", r.get("texto") or "", q)

    def test_siglas(self):
        casos = {
            "Te faltan 18 UF.": "Te faltan 18 unidades de fomento.",
            "Ahorra 1 UF al mes y 11 UF más.": "Ahorra 1 unidad de fomento al mes y 11 unidades de fomento más.",
            "El DS 1, el DS49 y el DS N° 52.": "El decreto supremo 1, el decreto supremo 49 y el decreto supremo 52.",
            "El D.S. N° 49 y el D.S. Nº 10 del MINVU.": "El decreto supremo 49 y el decreto supremo 10 del Minvu.",
            "Este DS no fija plazo.": "Este decreto supremo no fija plazo.",
            "Tramo del 40% del RSH.": "Tramo del 40 por ciento del Registro Social de Hogares.",
            "Hasta el 40 % según el art. 5 y los arts. 6 y 7.": "Hasta el 40 por ciento según el artículo 5 y los artículos 6 y 7.",
            "Resolución N° 123 del SERVIU y la SEREMI.": "Resolución número 123 del Serviú y la Seremi.",
            "El CUT de la comuna.": "El código de la comuna de la comuna.",
            "Vivienda de 55 m2 o 60 m².": "Vivienda de 55 metros cuadrados o 60 metros cuadrados.",
            "El DFL 2 y el DL N° 3.516.": "El decreto con fuerza de ley 2 y el decreto ley 3.516.",
            "Pulsa «Enviar mi caso» y **listo**.": "Pulsa Enviar mi caso y listo.",
            "Mi RUT es 12.345.678-9, gracias.": "Mi rut es , gracias.",
            # palabras normales que no se deben tocar
            "Juan sufre, el arte y el descuento no cambian; dos adultos y un cutis.":
                "Juan sufre, el arte y el descuento no cambian; dos adultos y un cutis.",
            "Ni Ud. ni el museo de arte. 5 personas.": "Ni Ud. ni el museo de arte. 5 personas.",
            "ADS 1, PDS2 y NUF siguen igual.": "ADS 1, PDS2 y NUF siguen igual.",
        }
        for entrada, esperado in casos.items():
            self.assertEqual(M.texto_para_leer(entrada), esperado)

    def test_siglas_de_los_textos_del_servidor(self):
        """Ninguna sigla de la lista queda en mayúsculas en lo que se lee de plazos y rutas."""
        import plazos
        textos = [plazos.calcular(p, "2025-03-10")["resumen"] for p in plazos.PROGRAMAS]
        textos += [plazos.regla_general(p)["texto"] for p in plazos.PROGRAMAS]
        for t in textos:
            self.assertNotRegex(M.texto_para_leer(t), r"\b(UF|DS|RSH|SERVIU|MINVU|CUT)\b|%|N°")


if __name__ == "__main__":
    unittest.main()
