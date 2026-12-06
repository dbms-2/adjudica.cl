#!/usr/bin/env python3
"""Ensayo general de la demo: recorre el flujo completo con tres familias ficticias contra un servidor local.

    vecino responde → resultado (alternativas del catálogo, programas, llamados) → guía para postular → envía su caso
    → la oficina lo ve en la bandeja y deja su orientación → la familia consulta con su código

En cada paso imprime qué debe DECIR y MOSTRAR quien presenta, y comprueba que el servidor respondió lo que
el guion promete. Termina con código 0 si todo salió como se espera y distinto de 0 si algo falló.

Uso:
    demo/ensayo.sh                       # lo normal: levanta un servidor de prueba, corre esto y lo apaga
    demo/flujo.py --url http://127.0.0.1:8000        # contra el servidor de la demo, ya encendido

Contra el servidor de la demo deja tres casos ficticios en la bandeja de Recoleta y Paine (sirve para no
presentar con la bandeja vacía). Entra a cada bandeja con la cuenta de su comuna (funcionario.recoleta,
funcionario.paine); si el servidor exige clave, se entrega con --clave o con la variable OFICINA_CLAVE. Con --no-guardar solo revisa el resultado y no envía nada.
Solo usa la biblioteca estándar de Python. Si hay `node`, además arma la guía imprimible con el mismo código
de la página (web/src/habita/guia.js) y la respuesta real del servidor.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
CUMPLE = "cumple_requisitos_basicos"


def cuenta_de(comuna):
    """La cuenta de la oficina de una comuna: «funcionario.» y su nombre sin tildes ni espacios (usuario_de en server.py)."""
    llano = "".join(ch for ch in unicodedata.normalize("NFD", comuna.lower()) if unicodedata.category(ch) != "Mn")
    return "funcionario." + re.sub(r"[^a-z0-9]", "", llano)


# Tres familias ficticias. `espera` es lo que el guion promete; si el servidor responde otra cosa, el ensayo falla.
PERSONAJES = [
    {"nombre": "Camila (ficticia)", "telefono": "+56 9 0000 0101",
     "quien": "Allegada urbana que quiere independizarse: 34 años, vive con su pareja y su hija en la casa de su mamá, en Recoleta.",
     "cut": "13127",
     "hogar": {"age": 34, "family_size": 3, "rsh_percent": 40, "savings_uf": 12, "savings_account_months": 14,
               "monthly_income_uf": 14, "owns_home": False},
     "situacion": {"necesidad": "independencia", "sitio_familiar": "no", "zona": "urbana", "prioridad": "flexible"},
     "responde": "Recoleta · «Tener una vivienda independiente» · «No hay terreno» · «En una ciudad» · «Podemos evaluar otro barrio» · "
                 "34 años · 3 personas · tramo 40 % · 12 UF de ahorro · cuenta de 14 meses · ingreso 14 UF · vivienda a tu nombre: No",
     "espera": {"sugerida": "otra_vivienda", "camino": "Buscar otra vivienda para tu familia",
                "cumple": ["ds49_compra_individual", "ds52_arriendo"], "no_evalua": ["ds27_", "ds10_", "ds49_sitio_propio"],
                "llamado_en_sugerida": None},
     "di": "«Camila cumple lo básico para comprar con el DS 49 y para el subsidio de arriendo. El sistema no le promete nada: "
           "le dice por dónde partir y que hoy no hay llamado abierto para ese camino, así que usa el tiempo para dejar todo listo.»"},
    {"nombre": "Rosa (ficticia)", "telefono": "+56 9 0000 0202",
     "quien": "Dueña que quiere ampliar: 52 años, casa propia en Recoleta, necesita una pieza más.",
     "cut": "13127",
     "hogar": {"age": 52, "family_size": 3, "rsh_percent": 50, "savings_uf": 6, "savings_account_months": 14,
               "monthly_income_uf": 14, "owns_home": True},
     "situacion": {"necesidad": "mejorar", "zona": "urbana", "prioridad": "cuidados"},
     "responde": "Recoleta · «Mejorar o ampliar la vivienda donde vivo» · «En una ciudad» · «Familia o personas que nos cuidan» · "
                 "52 años · 3 personas · tramo 50 % · 6 UF de ahorro · cuenta de 14 meses · ingreso 14 UF · vivienda a tu nombre: Sí",
     "espera": {"sugerida": "mejorar", "camino": "Mejorar o ampliar tu vivienda",
                "cumple": ["ds27_mejoramiento", "ds27_banco_materiales"], "no_evalua": ["ds10_", "ds49_sitio_propio"],
                "llamado_en_sugerida": "Banco de Materiales"},
     "di": "«A Rosa no le sirve un subsidio para comprar: ya tiene casa. El sistema cambia de camino, evalúa los programas de "
           "mejoramiento y le avisa que la Tarjeta Banco de Materiales está abierta y cierra el 9 de diciembre: quedan días, no meses.»"},
    {"nombre": "Juan (ficticio)", "telefono": "+56 9 0000 0303",
     "quien": "Familia rural con terreno propio: 45 años, 4 personas, un terreno a su nombre en Paine.",
     "cut": "13404",
     "hogar": {"age": 45, "family_size": 4, "rsh_percent": 40, "savings_uf": 12, "savings_account_months": 14,
               "monthly_income_uf": 12, "owns_home": False},
     "situacion": {"necesidad": "independencia", "sitio_familiar": "propio", "zona": "rural", "prioridad": "flexible"},
     "responde": "Paine · «Tener una vivienda independiente» · «Sí, un terreno que está a mi nombre» · «En el campo o en un pueblo chico» · "
                 "«Podemos evaluar otro barrio» · 45 años · 4 personas · tramo 40 % · 12 UF de ahorro · cuenta de 14 meses · "
                 "ingreso 12 UF · vivienda a tu nombre: No",
     "espera": {"sugerida": "sitio_familiar", "camino": "Construir en tu terreno",
                "cumple": ["ds49_sitio_propio", "ds10_sitio_residente"], "no_evalua": ["ds27_"],
                "llamado_en_sugerida": "Construir en tu terreno"},
     "di": "«Juan tiene terreno y vive en el campo: aparecen dos programas que a las otras dos familias ni se les mostraron, "
           "construcción en sitio propio y Habitabilidad Rural. Los programas son condicionales: cada familia ve solo lo que le toca.»"},
]

fallas, avisos = [], []


def color(texto, codigo):
    return f"\033[{codigo}m{texto}\033[0m" if sys.stdout.isatty() else texto


def paso(titulo):
    print("\n" + color(f"━━ {titulo}", "1"))


def di(texto):
    print(color("   DI       ", "36") + texto)


def muestra(texto):
    print(color("   MUESTRA  ", "35") + texto)


def ok(condicion, que, detalle=""):
    """Una comprobación. Si no se cumple, queda anotada y el ensayo terminará con error."""
    if condicion:
        print(color("   ok       ", "32") + que)
    else:
        print(color("   FALLA    ", "31;1") + que + (f" — {detalle}" if detalle else ""))
        fallas.append(que + (f" — {detalle}" if detalle else ""))
    return bool(condicion)


def aviso(texto):
    print(color("   aviso    ", "33") + texto)
    avisos.append(texto)


def http(url, metodo, ruta, cuerpo=None, crudo=False, token=None):
    datos = json.dumps(cuerpo).encode() if cuerpo is not None else None
    cabeceras = {"Authorization": f"Bearer {token}"} if token else {}
    try:
        with urllib.request.urlopen(urllib.request.Request(url + ruta, data=datos, method=metodo, headers=cabeceras), timeout=30) as r:
            texto = r.read().decode("utf-8", "replace")
            return r.status, texto if crudo else json.loads(texto)
    except urllib.error.HTTPError as e:
        texto = e.read().decode("utf-8", "replace")
        try:
            return e.code, texto if crudo else json.loads(texto)
        except ValueError:
            return e.code, {"error": texto[:200]}
    except (urllib.error.URLError, OSError, ValueError) as e:
        return 0, str(e) if crudo else {"error": f"sin respuesta del servidor ({e})"}


def guia_con_node(resultado, hogar, uf):
    """Arma la guía con el mismo módulo que usa la página. None si no hay node (entonces no se comprueba)."""
    if not shutil.which("node"):
        return None
    modulo = (RAIZ / "web/src/habita/guia.js").as_uri()
    codigo = (f"import {{ programaObjetivo, recomendaciones, documentos }} from {json.dumps(modulo)};"
              "let t='';process.stdin.on('data',d=>t+=d).on('end',()=>{const {r,hogar,uf}=JSON.parse(t);"
              "const o=programaObjetivo(r);console.log(JSON.stringify({objetivo:o&&{key:o.key,program:o.program,status:o.status},"
              "recomendaciones:recomendaciones(r,hogar,uf),documentos:documentos(r,hogar)}))})")
    try:
        p = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, timeout=30,
                           input=json.dumps({"r": resultado, "hogar": hogar, "uf": uf}))
        return json.loads(p.stdout) if p.returncode == 0 else {"error": p.stderr.strip()[-300:]}
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        return {"error": str(e)}


def texto_de(x):
    """Texto legible de un elemento de la guía, sea cadena u objeto."""
    if isinstance(x, str):
        return x
    if isinstance(x, dict):
        return str(x.get("titulo") or x.get("texto") or x.get("nombre") or next(iter(x.values()), ""))
    return str(x)


def revisar_servidor(url, exigir_llamados):
    paso("0 · Antes de empezar: ¿el servidor está listo?")
    s, salud = http(url, "GET", "/api/salud")
    if not ok(s == 200 and isinstance(salud, dict) and "listo" in salud, f"el servidor responde en {url}",
              salud.get("error", "") if isinstance(salud, dict) else str(salud)):
        print(f"\n   Enciéndelo con:  .venv/bin/python server.py --puerto {url.rsplit(':', 1)[-1]}")
        return None
    ok(salud["listo"], "el flujo de demo está completo (páginas compiladas, casos se pueden guardar)", "; ".join(salud["fallas"]))
    m, ll = salud["modelo"], salud["llamados"]
    print(f"            hoy {salud['hoy']}{' (FIJADO con HABITA_HOY)' if salud['hoy_fijado'] else ''} · "
          f"modelo {'activo: ' + str(m['nombre']) if m['activo'] else 'sin llave (plan B: fragmentos oficiales)'} · "
          f"UF {salud['uf']['valor'] if salud['uf'] else 'sin valor'} · llamados {ll['cargados']} cargados, "
          f"{ll['abiertos_para_vecinos']} visibles para vecinos · {salud['casos']['guardados']} casos guardados")
    for a in salud["avisos"]:
        aviso(a)
    s, html = http(url, "GET", "/", crudo=True)
    if ok(s == 200 and 'id="root"' in html, "el portal carga en la raíz (/)", f"respondió {s}"):
        recursos = re.findall(r'(?:src|href)="(/assets/[^"]+)"', html)
        malos = [a for a in recursos if http(url, "GET", a, crudo=True)[0] != 200]
        ok(recursos and not malos, f"sus {len(recursos)} archivos (JS y CSS) cargan", "faltan: " + ", ".join(malos))
    if exigir_llamados and not ll["abiertos_para_vecinos"]:
        aviso("Sin llamados abiertos el guion pierde su mejor momento. Enciende el servidor con HABITA_HOY=2026-12-06.")
    return salud


def recorrer(url, p, n, salud, exigir_llamados, guardar, sesiones):
    e = p["espera"]
    paso(f"{n} · {p['nombre']} — {p['quien']}")
    muestra(f"Portal (/) → «Comenzar». Responde: {p['responde']}.")
    s, r = http(url, "POST", "/api/chequeo", {**p["hogar"], "cut": p["cut"], "situacion": p["situacion"]})
    if not ok(s == 200 and "evaluacion" in r, "el resultado llega", r.get("error", f"respondió {s}")):
        return
    ev = r["evaluacion"]
    rutas = {x["id"]: x for x in ev["rutas"]}
    destacadas = ev.get("destacadas") or []
    ok(ev.get("version") == "rutas-4" and len(rutas) >= 4 and 1 <= len(destacadas) <= 3,
       f"se compara el catálogo de alternativas ({len(rutas)}) y se destacan hasta tres",
       f"versión {ev.get('version')}, {len(rutas)} alternativas, destacadas: {', '.join(destacadas)}")
    sugerida = rutas.get(ev["sugerida"]) or {}
    ok(ev["sugerida"] == e["sugerida"], f"camino sugerido: «{e['camino']}»", f"sugirió {ev['sugerida']}")
    ok((sugerida.get("vecino") or {}).get("nombre") == e["camino"], "el camino se nombra en palabras de la familia",
       str((sugerida.get("vecino") or {}).get("nombre")))
    estados = {x["key"]: x["status"] for x in r["programas"]}
    for clave in e["cumple"]:
        ok(estados.get(clave) == CUMPLE, f"cumple lo básico en {clave}", f"estado: {estados.get(clave, 'no se evaluó')}")
    sobran = [k for k in estados if any(k.startswith(pref) for pref in e["no_evalua"])]
    ok(not sobran, f"programas condicionales: no se le muestran {', '.join(x.rstrip('_') for x in e['no_evalua'])}",
       "aparecieron " + ", ".join(sobran))
    ok("no asegura" in r["resumen"]["aviso"] or "no asegura" in json.dumps(ev, ensure_ascii=False),
       "el resultado avisa que cumplir lo básico no asegura el subsidio")
    abiertos = (r.get("llamados") or {}).get(ev["sugerida"], [])
    if e["llamado_en_sugerida"]:
        hay = next((x for x in abiertos if e["llamado_en_sugerida"] in x["nombre"]), None)
        if hay:
            ok(True, f"llamado abierto en su camino: «{hay['nombre']}», cierra el {hay['cierra']} (faltan {hay['dias']} días)")
        elif exigir_llamados:
            ok(False, f"llamado abierto en su camino («{e['llamado_en_sugerida']}…»)",
               f"no está abierto el {salud['hoy']}; para la fecha de la demo enciende el servidor con HABITA_HOY=2026-12-06")
        else:
            aviso(f"El llamado «{e['llamado_en_sugerida']}…» no está abierto el {salud['hoy']} (se tolera por --sin-llamados).")
    else:
        ok(not abiertos, "sin llamado abierto en su camino: la página lo dice con calma y propone prepararse",
           "hay " + ", ".join(x["nombre"] for x in abiertos))
    di(p["di"])
    muestra(f"La tarjeta «{e['camino']}», marcada como sugerida, con «Qué falta revisar»; abajo, los programas con su estado.")

    g = guia_con_node(r, p["hogar"], (salud.get("uf") or {}).get("valor"))
    if g is None:
        aviso("No hay `node` en este computador: la guía imprimible no se comprobó aquí (pruébala a mano en la página).")
    elif ok("error" not in g, "la guía para postular se arma con este resultado", g.get("error", "")):
        ok(bool(g["objetivo"]) and bool(g["documentos"]),
           f"la guía apunta a «{(g['objetivo'] or {}).get('program', '')[:60]}» con {len(g['documentos'])} documentos y "
           f"{len(g['recomendaciones'])} recomendaciones")
        if g["recomendaciones"]:
            print("            primera recomendación: " + texto_de(g["recomendaciones"][0])[:110])
        muestra("Botón «Guía para postular» → hoja imprimible con pasos, documentos y el llamado. Se imprime o se guarda en PDF.")

    if not guardar:
        return
    s, c = http(url, "POST", "/api/casos", {"cut": p["cut"], "hogar": p["hogar"], "situacion": p["situacion"],
                                             "contacto": {"nombre": p["nombre"], "telefono": p["telefono"]}, "autoriza": True})
    if not ok(s == 200 and re.fullmatch(r"HAB-\d{3}-\d{4}", c.get("codigo", "")), "envía su caso y recibe un código",
              c.get("error", f"respondió {s}")):
        return
    codigo = c["codigo"]
    muestra(f"«Enviar mi caso» → nombre, teléfono y autorización → código {codigo} (la familia lo anota).")
    ultimos = re.sub(r"\D", "", p["telefono"])[-4:]
    # Cada comuna tiene su cuenta: el caso se revisa con la sesión de la oficina de esa comuna.
    cuenta, token = sesiones.get(p["cut"], (None, None))
    if not ok(bool(token), f"la oficina de {c.get('comuna')} tiene su sesión abierta ({cuenta})"):
        return
    for otro_cut, (otra, otro_token) in sesiones.items():
        if otro_cut != p["cut"] and otro_token:
            s, b = http(url, "GET", f"/api/casos?cut={p['cut']}", token=otro_token)
            ok(s == 403 and "casos" not in b, f"{otra} no puede abrir la bandeja de {c.get('comuna')}", f"respondió {s}")
    s, b = http(url, "GET", f"/api/casos?cut={p['cut']}")
    ok(s == 401 and "casos" not in b, "sin sesión la bandeja no se entrega", f"respondió {s}")
    s, b = http(url, "GET", f"/api/casos?cut={p['cut']}", token=token)
    caso = next((x for x in b.get("casos", []) if x["codigo"] == codigo), None) if s == 200 else None
    if not ok(caso is not None, f"el caso aparece en la bandeja de {c.get('comuna')}", b.get("error", "no está en la lista")):
        return
    ok(caso["evaluacion"]["id"] == ev["id"], "la oficina ve la misma evaluación que vio la familia (mismo identificador)",
       f"{caso['evaluacion']['id']} ≠ {ev['id']}")
    ok(caso["lista"] == "listo", "queda en la lista «Cumple lo básico»", caso["lista"])
    s, o = http(url, "POST", f"/api/casos/{codigo}/orientacion", {
        "cut": p["cut"], "decision": "aprobada", "ruta_id": ev["sugerida"], "evaluacion_id": ev["id"], "revision": 0,
        "motivo": "Ensayo: antecedentes coherentes con lo declarado.", "siguiente_paso": "Venir a la oficina el lunes con la cartola de ahorro.",
        "responsable": "Funcionaria de prueba"}, token=token)
    ok(s == 200 and (o.get("orientacion") or {}).get("decision") == "aprobada", "la oficina aprueba la orientación, con motivo y responsable",
       o.get("error", f"respondió {s}"))
    s, f = http(url, "POST", f"/api/casos/{codigo}/consulta", {"telefono4": re.sub(r"\D", "", p["telefono"])[-4:]})
    if ok(s == 200 and (f.get("orientacion") or {}).get("siguiente_paso", "").startswith("Venir a la oficina"),
          "la familia consulta con su código y ve el siguiente paso", f.get("error", f"respondió {s}")):
        privado = json.dumps(f, ensure_ascii=False)
        ok(p["nombre"] not in privado and '"notas"' not in privado and re.sub(r"\D", "", p["telefono"]) not in privado,
           "la consulta no devuelve el contacto ni las notas internas")
    s, x = http(url, "POST", f"/api/casos/{codigo}/consulta", {"telefono4": "9999"})
    ok(s == 400, "con otro teléfono el caso no se abre", f"respondió {s}")
    muestra(f"«Soy funcionario» → usuario {cuenta} → Ingresar → bandeja → caso {codigo} → aprobar. "
            f"Luego «Revisar mi caso» con {codigo} y {ultimos}.")


def asistente(url, salud):
    paso("4 · El asistente (opcional en el guion; es el primero que se corta si falta tiempo)")
    s, r = http(url, "POST", "/api/chat", {"q": "¿En cuántos años puedo vender la casa del DS49?", "hilo": "ensayo"})
    if ok(s == 200 and "cinco años" in json.dumps(r, ensure_ascii=False), "responde con la cita oficial («plazo de cinco años»)",
          r.get("error", f"respondió {s}") if isinstance(r, dict) else ""):
        print(f"            modo: {r.get('modo')} · {r.get('ms')} ms")
    if salud["modelo"]["activo"]:
        di("«El modelo redacta, pero no decide: cada cita se comprueba literal contra el decreto. Sin cita, no se muestra.»")
    else:
        di("«Sin modelo, el asistente muestra el fragmento oficial tal cual. Las reglas, los caminos y la bandeja no usan modelo.»")


def main():
    ap = argparse.ArgumentParser(description="Ensayo general de la demo de HABITA+.")
    ap.add_argument("--url", default="http://127.0.0.1:8000", help="servidor local a probar (por defecto, el puerto 8000)")
    ap.add_argument("--no-guardar", action="store_true", help="no envía casos: solo revisa resultado y guía")
    ap.add_argument("--sin-llamados", action="store_true",
                    help="no falla si los llamados del guion no están abiertos hoy (ensayo fuera del 6 al 9 de diciembre de 2026)")
    ap.add_argument("--clave", default=os.environ.get("OFICINA_CLAVE", ""),
                    help="clave de la oficina, solo si el servidor la exige (por defecto, la variable OFICINA_CLAVE; "
                         "en modo demostración no hay clave)")
    a = ap.parse_args()
    url = a.url.rstrip("/")
    if not re.match(r"https?://(127\.0\.0\.1|localhost)(:\d+)?$", url):
        sys.exit("El ensayo solo corre contra un servidor local (127.0.0.1 o localhost): envía casos de prueba.")
    salud = revisar_servidor(url, not a.sin_llamados)
    if salud:
        sesiones = {}  # cut -> (cuenta, token): una sesión por cada comuna del guion
        if not a.no_guardar:
            # La bandeja exige la sesión del funcionario. Cada comuna tiene su cuenta (funcionario.<comuna>); la clave
            # solo se manda si el servidor la exige.
            s, lista = http(url, "GET", "/api/comunas")
            nombres = {x["cut"]: x["comuna"] for x in lista.get("comunas", [])} if s == 200 else {}
            con_clave = bool(lista.get("oficina_con_clave")) if s == 200 else False
            if con_clave and not a.clave:
                aviso("El servidor exige clave para la oficina y no se entregó: usa --clave o la variable OFICINA_CLAVE.")
            paso("0b · La oficina inicia sesión " + ("(el servidor exige clave)" if con_clave else "(modo demostración: sin clave)"))
            for cut in dict.fromkeys(p["cut"] for p in PERSONAJES):
                cuenta = cuenta_de(nombres.get(cut, ""))
                s, ses = http(url, "POST", "/api/oficina/sesion", {"usuario": cuenta, **({"clave": a.clave} if con_clave else {})})
                sesiones[cut] = (cuenta, ses.get("token") if s == 200 else None)
                ok(s == 200 and ses.get("cut") == cut, f"{cuenta} inicia sesión y queda en la oficina de {nombres.get(cut, cut)}",
                   ses.get("error", f"respondió {s}"))
        for n, p in enumerate(PERSONAJES, 1):
            recorrer(url, p, n, salud, not a.sin_llamados, not a.no_guardar, sesiones)
        asistente(url, salud)
    print("\n" + "━" * 70)
    if fallas:
        print(color(f"ENSAYO FALLIDO: {len(fallas)} comprobación(es) no salieron como promete el guion.", "31;1"))
        for f in fallas:
            print("  · " + f)
        sys.exit(1)
    print(color("ENSAYO OK: el flujo completo salió como promete el guion con las tres familias.", "32;1")
          + (f" ({len(avisos)} aviso(s) arriba: no bloquean)" if avisos else ""))


if __name__ == "__main__":
    main()
