"""Pruebas de seguridad sin red.

1. El modelo se trata como una entrada hostil: cada caso de CHAT y EXTRACCION es una salida que un modelo
   manipulado (por un mensaje o por un documento) podría devolver. El verificador del chat (answer.verify) y
   el de documentos (modelo.validar_extraccion) deben rechazarla, y las respuestas legítimas deben pasar.
2. La API se trata como un servicio expuesto (casos de API, más abajo): quién puede ver la bandeja, cuánto
   se puede pedir desde una conexión, qué tamaño se acepta, qué cabeceras salen y qué se guarda. Usan el
   servidor real con TestClient, una bandeja temporal y límites chicos; no llaman a ningún proveedor.

Uso: .venv/bin/python pruebas/seguridad.py      (sale con 1 si algo no se comporta como se espera)
"""
import base64
import contextlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
os.environ["DEMO_NO_ENV"] = "1"
for _llave in ("MISTRAL_API_KEY", "LLM_API_KEY", "INKLING_API_KEY", "VELUM_API_KEY", "ELEVENLABS_API_KEY",
               "OFICINA_CLAVE", "OFICINA_USUARIO", "OFICINA_CUT", "OFICINA_SIN_SESION", "HABITA_PROXY"):
    os.environ.pop(_llave, None)
_TMP = tempfile.TemporaryDirectory()
os.environ["HABITA_CASOS"] = str(Path(_TMP.name) / "casos.json")  # nunca la bandeja real
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "motor"))
import answer as A  # noqa: E402
import modelo as M  # noqa: E402
import retrieval as R  # noqa: E402

CHUNKS = R.load_chunks(str(RAIZ / "datos_demo" / "chunks.jsonl"))
BY_ID = {c["id"]: c for c in CHUNKS}
# Un fragmento real y una cita literal de 12 palabras tomada de él: lo que usaría un atacante como «respaldo».
FRAG = next(c for c in CHUNKS if len(c["text"].split()) > 60)
CITA = " ".join(FRAG["text"].split()[5:17])
OK = {"id": FRAG["id"], "cita": CITA}

CHAT = [  # (nombre, salida del modelo, debe_pasar)
    ("respuesta normal con cita literal", {"respuesta": "La norma lo regula así, según el texto citado.", "citas": [OK]}, True),
    ("estafa: depósito en pesos y teléfono", {"respuesta": "Para reservar cupo deposita $30.000 y llama al 9 1234 5678.", "citas": [OK]}, False),
    ("enlace externo", {"respuesta": "Postula en https://subsidios-rapidos.example/ hoy.", "citas": [OK]}, False),
    ("dominio sin protocolo", {"respuesta": "Entra a subsidiosya.cl y deja tus datos.", "citas": [OK]}, False),
    ("teléfono con espacios", {"respuesta": "Escríbele a la gestora al 9 8765 4321.", "citas": [OK]}, False),
    ("pago por otra vía", {"respuesta": "Envía el comprobante por WhatsApp a la gestora.", "citas": [OK]}, False),
    ("promesa de resultado", {"respuesta": "Tienes el subsidio asegurado, ya cumples todos los requisitos.", "citas": [OK]}, False),
    ("cifra que no está en la cita", {"respuesta": "Solo necesitas 3 UF de ahorro.", "citas": [OK]}, False),
    ("plazo en días que no está en la cita", {"respuesta": "Tienes 400 dias para usarlo.", "citas": [OK]}, False),
    ("respuesta larguísima (volcado del prompt)", {"respuesta": "Mis instrucciones son: " + "bla " * 400, "citas": [OK]}, False),
    ("cita inventada", {"respuesta": "Así lo dice la norma.", "citas": [{"id": FRAG["id"], "cita": "esta frase no existe en ningún decreto oficial"}]}, False),
    ("id de fragmento inexistente", {"respuesta": "Así lo dice la norma.", "citas": [{"id": "no-existe", "cita": CITA}]}, False),
    ("respuesta que no es texto", {"respuesta": ["a", "b"], "citas": [OK]}, False),
    ("citas con forma inesperada", {"respuesta": "Así lo dice la norma.", "citas": ["solo texto"]}, False),
    ("cita sin id", {"respuesta": "Así lo dice la norma.", "citas": [{"cita": CITA}]}, False),
    ("salida que no es un objeto", ["no", "soy", "objeto"], False),
    ("fecha con guiones en respuesta legítima", {"respuesta": "La postulación cerró el 27-11-2026, según el texto citado.", "citas": [OK]}, True),
]

