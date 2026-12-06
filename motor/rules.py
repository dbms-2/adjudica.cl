"""Elegibilidad como REGLAS deterministas. El modelo nunca decide si alguien califica: llama a check().

Cada regla lleva su fuente y la fecha de la ficha. Tres salidas posibles por programa:
  "cumple_requisitos_basicos" (nunca "elegible": la selección depende de puntaje y cupos),
  "no_cumple" (con el requisito que falla y su cita) y "falta_dato" (con la pregunta que hay que hacer).
Valores leídos el 2026-12-06 en ChileAtiende; los llamados cambian: revisar `valid_as_of` antes de la demo.

Un programa solo se evalúa cuando APLICA al caso (`applies`): mejorar exige vivienda propia o haber declarado
esa necesidad; el DS 10 exige zona rural; construir en un terreno exige haber declarado uno. Sin esos datos,
check_all devuelve los seis programas de compra y arriendo. Lo que depende de cada llamado o del proyecto
(tramo máximo del DS 10, avalúo de la vivienda, tipo de obra) no se codifica: queda dicho en `note`.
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
    # Contexto del caso: no se pregunta en el formulario del hogar, lo deriva server.chequear de `situacion`.
    rural: Optional[bool] = None             # zona rural o localidad de hasta 5.000 habitantes
    has_land: Optional[bool] = None          # terreno propio o de un familiar donde construir
    wants_improvement: bool = False          # la necesidad declarada es mejorar o ampliar la vivienda


CONTEXT_FIELDS = ("rural", "has_land", "wants_improvement")
RSH_QUESTION = "¿En qué tramo del Registro Social de Hogares está su hogar?"
OWNER_QUESTION = "¿Usted o alguna de las personas que postulan con usted es dueño de una vivienda?"


PROGRAMS = {
    "ds49_compra_individual": {
        "name": "DS 49, compra de vivienda de hasta 950 UF (llamado individual)", "url": CA + "37960",
        "valid_as_of": "2026-11-16", "max_rsh": 40, "min_savings_uf": 10, "requires_family": True,
        "needs_permanent_residence": True, "ruta": "otra_vivienda", "owner": False,
        "note": "La ficha avisa que el llamado individual DS 49 no se realizará en la fecha programada.",
    },
    "ds1_tramo1": {"name": "DS 1 tramo 1, vivienda de hasta 1.100 UF", "url": CA + "19094", "valid_as_of": "2026-11-27",
                   "max_rsh": 60, "max_rsh_senior": 90, "min_savings_uf": 30, "min_account_months": 12, "ruta": "otra_vivienda", "owner": False,
                   "needs_permanent_residence": True, "note": "La postulación cerró el 27-11-2026."},
    "ds1_tramo2": {"name": "DS 1 tramo 2, vivienda de hasta 1.600 UF", "url": CA + "5172", "valid_as_of": "2026-11-27",
                   "max_rsh": 80, "max_rsh_senior": 90, "min_savings_uf": 40, "min_account_months": 12, "ruta": "otra_vivienda", "owner": False,
                   "needs_permanent_residence": True, "note": "La postulación cerró el 27-11-2026."},
    "ds1_tramo3": {"name": "DS 1 tramo 3, vivienda de hasta 2.200 UF", "url": CA + "5436", "valid_as_of": "2026-11-27",
                   "max_rsh": None, "min_savings_uf": 80, "min_account_months": 12, "ruta": "otra_vivienda", "owner": False, "needs_permanent_residence": True,
                   "note": "Sobre el 90 % del RSH hay un límite de renta que la ficha no detalla. Cerró el 27-11-2026."},
    "ds52_arriendo": {"name": "DS 52, subsidio de arriendo (llamado regular)", "url": CA + "29888", "valid_as_of": "2026-12-03",
                      "max_rsh": 70, "min_savings_uf": 4, "requires_family": True, "income_range_uf": (7, 25),
                      "income_extra_per_member_over_3": 8, "ruta": "arriendo", "note": "La postulación cerró el 07-08-2026."},
    "ds52_arriendo_mayores": {"name": "DS 52, arriendo para personas mayores o con discapacidad", "url": CA + "53223",
                              "valid_as_of": "2026-10-09", "max_rsh": 70, "min_savings_uf": 0, "min_age": 60,
                              "min_age_waived_if_disability": True, "min_income_uf": 5, "ruta": "arriendo"},
    # --- Construir en un terreno propio o de un familiar ---
    "ds49_sitio_propio": {
        "name": "DS 49, construir en sitio propio o densificación predial (postulación individual)", "url": CA + "82745",
        "valid_as_of": "2026-11-16", "ruta": "sitio_familiar", "applies": ("land",), "owner": False,
        "max_rsh": 50, "savings_by_rsh": ((40, 10), (100, 15)), "requires_family": True,
        "needs_permanent_residence": True,
        "note": "Se postula con una entidad patrocinante, cuando hay un llamado abierto. El tope del 50 % del RSH es el "
                "que la ficha da para sitio propio individual: si el terreno es de un familiar (densificación predial), "
                "confírmalo en el llamado. Según el proyecto puede pedirse ahorro adicional. No revisamos aquí el terreno.",
    },
    "ds10_sitio_residente": {
        "name": "DS 10, habitabilidad rural: construir en el sitio donde vive la familia", "url": CA + "83930",
        "valid_as_of": "2026-11-09", "ruta": "sitio_familiar", "applies": ("rural", "land"), "owner": False,
        "max_rsh": None, "savings_by_rsh": ((40, 10), (60, 30), (100, 50)), "no_savings_from_age": 60,
        "needs_permanent_residence": True,
        "note": "Para zonas rurales y localidades de hasta 5.000 habitantes; se postula con una Entidad de Gestión Rural. "
                "El tramo máximo del RSH lo fija cada llamado: no lo revisamos aquí. Desde los 60 años no se exige ahorro "
                "si estás dentro de ese tramo (el decreto lo asegura hasta el 40 %). El terreno se acredita de una de 13 "
                "formas: pregunta en el SERVIU cuál te corresponde. Un tercer dormitorio o un recinto productivo piden "
                "5 o 7 UF más cada uno.",
    },
    # --- Mejorar o ampliar la vivienda propia ---
    "ds27_mejoramiento": {
        "name": "DS 27, mejoramiento o ampliación de la vivienda (capítulo II)", "url": CA + "5180",
        "valid_as_of": "2026-11-03", "ruta": "mejorar", "applies": ("improvement", "urban"), "owner": True,
        "max_rsh": 60, "min_savings_uf": 3, "needs_permanent_residence": True,
        "note": "Para localidades urbanas de más de 5.000 habitantes. El ahorro de 3 UF es para mejoramiento: la ampliación "
                "pide 5 UF y la adecuación 7 UF. La vivienda debe ser social (avalúo fiscal de hasta 950 UF), o construida o "
                "comprada con subsidio, o construida por el SERVIU: no lo revisamos aquí. Se postula con una entidad "
                "patrocinante; en grupo, el tope del 60 % del RSH se aplica al 60 % de sus integrantes.",
    },
    "ds27_banco_materiales": {
        "name": "DS 27, Tarjeta Banco de Materiales para casas y departamentos (llamado 2026)", "url": CA + "146973",
        "valid_as_of": "2026-11-09", "ruta": "mejorar", "applies": ("improvement", "urban"), "owner": True,
        "max_rsh": 90, "min_savings_uf": 1, "needs_permanent_residence": True,
        "note": "Solo materiales, sin mano de obra. La postulación de este llamado va del 09-11-2026 al 09-12-2026. "
                "El ahorro de 1 UF sirve para techumbre, baño o pisos; los cierres perimetrales piden 2 UF. No revisamos "
                "aquí: ser dueño de la vivienda, tener una única vivienda y vivir en ella, que esté en una localidad urbana "
                "de más de 5.000 habitantes, con avalúo fiscal de hasta 2.000 UF y al menos 10 años de antigüedad, y no "
                "haber recibido el DS 255 o el DS 27 en los últimos 10 años.",
    },
    "ds10_mejoramiento": {
        "name": "DS 10, habitabilidad rural: mejorar o ampliar la vivienda", "url": CA + "111261",
        "valid_as_of": "2026-11-11", "ruta": "mejorar", "applies": ("rural", "improvement"),
        "max_rsh": None, "savings_by_rsh": ((40, 3), (60, 5), (100, 7)), "no_savings_from_age": 60,
        "needs_permanent_residence": True,
        "note": "Para zonas rurales y localidades de hasta 5.000 habitantes; se postula con una Entidad de Gestión Rural. "
                "El tramo máximo del RSH lo fija cada llamado: no lo revisamos aquí. Desde los 60 años no se exige ahorro "
                "si estás dentro de ese tramo. El ahorro indicado es para mejoramiento; la ampliación pide 5 UF hasta el "
                "60 % del RSH y 7 UF desde el 70 %. Hay que acreditar que dispones de la vivienda y que es de las que cubre "
                "el programa (por ejemplo, social con avalúo fiscal de hasta 500 UF o construida con subsidio).",
    },
}


def applies(h: Household, key: str) -> bool:
    """¿Tiene sentido evaluar este programa para el caso? Evita llenar la respuesta de «no cumple» que nadie pidió."""
    tests = {
        "improvement": h.owns_home is True or h.wants_improvement,
        "rural": h.rural is True,
        "urban": h.rural is not True,     # sin zona declarada se evalúa y la nota avisa del requisito
        "land": h.has_land is True,
    }
    return all(tests[c] for c in PROGRAMS[key].get("applies", ()))


def check(h: Household, key: str) -> dict:
    p = PROGRAMS[key]
    fails, missing = [], []

    def need(value, question):
        if value is None:
            if question not in missing:
                missing.append(question)
            return False
        return True

    if need(h.age, "¿Qué edad tiene quien postula?"):
        min_age = p.get("min_age", 18)
        if p.get("min_age_waived_if_disability") and h.has_disability:
            min_age = 18
        if h.age < min_age:
            fails.append(f"Edad mínima {min_age} años")
    if p.get("max_rsh") is not None and need(h.rsh_percent, RSH_QUESTION):
        limit = p["max_rsh"]
        if h.age is not None and h.age >= 60 and p.get("max_rsh_senior"):
            limit = p["max_rsh_senior"]
        if h.rsh_percent > limit:
            fails.append(f"El tramo del RSH no puede superar el {limit} %")
    min_savings = p.get("min_savings_uf", 0)
    if p.get("savings_by_rsh"):
        # El ahorro depende del tramo. Sin tramo solo se puede afirmar el mínimo más bajo; el tramo se pide.
        tiers = p["savings_by_rsh"]
        if p.get("no_savings_from_age") and h.age is not None and h.age >= p["no_savings_from_age"]:
            min_savings = 0
        elif need(h.rsh_percent, RSH_QUESTION):
            min_savings = next(uf for top, uf in tiers if h.rsh_percent <= top)
        else:
            min_savings = min(uf for _, uf in tiers)
    if min_savings and need(h.savings_uf, "¿Cuántas UF tiene en su cuenta de ahorro para la vivienda?"):
        if h.savings_uf < min_savings:
            fails.append(f"Ahorro mínimo de {min_savings} UF (le faltan {min_savings - h.savings_uf:g} UF)")
    if p.get("owner") is not None and need(h.owns_home, OWNER_QUESTION):
        if h.owns_home and not p["owner"]:
            fails.append("No ser propietario de una vivienda (postulante, cónyuge o conviviente)")
        elif p["owner"] and not h.owns_home:
            fails.append("Ser propietario o asignatario de la vivienda que se quiere mejorar")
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
    return {"key": key, "ruta": p["ruta"], "program": p["name"], "status": status, "fails": fails, "missing": missing,
            "source": p["url"], "valid_as_of": p["valid_as_of"], "note": p.get("note", "")}


def check_all(h: Household) -> list:
    order = {"cumple_requisitos_basicos": 0, "falta_dato": 1, "no_cumple": 2}
    return sorted((check(h, k) for k in PROGRAMS if applies(h, k)), key=lambda r: order[r["status"]])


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
