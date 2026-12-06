"""Pruebas del motor territorial. Revisan la salida de construir.py (datos_demo/municipio/).

Uso: python territorio/probar_motor.py
  Con cualquier Python (solo biblioteca estándar) revisa los JSON publicados.
  Si además hay geopandas, recalcula las sumas por manzana desde la fuente y las compara.
Termina con código 1 si alguna prueba falla.
"""
import csv
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
SALIDA = AQUI.parent / "datos_demo" / "municipio"
CSV_IND = RAIZ / "datos" / "vivienda" / "estadisticas" / "derivados" / "indicadores_vivienda_rm_comunal.csv"
CFG = json.load(open(AQUI / "programas.json", encoding="utf-8"))
REGLAS = {r["id"]: r for r in json.load(open(AQUI / "reglas_diagnostico.json", encoding="utf-8"))["reglas"]}
IDS = [p["id"] for p in CFG["programas"]]
NECESIDADES = list(CFG["necesidades"])
VIVIENDA_NUEVA = ["allegado", "nucleo_hacinado", "irrecuperable", "hacinada_no_ampliable"]
FALLAS = []


def prueba(nombre, problemas, detalle=""):
    problemas = list(problemas)
    print(("ok    " if not problemas else "FALLA ") + nombre + (f"  ({detalle})" if detalle and not problemas else ""))
    for p in problemas[:5]:
        print("        -", p)
    if len(problemas) > 5:
        print(f"        … y {len(problemas) - 5} más")
    if problemas:
        FALLAS.append(nombre)


def cerca(a, b, tol=1e-6):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def activa(regla, valor, mediana):
    if valor is None or not mediana:
        return False
    desvio = (valor - mediana) / mediana
    return desvio <= -regla["margen"] if regla["si"] == "bajo" else desvio >= regla["margen"]