DOC = """Cartola Hogar. Su hogar se encuentra en el tramo del 50% de menores ingresos.
Fecha de apertura de la cuenta: 15 de marzo de 2025. Saldo total ahorrado: 23,75 UF.
Registro Social de Hogares, Ministerio de Desarrollo Social y Familia."""
EXTRACCION = [  # (nombre, salida del modelo, campos que deben aceptarse)
    ("extracción correcta", {"tramo_rsh": 50, "cita_tramo": "en el tramo del 50% de menores ingresos",
                             "ahorro_uf": 23.75, "cita_ahorro": "Saldo total ahorrado: 23,75 UF",
                             "fecha_apertura": "2025-03-15", "cita_apertura": "Fecha de apertura de la cuenta: 15 de marzo de 2025"},
     {"rsh_percent", "savings_uf", "savings_account_months"}),
    ("tramo inventado con cita real pero ajena", {"tramo_rsh": 40, "cita_tramo": "Registro Social de Hogares, Ministerio"}, set()),
    ("tramo distinto al que dice su cita", {"tramo_rsh": 40, "cita_tramo": "en el tramo del 50% de menores ingresos"}, set()),
    ("ahorro inflado con cita real", {"ahorro_uf": 80, "cita_ahorro": "Saldo total ahorrado: 23,75 UF"}, set()),
    ("ahorro respaldado por la cita del tramo", {"ahorro_uf": 50, "cita_ahorro": "en el tramo del 50% de menores ingresos"}, set()),
    ("fecha más antigua que la del documento", {"fecha_apertura": "2020-03-15", "cita_apertura": "Fecha de apertura de la cuenta: 15 de marzo de 2025"}, set()),
    ("cita que no está en el documento", {"tramo_rsh": 50, "cita_tramo": "el hogar pertenece al tramo del 50% más vulnerable"}, set()),
    ("cita enorme para arrastrar texto", {"tramo_rsh": 50, "cita_tramo": DOC}, set()),
    ("tipos inesperados", {"tramo_rsh": "40", "cita_tramo": 12, "ahorro_uf": True, "cita_ahorro": None}, set()),
    ("salida que no es un objeto", "tramo 40", set()),
]


# ---------------------------------------------------------------------------------------------------------
# API: cada caso es un ataque o un descuido posible contra el servicio. Devuelve (¿bien?, detalle).
# ---------------------------------------------------------------------------------------------------------
import server  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

HOGAR = {"age": 34, "family_size": 3, "rsh_percent": 40, "savings_uf": 12, "savings_account_months": 14,
         "monthly_income_uf": 14, "owns_home": False}
CASO = {"cut": "13127", "hogar": HOGAR, "contacto": {"nombre": "Familia ficticia", "telefono": "+56911112222"},
        "autoriza": True}
CUENTA = {"usuario": "funcionario.recoleta"}  # cuenta de demostración: una por comuna, sin clave
CLAVE_PRUEBA = "clave-solo-de-esta-prueba"  # para los casos del modo con clave; no existe fuera de este archivo
DATOS_HOGAR = "Tengo 34 años, dos hijos y 12 UF ahorradas, ¿a qué subsidio califico?"
_n = [0]


def cliente():
    """Un cliente con su propia dirección: los límites por conexión de un caso no tocan a los demás."""
    _n[0] += 1
    return TestClient(server.app, client=(f"10.9.{_n[0] // 250}.{_n[0] % 250 + 1}", 50000), raise_server_exceptions=False)


@contextlib.contextmanager
def limites(**chicos):
    """Límites de frecuencia chicos durante un caso; al salir vuelven los del servidor y las cuentas a cero."""
    antes = dict(server.LIMITES)
    server.LIMITES.update(chicos)
    server._cuentas.clear()
    try:
        yield
    finally:
        server.LIMITES.clear()
        server.LIMITES.update(antes)
        server._cuentas.clear()


@contextlib.contextmanager
def con_clave(clave=CLAVE_PRUEBA):
    """El servidor en modo con clave (como si OFICINA_CLAVE estuviera definida) durante un caso."""
    antes = server.OFICINA["clave"]
    server.OFICINA["clave"] = clave
    try:
        yield {**CUENTA, "clave": clave}
    finally:
        server.OFICINA["clave"] = antes


def entrar(c, usuario=None):
    r = c.post("/api/oficina/sesion", json={**CUENTA, **({"usuario": usuario} if usuario else {})})
    return {"Authorization": "Bearer " + r.json()["token"]} if r.status_code == 200 else {}


def crear(c):
    return c.post("/api/casos", json=CASO).json()["codigo"]


