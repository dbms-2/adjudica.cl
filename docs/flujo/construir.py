"""Arma docs/flujo/index.html: los diagramas, la tabla de umbrales y la matriz de perfiles, todo leído del código.

Uso (desde la raíz del repositorio):
  ~/.claude/skills/diagramas-arquitectura/scripts/render.sh docs/flujo     # solo si cambiaste un .puml
  .venv/bin/python docs/flujo/construir.py
"""
import html
import importlib.util
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
sys.path.insert(0, str(RAIZ / "motor"))
import rules  # noqa: E402
import rutas  # noqa: E402

INLINAR = Path.home() / ".claude/skills/diagramas-arquitectura/scripts/inlinar_svg.py"
sys.argv = ["inlinar", str(AQUI)]
spec = importlib.util.spec_from_file_location("inlinar", INLINAR)
inl = importlib.util.module_from_spec(spec)
_argv = sys.argv
try:
    spec.loader.exec_module(inl)
except SystemExit:
    pass
inl.UML = str(AQUI)
e = html.escape

FIGURAS = [
    ("01-reglas-por-programa", "Diagrama 1 · reglas por programa",
     "Demuestra que el resultado de un programa no depende del orden de las respuestas: los ocho requisitos se revisan siempre, y basta una falla para «no cumple» aunque además falte un dato.", 1100),
    ("02-bandeja-y-asistente", "Diagrama 2 · de las respuestas al resultado: programas condicionales, 4 caminos y llamados",
     "Demuestra qué programas se evalúan según el caso, cómo se elige el camino sugerido, que los llamados abiertos van fuera de la evaluación, y dónde se separan lo que lee la familia (asistente y guía) y lo que ordena la oficina (bandeja).", None),
    ("03-circuito", "Diagrama 3 · circuito familia → oficina → familia",
     "Demuestra que el caso guardado se calcula en el servidor, no con lo que diga el navegador, y que la familia nunca recibe datos de contacto ni notas internas.", 1100),
    ("04-estados-del-caso", "Diagrama 4 · estados de un caso",
     "Demuestra que seguimiento y orientación son independientes y que el servidor no impone un orden entre los estados.", 900),
]


def tabla_umbrales():
    def v(x, sufijo=""):
        return "—" if x in (None, False, 0) else f"{x}{sufijo}"
    filas = ""
    for k, p in rules.PROGRAMS.items():
        ingreso = (f"{p['income_range_uf'][0]} a {p['income_range_uf'][1]} UF (+{p['income_extra_per_member_over_3']} por integrante sobre 3)"
                   if p.get("income_range_uf") else f"mínimo {p['min_income_uf']} UF" if p.get("min_income_uf") else "—")
        tramo = "no se revisa" if p.get("max_rsh") is None else f"{p['max_rsh']} %" + (f" ({p['max_rsh_senior']} % desde los 60 años)" if p.get("max_rsh_senior") else "")
        if p.get("savings_by_rsh"):  # el ahorro depende del tramo
            ahorro = "; ".join(f"{uf} UF hasta el {tope} %" for tope, uf in p["savings_by_rsh"])
            if p.get("no_savings_from_age"):
                ahorro += f" (sin ahorro desde los {p['no_savings_from_age']} años)"
        else:
            ahorro = v(p.get("min_savings_uf"), " UF")
        vivienda = {None: "—", False: "no ser dueño", True: "ser dueño de la vivienda"}[p.get("owner")]
        aplica = {"land": "declaró un terreno", "rural": "zona rural", "urban": "no es zona rural",
                  "improvement": "es dueño o quiere mejorar"}
        cuando = " y ".join(aplica[c] for c in p.get("applies", ())) or "siempre"
        filas += (f"<tr><th>{e(p['name'])}<small>ficha del {e(p['valid_as_of'])} · camino: {e(p['ruta'])}</small></th><td>{e(cuando)}</td>"
                  f"<td>{p.get('min_age', 18)} años</td><td>{tramo}</td>"
                  f"<td>{ahorro}</td><td>{v(p.get('min_account_months'), ' meses')}</td>"
                  f"<td>{'sí' if p.get('requires_family') else '—'}</td><td>{ingreso}</td>"
                  f"<td>{vivienda}</td></tr>")
    return ("<table><thead><tr><th>Programa</th><th>Se evalúa cuando</th><th>Edad mínima</th><th>Tramo máximo</th><th>Ahorro mínimo</th><th>Antigüedad cuenta</th>"
            "<th>Grupo familiar</th><th>Ingreso mensual</th><th>Vivienda</th></tr></thead><tbody>" + filas + "</tbody></table>")


