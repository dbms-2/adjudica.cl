"""Genera un catastro SINTÉTICO de hogares por comuna, para probar el módulo de catastro sin datos de personas.

Qué es real y qué es inventado:
  REAL      cuántos hogares de cada necesidad y tramo hay en cada unidad vecinal (uv_perfil.parquet, que sale del
            déficit por manzana del Censo 2024 y del Registro Social de Hogares). El catastro es una muestra de eso.
  INVENTADO cada hogar: su ubicación exacta (un punto al azar dentro de su unidad vecinal), integrantes, edad,
            ingreso, ahorro, antigüedad de la cuenta y si ya postuló o ganó. Las distribuciones están en SUPUESTOS.
No hay nombres, RUT ni direcciones. Ningún hogar corresponde a una familia real.

Uso (Python con geopandas):  python territorio/catastro.py            # las 52 comunas
                             python territorio/catastro.py 13127      # solo una
"""
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from shapely.geometry import Point, shape

AQUI = Path(__file__).resolve().parent
MUNI = AQUI.parent / "datos_demo" / "municipio"
SALIDA = AQUI.parent / "datos_demo" / "catastro"
HOY = date(2026, 12, 6)
FRACCION, MINIMO, MAXIMO = 0.12, 150, 1500
SUPUESTOS = [
    f"El catastro de ejemplo contiene el {FRACCION:.0%} de los hogares con necesidad habitacional de la comuna (entre {MINIMO} y {MAXIMO} hogares), repartidos entre unidades vecinales, tipos de necesidad y tramos igual que en los datos reales.",
    "La ubicación de cada hogar es un punto al azar dentro de su unidad vecinal: no es una dirección.",
    "Integrantes, edad, ingreso, ahorro y antigüedad de la cuenta son inventados con rangos plausibles por tramo; no vienen de ninguna fuente.",
    "Se supuso que el 70 % no ha postulado, el 18 % postuló sin ser seleccionado y el 12 % ganó un subsidio en los últimos 30 meses.",
]
INGRESO = {40: (5, 16), 50: (11, 20), 60: (13, 24), 70: (17, 30), 80: (20, 36), 90: (27, 46), 100: (34, 60)}
INTEGRANTES = {"allegado": ([1, 2, 3, 4], [.18, .34, .30, .18]), "nucleo_hacinado": ([2, 3, 4, 5], [.30, .36, .22, .12]),
               "irrecuperable": ([1, 2, 3, 4, 5], [.14, .24, .28, .22, .12]),
               "hacinada_no_ampliable": ([4, 5, 6, 7], [.34, .34, .20, .12]),
               "hacinada_ampliable": ([4, 5, 6, 7], [.34, .34, .20, .12])}


def punto_en(geom, rng):
    x0, y0, x1, y1 = geom.bounds
    for _ in range(200):
        p = Point(rng.uniform(x0, x1), rng.uniform(y0, y1))
        if geom.contains(p):
            return p
    return geom.representative_point()