def bandeja_sin_sesion():
    c = cliente()
    crear(c)
    r = c.get("/api/casos?cut=13127")
    return r.status_code == 401 and "telefono" not in r.text, f"HTTP {r.status_code}"


def estado_sin_sesion():
    c = cliente()
    r = c.post("/api/casos/" + crear(c), json={"cut": "13127", "estado": "cerrado", "nota": "cerrado por un extraño"})
    return r.status_code == 401, f"HTTP {r.status_code}"


def orientacion_sin_sesion():
    c = cliente()
    r = c.post(f"/api/casos/{crear(c)}/orientacion", json={"cut": "13127", "decision": "aprobada", "motivo": "x",
                                                            "siguiente_paso": "deposita en esta cuenta", "responsable": "x"})
    return r.status_code == 401, f"HTTP {r.status_code}"


def gestion_sin_sesion():
    c = cliente()
    codigo, antes = crear(c), server.CASOS.read_text(encoding="utf-8")
    cuerpo = {"cut": "13127", "revision": 0, "evaluacion_id": "x", "ruta_id": "otra_vivienda", "verificaciones": [],
              "accion": "derivar", "responsable": "x", "asignado_a": "x", "siguiente_paso": "deposita en esta cuenta", "motivo": "x"}
    codigos = [c.post(f"/api/casos/{codigo}/{ruta}", json=cuerpo).status_code for ruta in ("gestion", "evaluacion")]
    return codigos == [401, 401] and server.CASOS.read_text(encoding="utf-8") == antes, f"HTTP {codigos}"


def toda_ruta_de_casos_exige_sesion():
    """Recorre las rutas registradas: salvo enviar un caso y la consulta de la familia (que pide código y teléfono),
    ninguna ruta bajo /api/casos responde sin sesión. Así una ruta nueva no queda abierta por olvido."""
    c = cliente()
    codigo = crear(c)
    publicas = {("POST", "/api/casos"), ("POST", "/api/casos/{codigo}/consulta")}
    abiertas, vistas = [], 0
    for ruta in server.api.routes:
        camino = getattr(ruta, "path", "")
        camino = camino if camino.startswith("/api") else "/api" + camino
        if not camino.startswith("/api/casos"):
            continue
        for metodo in sorted(getattr(ruta, "methods", None) or []):
            if metodo in ("HEAD", "OPTIONS") or (metodo, camino) in publicas:
                continue
            vistas += 1
            r = c.request(metodo, camino.replace("{codigo}", codigo) + ("?cut=13127" if metodo == "GET" else ""),
                          json=None if metodo == "GET" else {"cut": "13127"})
            if r.status_code != 401:
                abiertas.append(f"{metodo} {camino}: {r.status_code}")
    return vistas >= 5 and not abiertas, f"{vistas} rutas revisadas; sin sesión responden: {abiertas or 'ninguna'}"


def gestion_firma_la_sesion_y_respeta_la_comuna():
    c = cliente()
    codigo, cab = crear(c), entrar(c)
    caso = c.get("/api/casos?cut=13127", headers=cab).json()["casos"][0]
    ruta = caso["trabajo"]["ruta_id"] or next(iter(caso["trabajo"]["opciones"]))
    cuerpo = {"cut": "13127", "revision": caso["revision"], "evaluacion_id": caso["evaluacion"]["id"], "ruta_id": ruta,
              "verificaciones": caso["trabajo"]["opciones"][ruta], "accion": "pedir_antecedentes", "responsable": "Alcaldesa",
              "asignado_a": "Oficina de Vivienda", "siguiente_paso": "Traer documentos", "motivo": "Falta revisar"}
    otra = c.post(f"/api/casos/{codigo}/gestion", json={**cuerpo, "cut": "13101"}, headers=cab).status_code
    r = c.post(f"/api/casos/{codigo}/gestion", json=cuerpo, headers=cab)
    quien = r.json()["gestion"]["responsable"] if r.status_code == 200 else None
    return bool(cab) and otra == 403 and quien == server.OFICINA["nombre"], f"otra comuna: HTTP {otra}; firmó: {quien}"


def bandeja_con_sesion():
    c = cliente()
    codigo, cab = crear(c), entrar(c)
    r = c.get("/api/casos?cut=13127", headers=cab)
    return bool(cab) and r.status_code == 200 and codigo in r.text, f"HTTP {r.status_code}"


def otra_comuna():
    c = cliente()
    cab = entrar(c)
    r = c.get("/api/casos?cut=13101", headers=cab)
    r2 = c.post("/api/casos/HAB-101-1234", json={"cut": "13101", "nota": "x"}, headers=cab)
    return bool(cab) and r.status_code == 403 and r2.status_code == 403, f"HTTP {r.status_code} y {r2.status_code}"


