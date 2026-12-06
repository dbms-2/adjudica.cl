"""Clasifica cada hogar de un catastro: qué programa le corresponde, si cumple los requisitos básicos, qué le
falta y en qué lista de trabajo cae. No decide nada: ordena a quién contactar primero. Usa las mismas piezas
que la ventanilla: programas como datos (territorio/programas.json), reglas (rules.py) y plazos (plazos.py).
"""
import json
import re
from datetime import date
from pathlib import Path

import plazos
import rules

PROG = json.load(open(Path(__file__).resolve().parent.parent / "territorio" / "programas.json", encoding="utf-8"))
NOMBRE = {p["id"]: p.get("corto") or p["nombre"] for p in PROG["programas"]}
A_REGLA = {"ds49": "ds49_compra_individual", "ds1_t1": "ds1_tramo1", "ds1_t2": "ds1_tramo2", "ds1_t3": "ds1_tramo3"}
LISTAS = [
    ("por_vencer", "Subsidio por vencer", "Ganaron un subsidio y el plazo vence en menos de 90 días. Contactar esta semana."),
    ("vencido", "Subsidio vencido", "El plazo ya venció. Revisar si aún pueden presentarlo a cobro o pedir un nuevo plazo."),
    ("listo", "Cumplen y no han postulado", "Cumplen los requisitos básicos del programa que les corresponde. Avisar del próximo llamado."),
    ("falta_poco", "Les falta ahorro o antigüedad", "Solo les falta ahorro o meses de cuenta. Orientar para que lleguen al próximo llamado."),
    ("ampliacion", "Ampliación de la vivienda", "Vivienda hacinada que se puede ampliar, hasta el tramo 60 %. Difundir el DS 27."),
    ("no_cumple", "No cumplen hoy", "Falla un requisito que no depende del ahorro. Revisar caso a caso."),
    ("sin_programa", "Sin programa que calce", "Su necesidad y tramo no calzan con ningún programa cargado."),
    ("vigente", "Subsidio vigente", "Ganaron un subsidio y el plazo está vigente. Seguimiento normal."),
]
SOLO_AHORRO = ("Ahorro mínimo", "Cuenta de ahorro")


def principal(nec, tramo):
    for p in PROG["programas"]:
        if not p.get("alternativa") and nec in p["necesidades"] and tramo <= p["tramo_max"]:
            return p["id"]
    return None


def clasificar(h, hoy=None):
    hoy = hoy or date.today()
    r = dict(h)
    if h.get("estado") == "gano":
        try:
            c = plazos.calcular(h["gano"], h["fecha"], hoy=hoy)
            r.update(lista=c["estado"], rec=h["gano"], rec_nombre=c["corto"], vence=c["vencimiento"], dias=c["dias_restantes"],
                     detalle=c["resumen"], accion=c["pasos"][0] if c["pasos"] else "")
        except ValueError as e:
            r.update(lista="vigente", rec=h["gano"], rec_nombre=h["gano"], detalle=str(e), accion="")
        return r
    rec = principal(h["nec"], h["tramo"])
    r.update(rec=rec, rec_nombre=NOMBRE.get(rec, "Ninguno"))
    hogar = rules.Household(age=h["edad"], rsh_percent=h["tramo"], savings_uf=h["ahorro"], owns_home=False, family_size=h["n"],
                            monthly_income_uf=h["ingreso"], has_disability=h.get("disc", False),
                            foreigner_without_permanent_residence=h.get("sin_res", False), savings_account_months=h["cuenta"])
    arr = rules.check(hogar, "ds52_arriendo_mayores" if h["edad"] >= 60 else "ds52_arriendo")
    r["arriendo"] = arr["status"] == "cumple_requisitos_basicos" and h["nec"] in ("allegado", "nucleo_hacinado")
    if rec is None:
        r.update(lista="sin_programa", detalle="Su necesidad y tramo no calzan con un programa cargado.", accion="Revisar el caso en la oficina.")
    elif rec == "ds27":
        r.update(lista="ampliacion", detalle="Perfil para ampliación; los requisitos de detalle del DS 27 no están modelados.",
                 accion="Informar del llamado de mejoramiento y ampliación.")
    else:
        c = rules.check(hogar, A_REGLA[rec])
        if c["status"] == "cumple_requisitos_basicos":
            via = " El llamado individual no se hizo en 2026: orientar hacia un comité." if rec == "ds49" else ""
            r.update(lista="listo", detalle="Cumple los requisitos básicos." + via, accion="Avisar del próximo llamado.")
        elif all(f.startswith(SOLO_AHORRO) for f in c["fails"]):
            r.update(lista="falta_poco", detalle="; ".join(c["fails"]) + ".", accion="Orientar sobre la cuenta de ahorro para la vivienda.")
        else:
            r.update(lista="no_cumple", detalle="; ".join(c["fails"]) + ".", accion="Revisar el caso en la oficina.")
    r["detalle"] = re.sub(r"(\d)\.(\d)", r"\1,\2", r["detalle"])
    if r.get("estado") == "postulo":
        r["detalle"] += " Ya postuló y no fue seleccionado."
    return r


def procesar(catastro, hoy=None):
    hogares = [clasificar(h, hoy) for h in catastro["hogares"]]
    cuenta = {k: 0 for k, _, _ in LISTAS}
    for h in hogares:
        cuenta[h["lista"]] += 1
    return {**{k: v for k, v in catastro.items() if k != "hogares"}, "hogares": hogares,
            "listas": [{"id": k, "titulo": t, "texto": x, "hogares": cuenta[k]} for k, t, x in LISTAS],
            "necesidades": PROG["necesidades"], "aviso": "Datos de ejemplo: ningún hogar corresponde a una familia real. "
            "El sistema ordena a quién contactar; la decisión es del equipo municipal y la selección, del SERVIU."}