def tabla_perfiles():
    r = subprocess.run([sys.executable, str(RAIZ / "pruebas/perfiles.py"), "--json"], capture_output=True, text=True)
    perfiles = json.loads(r.stdout)
    cols = ["DS49", "DS1-T1", "DS1-T2", "DS1-T3", "DS52", "DS52-M"]
    signo = {"cumple_requisitos_basicos": ("sí", "ok"), "falta_dato": ("?", "duda"), "no_cumple": ("no", "no")}
    campos = [("age", "edad"), ("family_size", "personas"), ("rsh_percent", "tramo"), ("savings_uf", "ahorro UF"),
              ("savings_account_months", "meses cuenta"), ("monthly_income_uf", "ingreso UF"), ("owns_home", "dueño")]
    filas = ""
    for p in perfiles:
        hogar = " · ".join(f"{n} {('sí' if val else 'no') if isinstance(val, bool) else 'no sabe' if val is None else val}"
                           for k, n in campos for val in [p["hogar"][k]])
        celdas = ""
        for c in cols:
            pr = p["programas"][c]
            txt, cls = signo[pr["status"]]
            celdas += f'<td class="{cls}" title="{e("; ".join(pr["fails"] + pr["missing"]) or "cumple")}">{txt}</td>'
        diverge = ' class="diverge"' if p["nombre"].startswith("DIVERGE") else ""
        filas += (f"<tr{diverge}><th>{e(p['nombre'])}<small>{e(hogar)}</small><small class='pq'>{e(p['porque'])}</small></th>{celdas}"
                  f"<td>{e(p['lista'])}<small>{e(p['detalle'])}</small></td><td class='adi'>{e(p['asistente'] or 'sin Node')}</td></tr>")
    ok = sum(p["ok"] for p in perfiles)
    return (f"<p class='nota'>{ok} de {len(perfiles)} perfiles responden lo esperado. Pasa el mouse sobre una celda para ver el requisito que falla.</p>"
            "<div class='scroll'><table class='perfiles'><thead><tr><th>Perfil</th>" + "".join(f"<th>{c}</th>" for c in cols) +
            "<th>Bandeja de la oficina</th><th>Lo que dice el asistente</th></tr></thead><tbody>" + filas + "</tbody></table></div>")