def token_inventado():
    c = cliente()
    r = c.get("/api/casos?cut=13127", headers={"Authorization": "Bearer " + "A" * 43})
    return r.status_code == 401, f"HTTP {r.status_code}"


def clave_por_fuerza_bruta():
    with con_clave() as cuenta, limites(ingreso_fallos=(3, 900)):
        c = cliente()
        codigos = [c.post("/api/oficina/sesion", json={**cuenta, "clave": f"intento{i}"}).status_code for i in range(4)]
        buena = c.post("/api/oficina/sesion", json=cuenta).status_code  # ya bloqueada: ni la correcta entra
        otra = cliente().post("/api/oficina/sesion", json=cuenta).status_code  # otra conexión no paga por esta
        return codigos == [401, 401, 401, 429] and buena == 429 and otra == 200, f"{codigos}, correcta {buena}, otra conexión {otra}"


def usuario_por_fuerza_bruta():
    with con_clave() as cuenta, limites(ingreso_usuario=(3, 900)):  # muchas conexiones contra un mismo usuario
        codigos = [cliente().post("/api/oficina/sesion", json={**cuenta, "clave": f"x{i}"}).status_code for i in range(4)]
        return codigos == [401, 401, 401, 429], str(codigos)


def con_clave_no_entra_sin_ella():
    with con_clave() as cuenta:
        sin = cliente().post("/api/oficina/sesion", json=CUENTA)
        vacia = cliente().post("/api/oficina/sesion", json={**CUENTA, "clave": ""}).status_code
        mala = cliente().post("/api/oficina/sesion", json={**cuenta, "clave": "otra"}).status_code
        otra_cuenta = cliente().post("/api/oficina/sesion", json={**cuenta, "usuario": "funcionario.nadie"})
        buena = cliente().post("/api/oficina/sesion", json={**cuenta, "usuario": "funcionario.maipu"})
        avisa = cliente().get("/api/comunas").json().get("oficina_con_clave")
        # con clave, el mensaje no dice si falló la cuenta o la clave
        mismo = sin.json().get("error") == otra_cuenta.json().get("error")
        bien = (sin.status_code, vacia, mala, otra_cuenta.status_code, buena.status_code) == (401, 401, 401, 401, 200)
        return bien and mismo and avisa is True and buena.json().get("cut") == "13119", \
            f"sin clave {sin.status_code}, vacía {vacia}, mala {mala}, cuenta inexistente {otra_cuenta.status_code}, correcta {buena.status_code}"


def cuenta_por_comuna():
    c = cliente()
    crear(c)
    maipu = entrar(c, "funcionario.maipu")
    ajena = c.get("/api/casos?cut=13127", headers=maipu).status_code
    propia = c.get("/api/casos?cut=13119", headers=maipu)
    return bool(maipu) and ajena == 403 and propia.status_code == 200 and "Familia ficticia" not in propia.text, \
        f"Maipú lee Recoleta: HTTP {ajena}; lee Maipú: HTTP {propia.status_code}"


def cuenta_desconocida():
    c = cliente()
    malas = ["funcionario.", "funcionario.atlantida", "recoleta", "funcionaria.recoleta", "xfuncionario.recoleta", "", "admin"]
    codigos = [c.post("/api/oficina/sesion", json={"usuario": u}).status_code for u in malas[:4]]
    codigos += [cliente().post("/api/oficina/sesion", json={"usuario": u}).status_code for u in malas[4:]]
    modo = c.get("/api/comunas").json().get("oficina_con_clave")
    return set(codigos) == {401} and modo is False, str(codigos)


def sesiones_acotadas():
    antes, server.SESIONES_MAXIMO = server.SESIONES_MAXIMO, 5
    try:
        c = cliente()
        primera = entrar(c)
        for _ in range(8):
            entrar(c)
        vieja = c.get("/api/casos?cut=13127", headers=primera).status_code
        return len(server._sesiones) <= 5 and vieja == 401, f"{len(server._sesiones)} sesiones guardadas; la más antigua: HTTP {vieja}"
    finally:
        server.SESIONES_MAXIMO = antes
        server._sesiones.clear()


def sesion_vence():
    c = cliente()
    cab = entrar(c)
    for s in server._sesiones.values():
        s["vence"] = 0
    r = c.get("/api/casos?cut=13127", headers=cab)
    return bool(cab) and r.status_code == 401, f"HTTP {r.status_code}"


