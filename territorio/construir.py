"""Motor territorial: estima cuántos hogares de cada perfil hay en cada unidad vecinal y qué programa les sirve.

  perfil = necesidad habitacional x tramo del Registro Social de Hogares (RSH)
  demanda potencial por programa = (unidad vecinal x perfil) cruzado con (perfil x programa)

Fuentes (todas públicas, ver datos/poblacion/FUENTES.md y datos/vivienda/estadisticas/FUENTES.md):
  - Déficit habitacional cuantitativo MINVU 2024 por manzana (Censo 2024): tipo de necesidad.
  - RSH por unidad vecinal, junio de 2024: hogares por tramo.
  - RSH por comuna, noviembre de 2026: hacinamiento por tramo (para repartir la necesidad entre tramos).
  - Indicadores comunales derivados (indicadores_vivienda_rm_comunal.csv): diagnóstico y comparación.

Supuestos (se copian a la salida para que el panel los muestre; ver SUPUESTOS más abajo):
  1. Una manzana pertenece a la unidad vecinal donde cae su punto interior.
  2. Dentro de una unidad vecinal, la necesidad se reparte entre tramos según los hogares de cada tramo en esa
     unidad, ponderados por la tasa de hacinamiento de cada tramo en la comuna. Si la unidad no tiene hogares en
     el registro, se usan los tramos de la comuna.
  3. Los valores "entre 1 y 9" del RSH se reemplazan por el saldo entre el total de la unidad y las celdas
     conocidas, repartido en partes iguales (acotado a 1-9); si el total también viene oculto, se toma 5.
Es demanda POTENCIAL para priorizar sectores; no es un conteo de hogares que califican.

Uso: python construir.py   (necesita geopandas y pyarrow)
Pruebas: python probar_motor.py
"""
import json
import math
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import geopandas as gpd
import pandas as pd

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
POB = RAIZ / "datos" / "poblacion"
EST = RAIZ / "datos" / "vivienda" / "estadisticas"
SALIDA = AQUI.parent / "datos_demo" / "municipio"
CFG = json.load(open(AQUI / "programas.json", encoding="utf-8"))
REGLAS = json.load(open(AQUI / "reglas_diagnostico.json", encoding="utf-8"))["reglas"]
TRAMOS = CFG["tramos"]
COL_UV = ["ndhet0-4-u", "ndhet4-5-u", "ndhet5-6-u", "ndhet6-7-u", "ndhet7-8-u", "ndhet8-9-u", "ndhet9-1-u"]
COL_COM = ["0_40", "41_50", "51_60", "61_70", "71_80", "81_90", "91_100"]
NECESIDADES = list(CFG["necesidades"])
VIVIENDA_NUEVA = ["allegado", "nucleo_hacinado", "irrecuperable", "hacinada_no_ampliable"]  # déficit cuantitativo
IDS = [p["id"] for p in CFG["programas"]]

