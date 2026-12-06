"""Acceso al modelo de lenguaje y a la lectura de documentos. Un solo lugar para llaves, URL y modelos.

Proveedor según la llave que exista (en el entorno o en el .env de la raíz; nunca se imprime):
  MISTRAL_API_KEY                   -> Mistral: chat en /v1/chat/completions y Document AI (OCR) en /v1/ocr
  LLM_API_KEY / INKLING_API_KEY / VELUM_API_KEY -> cualquier API compatible con OpenAI (por defecto, Inkling)

Variables opcionales: LLM_BASE_URL, LLM_MODEL, OCR_MODEL, VOZ_MODEL, ASISTENTE_NOMBRE.
  ELEVENLABS_API_KEY                -> ElevenLabs: el asistente lee sus respuestas en voz alta (/api/habla)
                                       opcionales ELEVENLABS_VOICE_ID, ELEVENLABS_MODEL, HABLA_PRESUPUESTO, HABLA_SECRETO
Con DEMO_NO_ENV=1 se ignora el .env (lo usan las pruebas para correr sin modelo).

El modelo nunca decide elegibilidad: redacta sobre fragmentos oficiales (su salida pasa por answer.verify)
y transcribe documentos (cada dato leído se comprueba contra el texto transcrito antes de mostrarse).
"""
import hashlib
import hmac
import json
import os
import base64
import re
import secrets
import sys
import threading
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUT_RE = re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}\s*-\s*[\dkK]\b")


def _leer_env():
    env = RAIZ / ".env"
    valores = {}
    if env.exists() and not os.environ.get("DEMO_NO_ENV"):
        for linea in env.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*(?:export\s+)?([A-Z_][A-Z0-9_]*)\s*=\s*(.*)", linea)
            if m and m.group(2).strip():
                valores[m.group(1)] = m.group(2).split(" #")[0].strip().strip("'\"")
    return valores


_ENV = _leer_env()


def conf(nombre, defecto=""):
    return (os.environ.get(nombre) or _ENV.get(nombre) or defecto).strip()


def url_segura(url, defecto, nombre=""):
    """Las direcciones configurables llevan llaves o datos de personas: solo https, o http hacia este mismo
    computador (los servicios de mentira de las pruebas). Cualquier otra (file:, ftp:, http a otra máquina)
    se ignora y se usa la dirección por defecto; se avisa sin imprimir el valor."""
    url = (url or "").strip()
    if not url:
        return defecto
    try:
        partes = urllib.parse.urlsplit(url)
        local = partes.hostname in ("127.0.0.1", "localhost", "::1")
    except ValueError:
        partes, local = None, False
    if partes and partes.hostname and (partes.scheme == "https" or (partes.scheme == "http" and local)):
        return url
    print(f"AVISO: {nombre or 'una dirección configurada'} no es https; se usa la dirección por defecto.", file=sys.stderr)
    return defecto


if conf("MISTRAL_API_KEY"):
    PROVEEDOR, LLAVE = "mistral", conf("MISTRAL_API_KEY")
    LLM_URL = url_segura(conf("LLM_BASE_URL"), "https://api.mistral.ai/v1", "LLM_BASE_URL")
    LLM_MODEL = conf("LLM_MODEL", "mistral-medium-latest")
else:
    LLAVE = conf("LLM_API_KEY") or conf("INKLING_API_KEY") or conf("VELUM_API_KEY")
    PROVEEDOR = "compatible-openai" if LLAVE else ""
    LLM_URL = url_segura(conf("LLM_BASE_URL"), "https://inkling.velum.sh/v1", "LLM_BASE_URL")
    LLM_MODEL = conf("LLM_MODEL", "inkling-2-mini")
OCR_MODEL = conf("OCR_MODEL", "mistral-ocr-latest")
VOZ_MODEL = conf("VOZ_MODEL", "voxtral-mini-latest")
DOCUMENTOS = PROVEEDOR == "mistral"  # la lectura de documentos solo existe con Mistral
VOZ = PROVEEDOR == "mistral"         # el dictado usa Voxtral, de Mistral
NOMBRE = conf("ASISTENTE_NOMBRE", "Adi")
PERSONA = (Path(__file__).resolve().parent / "prompts" / "asistente.md").read_text(encoding="utf-8").replace("{nombre}", NOMBRE)