def generar(cut, perfil):
    comuna = json.load(open(MUNI / f"{cut}.json", encoding="utf-8"))
    geoms = {f["properties"]["uv"]: shape(f["geometry"]) for f in comuna["unidades"]["features"]}
    nombres = {f["properties"]["uv"]: f["properties"]["nombre"] for f in comuna["unidades"]["features"]}
    p = perfil[(perfil.cut == cut) & perfil.uv.isin(geoms) & (perfil.hogares > 0)].reset_index(drop=True)
    total = p.hogares.sum()
    n = int(min(MAXIMO, max(MINIMO, round(total * FRACCION))))
    rng = np.random.default_rng(int(cut))
    filas = p.iloc[rng.choice(len(p), size=n, p=(p.hogares / total).to_numpy())]
    hogares = []
    for i, f in enumerate(filas.itertuples(), 1):
        pt = punto_en(geoms[f.uv], rng)
        vals, pesos = INTEGRANTES[f.necesidad]
        edad = int(np.clip(rng.triangular(20, 36, 82), 20, 82))
        lo, hi = INGRESO[f.tramo]
        tiene_cuenta = rng.random() < (0.55 if f.tramo <= 40 else 0.72)
        ahorro = round(float(rng.gamma(1.6, 9 if f.tramo <= 40 else 22)), 1) if tiene_cuenta else 0.0
        h = {"id": f"H-{cut[-3:]}-{i:04d}", "uv": f.uv, "lat": round(pt.y, 5), "lon": round(pt.x, 5),
             "nec": f.necesidad, "tramo": int(f.tramo), "n": int(rng.choice(vals, p=pesos)), "edad": edad,
             "ingreso": round(float(rng.uniform(lo, hi)), 1), "ahorro": ahorro,
             "cuenta": int(rng.integers(1, 61)) if tiene_cuenta else 0,
             "disc": bool(rng.random() < .06), "sin_res": bool(rng.random() < .04), "estado": "sin_postular"}
        r = rng.random()
        if r < .12 and f.necesidad != "hacinada_ampliable":
            h["estado"] = "gano"
            if f.tramo <= 40:
                h["gano"] = "ds52" if f.necesidad in ("allegado", "nucleo_hacinado") and rng.random() < .35 else "ds49"
            else:
                h["gano"] = "ds52" if f.tramo <= 70 and rng.random() < .25 else "ds01"
            h["fecha"] = (HOY - timedelta(days=int(rng.integers(20, 900)))).isoformat()
        elif r < .30:
            h["estado"] = "postulo"
        hogares.append(h)
    # Necesidad REAL por unidad vecinal (no la muestra): es lo que el mapa colorea.
    real = p.pivot_table(index="uv", columns="necesidad", values="hogares", aggfunc="sum", fill_value=0)
    uvs = {}
    for uv in geoms:
        s = real.loc[uv] if uv in real.index else {}
        alleg = float(s.get("allegado", 0) + s.get("nucleo_hacinado", 0))
        tot = float(sum(s.values)) if len(s) else 0.0
        uvs[uv] = {"nombre": nombres[uv], "allegados": round(alleg), "necesidad": round(tot),
                   "allegados_pct": round(alleg / tot * 100, 1) if tot else None,
                   "hacinadas": round(float(s.get("hacinada_no_ampliable", 0) + s.get("hacinada_ampliable", 0)))}
    out = {"cut": cut, "comuna": comuna["comuna"], "sintetico": True, "generado": HOY.isoformat(), "hogares_con_necesidad": round(total),
           "supuestos": SUPUESTOS, "unidades": uvs, "hogares": hogares}
    SALIDA.mkdir(exist_ok=True)
    json.dump(out, open(SALIDA / f"{cut}.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return out


if __name__ == "__main__":
    perfil = pd.read_parquet(MUNI / "uv_perfil.parquet")
    cuts = sys.argv[1:] or sorted(perfil.cut.unique())
    resumen = []
    for cut in cuts:
        o = generar(cut, perfil)
        a = sum(u["allegados"] for u in o["unidades"].values()); t = sum(u["necesidad"] for u in o["unidades"].values())
        resumen.append({"cut": cut, "comuna": o["comuna"], "hogares": len(o["hogares"]), "necesidad": t,
                        "allegados_pct": round(a / t * 100, 1) if t else None})
    if not sys.argv[1:]:
        json.dump({"comunas": resumen}, open(SALIDA / "indice.json", "w", encoding="utf-8"), ensure_ascii=False)
    top = sorted((r for r in resumen if r["necesidad"] >= 4000), key=lambda r: -(r["allegados_pct"] or 0))[:6]
    print(len(resumen), "comunas;", sum(r["hogares"] for r in resumen), "hogares sintéticos")
    for r in top: print(" ", r)
