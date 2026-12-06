"""Separa de datos/vivienda solo lo que usa la demo y lo deja en datos_demo/ (liviano, apto para git).

Uso: python preparar_datos.py
"""
import csv
import json
import shutil
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
EST = RAIZ / "datos" / "vivienda" / "estadisticas"
OUT = AQUI / "datos_demo"


def leer(ruta):
    return list(csv.DictReader(open(ruta, encoding="utf-8-sig")))


def num(v):
    try:
        f = float(v)
        return int(f) if f == int(f) else round(f, 1)
    except (TypeError, ValueError):
        return None


def main():
    OUT.mkdir(exist_ok=True)
    # 1. Corpus del asistente: decretos por artículo y fichas de ChileAtiende
    shutil.copy(AQUI.parent / "vivienda-rag" / "chunks.jsonl", OUT / "chunks.jsonl")

    # 2. Indicadores por comuna de la RM
    campos = {
        "hogares": "hogares_censo", "deficit": "deficit_cuantitativo", "deficit_pct": "i1_deficit_pct_hogares",
        "ds1_postulantes": "ds01_postulantes_2021_2025", "ds1_seleccionados": "ds01_selec_2021_2025",
        "ds1_seleccion_pct": "i4_ds01_tasa_seleccion_2021_2025_pct",
        "ds1_pago_pct": "i5_ds01_tasa_pago_cohortes_2015_2020_pct",
        "ds1_renuncia_pct": "i5b_ds01_tasa_renuncia_cohortes_2015_2020_pct",
        "ds52_seleccionados": "ds52_selec_2019_2023", "ds52_uso_pct": "i6_ds52_tasa_uso_cohortes_2019_2023_pct",
        "ds49_beneficiarios_2021_2025": "ds49_benef_2021_2025", "sin_usar": "i8_subsidios_sin_usar_estimados",
        "campamentos": "campamentos_2026",
    }
    comunas = {}
    for r in leer(EST / "derivados" / "indicadores_vivienda_rm_comunal.csv"):
        comunas[r["cut"]] = {"cut": r["cut"], "comuna": r["comuna"], **{k: num(r[v]) for k, v in campos.items()}}

    # 3. Proyectos con subsidio en cada comuna (lo que el asistente del MINVU dijo no tener)
    proyectos = []
    for r in leer(EST / "minvu_geoide" / "ds19_proyectos.csv"):
        if r["CUT_REGION"] == "13":
            proyectos.append({"cut": r["CUT_COMUNA"], "programa": "DS 19", "nombre": r["NOM_PROY"].title(),
                              "anio": num(r["AGNO_DECLA"]), "estado": r["ULT_EST_OB"], "tipo": r["TIP_VIV"],
                              "viviendas": num(r["N_VIV"]), "lat": num6(r["lat"]), "lon": num6(r["lon"])})
    for r in leer(EST / "minvu_geoide" / "ds49_proyectos.csv"):
        if r["CUT_REGION"] == "13":
            proyectos.append({"cut": r["CUT_COMUNA"], "programa": "DS 49", "nombre": r["NOM_PROY"].title(),
                              "anio": num(r["AGNO_DECLA"]), "estado": r["ULT_EST_OB"], "tipo": r["TIPOLOGIA"],
                              "viviendas": num(r["N_VIV"]), "lat": num6(r["lat"]), "lon": num6(r["lon"])})

    # 4. Oficinas del SERVIU en la RM
    oficinas = [{"tipo": r["TIPO"].title(), "cut": r["CUT"], "direccion": " ".join(r["DIR"].split()),
                 "telefono": r["FON"], "horario": r["HAT"].strip(), "lat": num6(r["lat"]), "lon": num6(r["lon"])}
                for r in leer(EST / "minvu_geoide" / "oficinas_serviu.csv") if r["REGION"] == "13"]
    nombres = {c["cut"]: c["comuna"] for c in comunas.values()}
    for o in oficinas:
        o["comuna"] = nombres.get(o["cut"], "")

    json.dump({"comunas": comunas, "proyectos": proyectos, "oficinas": oficinas,
               "fuente": "MINVU (Centro de Estudios y geoportal), Censo 2024. Corte: octubre de 2026."},
              open(OUT / "territorio.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"comunas {len(comunas)} · proyectos {len(proyectos)} · oficinas {len(oficinas)}")
    for f in sorted(OUT.iterdir()):
        print(f"  {f.name}  {f.stat().st_size / 1e6:.2f} MB")


def num6(v):
    try:
        return round(float(v), 6)
    except (TypeError, ValueError):
        return None


if __name__ == "__main__":
    main()