# Catálogo de indicadores comunales: columna de origen, texto para el panel y en qué sentido es mejor.
INDICADORES = [
    {"id": "deficit_pct", "col": "i1_deficit_pct_hogares", "nombre": "Hogares en déficit habitacional", "corto": "Déficit habitacional",
     "unidad": "%", "mejor": "bajo", "clave": True, "fuente": "MINVU, déficit habitacional cuantitativo, Censo 2024"},
    {"id": "hacinamiento_pct", "col": "i7_hog_hacinados_rsh_pct", "nombre": "Hogares hacinados en el Registro Social de Hogares", "corto": "Hacinamiento",
     "unidad": "%", "mejor": "bajo", "clave": True, "fuente": "Registro Social de Hogares, noviembre de 2026"},
    {"id": "ds49_por_1000", "col": "i2_ds49_benef_anual_por_1000_hog_rsh40", "nombre": "Subsidios DS 49 al año por cada 1.000 hogares del tramo 40 %", "corto": "DS 49 por 1.000 vulnerables",
     "unidad": "", "mejor": "alto", "clave": True, "fuente": "MINVU, beneficiarios DS 49 de 2021 a 2025; Registro Social de Hogares"},
    {"id": "ds1_seleccion_pct", "col": "i4_ds01_tasa_seleccion_2021_2025_pct", "nombre": "Postulantes al DS 1 que fueron seleccionados", "corto": "Selección DS 1",
     "unidad": "%", "mejor": "alto", "clave": True, "fuente": "MINVU, postulantes y seleccionados DS 1, 2021 a 2025"},
    {"id": "ds1_renuncia_pct", "col": "i5b_ds01_tasa_renuncia_cohortes_2015_2020_pct", "nombre": "Ganadores del DS 1 que renunciaron", "corto": "Renuncia DS 1",
     "unidad": "%", "mejor": "bajo", "clave": False, "fuente": "MINVU, cohortes DS 1 de 2015 a 2020"},
    {"id": "ds52_uso_pct", "col": "i6_ds52_tasa_uso_cohortes_2019_2023_pct", "nombre": "Ganadores del subsidio de arriendo que llegaron a usarlo", "corto": "Uso del subsidio de arriendo",
     "unidad": "%", "mejor": "alto", "clave": True, "fuente": "MINVU, cohortes DS 52 de 2019 a 2023"},
    {"id": "peh_pct", "col": "i9_peh_pct_terminadas_sobre_meta", "nombre": "Viviendas terminadas sobre la meta del Plan de Emergencia Habitacional", "corto": "Avance del Plan de Emergencia",
     "unidad": "%", "mejor": "alto", "clave": False, "fuente": "MINVU, informe de cumplimiento del Plan de Emergencia Habitacional, febrero de 2026"},
    {"id": "campamentos_por_1000", "col": None, "nombre": "Hogares en campamentos por cada 1.000 hogares", "corto": "En campamentos por 1.000",
     "unidad": "", "mejor": "bajo", "clave": False, "fuente": "MINVU, catastro de campamentos 2026; Censo 2024"},
]
NOMBRE_IND = {i["id"]: i for i in INDICADORES}

SUPUESTOS = [
    "Una manzana pertenece a la unidad vecinal donde cae su punto interior.",
    "Dentro de una unidad vecinal, la necesidad se reparte entre tramos del Registro Social de Hogares según los hogares de cada tramo en esa unidad, ponderados por la tasa de hacinamiento de cada tramo en la comuna. Es una aproximación: no existe un cruce público entre necesidad y tramo.",
    "Los valores \"entre 1 y 9\" del Registro Social de Hogares se reemplazan por el saldo entre el total de la unidad vecinal y las celdas conocidas (5 si el total también viene oculto).",
    "Las cuatro necesidades del déficit cuantitativo (allegamiento, núcleos hacinados, vivienda irrecuperable y vivienda hacinada no ampliable) se asignan a los programas de vivienda nueva; la vivienda hacinada que sí se puede ampliar, al programa de ampliación.",
    "El subsidio de arriendo es una alternativa para hogares allegados: no se suma a los demás programas.",
    "El programa de ampliación (DS 27) se cuenta hasta el tramo 60 %, que es el tope para postular individualmente; en postulaciones grupales parte del grupo puede superarlo.",
    "El déficit por manzana publicado por el MINVU suma algo menos que su cifra comunal (2,2 % menos en la región); el panel muestra la diferencia de cada comuna.",
]
FUENTES = [
    {"nombre": "Déficit habitacional cuantitativo por manzana", "organismo": "MINVU", "fecha": "Censo 2024"},
    {"nombre": "Hogares del Registro Social de Hogares por tramo y unidad vecinal", "organismo": "Ministerio de Desarrollo Social y Familia", "fecha": "junio de 2024"},
    {"nombre": "Hogares y hogares hacinados del Registro Social de Hogares por tramo y comuna", "organismo": "Ministerio de Desarrollo Social y Familia", "fecha": "noviembre de 2026"},
    {"nombre": "Postulantes, seleccionados y subsidios pagados de DS 1, DS 49 y DS 52", "organismo": "MINVU, Centro de Estudios", "fecha": "corte de octubre de 2026"},
    {"nombre": "Plan de Emergencia Habitacional, cumplimiento por comuna", "organismo": "MINVU", "fecha": "febrero de 2026"},
    {"nombre": "Catastro de campamentos", "organismo": "MINVU", "fecha": "2026"},
    {"nombre": "Requisitos de tramo de cada programa", "organismo": "ChileAtiende y Circular N° 5 de 2026 del MINVU", "fecha": "fichas de noviembre y diciembre de 2026"},
]