class ModeloNoDisponible(RuntimeError):
    pass


def _post(ruta, cuerpo, espera=40):
    req = urllib.request.Request(LLM_URL + ruta, data=json.dumps(cuerpo).encode(), headers={
        "Authorization": "Bearer " + LLAVE, "Content-Type": "application/json", "Accept": "application/json",
        "User-Agent": "habita-plus/0.2"})
    try:
        with urllib.request.urlopen(req, timeout=espera) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as exc:  # el cuerpo del error puede traer datos del documento: solo el código
        raise ModeloNoDisponible(f"el proveedor respondió {exc.code}") from None
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ModeloNoDisponible(f"sin conexión con el proveedor ({type(exc).__name__})") from None


def chat_json(sistema, usuario, max_tokens=900):
    """Una respuesta del modelo como objeto JSON. `response_format` json_object lo aceptan Mistral e Inkling."""
    r = _post("/chat/completions", {
        "model": LLM_MODEL, "temperature": 0, "max_tokens": max_tokens, "response_format": {"type": "json_object"},
        "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": usuario}]})
    crudo = r["choices"][0]["message"]["content"]
    if isinstance(crudo, list):  # algunos modelos devuelven el contenido en trozos (texto, razonamiento)
        crudo = "".join(t.get("text", "") for t in crudo if isinstance(t, dict) and t.get("type", "text") == "text")
    return json.loads(crudo[crudo.find("{"): crudo.rfind("}") + 1])


# ---------- Document AI: leer una cartola para no hacerle adivinar al vecino ----------
TIPOS_ARCHIVO = {"application/pdf": "document_url", "image/png": "image_url", "image/jpeg": "image_url", "image/webp": "image_url"}
MAX_BYTES = 8 * 1024 * 1024


def tipo_real(tipo, b64):
    """¿El archivo empieza como dice su tipo? Un HTML o un ejecutable rotulado como PDF no se envía a leer."""
    try:
        inicio = base64.b64decode(re.sub(r"\s+", "", b64[:64])[:16])
    except ValueError:
        return False
    return {"application/pdf": inicio.startswith(b"%PDF-"), "image/png": inicio.startswith(b"\x89PNG\r\n\x1a\n"),
            "image/jpeg": inicio.startswith(b"\xff\xd8\xff"),
            "image/webp": inicio.startswith(b"RIFF") and inicio[8:12] == b"WEBP"}.get(tipo, False)
TRAMOS = (40, 50, 60, 70, 80, 90, 100)
EXTRAER = """Recibes la transcripción de un documento que un vecino subió para su diagnóstico de vivienda en Chile.
Puede ser la Cartola Hogar del Registro Social de Hogares o una cartola o certificado de su cuenta de ahorro para la vivienda.
Extrae SOLO estos datos, y solo si aparecen escritos en el texto. Si un dato no está, usa null. No calcules ni estimes.
Por cada dato entrega además la cita: copia LITERAL de 3 a 25 palabras del texto donde aparece.
No copies nombres, RUT, direcciones ni otros datos personales en ningún campo.
Devuelve solo JSON:
{"tipo": "cartola_rsh" | "cuenta_ahorro" | "otro",
 "tramo_rsh": 40|50|60|70|80|90|100|null, "cita_tramo": str|null,
 "ahorro_uf": number|null, "cita_ahorro": str|null,
 "fecha_apertura": "AAAA-MM-DD"|"AAAA-MM"|null, "cita_apertura": str|null}"""


