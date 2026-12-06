"""Servidor MCP probado como lo usa un agente: proceso aparte, protocolo MCP por stdio y casos en un archivo temporal."""
import asyncio
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

RAIZ = Path(__file__).resolve().parent.parent
MARIA = {"edad": 34, "personas": 3, "tramo_rsh": 40, "ahorro_uf": 12, "meses_cuenta": 14,
         "ingreso_mensual_uf": 14, "tiene_vivienda": False}


class McpTest(unittest.TestCase):
    def test_un_agente_recorre_el_flujo_completo(self):
        asyncio.run(self.recorrer())

    async def recorrer(self):
        with tempfile.TemporaryDirectory() as tmp:
            env = {**os.environ, "DEMO_NO_ENV": "1", "HABITA_CASOS": str(Path(tmp) / "casos.json")}
            env.pop("ADJUDICA_URL", None)
            servidor = StdioServerParameters(command=sys.executable, args=[str(RAIZ / "mcp_server.py")], env=env)
            with open(Path(tmp) / "stderr.txt", "w", encoding="utf-8") as errlog:
                async with stdio_client(servidor, errlog=errlog) as (leer, escribir):
                    async with ClientSession(leer, escribir) as s:
                        await s.initialize()
                        await self.revisar(s)

    async def llamar(self, s, nombre, argumentos, error=False):
        r = await s.call_tool(nombre, argumentos)
        self.assertEqual(r.isError, error, r.content[0].text)
        return r.content[0].text if error else json.loads(r.content[0].text)

    async def revisar(self, s):
        herramientas = {t.name: t for t in (await s.list_tools()).tools}
        self.assertEqual(set(herramientas), {"revisar_requisitos_hogar", "datos_vivienda_comuna", "buscar_en_normativa",
                                             "calcular_vencimiento_subsidio", "consultar_caso", "enviar_caso_a_oficina"})
        self.assertTrue(herramientas["revisar_requisitos_hogar"].annotations.readOnlyHint)
        self.assertFalse(herramientas["enviar_caso_a_oficina"].annotations.readOnlyHint)

        r = await self.llamar(s, "revisar_requisitos_hogar", {**MARIA, "necesidad": "independencia",
                                                              "sitio_familiar": "si", "prioridad": "cuidados", "comuna": "recoleta"})
        self.assertIn("DS 49, compra de vivienda de hasta 950 UF (llamado individual)", r["cumple_lo_basico_en"])
        self.assertEqual(r["segun_su_necesidad"]["primera_a_revisar"], "sitio_familiar")
        self.assertIn("ni adjudica un subsidio", r["aviso"])
        sin_datos = await self.llamar(s, "revisar_requisitos_hogar", {})
        self.assertTrue(all(p["estado"] == "falta un dato" for p in sin_datos["programas"]))

        comuna = await self.llamar(s, "datos_vivienda_comuna", {"comuna": "Penalolen"})
        self.assertEqual((comuna["cut"], comuna["comuna"]), ("13122", "Peñalolén"))
        self.assertIn("Recoleta", await self.llamar(s, "datos_vivienda_comuna", {"comuna": "Viña del Mar"}, error=True))

        norma = await self.llamar(s, "buscar_en_normativa", {"pregunta": "¿Puedo vender la casa del DS 49?"})
        self.assertTrue(norma["pasajes_oficiales"][0]["enlace"].startswith("https://"))

        plazo = await self.llamar(s, "calcular_vencimiento_subsidio", {"programa": "ds01", "fecha_certificado": "2025-03-10"})
        self.assertEqual(plazo["vencimiento"], "2026-12-10")

        self.assertIn("autoriza", await self.llamar(s, "enviar_caso_a_oficina", {
            "comuna": "Recoleta", "nombre": "Familia ficticia", "telefono": "900000000", "autoriza_contacto": False}, error=True))
        caso = await self.llamar(s, "enviar_caso_a_oficina", {
            "comuna": "Recoleta", "nombre": "Familia ficticia", "telefono": "900000000", "autoriza_contacto": True,
            **MARIA, "necesidad": "independencia", "sitio_familiar": "si", "prioridad": "cuidados"})
        self.assertRegex(caso["codigo"], r"^HAB-127-\d{4}$")

        visto = await self.llamar(s, "consultar_caso", {"codigo": caso["codigo"].lower(), "ultimos4_telefono": "0000"})
        self.assertEqual(visto["codigo"], caso["codigo"])
        self.assertEqual(visto["diagnostico_preliminar"]["primera_a_revisar"], "sitio_familiar")
        self.assertNotIn("900000000", json.dumps(visto))  # la familia no ve contactos ni notas internas
        self.assertIn("no encontramos", await self.llamar(
            s, "consultar_caso", {"codigo": caso["codigo"], "ultimos4_telefono": "1234"}, error=True))


if __name__ == "__main__":
    unittest.main()