def es_oculto(v):
    return isinstance(v, str) and "entre" in v.lower()


def a_numero(v):
    try:
        x = float(v)
        return 0.0 if math.isnan(x) else x
    except (TypeError, ValueError):
        return 0.0


def tramos_de_fila(valores, total):
    """Hogares por tramo de una unidad vecinal. Las celdas ocultas ("Valores entre 1 y 9") se estiman con el saldo
    entre el total de la unidad y las celdas conocidas, en partes iguales y acotado a 1-9; sin total, 5."""
    ocultas = [es_oculto(v) for v in valores]
    numeros = [0.0 if o else a_numero(v) for v, o in zip(valores, ocultas)]
    n = sum(ocultas)
    if n:
        if es_oculto(total) or a_numero(total) <= 0:
            relleno = 5.0
        else:
            relleno = min(9.0, max(1.0, (a_numero(total) - sum(numeros)) / n))
        numeros = [relleno if o else x for x, o in zip(numeros, ocultas)]
    return numeros


def nombre_legible(numero, nombre):
    """'039' -> 'Unidad vecinal 39'; ('3', 'SANTA RITA') -> 'Unidad vecinal 3 · Santa Rita'."""
    def limpio(s):
        s = str(s or "").strip()
        return (s.lstrip("0") or "0") if s else ""
    num, nom = limpio(numero), str(nombre or "").strip()
    if not nom or limpio(nom).upper() == num.upper():
        return f"Unidad vecinal {num}" if num else "Unidad vecinal sin nombre"
    menores = {"De", "Del", "La", "Las", "Los", "El", "Y", "En"}
    palabras = [p if i == 0 or p not in menores else p.lower() for i, p in enumerate(nom.title().split())]
    return (f"Unidad vecinal {num} · " if num else "") + " ".join(palabras)


def cargar_uv():
    uv = gpd.read_file(POB / "unidades_vecinales_rm.gpkg", layer="uv_rsh_hogares_tramos_202406")
    filas = [tramos_de_fila([f[c] for c in COL_UV], f["totl-uv"]) for _, f in uv.iterrows()]
    for k, t in enumerate(TRAMOS):
        uv[f"t{t}"] = [f[k] for f in filas]
    uv["celdas_ocultas"] = [sum(es_oculto(f[c]) for c in COL_UV) for _, f in uv.iterrows()]
    uv["cut"] = uv["cod_cmn"].astype(int).astype(str)
    uv["uv"] = uv["id_v_rs"].astype(str)
    uv["nombre"] = [nombre_legible(c, n) for c, n in zip(uv["uv_cart"], uv["uv_nmbr"])]
    uv["hog_rsh"] = uv[[f"t{t}" for t in TRAMOS]].sum(axis=1)
    return uv[["uv", "cut", "nombre", "hog_rsh", "celdas_ocultas", "geometry"] + [f"t{t}" for t in TRAMOS]]


