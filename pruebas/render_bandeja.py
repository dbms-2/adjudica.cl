"""Render estático de la mesa de trabajo de la oficina y de la consulta de la familia, sin navegador.

Crea expedientes ficticios en un archivo temporal (uno nuevo, con gestión y orientación, y otros dejados como los
guardaban «rutas-1», «rutas-2» y «rutas-3»), los pide por la API con la sesión del funcionario y dibuja con
react-dom/server los mismos componentes de la página (web/src/habita/bandeja.jsx y rutas.jsx). Falla si algún
expediente lanza una excepción al dibujarse o si falta un texto que debe verse.

Uso:  DEMO_NO_ENV=1 .venv/bin/python pruebas/render_bandeja.py     (necesita web/node_modules)
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TMP = tempfile.TemporaryDirectory()
os.environ.setdefault("DEMO_NO_ENV", "1")
os.environ["HABITA_CASOS"] = str(Path(TMP.name) / "casos.json")   # nunca la bandeja real
sys.path.insert(0, str(RAIZ))
from fastapi.testclient import TestClient  # noqa: E402
import server  # noqa: E402

HOGAR = {"age": 34, "family_size": 3, "rsh_percent": 40, "savings_uf": 12, "savings_account_months": 14,
         "monthly_income_uf": 14, "owns_home": False}
NUEVO_EN_4 = ("programa", "modalidades", "opcion_constructiva", "aviso_llamado", "aviso_requisitos")


def huella(e):
    return hashlib.sha256(json.dumps(e, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def envejecer(caso, version):
    """Deja el expediente como lo guardaba esa versión (ver tests/test_caminos.py)."""
    e = caso["evaluacion"]
    e.pop("id"); e.pop("destacadas"); e["version"] = version
    e["situacion"].pop("tipo_mejora"); caso["situacion"].pop("tipo_mejora", None)
    tres = version in ("rutas-1", "rutas-2")
    e["rutas"] = [r for r in e["rutas"] if r["id"] in ("sitio_familiar", "otra_vivienda", "arriendo") + (() if tres else ("mejorar",))]
    for r in e["rutas"]:
        for campo in NUEVO_EN_4:
            r.pop(campo, None)
        if tres:
            r["programas"] = [{k: v for k, v in p.items() if k not in ("key", "ruta")} for p in r["programas"]]
        if version == "rutas-1":
            r.pop("vecino")
    if tres:
        caso["programas"] = [{k: v for k, v in p.items() if k not in ("key", "ruta")} for p in caso["programas"]]
        e["situacion"].pop("zona"); caso["situacion"].pop("zona", None)
    if version == "rutas-1":
        e.pop("vecino")
    e["id"] = huella(e)


def main():
    cliente = TestClient(server.app)
    r = cliente.post("/api/oficina/sesion", json={"usuario": server.OFICINA["usuario"], "clave": server.OFICINA["clave"]})
    cliente.headers["Authorization"] = "Bearer " + r.json()["token"]

    def crear(nombre, situacion, **hogar):
        r = cliente.post("/api/casos", json={"cut": "13127", "hogar": {**HOGAR, **hogar}, "situacion": situacion, "autoriza": True,
                                             "contacto": {"nombre": nombre, "telefono": "+56900000000"}})
        assert r.status_code == 200, r.text
        return r.json()["codigo"]

    sitio = {"necesidad": "independencia", "sitio_familiar": "si", "prioridad": "cuidados", "zona": "urbana"}
    antiguos = {crear(f"Familia ficticia {v}", sitio): v for v in ("rutas-1", "rutas-2", "rutas-3")}
    guardados = server.leer_casos()
    for caso in guardados:
        envejecer(caso, antiguos[caso["codigo"]])
    server.guardar_casos(guardados)
    crear("Familia ficticia sin tipo", {"necesidad": "mejorar", "zona": "rural"}, owns_home=True)
    nuevo = crear("Familia ficticia nueva", {"necesidad": "mejorar", "tipo_mejora": "ampliar", "zona": "urbana"}, owns_home=True)

    def caso(codigo):
        return next(c for c in cliente.get("/api/casos?cut=13127").json()["casos"] if c["codigo"] == codigo)

    def gestion(codigo, accion, confirmar):
        c = caso(codigo)
        ruta = c["trabajo"]["ruta_id"]
        checks = c["trabajo"]["opciones"][ruta]
        for v in checks[:confirmar]:
            v.update(estado="confirmado", evidencia="Antecedente ficticio revisado")
        r = cliente.post(f"/api/casos/{codigo}/gestion", json={
            "cut": "13127", "revision": c["revision"], "evaluacion_id": c["evaluacion"]["id"], "ruta_id": ruta,
            "verificaciones": checks, "accion": accion, "asignado_a": "Oficina de Vivienda",
            "siguiente_paso": "Lleva a la oficina los documentos de tu vivienda.", "motivo": "Partimos por revisar tus documentos."})
        assert r.status_code == 200, r.text

    gestion(nuevo, "pedir_antecedentes", 1)
    gestion(nuevo, "orientar", 99)
    r = cliente.post(f"/api/casos/{nuevo}", json={"cut": "13127", "estado": "contactado", "nota": "Nota interna ficticia"})
    assert r.status_code == 200, r.text
    rutas3 = next(k for k, v in antiguos.items() if v == "rutas-3")
    gestion(rutas3, "solicitar_evaluacion", 1)            # la mesa de trabajo también gestiona un expediente antiguo

    bandeja = cliente.get("/api/casos?cut=13127").json()
    consultas = [cliente.post(f"/api/casos/{c['codigo']}/consulta", json={"telefono4": "0000"}).json() for c in bandeja["casos"]]
    datos = Path(TMP.name) / "datos.json"
    datos.write_text(json.dumps({"bandeja": bandeja, "consultas": consultas}, ensure_ascii=False), encoding="utf-8")
    salida = Path(TMP.name) / "render.cjs"
    web = RAIZ / "web"
    subprocess.run([str(web / "node_modules" / ".bin" / "esbuild"), str(RAIZ / "pruebas" / "render_bandeja.jsx"), "--bundle",
                    "--platform=node", "--format=cjs", "--jsx=automatic", "--log-level=warning", f"--outfile={salida}"],
                   check=True, cwd=web, env={**os.environ, "NODE_PATH": str(web / "node_modules")})
    return subprocess.run(["node", str(salida), str(datos)], cwd=web).returncode


if __name__ == "__main__":
    sys.exit(main())
