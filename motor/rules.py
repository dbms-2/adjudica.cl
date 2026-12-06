"""Elegibilidad como REGLAS deterministas. El modelo nunca decide si alguien califica: llama a check().

Cada regla lleva su fuente y la fecha de la ficha. Tres salidas posibles por programa:
  "cumple_requisitos_basicos" (nunca "elegible": la selección depende de puntaje y cupos),
  "no_cumple" (con el requisito que falla y su cita) y "falta_dato" (con la pregunta que hay que hacer).
Valores leídos el 2026-12-06 en ChileAtiende; los llamados cambian: revisar `valid_as_of` antes de la demo.
"""
from dataclasses import dataclass
from typing import Optional

CA = "https://www.chileatiende.gob.cl/fichas/"


@dataclass
class Household:
    age: Optional[int] = None
    rsh_percent: Optional[int] = None        # tramo RSH: 40, 50, 60, 70, 80, 90, 100
    savings_uf: Optional[float] = None
    owns_home: Optional[bool] = None         # postulante o cualquier integrante del grupo familiar que postula con él
    family_size: Optional[int] = None        # 1 = persona sola
    monthly_income_uf: Optional[float] = None
    has_disability: bool = False
    is_widow: bool = False
    is_indigenous: bool = False
    foreigner_without_permanent_residence: bool = False
    savings_account_months: Optional[int] = None


PROGRAMS = {
    "ds49_compra_individual": {
        "name": "DS 49, compra de vivienda de hasta 950 UF (llamado individual)", "url": CA + "37960",
        "valid_as_of": "2026-11-16", "max_rsh": 40, "min_savings_uf": 10, "requires_family": True,
        "needs_permanent_residence": True,
        "note": "La ficha avisa que el llamado individual DS 49 no se realizará en la fecha programada.",
    },
    "ds1_tramo1": {"name": "DS 1 tramo 1, vivienda de hasta 1.100 UF", "url": CA + "19094", "valid_as_of": "2026-11-27",
                   "max_rsh": 60, "max_rsh_senior": 90, "min_savings_uf": 30, "min_account_months": 12,
                   "needs_permanent_residence": True, "note": "La postulación cerró el 27-11-2026."},
    "ds1_tramo2": {"name": "DS 1 tramo 2, vivienda de hasta 1.600 UF", "url": CA + "5172", "valid_as_of": "2026-11-27",
                   "max_rsh": 80, "max_rsh_senior": 90, "min_savings_uf": 40, "min_account_months": 12,
                   "needs_permanent_residence": True, "note": "La postulación cerró el 27-11-2026."},
    "ds1_tramo3": {"name": "DS 1 tramo 3, vivienda de hasta 2.200 UF", "url": CA + "5436", "valid_as_of": "2026-11-27",
                   "max_rsh": None, "min_savings_uf": 80, "min_account_months": 12, "needs_permanent_residence": True,
                   "note": "Sobre el 90 % del RSH hay un límite de renta que la ficha no detalla. Cerró el 27-11-2026."},
    "ds52_arriendo": {"name": "DS 52, subsidio de arriendo (llamado regular)", "url": CA + "29888", "valid_as_of": "2026-12-03",
                      "max_rsh": 70, "min_savings_uf": 4, "requires_family": True, "income_range_uf": (7, 25),
                      "income_extra_per_member_over_3": 8, "note": "La postulación cerró el 07-08-2026."},
    "ds52_arriendo_mayores": {"name": "DS 52, arriendo para personas mayores o con discapacidad", "url": CA + "53223",
                              "valid_as_of": "2026-10-09", "max_rsh": 70, "min_savings_uf": 0, "min_age": 60,
                              "min_age_waived_if_disability": True, "min_income_uf": 5},
}