def necesidad_por_uv(uv):
    mz = gpd.read_file(POB / "deficit_habitacional_2024_rm.gpkg", layer="deficit_manzana_entidad_rm")
    mz["cut_mz"] = mz["CUT"].astype(int).astype(str)
    mz["geometry"] = mz.geometry.representative_point()
    mz["hacinada_ampliable"] = (mz["n_viv_hacinadas"].fillna(0) - mz["n_viv_no_ampliables"].fillna(0)).clip(lower=0)
    mz = mz.rename(columns={"n_hog_allegados": "allegado", "n_nucleos_hacinados_allegados": "nucleo_hacinado",
                            "n_viv_irrecuperables": "irrecuperable", "n_viv_no_ampliables": "hacinada_no_ampliable",
                            "n_hog": "hog_censo"})
    cols = NECESIDADES + ["hog_censo"]
    mz[cols] = mz[cols].fillna(0)
    unido = gpd.sjoin(mz[cols + ["cut_mz", "geometry"]], uv[["uv", "cut", "geometry"]], predicate="within", how="left")
    unido = unido[~unido.index.duplicated()]  # si dos unidades se traslapan, la manzana cuenta una sola vez
    sin_uv = unido["uv"].isna()
    otra = ~sin_uv & (unido["cut_mz"] != unido["cut"])
    resumen = {"manzanas": len(mz), "manzanas_sin_unidad_vecinal": int(sin_uv.sum()),
               "hogares_sin_unidad_vecinal": int(unido.loc[sin_uv, "hog_censo"].sum()),
               "hogares_censo": int(mz["hog_censo"].sum()),
               "manzanas_en_unidad_de_otra_comuna": int(otra.sum()),
               "necesidad_en_unidad_de_otra_comuna": int(unido.loc[otra, VIVIENDA_NUEVA].sum().sum()),
               "necesidad_por_manzana": {n: float(mz[n].sum()) for n in NECESIDADES},
               "necesidad_asignada_a_unidades": {n: float(unido.loc[~sin_uv, n].sum()) for n in NECESIDADES}}
    return unido[~sin_uv].groupby("uv")[cols].sum(), resumen


def rsh_comunal():
    """Por comuna: hogares por tramo y tasa de hacinamiento por tramo (RSH, noviembre de 2026)."""
    r = pd.read_csv(EST / "derivados" / "rsh_202611_comunal.csv", dtype={"cut": str})
    hogares, tasas = {}, {}
    for _, f in r.iterrows():
        hog = [a_numero(f[f"hog_rsh_tramo_{c}"]) for c in COL_COM]
        tasa = [a_numero(f[f"hog_hacinados_rsh_tramo_{c}"]) / h if h else 0.0 for c, h in zip(COL_COM, hog)]
        hogares[f["cut"]] = hog
        tasas[f["cut"]] = tasa if sum(tasa) > 0 else [1.0] * len(COL_COM)
    return hogares, tasas


def programa_principal(necesidad, tramo):
    for p in CFG["programas"]:
        if not p.get("alternativa") and necesidad in p["necesidades"] and tramo <= p["tramo_max"]:
            return p["id"]
    return None


def perfiles_por_uv(uv, nec, hogares_com, tasas):
    filas, sin_repartir, con_respaldo = [], {n: 0.0 for n in NECESIDADES}, 0
    for u in uv.itertuples():
        if u.uv not in nec.index:
            continue
        tasa = tasas.get(u.cut, [1.0] * len(TRAMOS))
        pesos = [getattr(u, f"t{t}") * k for t, k in zip(TRAMOS, tasa)]
        if sum(pesos) <= 0:  # unidad sin hogares en el registro: se usan los tramos de la comuna
            pesos = [h * k for h, k in zip(hogares_com.get(u.cut, [0] * len(TRAMOS)), tasa)]
            con_respaldo += 1
        total = sum(pesos)
        for n in NECESIDADES:
            cantidad = float(nec.at[u.uv, n])
            if cantidad <= 0:
                continue
            if total <= 0:
                sin_repartir[n] += cantidad
                continue
            for t, w in zip(TRAMOS, pesos):
                h = cantidad * w / total
                if h > 0:
                    filas.append({"uv": u.uv, "cut": u.cut, "necesidad": n, "tramo": t, "hogares": h,
                                  "programa": programa_principal(n, t),
                                  "arriendo": any(p.get("alternativa") and n in p["necesidades"] and t <= p["tramo_max"]
                                                  for p in CFG["programas"])})
    return pd.DataFrame(filas), sin_repartir, con_respaldo