_NULO = lambda tipo, desc: {"type": [tipo, "null"], "description": desc}  # noqa: E731
ESQUEMA = {"type": "object", "additionalProperties": False,
           "required": ["tipo", "tramo_rsh", "cita_tramo", "ahorro_uf", "cita_ahorro", "fecha_apertura", "cita_apertura"],
           "properties": {
               "tipo": {"type": "string", "enum": ["cartola_rsh", "cuenta_ahorro", "otro"]},
               "tramo_rsh": _NULO("integer", "Tramo de calificación socioeconómica del Registro Social de Hogares: 40, 50, 60, 70, 80, 90 o 100"),
               "cita_tramo": _NULO("string", "Copia literal de 3 a 25 palabras del documento donde aparece el tramo"),
               "ahorro_uf": _NULO("number", "Saldo de la cuenta de ahorro para la vivienda, en UF"),
               "cita_ahorro": _NULO("string", "Copia literal de 3 a 25 palabras del documento donde aparece el saldo"),
               "fecha_apertura": _NULO("string", "Fecha de apertura de la cuenta de ahorro, como AAAA-MM-DD o AAAA-MM"),
               "cita_apertura": _NULO("string", "Copia literal de 3 a 25 palabras del documento donde aparece la fecha de apertura")}}


def _plano(texto):
    return re.sub(r"[^a-z0-9%,.]+", " ", texto.lower()).strip()


MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
         "noviembre", "diciembre")


def _numeros(texto):
    """Números escritos en un texto, como float: «23,75 UF» -> 23.75; «1.250,5» -> 1250.5; «50%» -> 50."""
    salida = []
    for n in re.findall(r"\d[\d.,]*", texto):
        n = n.rstrip(".,")
        if "," in n:
            n = n.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"\d{1,3}(\.\d{3})+", n):
            n = n.replace(".", "")
        try:
            salida.append(float(n))
        except ValueError:
            pass
    return salida


def validar_extraccion(r, texto, hoy=None):
    """Acepta un dato solo si (1) su cita existe literal en la transcripción, (2) la cita es corta y
    (3) la cita CONTIENE el dato: el tramo, el monto o el año y mes. Así una cita real pero ajena
    no puede respaldar un valor inventado, venga de un PDF malicioso o de un error del modelo."""
    campos, evidencia = {}, {}
    if not isinstance(r, dict):
        return campos, evidencia
    plano = _plano(texto)

    def respaldado(cita):
        return isinstance(cita, str) and 3 <= len(cita.split()) and len(cita) <= 200 and _plano(cita) in plano

    tramo, cita = r.get("tramo_rsh"), r.get("cita_tramo")
    if tramo in TRAMOS and not isinstance(tramo, bool) and respaldado(cita) and float(tramo) in _numeros(cita) \
            and re.search(r"tramo|%|por ?ciento|vulnerab", cita, re.I):
        campos["rsh_percent"], evidencia["rsh_percent"] = tramo, cita
    ahorro, cita = r.get("ahorro_uf"), r.get("cita_ahorro")
    if isinstance(ahorro, (int, float)) and not isinstance(ahorro, bool) and 0 <= ahorro < 100000 and respaldado(cita) \
            and any(abs(n - ahorro) < 0.005 for n in _numeros(cita)) and re.search(r"\bu\.?f\b", cita, re.I):
        campos["savings_uf"], evidencia["savings_uf"] = round(float(ahorro), 2), cita
    f, cita = re.match(r"(\d{4})-(\d{2})", str(r.get("fecha_apertura") or "")), r.get("cita_apertura")
    if f and respaldado(cita) and 1 <= int(f.group(2)) <= 12:
        anio, mes = int(f.group(1)), int(f.group(2))
        nums = _numeros(cita)
        dice_mes = MESES[mes - 1] in cita.lower() or float(mes) in nums
        ref = date.fromisoformat(hoy) if hoy else date.today()
        meses = (ref.year - anio) * 12 + ref.month - mes
        if (float(anio) in nums or re.search(rf"\b{anio}\b", cita)) and dice_mes and 0 <= meses <= 1200:
            campos["savings_account_months"], evidencia["savings_account_months"] = meses, cita
    return campos, evidencia