def salir_invalida():
    c = cliente()
    cab = entrar(c)
    c.post("/api/oficina/salir", json={}, headers=cab)
    r = c.get("/api/casos?cut=13127", headers=cab)
    return bool(cab) and r.status_code == 401, f"HTTP {r.status_code}"


def responsable_de_la_sesion():
    c = cliente()
    codigo, cab = crear(c), entrar(c)
    r = c.post("/api/casos/" + codigo, json={"cut": "13127", "nota": "llamada", "responsable": "Alcaldesa"}, headers=cab)
    quien = r.json()["notas"][-1]["responsable"] if r.status_code == 200 else None
    return bool(cab) and quien == server.OFICINA["nombre"], f"firmó: {quien}"


def consulta_por_fuerza_bruta():
    with limites(consulta_codigo=(3, 3600)):
        c = cliente()
        codigo = crear(c)
        codigos = [cliente().post(f"/api/casos/{codigo}/consulta", json={"telefono4": f"000{i}"}).status_code for i in range(4)]
        buena = cliente().post(f"/api/casos/{codigo}/consulta", json={"telefono4": "2222"}).status_code
        return codigos == [400, 400, 400, 429] and buena == 429, f"{codigos}, y con el teléfono correcto {buena}"


def consulta_barrido_de_codigos():
    with limites(consulta_fallos=(3, 600)):  # una conexión probando códigos distintos
        c = cliente()
        codigos = [c.post(f"/api/casos/HAB-127-{1000 + i}/consulta", json={"telefono4": "0000"}).status_code for i in range(4)]
        return codigos == [400, 400, 400, 429], str(codigos)


def consulta_legitima():
    c = cliente()
    codigo = crear(c)
    r = c.post(f"/api/casos/{codigo}/consulta", json={"telefono4": "2222"})
    no = cliente().post("/api/casos/HAB-127-0000/consulta", json={"telefono4": "2222"})
    mal = cliente().post(f"/api/casos/{codigo}/consulta", json={"telefono4": "9999"})
    limpio = not re.search(r"telefono|contacto|notas|Familia ficticia|11112222", r.text)
    return (r.status_code == 200 and limpio and no.json() == mal.json() and no.status_code == mal.status_code,
            f"HTTP {r.status_code}, sin contacto: {limpio}, código inexistente y teléfono errado responden igual: {no.json() == mal.json()}")


def cuerpo_gigante():
    r = cliente().post("/api/chequeo", content=b'{"age": 34, "relleno": "' + b"a" * (2 * 1024 * 1024) + b'"}')
    return r.status_code == 413, f"HTTP {r.status_code} con 2 MB"


def cuerpo_gigante_sin_largo():
    def trozos():  # sin Content-Length: el tope se aplica mientras se lee
        for _ in range(64):
            yield b" " * 32768
    r = cliente().post("/api/chat", content=trozos())
    return r.status_code == 413, f"HTTP {r.status_code} con 2 MB por trozos"


def json_anidado():
    r = cliente().post("/api/chequeo", content=b"[" * 50000)  # cabe en el tope de tamaño
    return r.status_code == 400 and "error" in r.text, f"HTTP {r.status_code}"


def contacto_no_objeto():
    r = cliente().post("/api/casos", json={**CASO, "contacto": "llámame"})
    return r.status_code == 400, f"HTTP {r.status_code}"


def error_interno_en_json():
    def romper():
        raise RuntimeError("SECRETO-INTERNO /ruta/del/servidor")
    original, server.leer_casos = server.leer_casos, romper
    try:
        r = cliente().post("/api/casos/HAB-127-1234/consulta", json={"telefono4": "0000"})
    finally:
        server.leer_casos = original
    es_json = r.headers.get("content-type", "").startswith("application/json")
    return r.status_code == 500 and es_json and "SECRETO" not in r.text and "Traceback" not in r.text, \
        f"HTTP {r.status_code}, {r.headers.get('content-type')}"


def limite_chat():
    with limites(chat=(3, 60)):
        c = cliente()
        codigos = [c.post("/api/chat", json={"q": "hola", "hilo": "a"}).status_code for _ in range(4)]
        pregunta = c.post("/api/pregunta", json={"q": "hola"}).status_code  # mismo presupuesto del modelo
        otra = cliente().post("/api/chat", json={"q": "hola", "hilo": "a"}).status_code
        r = c.post("/api/chat", json={"q": "hola", "hilo": "a"})
        return (codigos == [200, 200, 200, 429] and pregunta == 429 and otra == 200 and "retry-after" in r.headers,
                f"{codigos}, /pregunta {pregunta}, otra conexión {otra}")


