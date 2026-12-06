"""Llamados abiertos hoy, por ruta. Los datos viven en datos_demo/llamados.json y se leen en cada consulta.

Cada llamado: {"id", "programa_key" (clave de rules.PROGRAMS o null), "ruta" (id de ruta), "nombre",
"abre" ("AAAA-MM-DD" o null si no se conoce: se toma como ya abierto), "cierra" ("AAAA-MM-DD"),
"alcance" (regiones o a quién aplica), "url", "consultada" ("AAAA-MM-DD"), "nota"}.

Un llamado está abierto si abre ≤ hoy ≤ cierra. Si el archivo no existe o está dañado no hay llamados:
el diagnóstico sigue funcionando. Una entrada mal escrita se descarta sola, sin botar las demás.
Esto va fuera de `evaluacion` a propósito: cambia con el calendario y no debe alterar su `id`.
"""
import json
import os
from datetime import date
from pathlib import Path

ARCHIVO = Path(os.environ.get("HABITA_LLAMADOS") or Path(__file__).resolve().parent.parent / "datos_demo" / "llamados.json")
CAMPOS_SALIDA = ("nombre", "cierra", "alcance", "url", "consultada", "nota", "programa_key")


def fecha(valor):
    """date desde "AAAA-MM-DD" (o desde un date); None si no es una fecha."""
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(valor) if isinstance(valor, str) else None
    except ValueError:
        return None


def leer(archivo=None):
    """Llamados bien formados del archivo; lista vacía si falta, no es JSON o no es una lista."""
    try:
        crudo = json.loads(Path(archivo or ARCHIVO).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(crudo, list):
        return []
    validos = []
    for x in crudo:
        if not isinstance(x, dict) or not isinstance(x.get("nombre"), str) or not isinstance(x.get("ruta"), str):
            continue
        if fecha(x.get("cierra")) is None or (x.get("abre") is not None and fecha(x["abre"]) is None):
            continue
        validos.append(x)
    return validos


def abiertos(hoy=None, rutas=(), archivo=None, zona=None, grupos=True):
    """{ruta_id: [llamados abiertos hoy, del que cierra antes al que cierra después]}.
    Cada id de `rutas` aparece siempre, con lista vacía si no tiene llamados. `hoy` se fija en las pruebas.
    Con `zona` ("rural" o "urbana") se omiten los llamados marcados para la otra zona; con `grupos=False`,
    los marcados `solo_grupos` (cortes para comités con proyecto ya armado: no sirven a quien parte solo)."""
    dia = fecha(hoy) or date.today()
    salida = {r: [] for r in rutas}
    for x in sorted(leer(archivo), key=lambda x: (x["cierra"], x["nombre"])):
        abre, cierra = fecha(x.get("abre")), fecha(x["cierra"])
        if x.get("zona") and zona and x["zona"] != zona:
            continue
        if x.get("solo_grupos") and not grupos:
            continue
        if (abre is None or abre <= dia) and dia <= cierra:
            item = {c: x.get(c) for c in CAMPOS_SALIDA}
            item["dias"] = (cierra - dia).days   # días que faltan para el cierre; 0 = cierra hoy
            salida.setdefault(x["ruta"], []).append(item)
    return salida


if __name__ == "__main__":
    # Autoprueba con fechas fijas (la usa probar.sh) y, después, lo que hay abierto hoy en el archivo real.
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        prueba = Path(tmp) / "llamados.json"
        assert abiertos("2026-12-06", ("mejorar",), prueba) == {"mejorar": []}, "archivo ausente"
        prueba.write_text("{dañado", encoding="utf-8")
        assert abiertos("2026-12-06", ("mejorar",), prueba) == {"mejorar": []}, "archivo dañado"
        prueba.write_text(json.dumps([
            {"nombre": "B", "ruta": "mejorar", "abre": "2026-11-09", "cierra": "2026-12-15"},
            {"nombre": "A", "ruta": "mejorar", "abre": None, "cierra": "2026-12-06"},
            {"nombre": "cerrado", "ruta": "mejorar", "abre": "2026-01-01", "cierra": "2026-12-05"},
            {"nombre": "futuro", "ruta": "mejorar", "abre": "2026-12-07", "cierra": "2026-12-31"}]), encoding="utf-8")
        r = abiertos("2026-12-06", ("mejorar", "arriendo"), prueba)
        assert [(x["nombre"], x["dias"]) for x in r["mejorar"]] == [("A", 0), ("B", 9)] and r["arriendo"] == [], r
    print("ok  llamados: archivo ausente o dañado, abierto, cerrado, aún no abre, orden y días")
    hoy = abiertos()
    print(f"    {ARCHIVO.name}: {len(leer())} llamados cargados, {sum(len(v) for v in hoy.values())} abiertos hoy ({date.today()})")
    for ruta, lista in hoy.items():
        for x in lista:
            print(f"    {ruta:15s} cierra {x['cierra']} (faltan {x['dias']} días)  {x['nombre']}")