def check(h: Household, key: str) -> dict:
    p = PROGRAMS[key]
    fails, missing = [], []

    def need(value, question):
        if value is None:
            missing.append(question)
            return False
        return True

    if need(h.age, "¿Qué edad tiene quien postula?"):
        min_age = p.get("min_age", 18)
        if p.get("min_age_waived_if_disability") and h.has_disability:
            min_age = 18
        if h.age < min_age:
            fails.append(f"Edad mínima {min_age} años")
    if p.get("max_rsh") is not None and need(h.rsh_percent, "¿En qué tramo del Registro Social de Hogares está su hogar?"):
        limit = p["max_rsh"]
        if h.age is not None and h.age >= 60 and p.get("max_rsh_senior"):
            limit = p["max_rsh_senior"]
        if h.rsh_percent > limit:
            fails.append(f"El tramo del RSH no puede superar el {limit} %")
    if p["min_savings_uf"] and need(h.savings_uf, "¿Cuántas UF tiene en su cuenta de ahorro para la vivienda?"):
        if h.savings_uf < p["min_savings_uf"]:
            fails.append(f"Ahorro mínimo de {p['min_savings_uf']} UF (le faltan {p['min_savings_uf'] - h.savings_uf:g} UF)")
    if not key.startswith("ds52") and need(h.owns_home, "¿Usted o alguna de las personas que postulan con usted es dueño de una vivienda?"):
        if h.owns_home:
            fails.append("No ser propietario de una vivienda (postulante, cónyuge o conviviente)")
    if p.get("requires_family") and need(h.family_size, "¿Cuántas personas componen su grupo familiar?"):
        exempt = (h.age or 0) >= 60 or h.has_disability or h.is_widow or h.is_indigenous
        if h.family_size <= 1 and not (key.startswith("ds49") and exempt):
            fails.append("Debe postular con grupo familiar (no persona sola)")
    if p.get("income_range_uf") and need(h.monthly_income_uf, "¿Cuál es el ingreso mensual del grupo familiar, en UF?"):
        lo, hi = p["income_range_uf"]
        hi += p["income_extra_per_member_over_3"] * max(0, (h.family_size or 0) - 3)
        if not lo <= h.monthly_income_uf <= hi:
            fails.append(f"Ingreso familiar entre {lo} y {hi} UF mensuales")
    if p.get("min_income_uf") and need(h.monthly_income_uf, "¿Cuál es su ingreso mensual, en UF?"):
        if h.monthly_income_uf < p["min_income_uf"]:
            fails.append(f"Ingreso mínimo de {p['min_income_uf']} UF")
    if p.get("min_account_months") and need(h.savings_account_months, "¿Cuántos meses de antigüedad tiene su cuenta de ahorro?"):
        if h.savings_account_months < p["min_account_months"]:
            fails.append(f"Cuenta de ahorro con al menos {p['min_account_months']} meses de antigüedad")
    if p.get("needs_permanent_residence") and h.foreigner_without_permanent_residence:
        fails.append("Personas extranjeras: cédula con residencia definitiva")

    status = "no_cumple" if fails else ("falta_dato" if missing else "cumple_requisitos_basicos")
    return {"program": p["name"], "status": status, "fails": fails, "missing": missing,
            "source": p["url"], "valid_as_of": p["valid_as_of"], "note": p.get("note", "")}


def check_all(h: Household) -> list:
    order = {"cumple_requisitos_basicos": 0, "falta_dato": 1, "no_cumple": 2}
    return sorted((check(h, k) for k in PROGRAMS), key=lambda r: order[r["status"]])


if __name__ == "__main__":
    cases = {
        "Madre de 34, RSH 40 %, 2 hijos, 12 UF, sin vivienda, cuenta de 14 meses": Household(
            age=34, rsh_percent=40, savings_uf=12, owns_home=False, family_size=3, monthly_income_uf=14, savings_account_months=14),
        "Hombre solo de 29, RSH 60 %, 35 UF": Household(
            age=29, rsh_percent=60, savings_uf=35, owns_home=False, family_size=1, monthly_income_uf=20, savings_account_months=24),
        "Mujer de 68, pensión de 6 UF, RSH 70 %, sin ahorro": Household(
            age=68, rsh_percent=70, savings_uf=0, owns_home=False, family_size=1, monthly_income_uf=6, savings_account_months=0),
        "Solo se sabe la edad (30)": Household(age=30),
    }
    for label, h in cases.items():
        print("\n" + label)
        for r in check_all(h):
            detail = "; ".join(r["fails"] or r["missing"][:2])
            print(f"  [{r['status']:26s}] {r['program']}" + (f" -> {detail}" if detail else ""))