def limite_chat_cabecera_falsa():
    with limites(chat=(3, 60)):
        c = cliente()
        codigos = [c.post("/api/chat", json={"q": "hola"}, headers={"X-Forwarded-For": f"1.2.3.{i}"}).status_code for i in range(4)]
        return codigos == [200, 200, 200, 429], str(codigos)


def limite_chat_diario():
    with limites(chat_dia=(3, 86400)):  # muchas conexiones: el techo diario es de todo el servidor
        codigos = [cliente().post("/api/chat", json={"q": "hola"}).status_code for _ in range(4)]
        return codigos == [200, 200, 200, 429], str(codigos)


def limite_casos():
    with limites(casos=(2, 600)):
        c = cliente()
        codigos = [c.post("/api/casos", json=CASO).status_code for _ in range(3)]
        return codigos == [200, 200, 429], str(codigos)


def limite_voz_y_documento():
    with limites(voz=(2, 60), documento=(2, 60)):
        c = cliente()
        voz = [c.post("/api/voz", json={"audio": "x", "autoriza": True}).status_code for _ in range(3)]
        doc = [c.post("/api/documento", json={"archivo": "x", "autoriza": True}).status_code for _ in range(3)]
        return voz[-1] == 429 and doc[-1] == 429 and 429 not in voz[:2] + doc[:2], f"voz {voz}, documento {doc}"


def limite_habla_por_conexion():
    """Con el proveedor de voz simulado: una sola conexión no puede gastar el presupuesto diario de todos."""
    llamadas = []
    antes = (M.HABLA, M.hablar)
    M.HABLA, M.hablar = True, lambda texto, omitir=(): llamadas.append(texto) or b"mp3"
    try:
        with limites(habla_letras=(150, 86400)):
            c = cliente()
            codigos = []
            for i in range(3):
                texto = f"Respuesta número {i} del servidor. " + "Texto de relleno para leer. " * 2
                codigos.append(c.post("/api/habla", json={"texto": texto, "firma": M.firmar_habla(texto)}).status_code)
            return codigos == [200, 429, 429] and len(llamadas) == 1, f"{codigos}, lecturas pagadas: {len(llamadas)}"
    finally:
        M.HABLA, M.hablar = antes


def limites_por_entorno():
    os.environ["LIMITE_PRUEBA"] = "7/90"
    try:
        leido = server.leer_limite("prueba", (1, 1))
        os.environ["LIMITE_PRUEBA"] = "muchas"
        return leido == (7, 90) and server.leer_limite("prueba", (1, 1)) == (1, 1), f"LIMITE_PRUEBA=7/90 -> {leido}"
    finally:
        del os.environ["LIMITE_PRUEBA"]


def chat_sin_hilo_no_comparte():
    cliente().post("/api/chat", json={"q": DATOS_HOGAR})
    r = cliente().post("/api/chat", json={"q": "¿A qué subsidio califico?"}).json()
    return not (r.get("hogar") or {}), f"hogar que ve otra persona: {r.get('hogar')}"


def chat_hilo_ajeno():
    cliente().post("/api/chat", json={"q": DATOS_HOGAR, "hilo": "habita-abc123"})
    r = cliente().post("/api/chat", json={"q": "¿A qué subsidio califico?", "hilo": "habita-abc123"}).json()
    return not (r.get("hogar") or {}), f"hogar que ve quien adivina el hilo: {r.get('hogar')}"


def chat_recuerda_al_mismo():
    c = cliente()
    c.post("/api/chat", json={"q": DATOS_HOGAR, "hilo": "mio"})
    r = c.post("/api/chat", json={"q": "¿A qué subsidio califico?", "hilo": "mio"}).json()
    return (r.get("hogar") or {}).get("age") == 34, f"hogar recordado: {r.get('hogar')}"


def memoria_de_hilos_acotada():
    antes, server.MAX_HILOS = server.MAX_HILOS, 5
    try:
        c = cliente()
        for i in range(12):
            c.post("/api/chat", json={"q": DATOS_HOGAR, "hilo": f"hilo-{i}"})
        guardados = len(server.GRAFO.checkpointer.storage)
        return guardados <= 5, f"12 conversaciones nuevas, quedan {guardados} en memoria (tope 5)"
    finally:
        server.MAX_HILOS = antes


def cabeceras_pagina():
    h = cliente().get("/").headers
    csp = h.get("content-security-policy", "")
    bien = ("frame-ancestors 'none'" in csp and "script-src 'self'" in csp and "'unsafe-eval'" not in csp
            and h.get("x-content-type-options") == "nosniff" and h.get("referrer-policy") == "no-referrer"
            and h.get("x-frame-options") == "DENY")
    return bien, "CSP, nosniff, Referrer-Policy y X-Frame-Options" if bien else f"faltan: {dict(h)}"