PAGINA = """<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mapa del flujo de decisión</title>
<style>
:root{--bg:#fff;--surface:#fff;--surface-2:#f3f5f8;--line:#d9dee6;--ink:#14181f;--muted:#5a6472;--faint:#7b8594;--acc:#2b5c8a;--bad:#b4471f;--ok:#2e6b4f;--badbg:#faede7;--okbg:#e8f1ec;--accbg:#e9f0f7;
 --mono:ui-monospace,Menlo,Consolas,monospace;--sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
@media (prefers-color-scheme: dark){:root{--bg:#161b22;--surface:#161b22;--surface-2:#1d242e;--line:#2f3945;--ink:#e4e8ee;--muted:#98a2b1;--faint:#7b8594;--acc:#7fb2e0;--bad:#e08256;--ok:#6db58c;--badbg:#3a251c;--okbg:#1c3327;--accbg:#1c2c3d}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 var(--sans)}
main{max-width:1240px;margin:0 auto;padding:40px 24px 80px}
h1{font-size:32px;line-height:1.15;margin:0 0 10px;letter-spacing:-.01em;text-wrap:balance}h2{font-size:22px;margin:56px 0 8px}
p{max-width:72ch;margin:10px 0}.bajada{font-size:18px;color:var(--muted)}.nota{color:var(--muted);font-size:14px}
code{font-family:var(--mono);font-size:.9em;background:var(--surface-2);padding:1px 5px;border-radius:4px}
pre{background:var(--surface-2);border:1px solid var(--line);padding:14px 16px;overflow-x:auto;font:13px/1.5 var(--mono)}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
thead th{background:var(--surface-2);font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--muted)}
tbody th{font-weight:600}small{display:block;font-weight:400;color:var(--muted);font-size:12.5px;margin-top:3px}small.pq{color:var(--ink)}
.scroll{overflow-x:auto}.perfiles{min-width:1100px}.perfiles td.ok,.perfiles td.no,.perfiles td.duda{text-align:center;font-weight:700;width:58px}
td.ok{background:var(--okbg);color:var(--ok)}td.no{color:var(--faint);font-weight:400!important}td.duda{background:var(--accbg);color:var(--acc)}
tr.diverge th{box-shadow:inset 4px 0 0 var(--bad)}td.adi{font-size:13px;min-width:260px}
.hallazgos{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:14px;padding:0;list-style:none;margin:16px 0}
.hallazgos li{border:1px solid var(--line);border-left:4px solid var(--bad);padding:14px 16px;font-size:15px}.hallazgos li.info{border-left-color:var(--acc)}
.hallazgos b{display:block;margin-bottom:4px}
.dgm-fig:nth-of-type(2) svg.dgm{min-width:2300px}
</style>
__CSS_DGM__
</head><body><main>
<h1>Cómo decide el sistema según las características del hogar</h1>
<p class="bajada">Mapa del flujo de decisión, dibujado contra el código y generado el __HOY__. Las cifras y tablas de esta página se leen directo de <code>motor/rules.py</code> y de <code>pruebas/perfiles.py</code>; si cambian las reglas, vuelve a ejecutar <code>docs/flujo/construir.py</code>.</p>

<h2>La idea en tres capas</h2>
<p>Las respuestas del vecino (su situación y los siete datos del hogar) pasan por estas capas:</p>
<ol>
<li><b>Motor de reglas</b> (<code>motor/rules.py</code>): de los __N_PROGRAMAS__ programas evalúa solo los que aplican al caso (de 6 a 9) y para cada uno dice <i>cumple lo básico</i>, <i>falta un dato</i> o <i>no cumple</i>, con el requisito exacto.</li>
<li><b>Caminos</b> (<code>motor/rutas.py</code>, versión <code>__V_RUTAS__</code>): ordena el caso en 4 caminos (terreno propio o familiar, otra vivienda, arriendo, mejorar) y sugiere por cuál partir. Es una política del prototipo, no una regla del MINVU.</li>
<li><b>Llamados</b> (<code>motor/llamados.py</code>): agrega los llamados abiertos hoy para cada camino, fuera de la evaluación.</li>
<li><b>Familia</b>: el asistente (<code>recomendarVecino</code> en <code>adi.jsx</code>) lee el resumen del camino sugerido, y la guía imprimible (<code>guia.js</code>) arma pasos y documentos en el navegador.</li>
<li><b>Bandeja de la oficina</b> (<code>clasificar_caso</code> en <code>server.py</code>): reduce los resultados por programa a una de cuatro listas de trabajo.</li>
</ol>
<p>El modelo de lenguaje no participa en ninguna: solo redacta respuestas a preguntas sobre la norma.</p>

<h2>Qué pide cada programa</h2>
<p class="nota">Leído de <code>rules.PROGRAMS</code>. Un guion significa que el motor no revisa ese requisito para ese programa.</p>
<div class="scroll">__UMBRALES__</div>

<h2>Los diagramas</h2>
__FIGURAS__

<h2>Lo que encontramos al probar</h2>
<p class="nota">Hallazgos registrados con la versión de tres rutas. Desde <code>rutas-1</code> el asistente lee el resumen del camino sugerido y no los resultados por programa, así que los dos primeros ya no llegan al vecino en el flujo normal; se conservan porque la rama antigua de <code>recomendarVecino</code> sigue en el código.</p>
<ul class="hallazgos">
<li><b>El asistente lee mal los decimales</b>Con 7,5 UF de ahorro, al DS 49 le faltan 2,5 UF; el asistente le dice al vecino que le faltan 25 UF y 25 meses. El motor escribe «2.5» y <code>adi.jsx:35</code> borra el punto.</li>
<li><b>Cuenta de ahorro nueva: mensajes opuestos</b>Con ahorro suficiente pero menos de 12 meses de cuenta, la oficina ve «le falta ahorro o antigüedad» y el vecino lee «hoy no calzas».</li>
<li><b>«Falta un dato» aunque el dato no cambie nada</b>Si la persona no sabe su tramo y además falla por otros requisitos, la bandeja igual la deja en «falta un dato».</li>
<li class="info"><b>La lista «no cumple hoy» casi no se usa</b>El DS 1 tramo 3 no revisa tramo ni ingreso, así que a casi todo adulto sin vivienda «solo le falta ahorro» (hasta 80 UF). En la práctica solo caen en «no cumple» menores de 18 y propietarios sin acceso al arriendo.</li>
<li class="info"><b>Cuatro excepciones que el portal no puede activar</b>Discapacidad, viudez, pueblo originario y residencia definitiva existen en el motor, pero el portal no las pregunta.</li>
<li class="info"><b>Un propietario puede calzar con el arriendo</b>El motor no revisa la vivienda propia en los dos programas DS 52.</li>
</ul>

<h2>Matriz de perfiles</h2>
<p>Cada fila es un hogar tipo, elegido para pisar una rama distinta del mapa. Las filas con borde rojo son los casos donde la oficina y el asistente no coinciden.</p>
__PERFILES__

<h2>Cómo hacer tus propias pruebas</h2>
<pre>.venv/bin/python pruebas/perfiles.py            # corre la matriz completa; falla si algo deja de responder lo esperado
.venv/bin/python pruebas/perfiles.py --hogar age=62 family_size=2 rsh_percent=90 savings_uf=45 \\
      savings_account_months=18 monthly_income_uf=30 owns_home=false      # un hogar suelto, por terminal</pre>
<p>Para sumar un caso a la matriz, agrega una línea a <code>PERFILES</code> en <code>pruebas/perfiles.py</code> con lo que esperas que responda el sistema.</p>
<p class="nota">Los diagramas 1 a 4 se actualizaron el 6 de diciembre de 2026 a la versión <code>__V_RUTAS__</code> (4 caminos, programas condicionales, llamados y guía). Citan funciones y no números de línea, porque <code>server.py</code> cambia a diario. Esta actualización no pasó por una segunda revisión independiente; la versión anterior, de tres rutas, sí.</p>
</main></body></html>"""

figuras = "".join(inl.figura(n, t, pie, ancho) for n, t, pie, ancho in FIGURAS)
(AQUI / "index.html").write_text(
    PAGINA.replace("__CSS_DGM__", inl.CSS_DGM).replace("__HOY__", date.today().isoformat())
    .replace("__UMBRALES__", tabla_umbrales()).replace("__N_PROGRAMAS__", str(len(rules.PROGRAMS))).replace("__V_RUTAS__", rutas.VERSION).replace("__FIGURAS__", figuras).replace("__PERFILES__", tabla_perfiles()),
    encoding="utf-8")
print("escrito", AQUI / "index.html")