def num_es(x, dec=1):
    """Número con formato chileno. Redondea la mitad hacia arriba, igual que el navegador (16,45 -> 16,5)."""
    x = float(Decimal(str(x)).quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP))
    return f"{x:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def diagnosticar(indicadores, medianas):
    hallazgos = []
    for r in REGLAS:
        valor, mediana = indicadores.get(r["indicador"]), medianas[r["indicador"]]
        if valor is None or not mediana:
            continue
        desvio = (valor - mediana) / mediana
        if (r["si"] == "bajo" and desvio <= -r["margen"]) or (r["si"] == "alto" and desvio >= r["margen"]):
            ind = NOMBRE_IND[r["indicador"]]
            umbral = mediana * (1 - r["margen"] if r["si"] == "bajo" else 1 + r["margen"])
            hallazgos.append({
                "id": r["id"], "gravedad": r["gravedad"], "titulo": r["titulo"], "accion": r["accion"],
                "texto": r["texto"].format(valor=num_es(valor), mediana=num_es(mediana)),
                "regla": (f"«{ind['nombre']}» al menos un {int(r['margen'] * 100)} % "
                          f"{'bajo' if r['si'] == 'bajo' else 'sobre'} la mediana de las 52 comunas de la región "
                          f"(umbral: {num_es(umbral)}; valor de la comuna: {num_es(valor)})"),
                "fuente": ind["fuente"], "indicador": r["indicador"], "valor": valor, "mediana": mediana})
    return hallazgos


def parecidas(ind, cut, n=3):
    """Las comunas más cercanas en tamaño (logaritmo de hogares) y en porcentaje de déficit, ambos estandarizados."""
    x = ind["hogares_censo"].map(math.log)
    y = ind["deficit_pct"]
    zx, zy = (x - x.mean()) / x.std(), (y - y.mean()) / y.std()
    i = ind.index[ind["cut"] == cut][0]
    dist = ((zx - zx[i]) ** 2 + (zy - zy[i]) ** 2) ** 0.5
    return [ind.at[j, "cut"] for j in dist.drop(i).sort_values().index[:n]]