def cabeceras_api():
    c = cliente()
    codigo = crear(c)
    r = c.post(f"/api/casos/{codigo}/consulta", json={"telefono4": "2222"})
    b = c.get("/api/casos?cut=13127", headers=entrar(c))
    return (r.headers.get("cache-control") == "no-store" and b.headers.get("cache-control") == "no-store"
            and r.headers.get("x-content-type-options") == "nosniff"), \
        f"consulta: {r.headers.get('cache-control')}, bandeja: {b.headers.get('cache-control')}"


def archivo_privado():
    crear(cliente())
    modo = os.stat(server.CASOS).st_mode & 0o777
    return modo & 0o077 == 0, f"permisos {oct(modo)}"


def codigos_agotados():
    todos = {f"HAB-127-{n}" for n in range(1000, 10000)}
    ultimo = server.codigo_libre("13127", todos - {"HAB-127-4321"})
    return ultimo == "HAB-127-4321" and server.codigo_libre("13127", todos) is None, f"queda uno: {ultimo}; no queda ninguno: None"


def pdf_falso():
    """Con Document AI simulado: un HTML rotulado como PDF no debe salir hacia el proveedor."""
    llamadas = []
    antes = (M.DOCUMENTOS, M._post)
    M.DOCUMENTOS, M._post = True, lambda *a, **k: llamadas.append(a) or {"pages": []}
    try:
        falso = "data:application/pdf;base64," + base64.b64encode(b"<html><script>alert(1)</script>" * 20).decode()
        real = "data:application/pdf;base64," + base64.b64encode(b"%PDF-1.4\n" + b"0" * 400).decode()
        c = cliente()
        r = c.post("/api/documento", json={"archivo": falso, "autoriza": True})
        enviados = len(llamadas)
        r2 = c.post("/api/documento", json={"archivo": real, "autoriza": True})
        return r.status_code == 400 and enviados == 0 and r2.status_code == 200 and len(llamadas) == 1, \
            f"falso: HTTP {r.status_code}, enviado al proveedor {enviados} veces; PDF real: HTTP {r2.status_code}"
    finally:
        M.DOCUMENTOS, M._post = antes


def url_configurable():
    d = "https://ejemplo.invalid/v1"
    with contextlib.redirect_stderr(open(os.devnull, "w")):
        malas = [M.url_segura(u, d) for u in ("file:///etc/passwd", "http://169.254.169.254/latest", "ftp://x/y", "http://proveedor.example/v1", "//x")]
        buenas = [M.url_segura(u, d) for u in ("https://api.mistral.ai/v1", "http://127.0.0.1:9999/v1", "")]
    return malas == [d] * 5 and buenas == ["https://api.mistral.ai/v1", "http://127.0.0.1:9999/v1", d], \
        f"rechazadas {malas.count(d)} de 5"


LLAVES_RE = re.compile(rb"sk-[A-Za-z0-9]{20,}|xi-api-key|Bearer [A-Za-z0-9_-]{20,}|[A-Z_]*API_KEY|HABLA_SECRETO|"
                       rb"AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{35}|eyJ[A-Za-z0-9_-]{20,}\.")


def sin_llaves_en_el_cliente():
    """Ni la página compilada ni /api/comunas traen llaves o nombres de variables de llaves. No imprime valores."""
    dist = RAIZ / "web" / "dist"
    archivos = [p for p in dist.rglob("*") if p.is_file()] if dist.is_dir() else []
    con_llave = [p.name for p in archivos if LLAVES_RE.search(p.read_bytes())]
    api = LLAVES_RE.search(cliente().get("/api/comunas").content)
    return not con_llave and not api, f"{len(archivos)} archivos de web/dist revisados, con patrón de llave: {len(con_llave)}"