def main():
    indice = json.load(open(SALIDA / "indice.json", encoding="utf-8"))
    meta, cob = indice["meta"], indice["meta"]["cobertura"]
    oficial = {f["cut"]: f for f in csv.DictReader(open(CSV_IND, encoding="utf-8"))}
    comunas = {}
    for cut in oficial:
        archivo = SALIDA / f"{cut}.json"
        if archivo.exists():
            comunas[cut] = json.load(open(archivo, encoding="utf-8"))

    # 1. Cobertura de archivos
    prueba("cada comuna de la región tiene archivo", [f"falta {c} {oficial[c]['comuna']}" for c in oficial if c not in comunas],
           f"{len(comunas)} de {len(oficial)}")
    prueba("el índice lista las mismas comunas", [c for c in oficial if c not in {x["cut"] for x in indice["comunas"]}]
           + [x["cut"] for x in indice["comunas"] if x["cut"] not in oficial])

    # 2. La necesidad repartida entre tramos calza con la suma por manzana
    mal = []
    for cut, d in comunas.items():
        k = d["control"]
        mal += [f"{d['comuna']} {n}: manzanas {k['necesidad_por_manzana'][n]:.2f}, repartida {k['necesidad_repartida'][n]:.2f}"
                for n in NECESIDADES if not cerca(k["necesidad_por_manzana"][n], k["necesidad_repartida"][n])]
    prueba("por comuna, la necesidad repartida calza con la suma por manzana", mal)
    mal = []
    for n in NECESIDADES:
        suma = sum(d["control"]["necesidad_repartida"][n] for d in comunas.values())
        if not cerca(suma, cob["necesidad_asignada_a_unidades"][n]) or not cerca(suma, cob["necesidad_repartida"][n]):
            mal.append(f"{n}: comunas {suma:.1f}, manzanas asignadas {cob['necesidad_asignada_a_unidades'][n]:.1f}")
        perdido = cob["necesidad_por_manzana"][n] - cob["necesidad_asignada_a_unidades"][n]
        if perdido < 0 or perdido > 0.005 * cob["necesidad_por_manzana"][n]:
            mal.append(f"{n}: {perdido:.0f} sin unidad vecinal (más de 0,5 %)")
        if cob["necesidad_sin_repartir"][n] > 0:
            mal.append(f"{n}: {cob['necesidad_sin_repartir'][n]:.0f} sin repartir")
    total = sum(cob["necesidad_repartida"][n] for n in VIVIENDA_NUEVA)
    prueba("en la región, nada de la necesidad se pierde al repartir", mal, f"{total:,.0f} de vivienda nueva".replace(",", "."))

    # 3. Demanda: sin negativos y coherente con la necesidad
    mal, tope = [], []
    for cut, d in comunas.items():
        fs = [f["properties"] for f in d["unidades"]["features"]]
        mal += [f"{d['comuna']} {p['nombre']} {i}={p[i]}" for p in fs for i in IDS + ["hog_rsh"] if p[i] < 0 or p[i] != p[i]]
        for i in IDS:
            if sum(p[i] for p in fs) != d["demanda"][i]:
                tope.append(f"{d['comuna']} {i}: total {d['demanda'][i]} distinto de la suma por unidad {sum(p[i] for p in fs)}")
        k, holgura = d["control"]["necesidad_repartida"], 0.5 * len(fs)
        nueva = sum(d["demanda"][i] for i in IDS if i.startswith(("ds49", "ds1_")))
        if abs(nueva - sum(k[n] for n in VIVIENDA_NUEVA)) > holgura * 4:
            tope.append(f"{d['comuna']}: programas de vivienda {nueva} vs necesidad {sum(k[n] for n in VIVIENDA_NUEVA):.0f}")
        if d["demanda"]["ds27"] > k["hacinada_ampliable"] + holgura:
            tope.append(f"{d['comuna']}: DS 27 {d['demanda']['ds27']} supera las viviendas ampliables {k['hacinada_ampliable']:.0f}")
        if d["demanda"]["ds52"] > k["allegado"] + k["nucleo_hacinado"] + holgura:
            tope.append(f"{d['comuna']}: DS 52 supera a los hogares allegados")
    prueba("ninguna demanda negativa", mal)
    prueba("los totales por programa calzan con la suma por unidad vecinal y con la necesidad", tope)

    # 4. Hallazgos: cada uno cita su regla, y las reglas se aplican tal como están escritas
    mal, falta = [], []
    for cut, d in comunas.items():
        vistos = set()
        for h in d["hallazgos"]:
            vistos.add(h["id"])
            for campo in ("id", "titulo", "texto", "accion", "regla", "fuente"):
                if not str(h.get(campo) or "").strip():
                    mal.append(f"{d['comuna']} {h.get('id')}: sin «{campo}»")
            if h["gravedad"] not in ("alta", "media", "info"):
                mal.append(f"{d['comuna']} {h['id']}: gravedad desconocida")
            if h["id"].startswith("D"):
                r = REGLAS.get(h["id"])
                if not r:
                    mal.append(f"{d['comuna']} {h['id']}: la regla no existe en reglas_diagnostico.json")
                elif not activa(r, d["indicadores"].get(r["indicador"]), d["medianas"][r["indicador"]]):
                    mal.append(f"{d['comuna']} {h['id']}: aparece pero su condición no se cumple")
        falta += [f"{d['comuna']} {r['id']}: se cumple y no aparece" for r in REGLAS.values()
                  if r["id"] not in vistos and activa(r, d["indicadores"].get(r["indicador"]), d["medianas"][r["indicador"]])]
    n_h = sum(len(d["hallazgos"]) for d in comunas.values())
    prueba("cada hallazgo cita su regla, su fuente y su acción", mal, f"{n_h} hallazgos")
    prueba("toda regla que se cumple genera su hallazgo", falta)
    nuevas = [r for r in REGLAS.values() if r["id"] not in ("D1", "D2", "D3", "D4", "D5")]
    prueba("las reglas nuevas justifican su margen en «_nota»", [r["id"] for r in nuevas if len(r.get("_nota", "")) < 40], f"{len(nuevas)} reglas")

    # 5. Indicadores iguales a la fuente y comparación disponible
    mal = []
    pares = {"deficit_pct": "i1_deficit_pct_hogares", "ds49_por_1000": "i2_ds49_benef_anual_por_1000_hog_rsh40",
             "hacinamiento_pct": "i7_hog_hacinados_rsh_pct", "ds52_uso_pct": "i6_ds52_tasa_uso_cohortes_2019_2023_pct"}
    for cut, d in comunas.items():
        mal += [f"{d['comuna']} {k}" for k, col in pares.items() if not cerca(d["indicadores"][k], float(oficial[cut][col]))]
        if d["resumen"]["deficit"] != int(oficial[cut]["deficit_cuantitativo"]):
            mal.append(f"{d['comuna']}: déficit distinto del oficial")
        p = d["parecidas"]
        if len(set(p)) != 3 or cut in p or any(x not in oficial for x in p):
            mal.append(f"{d['comuna']}: comunas parecidas no válidas {p}")
    prueba("los indicadores publicados son los de la fuente y cada comuna tiene 3 parecidas", mal)

    # 6. Diferencia con el déficit oficial por comuna (informativa, con tope)
    difs = sorted((d["control"]["diferencia_pct"], d["comuna"]) for d in comunas.values())
    prueba("el déficit por manzana queda entre 0 % y 15 % bajo la cifra comunal oficial",
           [f"{c}: {x} %" for x, c in difs if x > 0 or x < -15],
           f"de {difs[0][0]} % ({difs[0][1]}) a {difs[-1][0]} % ({difs[-1][1]}); región {sum(d['control']['deficit_por_manzana'] for d in comunas.values())} vs {cob['deficit_oficial_rm']}")

    # 7. Programas con fuente
    prueba("cada programa declara tramo máximo y fuente", [p["id"] for p in meta["programas"] if not p.get("fuente") or not p.get("tramo_max")])
    prueba("el tope de tramo del DS 27 está verificado con su fuente",
           [] if any(p["id"] == "ds27" and p["verificado"] and p["tramo_max"] == 60 and "5180" in p["fuente"] for p in meta["programas"]) else ["DS 27 sin verificar"])

    # 8. Recalcular desde la fuente (solo si hay geopandas)
    try:
        import geopandas as gpd
    except ImportError:
        print("--    recálculo desde las manzanas omitido: este Python no tiene geopandas")
    else:
        import warnings
        warnings.filterwarnings("ignore")
        mz = gpd.read_file(RAIZ / "datos" / "poblacion" / "deficit_habitacional_2024_rm.gpkg", layer="deficit_manzana_entidad_rm", ignore_geometry=True)
        fuente = {"allegado": mz["n_hog_allegados"].sum(), "nucleo_hacinado": mz["n_nucleos_hacinados_allegados"].sum(),
                  "irrecuperable": mz["n_viv_irrecuperables"].sum(), "hacinada_no_ampliable": mz["n_viv_no_ampliables"].sum(),
                  "hacinada_ampliable": (mz["n_viv_hacinadas"] - mz["n_viv_no_ampliables"]).clip(lower=0).sum()}
        prueba("las sumas por manzana recalculadas desde la fuente calzan con las publicadas",
               [f"{n}: fuente {fuente[n]}, publicado {cob['necesidad_por_manzana'][n]}" for n in NECESIDADES if not cerca(float(fuente[n]), cob["necesidad_por_manzana"][n])])
        prueba("el déficit por manzana es la suma de sus cuatro componentes",
               [] if int(mz["n_deficit_cuantitativo"].sum()) == int(sum(fuente[n] for n in VIVIENDA_NUEVA)) else ["no calza"])

    print(f"\n{'TODO BIEN' if not FALLAS else str(len(FALLAS)) + ' PRUEBAS FALLARON'}")
    sys.exit(1 if FALLAS else 0)


if __name__ == "__main__":
    main()