def leer_documento(data_uri, hoy=None):
    """Lee el documento con Mistral Document AI y extrae tramo, ahorro y antigüedad de la cuenta.

    Devuelve solo los datos cuya cita existe literal en la transcripción, con la cita como evidencia.
    No guarda nada: ni el archivo ni la transcripción salen de esta función, y el RUT se borra de la
    transcripción y de las citas antes de devolverlas."""
    if not DOCUMENTOS:
        raise ModeloNoDisponible("la lectura de documentos necesita MISTRAL_API_KEY")
    m = re.match(r"data:([\w/+.-]+);base64,([A-Za-z0-9+/=\s]+)$", data_uri or "")
    if not m or m.group(1) not in TIPOS_ARCHIVO:
        raise ValueError("sube un PDF o una foto (PNG, JPG o WEBP)")
    if len(m.group(2)) * 3 // 4 > MAX_BYTES:
        raise ValueError("el archivo pesa más de 8 MB")
    if not tipo_real(m.group(1), m.group(2)):
        raise ValueError("el archivo no parece un PDF ni una foto; sube un PDF o una foto (PNG, JPG o WEBP)")
    tipo = TIPOS_ARCHIVO[m.group(1)]
    # Una sola llamada a Document AI: transcribe y, con `document_annotation_format`, devuelve los datos ya
    # estructurados según ESQUEMA. La transcripción vuelve en la misma respuesta y sirve para comprobar las citas.
    ocr = _post("/ocr", {"model": OCR_MODEL, "document": {"type": tipo, tipo: data_uri}, "include_image_base64": False,
                         "document_annotation_prompt": EXTRAER,
                         "document_annotation_format": {"type": "json_schema", "json_schema": {
                             "name": "datos_del_hogar", "schema": ESQUEMA, "strict": True}}}, espera=90)
    texto = RUT_RE.sub("[RUT omitido]", "\n\n".join(p.get("markdown", "") for p in ocr.get("pages", [])))[:20000]
    if len(texto.strip()) < 20:
        return {"tipo": "otro", "campos": {}, "evidencia": {}, "paginas": len(ocr.get("pages", []))}
    try:
        r = json.loads(ocr.get("document_annotation") or "")
    except (TypeError, ValueError):
        r = chat_json(EXTRAER, texto, max_tokens=500)  # respaldo: extraer con el modelo de chat, ya sin RUT
    campos, evidencia = validar_extraccion(r, texto, hoy)
    return {"tipo": r.get("tipo") if isinstance(r, dict) and r.get("tipo") in ("cartola_rsh", "cuenta_ahorro") else "otro",
            "campos": campos, "evidencia": {k: RUT_RE.sub("[RUT omitido]", str(v))[:200] for k, v in evidencia.items()},
            "paginas": len(ocr.get("pages", []))}


# ---------- voz: dictar la pregunta en vez de escribirla (Voxtral) ----------
TIPOS_AUDIO = {"audio/webm": "webm", "audio/mp4": "mp4", "audio/ogg": "ogg", "audio/wav": "wav", "audio/x-wav": "wav",
               "audio/mpeg": "mp3"}  # webm lo graba Chrome y Firefox; mp4, Safari
MAX_AUDIO = 3 * 1024 * 1024  # unos 3 minutos de voz comprimida; el portal corta la grabación al minuto