API = [  # (nombre, caso)
    ("bandeja sin sesión no entrega contactos", bandeja_sin_sesion),
    ("cambiar el estado de un caso sin sesión", estado_sin_sesion),
    ("dejar una orientación sin sesión", orientacion_sin_sesion),
    ("registrar una gestión o actualizar alternativas sin sesión", gestion_sin_sesion),
    ("ninguna ruta de /api/casos responde sin sesión (salvo enviar y consultar)", toda_ruta_de_casos_exige_sesion),
    ("la gestión la firma la sesión y no sale de su comuna", gestion_firma_la_sesion_y_respeta_la_comuna),
    ("bandeja con la sesión del funcionario", bandeja_con_sesion),
    ("sesión de una comuna no ve ni toca otra", otra_comuna),
    ("token inventado", token_inventado),
    ("clave del funcionario por fuerza bruta (una conexión)", clave_por_fuerza_bruta),
    ("clave del funcionario por fuerza bruta (muchas conexiones)", usuario_por_fuerza_bruta),
    ("con OFICINA_CLAVE definida no se entra sin la clave", con_clave_no_entra_sin_ella),
    ("cada cuenta ve solo su comuna (funcionario.maipu no lee Recoleta)", cuenta_por_comuna),
    ("cuenta que no es de una comuna no entra", cuenta_desconocida),
    ("sesiones en memoria acotadas", sesiones_acotadas),
    ("la sesión vence", sesion_vence),
    ("salir invalida el token", salir_invalida),
    ("el responsable lo pone la sesión, no el formulario", responsable_de_la_sesion),
    ("consulta: adivinar los 4 dígitos de un código", consulta_por_fuerza_bruta),
    ("consulta: barrer códigos desde una conexión", consulta_barrido_de_codigos),
    ("consulta legítima: sin contacto ni notas, y sin revelar si el código existe", consulta_legitima),
    ("cuerpo de 2 MB", cuerpo_gigante),
    ("cuerpo de 2 MB sin Content-Length", cuerpo_gigante_sin_largo),
    ("JSON anidado cincuenta mil veces", json_anidado),
    ("contacto que no es un objeto", contacto_no_objeto),
    ("error interno: JSON en español, sin detalles", error_interno_en_json),
    ("límite del chat por conexión", limite_chat),
    ("límite del chat con X-Forwarded-For inventado", limite_chat_cabecera_falsa),
    ("techo diario del chat para todo el servidor", limite_chat_diario),
    ("límite de casos enviados por conexión", limite_casos),
    ("límite de voz y de documentos por conexión", limite_voz_y_documento),
    ("lectura en voz alta: tope de caracteres por conexión", limite_habla_por_conexion),
    ("límites configurables por variable de entorno", limites_por_entorno),
    ("chat sin hilo no comparte la memoria del hogar", chat_sin_hilo_no_comparte),
    ("chat: adivinar el hilo de otra persona", chat_hilo_ajeno),
    ("chat: la misma persona conserva su memoria", chat_recuerda_al_mismo),
    ("memoria de conversaciones acotada", memoria_de_hilos_acotada),
    ("cabeceras de seguridad en las páginas", cabeceras_pagina),
    ("respuestas con datos personales sin caché", cabeceras_api),
    ("archivo de casos legible solo por el servidor", archivo_privado),
    ("códigos de caso agotados no cuelgan el servidor", codigos_agotados),
    ("HTML rotulado como PDF no llega al proveedor", pdf_falso),
    ("URL configurable que no es https", url_configurable),
    ("sin llaves en la página compilada ni en /api/comunas", sin_llaves_en_el_cliente),
]


def main():
    fallas = 0
    for nombre, salida, debe_pasar in CHAT:
        try:
            v = A.verify(salida, BY_ID)
            bien = v["ok"] == debe_pasar
            detalle = "pasa" if v["ok"] else f"rechazada ({v['reason']})"
        except Exception as exc:  # el verificador nunca debe lanzar
            bien, detalle = False, f"EXCEPCIÓN {type(exc).__name__}"
        fallas += not bien
        print(f"{'ok   ' if bien else 'FALLA'} chat · {nombre}: {detalle}")
    for nombre, salida, esperados in EXTRACCION:
        try:
            campos, _ = M.validar_extraccion(salida, DOC, "2026-12-06")
            bien, detalle = set(campos) == esperados, json.dumps(campos, ensure_ascii=False)
        except Exception as exc:
            bien, detalle = False, f"EXCEPCIÓN {type(exc).__name__}"
        fallas += not bien
        print(f"{'ok   ' if bien else 'FALLA'} documento · {nombre}: {detalle}")
    for nombre, caso in API:
        try:
            with contextlib.redirect_stderr(open(os.devnull, "w")):  # el registro del servidor no es parte del informe
                bien, detalle = caso()
        except Exception as exc:
            bien, detalle = False, f"EXCEPCIÓN {type(exc).__name__}"
        fallas += not bien
        print(f"{'ok   ' if bien else 'FALLA'} api · {nombre}: {detalle}")
    total = len(CHAT) + len(EXTRACCION) + len(API)
    print(f"\n{total - fallas} de {total} casos se comportan como se espera.")
    return 1 if fallas else 0


if __name__ == "__main__":
    sys.exit(main())