def redondear(c):
    return [redondear(x) for x in c] if isinstance(c[0], list) else [round(c[0], 5), round(c[1], 5)]


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    uv = cargar_uv()
    nec, resumen = necesidad_por_uv(uv)
    hogares_com, tasas = rsh_comunal()
    perfiles, sin_repartir, con_respaldo = perfiles_por_uv(uv, nec, hogares_com, tasas)
    perfiles.to_parquet(SALIDA / "uv_perfil.parquet", index=False)

    demanda_f = perfiles.pivot_table(index="uv", columns="programa", values="hogares", aggfunc="sum").fillna(0)
    demanda_f["ds52"] = perfiles[perfiles["arriendo"]].groupby("uv")["hogares"].sum()
    for i in IDS:
        if i not in demanda_f:
            demanda_f[i] = 0.0
    demanda_f = demanda_f[IDS].fillna(0)
    demanda = demanda_f.round(0).astype(int)

    ind = pd.read_csv(EST / "derivados" / "indicadores_vivienda_rm_comunal.csv", dtype={"cut": str})
    ind["campamentos_por_1000"] = (ind["hog_campamentos_2026"].fillna(0) / ind["hogares_censo"] * 1000).round(2)
    ind = ind.rename(columns={i["col"]: i["id"] for i in INDICADORES if i["col"]}).reset_index(drop=True)
    claves = [i["id"] for i in INDICADORES]
    medianas = {k: round(float(ind[k].median()), 3) for k in claves}
    territorio = json.load(open(AQUI.parent / "datos_demo" / "territorio.json", encoding="utf-8"))
    repartida = perfiles.groupby(["cut", "necesidad"])["hogares"].sum()
    por_uv_nec = nec.join(uv.set_index("uv")["cut"])

    uv_geo = uv.merge(demanda, left_on="uv", right_index=True, how="left").fillna({i: 0 for i in IDS})
    uv_geo[IDS] = uv_geo[IDS].astype(int)
    uv_geo["hog_rsh"] = uv_geo["hog_rsh"].round(0).astype(int)
    uv_geo["geometry"] = uv_geo.geometry.simplify(0.00015, preserve_topology=True)
    indice = []
    for cut, grupo in uv_geo.groupby("cut"):
        fila = ind[ind["cut"] == cut]
        if fila.empty:
            continue
        fila = fila.iloc[0]
        indicadores = {k: (None if pd.isna(fila[k]) else float(fila[k])) for k in claves}
        totales = {i: int(grupo[i].sum()) for i in IDS}
        hallazgos = diagnosticar(indicadores, medianas)
        # Hallazgo territorial: concentración de la demanda del programa con más hogares
        mayor = max((i for i in IDS if i != "ds52"), key=lambda i: totales[i])
        if totales[mayor] > 0:
            orden = grupo.sort_values(mayor, ascending=False)
            n_top = max(1, round(len(orden) * 0.2))
            parte = orden[mayor].head(n_top).sum() / totales[mayor] * 100
            nombre = next(p["nombre"] for p in CFG["programas"] if p["id"] == mayor)
            hallazgos.append({"id": "T1", "gravedad": "info", "titulo": "Dónde se concentra la mayor demanda", "programa": mayor,
                              "texto": f"El programa con más demanda potencial es {nombre}: unos {num_es(totales[mayor], 0)} hogares. "
                                       f"{n_top} de las {len(orden)} unidades vecinales reúnen el {parte:.0f} %.",
                              "accion": "Empezar la difusión por esas unidades vecinales (ver mapa y tabla).",
                              "regla": "20 % de las unidades vecinales con más demanda potencial del programa con más hogares con perfil (sin contar el arriendo, que es alternativa)",
                              "fuente": "Motor territorial: déficit por manzana (Censo 2024) y Registro Social de Hogares por unidad vecinal (junio de 2024)"})
        dificiles = [p for p in territorio["proyectos"] if p["cut"] == cut and p["estado"] in ("Avanza con Dificultades", "Sin inicio")]
        if dificiles:
            hallazgos.append({"id": "P1", "gravedad": "media", "titulo": "Hay proyectos detenidos o con dificultades",
                              "texto": (f"{len(dificiles)} proyectos con subsidio figuran" if len(dificiles) > 1 else "1 proyecto con subsidio figura") + " sin inicio o con dificultades: "
                                       + ", ".join(p["nombre"] for p in dificiles[:4]) + ("…" if len(dificiles) > 4 else "."),
                              "accion": "Pedir al SERVIU el estado de cada uno e informar a las familias inscritas.",
                              "regla": "Estado de obra «Sin inicio» o «Avanza con Dificultades» en el geoportal del MINVU",
                              "fuente": territorio["fuente"]})
        orden_g = {"alta": 0, "media": 1, "info": 2}
        hallazgos.sort(key=lambda h: orden_g[h["gravedad"]])

        nec_cut = por_uv_nec[por_uv_nec["cut"] == cut]
        necesidad = {n: float(nec_cut[n].sum()) for n in NECESIDADES}
        rep = {n: float(repartida.get((cut, n), 0.0)) for n in NECESIDADES}
        vivienda_nueva = sum(necesidad[n] for n in VIVIENDA_NUEVA)
        oficial = int(fila["deficit_cuantitativo"])
        control = {"necesidad_por_manzana": necesidad, "necesidad_repartida": rep,
                   "deficit_oficial": oficial, "deficit_por_manzana": int(round(vivienda_nueva)),
                   "diferencia_pct": round((vivienda_nueva - oficial) / oficial * 100, 1) if oficial else None,
                   "celdas_ocultas": int(grupo["celdas_ocultas"].sum()), "celdas": int(len(grupo) * len(TRAMOS))}
        resumen_c = {"hogares_censo": int(fila["hogares_censo"]), "deficit": oficial,
                     "hogares_rsh": int(fila["hog_rsh_total"]), "unidades_vecinales": len(grupo),
                     "campamentos": int(a_numero(fila["campamentos_2026"])), "hogares_campamentos": int(a_numero(fila["hog_campamentos_2026"])),
                     "sin_usar": None if pd.isna(fila["i8_subsidios_sin_usar_estimados"]) else int(fila["i8_subsidios_sin_usar_estimados"])}
        geo = json.loads(grupo[["uv", "nombre", "hog_rsh", "geometry"] + IDS].to_json())
        for f in geo["features"]:
            f.pop("id", None)
            f["geometry"]["coordinates"] = redondear(f["geometry"]["coordinates"])
        salida = {"cut": cut, "comuna": fila["comuna"], "indicadores": indicadores, "medianas": medianas,
                  "demanda": totales, "hallazgos": hallazgos, "parecidas": parecidas(ind, cut), "control": control,
                  "unidades": geo, "resumen": resumen_c}
        json.dump(salida, open(SALIDA / f"{cut}.json", "w", encoding="utf-8"), ensure_ascii=False)
        indice.append({"cut": cut, "comuna": fila["comuna"], "hallazgos": len(hallazgos),
                       "urgentes": sum(h["gravedad"] == "alta" for h in hallazgos),
                       "hogares_censo": resumen_c["hogares_censo"], "deficit": oficial,
                       "unidades_vecinales": len(grupo), "indicadores": indicadores, **totales})

    control_rm = {**{k: v for k, v in resumen.items()},
                  "necesidad_repartida": {n: float(perfiles.loc[perfiles.necesidad == n, "hogares"].sum()) for n in NECESIDADES},
                  "necesidad_sin_repartir": sin_repartir, "unidades_con_tramos_de_la_comuna": con_respaldo,
                  "deficit_oficial_rm": int(ind["deficit_cuantitativo"].sum()),
                  "celdas_ocultas": int(uv["celdas_ocultas"].sum()), "celdas": int(len(uv) * len(TRAMOS)),
                  "parte_en_tramo_40_pct": round(float(perfiles.loc[(perfiles.tramo == 40) & perfiles.necesidad.isin(VIVIENDA_NUEVA), "hogares"].sum()
                                                       / perfiles.loc[perfiles.necesidad.isin(VIVIENDA_NUEVA), "hogares"].sum() * 100), 1)}
    meta = {"programas": CFG["programas"], "necesidades": CFG["necesidades"], "cobertura": control_rm,
            "cupos_ds1_2026_pais": CFG.get("cupos_ds1_2026_pais"),
            "indicadores": [{k: v for k, v in i.items() if k != "col"} for i in INDICADORES], "medianas": medianas,
            "reglas": [{"id": r["id"], "indicador": r["indicador"], "si": r["si"], "margen": r["margen"]} for r in REGLAS],
            "supuestos": SUPUESTOS, "fuentes_detalle": FUENTES, "calculado": date.today().isoformat(),
            "fuentes": "Déficit habitacional MINVU 2024 (Censo 2024) por manzana; Registro Social de Hogares por unidad vecinal (junio de 2024) y por comuna (noviembre de 2026); estadísticas del MINVU a octubre de 2026."}
    json.dump({"comunas": sorted(indice, key=lambda c: c["comuna"]), "meta": meta}, open(SALIDA / "indice.json", "w", encoding="utf-8"), ensure_ascii=False)

    total = demanda[IDS].sum()
    print("cobertura", {k: v for k, v in control_rm.items() if not isinstance(v, dict)})
    print("perfiles", len(perfiles), "filas ·", perfiles["uv"].nunique(), "unidades vecinales · comunas", len(indice))
    print("necesidad por manzana (asignada):", {n: int(v) for n, v in resumen["necesidad_asignada_a_unidades"].items()})
    print("necesidad repartida (hogares):  ", {n: int(round(v)) for n, v in control_rm["necesidad_repartida"].items()})
    print("sin repartir:", sin_repartir, "· unidades con tramos de la comuna:", con_respaldo)
    print("demanda potencial RM:", {i: int(total[i]) for i in IDS})
    print("archivos:", len(list(SALIDA.glob("*.json"))), "json ·", round(sum(f.stat().st_size for f in SALIDA.iterdir()) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