def transcribir(data_uri):
    """Convierte una grabación corta en texto con Voxtral. No guarda el audio. Devuelve solo texto plano,
    sin RUT y con el mismo tope de 500 caracteres que una pregunta escrita: el texto dictado entra al chat
    por el mismo camino y con las mismas defensas que uno tecleado."""
    if not VOZ:
        raise ModeloNoDisponible("el dictado necesita MISTRAL_API_KEY")
    m = re.match(r"data:([\w/+.-]+)(?:;[\w=.+-]+)*;base64,([A-Za-z0-9+/=\s]+)$", data_uri or "")
    if not m or m.group(1) not in TIPOS_AUDIO:
        raise ValueError("no pudimos usar esa grabación; prueba de nuevo o escribe tu pregunta")
    if len(m.group(2)) * 3 // 4 > MAX_AUDIO + 1024:  # antes de decodificar, para no copiar algo enorme
        raise ValueError("la grabación es muy larga; cuéntalo en menos de un minuto")
    audio = base64.b64decode(m.group(2))
    if len(audio) > MAX_AUDIO:
        raise ValueError("la grabación es muy larga; cuéntalo en menos de un minuto")
    if len(audio) < 800:
        raise ValueError("la grabación quedó vacía; mantén presionado el botón mientras hablas")
    limite = uuid.uuid4().hex
    cuerpo = b"".join(
        [f'--{limite}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
         for k, v in (("model", VOZ_MODEL), ("language", "es"))] +
        [f'--{limite}\r\nContent-Disposition: form-data; name="file"; filename="voz.{TIPOS_AUDIO[m.group(1)]}"\r\n'
         f"Content-Type: {m.group(1)}\r\n\r\n".encode() + audio + b"\r\n", f"--{limite}--\r\n".encode()])
    req = urllib.request.Request(LLM_URL + "/audio/transcriptions", data=cuerpo, headers={
        "Authorization": "Bearer " + LLAVE, "Content-Type": f"multipart/form-data; boundary={limite}",
        "Accept": "application/json", "User-Agent": "habita-plus/0.2"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            texto = json.load(resp).get("text") or ""
    except urllib.error.HTTPError as exc:
        raise ModeloNoDisponible(f"el proveedor respondió {exc.code}") from None
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ModeloNoDisponible(f"sin conexión con el proveedor ({type(exc).__name__})") from None
    return re.sub(r"\s+", " ", RUT_RE.sub("[RUT omitido]", str(texto))).strip()[:500]


# ---------- habla: leer en voz alta las respuestas del asistente (ElevenLabs) ----------
LLAVE_HABLA = conf("ELEVENLABS_API_KEY")
HABLA = bool(LLAVE_HABLA)
HABLA_URL = url_segura(conf("ELEVENLABS_BASE_URL"), "https://api.elevenlabs.io/v1", "ELEVENLABS_BASE_URL")
HABLA_VOZ = conf("ELEVENLABS_VOICE_ID", "EXAVITQu4vr4xnSDxMaL")       # «Sarah», voz de fábrica con español verificado
HABLA_MODEL = conf("ELEVENLABS_MODEL", "eleven_multilingual_v2")
MAX_HABLA = 900                                                       # caracteres por lectura: lo que mide una respuesta
HABLA_PRESUPUESTO = int(conf("HABLA_PRESUPUESTO", "60000") or 0)      # caracteres por día para todo el servidor
# Solo se lee lo que el servidor firmó. Sin HABLA_SECRETO la llave nace con el proceso: al reiniciar, las
# firmas viejas dejan de valer (la página lo muestra como «no se pudo leer»). Con varios procesos, fijarla.
_SECRETO_HABLA = (conf("HABLA_SECRETO") or secrets.token_hex(32)).encode()
_habla = {"dia": "", "usados": 0, "cache": {}}
_habla_candado = threading.Lock()
# Siglas y abreviaturas que una voz lee mal si se dejan tal cual. El orden importa: «DS N° 49» antes que «N°».
# Todas distinguen mayúsculas y van entre límites de palabra, para no tocar palabras normales.
LECTURA = [
    (r"\bD\.?\s?S\.?\s*(?:N\s?[°º]\s*)?(\d+)", r"decreto supremo \1"),
    (r"\bDS\b", "decreto supremo"),
    (r"\bDFL\s*(?:N\s?[°º]\s*)?(\d+)", r"decreto con fuerza de ley \1"),
    (r"\bDL\s*(?:N\s?[°º]\s*)?(\d+)", r"decreto ley \1"),
    (r"\bN\s?[°º]\s*", "número "),
    (r"\b[Aa]rts\.\s*(?=\d)", "artículos "), (r"\b[Aa]rt\.\s*(?=\d)", "artículo "), (r"\binc\.\s*(?=\w)", "inciso "),
    (r"(\d)\s?%", r"\1 por ciento"),
    (r"(\d)\s?m(?:2\b|²)", r"\1 metros cuadrados"),
    (r"\b1 UF\b", "1 unidad de fomento"), (r"\bUF\b", "unidades de fomento"),
    (r"\bRSH\b", "Registro Social de Hogares"), (r"\bSERVIU\b", "Serviú"), (r"\bMINVU\b", "Minvu"),
    (r"\bSEREMI\b", "Seremi"), (r"\bCONADI\b", "Conadi"), (r"\bOIRS\b", "oficina de informaciones"),
    (r"\bDOM\b", "Dirección de Obras Municipales"), (r"\bCUT\b", "código de la comuna"),
    (r"\bOGUC\b", "Ordenanza General de Urbanismo y Construcciones"),
    (r"\bLGUC\b", "Ley General de Urbanismo y Construcciones"),
    (r"\bSII\b", "Servicio de Impuestos Internos"), (r"\bRUT\b", "rut"), (r"\bRUN\b", "run"),
    (r"[«»*_#]", ""), (r"\s+", " "),
]


def firmar_habla(texto):
    """Firma (HMAC-SHA256) de un texto que el servidor entrega para ser leído. Vacía si no hay lectura activa."""
    texto = str(texto or "")
    if not HABLA or not texto.strip():
        return ""
    return hmac.new(_SECRETO_HABLA, b"habla:" + texto.encode("utf-8"), hashlib.sha256).hexdigest()


def firma_habla_valida(texto, firma):
    esperada = firmar_habla(texto)
    return bool(esperada) and isinstance(firma, str) and hmac.compare_digest(esperada.encode(), firma.encode())


def texto_para_leer(texto, omitir=()):
    """Lo que de verdad se manda a la voz: sin coletillas (`omitir`), sin RUT, cortado en un final de frase
    antes del tope y con las siglas dichas en palabras."""
    texto = str(texto or "")
    for coletilla in omitir:
        texto = texto.replace(coletilla, " ")
    texto = re.sub(r"\s+", " ", RUT_RE.sub("", texto)).strip()
    if len(texto) > MAX_HABLA:
        texto = texto[:MAX_HABLA]
        fin = max(texto.rfind(". "), texto.rfind("? "), texto.rfind("! "))
        texto = texto[:fin + 1] if fin > MAX_HABLA // 2 else texto
    for patron, cambio in LECTURA:
        texto = re.sub(patron, cambio, texto)
    return texto.strip()


def hablar(texto, omitir=()):
    """Devuelve un MP3 con el texto leído en voz alta. El audio se pide a ElevenLabs y no se guarda en disco.

    Quien llama ya comprobó la firma del texto (firma_habla_valida). Además: tope de caracteres por lectura,
    presupuesto diario global y caché en memoria (la misma respuesta leída dos veces se cobra una)."""
    if not HABLA:
        raise ModeloNoDisponible("la lectura en voz alta necesita ELEVENLABS_API_KEY")
    texto = texto_para_leer(texto, omitir)
    if len(texto) < 2:
        raise ValueError("no hay texto para leer")
    hoy = date.today().isoformat()
    with _habla_candado:
        if _habla["dia"] != hoy:
            _habla.update(dia=hoy, usados=0)
        if texto in _habla["cache"]:
            return _habla["cache"][texto]
        if _habla["usados"] + len(texto) > HABLA_PRESUPUESTO:
            raise ModeloNoDisponible("se agotó la lectura en voz alta por hoy")
        _habla["usados"] += len(texto)
    req = urllib.request.Request(f"{HABLA_URL}/text-to-speech/{HABLA_VOZ}?output_format=mp3_44100_64", method="POST",
                                 data=json.dumps({"text": texto, "model_id": HABLA_MODEL}).encode(),
                                 headers={"xi-api-key": LLAVE_HABLA, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            audio = resp.read()
    except (urllib.error.URLError, TimeoutError) as exc:
        with _habla_candado:  # lo que no se leyó no se descuenta del presupuesto
            _habla["usados"] = max(0, _habla["usados"] - len(texto))
        if isinstance(exc, urllib.error.HTTPError):
            raise ModeloNoDisponible(f"el proveedor de voz respondió {exc.code}") from None
        raise ModeloNoDisponible(f"sin conexión con el proveedor de voz ({type(exc).__name__})") from None
    with _habla_candado:
        if len(_habla["cache"]) >= 200:
            _habla["cache"].pop(next(iter(_habla["cache"])))
        _habla["cache"][texto] = audio
    return audio
