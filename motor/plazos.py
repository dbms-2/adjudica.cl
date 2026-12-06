"""Plazos de un subsidio ya ganado (CU-08). Las reglas son DATOS (plazos.json), no código.

  calcular("ds01", "2025-03-10")  ->  vencimiento, días restantes, estado, qué se puede pedir, pasos y citas.

Cada plazo de plazos.json lleva artículo, cita literal, URL y fecha de versión, copiados de
datos_demo/chunks.jsonl. `verificar_citas()` comprueba que cada cita siga existiendo literal en su fragmento:
si alguien actualiza el corpus y un artículo cambió, la prueba falla en vez de mostrar un plazo viejo.

Uso:  python motor/plazos.py            (pruebas: citas literales y casos vigente, por vencer y vencido)
      python motor/plazos.py ds01 2025-03-10 [hoy AAAA-MM-DD]
"""
import calendar
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REGLAS = json.load(open(AQUI / "plazos.json", encoding="utf-8"))
PROGRAMAS = REGLAS["programas"]
UMBRAL = REGLAS["umbral_por_vencer_dias"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre"]
AVISO = ("Orientación calculada con la fecha indicada y el texto del reglamento. La fecha que vale es la del "
         "certificado o de la resolución, y solo el SERVIU puede confirmar el estado del subsidio.")
# Cómo nombra la gente cada programa. El orden importa: «ds 10» antes que «ds 1».
ALIAS = [("ds10", r"\bds\s*\.?\s*10\b|\bd\.?s\.?\s*n?\W{0,2}10\b|habitabilidad rural"),
         ("ds49", r"\bds\s*\.?\s*49\b|\bd\.?s\.?\s*n?\W{0,2}49\b|fondo solidario"),
         ("ds52", r"\bds\s*\.?\s*52\b|\bd\.?s\.?\s*n?\W{0,2}52\b|subsidio de arriendo"),
         ("ds01", r"\bds\s*\.?\s*0?1\b|\bd\.?s\.?\s*n?\W{0,2}0?1\b|sectores medios|clase media"),
         ("ds19", r"\bds\s*\.?\s*19\b|integracion social"),
         ("ds27", r"\bds\s*\.?\s*27\b|mejoramiento"),
         ("leasing", r"leasing"), ("ds52", r"\barriendo\b")]


def plano(texto):
    texto = unicodedata.normalize("NFD", str(texto).lower())
    return "".join(ch for ch in texto if unicodedata.category(ch) != "Mn")


def sumar_meses(d, n):
    total = d.month - 1 + n
    anio, mes = d.year + total // 12, total % 12 + 1
    return date(anio, mes, min(d.day, calendar.monthrange(anio, mes)[1]))


def fecha_larga(d):
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def detectar_programa(texto):
    """Clave del programa nombrado en el texto (también los que no tienen regla, para decirlo), o None."""
    t = plano(texto)
    return next((clave for clave, patron in ALIAS if re.search(patron, t)), None)


def extraer_fecha(texto):
    """(fecha, precisión) dicha con palabras o números. Mes y año bastan: precisión «mes», día 1."""
    t = plano(texto)
    nombres = "|".join(MESES) + "|setiembre"
    try:
        if m := re.search(r"\b(20\d{2})-(\d{1,2})-(\d{1,2})\b", t):
            return date(int(m[1]), int(m[2]), int(m[3])), "dia"
        if m := re.search(r"\b(\d{1,2})[/-](\d{1,2})[/-](20\d{2})\b", t):
            return date(int(m[3]), int(m[2]), int(m[1])), "dia"
        if m := re.search(rf"\b(\d{{1,2}})\s*(?:de\s+)?({nombres})\s*(?:de\s+|del\s+)?(?:ano\s+)?(20\d{{2}})\b", t):
            return date(int(m[3]), MESES.index(m[2].replace("setiembre", "septiembre")) + 1, int(m[1])), "dia"
        if m := re.search(rf"\b({nombres})\s*(?:de\s+|del\s+)?(?:ano\s+)?(20\d{{2}})\b", t):
            return date(int(m[2]), MESES.index(m[1].replace("setiembre", "septiembre")) + 1, 1), "mes"
        if m := re.search(r"\b(\d{1,2})[/-](20\d{2})\b", t):
            return date(int(m[2]), int(m[1]), 1), "mes"
        if m := re.search(r"\b(20\d{2})-(\d{1,2})\b", t):
            return date(int(m[1]), int(m[2]), 1), "mes"
    except ValueError:  # 31 de febrero y similares
        return None, None
    return None, None


def _fuente(regla, nombre_doc):
    return {"doc": nombre_doc, "article": regla["articulo"], "url": regla["url"], "version": regla["version"],
            "quote": regla["cita"].replace("\n", " ")}


def calcular(programa, fecha, hoy=None, precision=None):
    """Plazos de `programa` desde `fecha` (date o texto AAAA-MM-DD / AAAA-MM). Lanza ValueError si no se puede."""
    if programa not in PROGRAMAS:
        motivo = REGLAS["sin_regla"].get(programa)
        raise ValueError(motivo or f"programa sin regla de plazos; disponibles: {', '.join(PROGRAMAS)}")
    if not isinstance(fecha, date):
        fecha, p = extraer_fecha(str(fecha))
        precision = precision or p
    if fecha is None:
        raise ValueError("fecha no reconocida; use AAAA-MM-DD o AAAA-MM")
    precision = precision or "dia"
    if isinstance(hoy, str):
        hoy = date.fromisoformat(hoy)
    hoy = hoy or date.today()
    if fecha > hoy:
        raise ValueError("la fecha indicada es posterior a hoy")
    if fecha.year < 2011:
        raise ValueError("la fecha es anterior a estos reglamentos (2011)")

    p = PROGRAMAS[programa]
    fechas, hitos = {"base": fecha}, []
    for h in p["hitos"]:
        fechas[h["clave"]] = sumar_meses(fechas[h["desde"]], h["meses"])
        hitos.append({"clave": h["clave"], "etiqueta": h["etiqueta"], "fecha": fechas[h["clave"]].isoformat(),
                      "fecha_texto": fecha_larga(fechas[h["clave"]]), "condicional": bool(h.get("condicional")),
                      "pasado": fechas[h["clave"]] < hoy, "tramo": h.get("tramo", ""), "regla": h["regla"], "fuente": _fuente(h, p["nombre"])})
    textos = {k: fecha_larga(v) for k, v in fechas.items()}
    venc = fechas["vencimiento"]
    dias = (venc - hoy).days
    estado = "vencido" if dias < 0 else "por_vencer" if dias < UMBRAL else "vigente"
    aprox = precision == "mes"
    # Con solo el mes, el vencimiento real cae entre el día 1 (lo que se calcula) y el último día de ese mes
    venc_max = venc.replace(day=calendar.monthrange(venc.year, venc.month)[1]) if aprox else venc
    incierto = aprox and venc < hoy <= venc_max
    if incierto:
        estado = "por_vencer"  # no se puede afirmar que venció sin el día exacto
        hitos[0]["pasado"] = False

    opciones = []
    for o in p["opciones"]:
        desde, hasta = fechas.get(o.get("desde")), fechas.get(o.get("hasta"))
        opciones.append({"titulo": o["titulo"], "texto": o["texto"].format(**textos), "fuente": _fuente(o, p["nombre"]),
                         "aplica_hoy": (desde is None or hoy > desde) and (hasta is None or hoy <= hasta),
                         "momento": "mas_adelante" if desde and hoy <= desde else "ya_paso" if hasta and hoy > hasta else "ahora"})

    cuando = f"{MESES[fecha.month - 1]} de {fecha.year}" if aprox else fecha_larga(fecha)
    sujeto = p["que_vence"][0].upper() + p["que_vence"][1:]
    if aprox:
        rango = f"entre el {venc.day} y el {fecha_larga(venc_max)}"
        if hoy > venc_max:
            resumen = f"{sujeto} del {p['corto']} venció {rango}, hace al menos {(hoy - venc_max).days} días."
        elif hoy > venc:
            resumen = (f"{sujeto} del {p['corto']} vence {rango}: según el día exacto, puede haber vencido hace "
                       f"pocos días o estar por vencer.")
        else:
            resumen = f"{sujeto} del {p['corto']} vence {rango}: quedan al menos {dias} días."
        resumen += f" Solo se indicó el mes ({cuando}); las fechas se cuentan desde el día 1. Revise el día exacto en el documento."
    elif estado == "vencido":
        resumen = f"{sujeto} del {p['corto']} venció el {textos['vencimiento']}, hace {-dias} días."
    elif dias == 0:
        resumen = f"{sujeto} del {p['corto']} vence hoy, {textos['vencimiento']}."
    else:
        resumen = f"{sujeto} del {p['corto']} vence el {textos['vencimiento']}: quedan {dias} días."

    fuentes, vistas = [], set()
    for f in [h["fuente"] for h in hitos] + [o["fuente"] for o in opciones if estado != "vigente"] + \
            [_fuente(c, p["nombre"]) for c in p.get("citas_pasos", []) if estado == "por_vencer"]:
        if f["quote"] not in vistas:
            vistas.add(f["quote"])
            fuentes.append(f)

    return {
        "programa": programa, "nombre": p["nombre"], "corto": p["corto"], "fecha_base": p["fecha_base"],
        "emision": fecha.isoformat(), "emision_texto": cuando, "precision": precision,
        "hoy": hoy.isoformat(), "hoy_texto": fecha_larga(hoy),
        "vencimiento": venc.isoformat(), "vencimiento_texto": textos["vencimiento"],
        "dias_restantes": dias, "estado": estado,
        "estado_texto": {"vigente": "Vigente", "por_vencer": f"Por vencer (menos de {UMBRAL} días)", "vencido": "Vencido"}[estado],
        "resumen": resumen, "hitos": hitos,
        "opciones": opciones,                     # qué se puede pedir; importa sobre todo si venció
        "incierto": incierto,                     # solo se dio el mes y el vencimiento cae en el mes en curso
        "pasos": (["Revisar hoy mismo el día exacto en el documento: el vencimiento cae este mes."] if incierto else []) +
                 [s.format(**textos) for s in p["pasos"][estado]],
        "fuentes": fuentes, "aviso": AVISO, "nota_umbral": REGLAS["nota_umbral"], "reglas_leidas_el": REGLAS["leido_el"],
    }


def regla_general(programa):
    """La regla sin fechas, para cuando todavía no se sabe cuándo se emitió el certificado."""
    p = PROGRAMAS[programa]
    fuentes = []
    for f in (_fuente(h, p["nombre"]) for h in p["hitos"]):
        if f not in fuentes:
            fuentes.append(f)
    return {"texto": " ".join(h["regla"] for h in p["hitos"]), "fecha_base": p["fecha_base"], "corto": p["corto"],
            "fuentes": fuentes, "opciones": [o["titulo"][0].lower() + o["titulo"][1:] for o in p["opciones"]],
            "fuentes_opciones": [_fuente(o, p["nombre"]) for o in p["opciones"]]}


def catalogo():
    """Programas con regla (para el formulario) y los que no la tienen, con el motivo."""
    return {"programas": [{"clave": k, "nombre": p["nombre"], "fecha_base": p["fecha_base"],
                           "vigencia_meses": p["hitos"][0]["meses"]} for k, p in PROGRAMAS.items()],
            "sin_regla": REGLAS["sin_regla"], "leido_el": REGLAS["leido_el"]}


def _reglas_con_cita():
    for clave, p in PROGRAMAS.items():
        for r in p["hitos"] + p["opciones"] + p.get("citas_pasos", []):
            yield clave, r


def verificar_citas(ruta_chunks=None):
    """Errores encontrados al contrastar plazos.json con el corpus (lista vacía = todo literal)."""
    ruta = Path(ruta_chunks or AQUI.parent / "datos_demo" / "chunks.jsonl")
    chunks = {c["id"]: c for c in map(json.loads, open(ruta, encoding="utf-8"))}
    junto = lambda s: re.sub(r"\s+", " ", s).strip()  # noqa: E731
    errores = []
    for clave, r in _reglas_con_cita():
        c = chunks.get(r["chunk"])
        if not c:
            errores.append(f"{clave}: no existe el fragmento {r['chunk']}")
            continue
        if junto(r["cita"]) not in junto(c["text"]):
            errores.append(f"{clave} {r['articulo']}: la cita no está literal en {r['chunk']}")
        if c.get("repealed"):
            errores.append(f"{clave} {r['articulo']}: el fragmento está derogado")
        for campo, valor in (("articulo", c["article"]), ("url", c["url"]), ("version", c["version_date"])):
            if r[campo] != valor:
                errores.append(f"{clave} {r['articulo']}: {campo} no coincide con el corpus ({valor})")
        # el número del plazo debe aparecer en la propia cita, no solo en el JSON
        if "meses" in r and not re.search(rf"\b{r['meses']} meses\b|\b{r['meses'] // 12} años\b", r["cita"]):
            errores.append(f"{clave} {r['articulo']}: la cita no menciona los {r['meses']} meses")
    return errores


def _pruebas():
    fallas = verificar_citas()
    n_citas = sum(1 for _ in _reglas_con_cita())

    def espera(nombre, real, esperado):
        if real != esperado:
            fallas.append(f"{nombre}: esperaba {esperado!r}, salió {real!r}")

    hoy = date(2026, 12, 6)
    v = calcular("ds01", "2026-01-15", hoy)                       # vigente
    espera("vigente.vencimiento", v["vencimiento"], "2027-10-15")
    espera("vigente.estado", v["estado"], "vigente")
    espera("vigente.dias", v["dias_restantes"], 313)
    pv = calcular("ds01", "2025-03-10", hoy)                      # por vencer: quedan 4 días
    espera("por_vencer.vencimiento", pv["vencimiento"], "2026-12-10")
    espera("por_vencer.estado", pv["estado"], "por_vencer")
    espera("por_vencer.dias", pv["dias_restantes"], 4)
    x = calcular("ds01", "2023-06-20", hoy)                       # vencido, dentro del plazo de cobro
    espera("vencido.vencimiento", x["vencimiento"], "2025-03-20")
    espera("vencido.estado", x["estado"], "vencido")
    espera("vencido.cobro", x["hitos"][1]["fecha"], "2026-09-20")
    espera("vencido.tope", x["hitos"][2]["fecha"], "2028-06-20")
    espera("vencido.opcion_hoy", [o["aplica_hoy"] for o in x["opciones"]], [False, True, False])
    espera("limite.90_dias", calcular("ds01", "2025-06-06", hoy)["estado"], "vigente")      # quedan 90 justos
    espera("limite.89_dias", calcular("ds01", "2025-06-05", hoy)["estado"], "por_vencer")
    espera("limite.vence_hoy", calcular("ds01", "2025-03-06", hoy)["estado"], "por_vencer")
    espera("limite.ayer", calcular("ds01", "2025-03-05", hoy)["estado"], "vencido")
    espera("fin_de_mes", calcular("ds49", "2024-05-31", hoy)["vencimiento"], "2026-02-28")  # no existe 31 de febrero
    espera("ds49.prorroga", calcular("ds49", "2024-05-31", hoy)["hitos"][1]["fecha"], "2027-02-28")
    espera("ds52.24_meses", calcular("ds52", "2025-01-20", hoy)["vencimiento"], "2027-01-20")
    espera("ds52.8_anios", calcular("ds52", "2025-01-20", hoy)["hitos"][1]["fecha"], "2033-01-20")
    espera("solo_mes", calcular("ds01", "2025-03", hoy)["precision"], "mes")
    espera("solo_mes.no_afirma_vencido", calcular("ds01", "2025-03", hoy)["estado"], "por_vencer")
    espera("solo_mes.incierto", calcular("ds01", "2025-03", hoy)["incierto"], True)
    espera("solo_mes.vencido", calcular("ds01", "2025-02", hoy)["estado"], "vencido")
    espera("programa.ds1_y_arriendo", detectar_programa("gané el DS1 y hoy arriendo"), "ds01")
    espera("fecha.palabras", extraer_fecha("gané el DS1 en marzo de 2025"), (date(2025, 3, 1), "mes"))
    espera("fecha.completa", extraer_fecha("el 15 de marzo del 2025"), (date(2025, 3, 15), "dia"))
    espera("fecha.barras", extraer_fecha("emitido el 10/03/2025"), (date(2025, 3, 10), "dia"))
    espera("fecha.ninguna", extraer_fecha("gané el DS1 hace poco"), (None, None))
    espera("programa.ds10", detectar_programa("me salió el DS 10"), "ds10")
    espera("programa.ds1", detectar_programa("gané el ds1"), "ds01")
    espera("programa.arriendo", detectar_programa("tengo el subsidio de arriendo"), "ds52")
    for nombre, args in {"futuro": ("ds01", "2027-01-01"), "sin_regla": ("ds19", "2025-01-01"), "basura": ("ds01", "ayer")}.items():
        try:
            calcular(*args, hoy)
            fallas.append(f"{nombre}: debió rechazarse")
        except ValueError:
            pass
    for f in fallas:
        print("FALLA", f)
    print(f"{'FALLA' if fallas else 'ok'}  plazos: {n_citas} citas literales verificadas contra el corpus, "
          f"{len(PROGRAMAS)} programas, casos vigente / por vencer / vencido")
    return 1 if fallas else 0


if __name__ == "__main__":
    if len(sys.argv) >= 3:
        r = calcular(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
        print(r["resumen"])
        for h in r["hitos"]:
            print(f"  {h['fecha']}  {h['etiqueta']}  ({h['fuente']['article']})")
        for o in r["opciones"]:
            print(f"  {'>' if o['aplica_hoy'] else ' '} {o['titulo']}: {o['texto']}")
        sys.exit(0)
    sys.exit(_pruebas())
