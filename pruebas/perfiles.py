"""Matriz de perfiles: qué decide el sistema para cada tipo de hogar, en sus tres capas.

  1. motor/rules.py           estado por programa (cumple_requisitos_basicos, falta_dato, no_cumple)
  2. server.clasificar_caso   lista en que cae el caso en la bandeja de la oficina
  3. web/src/habita/adi.jsx   recomendación que el asistente le da al vecino

Cada perfil declara lo que se espera; si el sistema responde otra cosa, la prueba falla.
Los perfiles marcados DIVERGE documentan casos donde la bandeja y el asistente no dicen lo mismo.

Uso:
  .venv/bin/python pruebas/perfiles.py              tabla y veredicto (sale con 1 si algo no calza)
  .venv/bin/python pruebas/perfiles.py --json       lo mismo como JSON, para el mapa de docs/flujo
  .venv/bin/python pruebas/perfiles.py --hogar age=34 family_size=3 rsh_percent=40 savings_uf=12 \\
        savings_account_months=14 monthly_income_uf=14 owns_home=false      un hogar suelto
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
os.environ.setdefault("DEMO_NO_ENV", "1")                       # sin modelo: aquí solo se prueban reglas
os.environ.setdefault("HABITA_CASOS", os.devnull)               # no se toca la bandeja de la demo
sys.path.insert(0, str(RAIZ))
import server  # noqa: E402

CORTO = {"ds49_compra_individual": "DS49", "ds1_tramo1": "DS1-T1", "ds1_tramo2": "DS1-T2", "ds1_tramo3": "DS1-T3",
         "ds52_arriendo": "DS52", "ds52_arriendo_mayores": "DS52-M",
         # Solo se evalúan cuando aplican al caso (terreno, zona rural, vivienda propia o querer mejorar): «-» si no.
         "ds49_sitio_propio": "DS49-SP", "ds10_sitio_residente": "DS10-SR", "ds27_mejoramiento": "DS27",
         "ds27_banco_materiales": "BANCO", "ds10_mejoramiento": "DS10-M"}
SIGNO = {"cumple_requisitos_basicos": "SI", "falta_dato": "?", "no_cumple": "no"}


def h(age, family_size, rsh_percent, savings_uf, savings_account_months, monthly_income_uf, owns_home, **situacion):
    """Las siete respuestas del portal, en el orden en que se preguntan. None = «No lo sé todavía».
    Lo que venga con nombre (necesidad, sitio_familiar, zona, prioridad) es la situación declarada."""
    hogar = dict(age=age, family_size=family_size, rsh_percent=rsh_percent, savings_uf=savings_uf,
                 savings_account_months=savings_account_months, monthly_income_uf=monthly_income_uf, owns_home=owns_home)
    return {**hogar, "situacion": situacion} if situacion else hogar


# (nombre, hogar, programas que debe cumplir, lista esperada en la bandeja, tono esperado del asistente, por qué importa)
PERFILES = [
    ("María: madre de 34, dos hijos, tramo 40 %", h(34, 3, 40, 12, 14, 14, False), {"DS49", "DS52"}, "listo", "calza",
     "Caso base de la demo: vulnerable, con ahorro mínimo y familia."),
    ("Joven solo de 29, tramo 60 %, 35 UF", h(29, 1, 60, 35, 24, 20, False), {"DS1-T1"}, "listo", "calza",
     "Persona sola: el DS 49 y el arriendo regular exigen grupo familiar; el DS 1 no."),
    ("Adulta mayor sola de 68, pensión de 6 UF, sin ahorro", h(68, 1, 70, 0, 0, 6, False), {"DS52-M"}, "listo", "calza",
     "El arriendo para mayores no pide ahorro ni grupo familiar; pide 60 años e ingreso de 5 UF."),
    ("Pareja de 62, tramo 90 %, 45 UF", h(62, 2, 90, 45, 18, 30, False), {"DS1-T1", "DS1-T2"}, "listo", "calza",
     "Desde los 60 años el tope del DS 1 tramos 1 y 2 sube al 90 %."),
    ("La misma pareja con 59 años", h(59, 2, 90, 45, 18, 30, False), set(), "falta_poco", "cerca",
     "Un año menos y el tramo 90 % la deja fuera de los tramos 1 y 2; al tramo 3 le faltan 35 UF."),
    ("Familia de 4, tramo 80 %, 85 UF, ingreso 45 UF", h(40, 4, 80, 85, 36, 45, False), {"DS1-T2", "DS1-T3"}, "listo", "calza",
     "Sector medio: fuera del DS 49 y del arriendo por tramo; dentro del DS 1."),
    ("María sin saber su tramo", h(34, 3, None, 12, 14, 14, False), set(), "falta_dato", "dato",
     "«No lo sé todavía» en el Registro Social: nada se descarta, se pide el dato."),
    ("Dueño de casa, 45 años, familia de 3, tramo 50 %", h(45, 3, 50, 50, 24, 15, True), {"DS52", "DS27", "BANCO"}, "listo", "calza",
     "Ser propietario cierra la compra, pero el motor no lo revisa para el arriendo. Desde «rutas-3», declarar vivienda "
     "propia suma los dos programas para mejorarla (DS 27), que este hogar cumple."),
    ("Menor de edad (17)", h(17, 1, 40, 0, 0, 0, False), set(), "no_cumple", "no",
     "Bajo 18 años no cumple ningún programa."),
    ("Familia de 5 con ingreso de 40 UF, tramo 70 %", h(38, 5, 70, 4, 0, 40, False), {"DS52"}, "listo", "calza",
     "El tope de ingreso del arriendo sube 8 UF por integrante sobre 3: con 5 personas llega a 41 UF."),
    ("La misma familia pero de 3 personas", h(38, 3, 70, 4, 0, 40, False), set(), "falta_poco", "cerca",
     "Con 3 personas el tope es 25 UF y queda fuera del arriendo. Igual cae en «le falta ahorro»: el DS 1 tramo 3 "
     "no mira el tramo ni el ingreso, así que a casi todo adulto sin vivienda «solo le falta ahorro» (aquí, 76 UF)."),
    ("Familia vulnerable con 6 UF de ahorro e ingreso de 5 UF", h(34, 3, 40, 6, 14, 5, False), set(), "falta_poco", "cerca",
     "Solo falla por ahorro en el DS 49 (faltan 4 UF) y en el arriendo falla por ingreso mínimo."),
    ("Valores justo en el límite", h(18, 2, 40, 10, 12, 7, False), {"DS49", "DS52"}, "listo", "calza",
     "Los límites son inclusivos: 18 años, 40 %, 10 UF y 7 UF de ingreso cumplen."),
    ("Profesional de 30, tramo 100 %, 20 UF", h(30, 2, 100, 20, 12, 50, False), set(), "falta_poco", "cerca",
     "Sobre el 80 % solo queda el DS 1 tramo 3, que no mira el tramo: le faltan 60 UF."),
    ("DIVERGE · cuenta nueva: 35 UF pero solo 6 meses", h(30, 1, 60, 35, 6, 20, False), set(), "falta_poco", "no",
     "La bandeja dice «le falta ahorro o antigüedad», pero el asistente responde «hoy no calzas»."),
    ("DIVERGE · ahorro con decimales: 7,5 UF", h(34, 3, 40, 7.5, 14, 5, False), set(), "falta_poco", "cerca",
     "Al DS 49 le faltan 2,5 UF, pero el asistente borra el punto decimal y le dice al vecino que le faltan 25 UF."),
    ("DIVERGE · dueño que no sabe su tramo y falla en compra y arriendo", h(30, 1, None, 0, 0, 3, True), set(), "falta_dato", "cerca",
     "La bandeja lo deja en «falta un dato». Hasta «rutas-2» el asistente decía «hoy no calzas»; desde «rutas-3», por ser "
     "dueño se evalúan los programas para mejorar su vivienda y el respaldo del asistente dice «estás más cerca»: "
     "a la tarjeta Banco de Materiales del DS 27 solo le falta 1 UF de ahorro (el tramo sigue sin saberse)."),
    # --- Caminos nuevos: mejorar la vivienda, zona rural y construir en un terreno ---
    ("Dueña de 52 que quiere ampliar, tramo 50 %, 6 UF", h(52, 3, 50, 6, 20, 40, True, necesidad="mejorar", zona="urbana"),
     {"DS27", "BANCO"}, "listo", "calza",
     "Quiere ampliar su casa: cumple el DS 27 (hasta 60 %, 5 UF para ampliar) y el Banco de Materiales. Con ingreso "
     "de 40 UF queda fuera del arriendo, y eso no importa: la bandeja la clasifica por los programas de mejoramiento."),
    ("Familia rural con terreno propio, tramo 40 %, 12 UF", h(38, 4, 40, 12, 14, 12, False, necesidad="independencia",
                                                              sitio_familiar="propio", zona="rural"),
     {"DS49", "DS52", "DS49-SP", "DS10-SR"}, "listo", "calza",
     "Terreno a su nombre en zona rural: se abren el DS 49 en sitio propio y el DS 10 en sitio del residente (10 UF)."),
    ("Persona mayor rural de 72, sola, sin ahorro, quiere mejorar", h(72, 1, 40, 0, 0, 4, True, necesidad="mejorar", zona="rural"),
     {"DS10-M"}, "listo", "calza",
     "En zona rural corresponde el DS 10, no el DS 27. Desde los 60 años no se exige ahorro. Con 4 UF de ingreso "
     "no alcanza el arriendo para mayores (5 UF)."),
    ("Dueño urbano en tramo 100 % que quiere mejorar", h(41, 3, 100, 4, 24, 20, True, necesidad="mejorar", zona="urbana"),
     set(), "no_cumple", "no",
     "El DS 27 llega al 60 % y el Banco de Materiales al 90 %: sobre eso no hay programa de mejoramiento cargado."),
]
TONOS = {"calza": "Mi recomendación: calzas", "dato": "nos falta un dato", "cerca": "Estás más cerca", "no": "Hoy no calzas"}


def recomendaciones(resultados):
    """Ejecuta el recomendarVecino real del frontend (adi.jsx) con Node, para no reescribir su lógica aquí."""
    web = RAIZ / "web"
    esbuild = web / "node_modules" / ".bin" / "esbuild"
    if not esbuild.exists():
        return [None] * len(resultados)
    with tempfile.TemporaryDirectory(dir=web) as tmp:
        salida = Path(tmp) / "adi.mjs"
        subprocess.run([str(esbuild), str(web / "src/habita/adi.jsx"), "--bundle", "--format=esm", "--platform=node",
                        "--jsx=automatic", "--log-level=error", f"--outfile={salida}"], check=True)
        guion = (f"import {{recomendarVecino}} from {json.dumps(str(salida))};"
                 "let t='';process.stdin.on('data',d=>t+=d).on('end',()=>"
                 "console.log(JSON.stringify(JSON.parse(t).map(recomendarVecino))))")
        r = subprocess.run(["node", "--input-type=module", "-e", guion], input=json.dumps(resultados),
                           capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def evaluar(hogar):
    r = server.chequear(hogar)
    lista, detalle = server.clasificar_caso(r["programas"], r["evaluacion"]["situacion"])
    return {"respuesta": r, "programas": {CORTO[p["key"]]: p for p in r["programas"]}, "lista": lista, "detalle": detalle}


def main():
    args = sys.argv[1:]
    if args[:1] == ["--hogar"]:
        hogar = {}
        for par in args[1:]:
            k, v = par.split("=", 1)
            hogar[k] = {"true": True, "false": False}.get(v.lower(), v)
        e = evaluar(hogar)
        e["asistente"] = recomendaciones([e["respuesta"]])[0]
        for corto, p in e["programas"].items():
            print(f"  {corto:7s} {p['status']:26s} {'; '.join(p['fails'] or p['missing'])}")
        print(f"\n  Bandeja:   {e['lista']} · {e['detalle']}\n  Asistente: {e['asistente']}")
        return 0
    filas = [dict(nombre=n, hogar=hg, espera_cumple=sorted(c), espera_lista=l, espera_tono=t, porque=pq, **evaluar(hg))
             for n, hg, c, l, t, pq in PERFILES]
    # Desde «rutas-1» el vecino ve el resumen de rutas y no la recomendación por programa; desde «rutas-2»
    # es el resumen escrito para la familia (evaluacion.vecino.resumen), no el técnico de la oficina.
    # Aquí se comprueban las dos: la que se muestra hoy y la rama por programa, que queda como respaldo.
    visibles = recomendaciones([f["respuesta"] for f in filas])
    respaldo = recomendaciones([{k: v for k, v in f["respuesta"].items() if k != "evaluacion"} for f in filas])
    for f, texto, visible in zip(filas, respaldo, visibles):
        f["asistente"] = texto
        f["asistente_visible"] = visible
        f["visible_ok"] = visible is None or visible.startswith(f["respuesta"]["evaluacion"]["vecino"]["resumen"])
        f["cumple"] = sorted(k for k, p in f["programas"].items() if p["status"] == "cumple_requisitos_basicos")
        f["tono"] = next((k for k, frase in TONOS.items() if texto and frase in texto), None)
        f["ok"] = (f["cumple"] == f["espera_cumple"] and f["lista"] == f["espera_lista"]
                   and (texto is None or f["tono"] == f["espera_tono"]) and f["visible_ok"])
        del f["respuesta"]
    if "--json" in args:
        print(json.dumps(filas, ensure_ascii=False, indent=1))
    else:
        print(f"{'':5s} {'perfil':58s} " + " ".join(f"{c:7s}" for c in CORTO.values()) + " bandeja      asistente")
        for f in filas:
            celdas = " ".join(f"{SIGNO[f['programas'][c]['status']] if c in f['programas'] else '-':7s}" for c in CORTO.values())
            print(f"{'ok' if f['ok'] else 'FALLA':5s} {f['nombre'][:58]:58s} {celdas} {f['lista']:12s} {f['tono'] or 'sin node'}")
        print(f"\n{sum(f['ok'] for f in filas)} de {len(filas)} perfiles responden lo esperado.")
    return 0 if all(f["ok"] for f in filas) else 1


if __name__ == "__main__":
    sys.exit(main())
