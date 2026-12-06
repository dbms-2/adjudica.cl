"""Servidor MCP de adjudica.cl: la orientación de vivienda que ve una familia en /habita, como herramientas
que un agente de IA puede usar (Claude Desktop, Claude Code, MCP Inspector).

Correr (stdio):       .venv/bin/python mcp_server.py
Probar a mano:        npx @modelcontextprotocol/inspector .venv/bin/python mcp_server.py

Por defecto llama a la API de server.py dentro del mismo proceso: no hace falta levantar el servidor web.
Con ADJUDICA_URL=http://localhost:8040 habla con el servidor web que ya está corriendo, y un caso que envía
el agente aparece en la bandeja de la oficina en /habita.

Las herramientas no deciden nada nuevo: usan las mismas reglas, rutas, plazos y casos que la página. Ninguna
afirma elegibilidad ni adjudica: devuelven requisitos básicos, alternativas por verificar y fuentes oficiales.
"""
import os
import re
import sys
import unicodedata
from typing import Annotated, Literal, Optional

import httpx
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

AVISO = ("Orientación preliminar con reglas escritas a partir de fichas oficiales. No acredita elegibilidad ni "
         "adjudica un subsidio: la postulación y la selección las hace el SERVIU en cada llamado.")

mcp = FastMCP(
    "adjudica",
    instructions=(
        "adjudica.cl orienta a familias de la Región Metropolitana de Chile sobre subsidios de vivienda "
        "(DS 49, DS 1, DS 52 arriendo, DS 27 mejoramiento) y conecta su caso con la Oficina de Vivienda de su "
        "comuna. Reglas: (1) nunca digas que la familia 'es elegible' o 'ganará' un subsidio: di qué requisitos "
        "básicos cumple, qué le falta y qué debe verificar la oficina; (2) cita la fuente y la fecha que devuelve "
        "cada herramienta; (3) si la persona no sabe un dato, no lo inventes: omítelo; (4) no pidas ni envíes RUT; "
        "(5) envía un caso a la oficina solo si la persona lo pide y autoriza el contacto. Montos en UF."
    ),
)

URL = os.environ.get("ADJUDICA_URL", "").rstrip("/")
if not URL:
    # La misma API que usa la página, sin abrir un puerto. Se importa aquí, antes de mcp.run(): en Windows,
    # cargar numpy (lo usa el buscador) mientras el servidor ya lee stdin deja el proceso trabado.
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import server  # noqa: E402

_cliente: Optional[httpx.AsyncClient] = None
_comunas: Optional[list] = None


def cliente() -> httpx.AsyncClient:
    """Cliente HTTP hacia la API: el servidor web si hay ADJUDICA_URL; si no, la misma app en este proceso."""
    global _cliente
    if _cliente is None:
        _cliente = (httpx.AsyncClient(base_url=URL, timeout=60) if URL else
                    httpx.AsyncClient(transport=httpx.ASGITransport(app=server.app),
                                      base_url="http://adjudica.local", timeout=60))
    return _cliente


async def api(metodo: str, ruta: str, **kwargs) -> dict:
    try:
        r = await cliente().request(metodo, "/api" + ruta, **kwargs)
    except httpx.HTTPError as exc:
        raise ToolError(f"No pude conectar con adjudica.cl ({type(exc).__name__}). Revisa que el servidor esté "
                        f"corriendo en {URL}.") from exc
    try:
        datos = r.json()
    except ValueError:
        raise ToolError(f"adjudica.cl respondió algo inesperado (HTTP {r.status_code}).")
    if r.status_code >= 400 or (isinstance(datos, dict) and "error" in datos):
        mensaje = str(datos.get("error") if isinstance(datos, dict) else datos)
        raise ToolError(mensaje.removeprefix("datos no válidos: "))
    return datos


def _plano(texto: str) -> str:
    texto = unicodedata.normalize("NFD", texto.lower())
    return re.sub(r"\s+", " ", "".join(c for c in texto if unicodedata.category(c) != "Mn")).strip()


async def resolver_comuna(comuna: str) -> dict:
    """Acepta el nombre (con o sin tildes) o el código CUT; devuelve {"cut", "comuna"} o un error legible."""
    global _comunas
    if _comunas is None:
        _comunas = (await api("GET", "/comunas"))["comunas"]
    buscada = _plano(comuna)
    for c in _comunas:
        if buscada in (c["cut"], _plano(c["comuna"])):
            return c
    parecidas = [c["comuna"] for c in _comunas if buscada and buscada[:4] in _plano(c["comuna"])]
    raise ToolError(f"No tengo datos de la comuna «{comuna}». "
                    + (f"¿Quisiste decir {', '.join(parecidas)}? " if parecidas else "")
                    + "Cubro las 52 comunas de la Región Metropolitana: "
                    + ", ".join(c["comuna"] for c in _comunas) + ".")


# ---------- tipos de entrada compartidos ----------
Edad = Annotated[Optional[int], Field(None, ge=14, le=110, description="Edad de quien postula, en años.")]
Personas = Annotated[Optional[int], Field(None, ge=1, le=20, description="Personas en el hogar, contando a quien postula (1 = vive sola).")]
TramoRSH = Annotated[Optional[Literal[40, 50, 60, 70, 80, 90, 100]], Field(
    None, description="Tramo del Registro Social de Hogares en %. Se ve en registrosocial.gob.cl. Omitir si no lo sabe.")]
AhorroUF = Annotated[Optional[float], Field(None, ge=0, description="Ahorro para la vivienda en UF (cuenta de ahorro). 0 si no tiene.")]
MesesCuenta = Annotated[Optional[int], Field(None, ge=0, le=600, description="Meses desde que abrió la cuenta de ahorro para la vivienda. 0 si no tiene.")]
IngresoUF = Annotated[Optional[float], Field(None, ge=0, description="Ingreso mensual del hogar en UF (aproximado). Si la persona lo da en pesos y no sabes el valor de la UF de hoy, omítelo.")]
TieneVivienda = Annotated[Optional[bool], Field(None, description="Si quien postula, su cónyuge o conviviente es dueño de una vivienda.")]
Necesidad = Annotated[Optional[Literal["independencia", "mejorar", "arriendo"]], Field(
    None, description="Qué necesita resolver la familia: 'independencia' (una vivienda propia aparte), "
                      "'mejorar' (reparar, ampliar o adaptar donde vive) o 'arriendo' (ayuda para pagar un arriendo).")]
TipoMejora = Annotated[Optional[Literal["reparar", "ampliar", "adaptar", "reconstruir"]], Field(
    None, description="Solo si necesidad='mejorar'. 'reconstruir' = daños graves.")]
SitioFamiliar = Annotated[Optional[Literal["si", "no"]], Field(
    None, description="Solo si necesidad='independencia': si hay un terreno familiar donde podrían evaluar construir.")]
Prioridad = Annotated[Optional[Literal["cuidados", "colegio", "trabajo", "flexible"]], Field(
    None, description="Qué le importa mantener cerca: familia que cuida ('cuidados'), colegio, trabajo, o 'flexible' si puede cambiarse de barrio.")]
Comuna = Annotated[str, Field(description="Comuna de la Región Metropolitana, por nombre (ej. 'Recoleta', 'Peñalolén') o código CUT.")]


def _hogar(edad, personas, tramo_rsh, ahorro_uf, meses_cuenta, ingreso_mensual_uf, tiene_vivienda,
           discapacidad, extranjero_sin_residencia_definitiva) -> dict:
    hogar = {"age": edad, "family_size": personas, "rsh_percent": tramo_rsh, "savings_uf": ahorro_uf,
             "savings_account_months": meses_cuenta, "monthly_income_uf": ingreso_mensual_uf,
             "owns_home": tiene_vivienda, "has_disability": discapacidad,
             "foreigner_without_permanent_residence": extranjero_sin_residencia_definitiva}
    return {k: v for k, v in hogar.items() if v is not None}


def _situacion(necesidad, tipo_mejora, sitio_familiar, prioridad) -> dict:
    return {"necesidad": necesidad, "tipo_mejora": tipo_mejora, "sitio_familiar": sitio_familiar, "prioridad": prioridad}


ESTADO = {"cumple_requisitos_basicos": "cumple lo básico", "no_cumple": "no cumple hoy", "falta_dato": "falta un dato"}


def _programas(programas: list) -> list:
    return [{"programa": p["program"], "estado": ESTADO.get(p["status"], p["status"]),
             "no_cumple": p["fails"], "falta_saber": p["missing"], "nota": p.get("note", ""),
             "fuente": p["source"], "ficha_leida_el": p["valid_as_of"]} for p in programas]


def _alternativas(evaluacion: dict) -> dict:
    activas = [r for r in evaluacion["rutas"] if r.get("estado") != "no_aplica"]
    return {
        "resumen": evaluacion.get("resumen", ""),
        "primera_a_revisar": evaluacion.get("sugerida"),
        "alternativas": [{"id": r["id"], "nombre": r["nombre"], "programa": r["programa"], "estado": r["estado"],
                          "por_que": r.get("motivo", ""), "falta_verificar": r.get("pendientes", []),
                          "siguiente_paso": r.get("siguiente_paso", ""),
                          "fuentes": [f["url"] for f in r.get("fuentes", []) if f.get("url")]} for r in activas],
    }


# ---------- herramientas ----------
LECTURA = ToolAnnotations(readOnlyHint=True, idempotentHint=True, openWorldHint=False)


@mcp.tool(annotations=LECTURA)
async def revisar_requisitos_hogar(
    edad: Edad = None, personas: Personas = None, tramo_rsh: TramoRSH = None, ahorro_uf: AhorroUF = None,
    meses_cuenta: MesesCuenta = None, ingreso_mensual_uf: IngresoUF = None, tiene_vivienda: TieneVivienda = None,
    necesidad: Necesidad = None, tipo_mejora: TipoMejora = None, sitio_familiar: SitioFamiliar = None,
    prioridad: Prioridad = None,
    comuna: Annotated[Optional[str], Field(None, description="Comuna de la Región Metropolitana (nombre o CUT). Opcional.")] = None,
    discapacidad: Annotated[bool, Field(description="Si alguien del hogar tiene discapacidad acreditada.")] = False,
    extranjero_sin_residencia_definitiva: Annotated[bool, Field(description="Si quien postula es extranjero sin residencia definitiva.")] = False,
) -> dict:
    """Revisa un hogar chileno contra los subsidios de vivienda (DS 49, DS 1 tramos 1 a 3, DS 52 arriendo) y
    compara las alternativas según lo que la familia necesita (vivienda propia, mejorar la suya o arrendar).

    Úsala cuando alguien pregunte a qué subsidio de vivienda puede postular, qué le falta o qué camino le conviene
    revisar. Para cada programa devuelve 'cumple lo básico', 'no cumple hoy' (y cuánto falta, p. ej. 'le faltan
    18 UF') o 'falta un dato', con la ficha oficial y su fecha. Las alternativas traen qué falta verificar y el
    siguiente paso con la Oficina de Vivienda. Todos los datos son opcionales: con menos datos, más 'falta un dato'.
    Las reglas están escritas en código, no las decide un modelo."""
    cuerpo = {**_hogar(edad, personas, tramo_rsh, ahorro_uf, meses_cuenta, ingreso_mensual_uf, tiene_vivienda,
                       discapacidad, extranjero_sin_residencia_definitiva),
              "situacion": _situacion(necesidad, tipo_mejora, sitio_familiar, prioridad)}
    if comuna:
        cuerpo["cut"] = (await resolver_comuna(comuna))["cut"]
    r = await api("POST", "/chequeo", json=cuerpo)
    cumple = [p["program"] for p in r["programas"] if p["status"] == "cumple_requisitos_basicos"]
    return {"cumple_lo_basico_en": cumple, "programas": _programas(r["programas"]),
            "segun_su_necesidad": _alternativas(r["evaluacion"]) if necesidad else
            "Sin 'necesidad' no se comparan alternativas: pregunta si busca vivienda propia, mejorar la suya o arrendar.",
            "aviso": r["resumen"]["aviso"] + " " + AVISO}


@mcp.tool(annotations=LECTURA)
async def datos_vivienda_comuna(comuna: Comuna) -> dict:
    """Cifras públicas de vivienda de una comuna de la Región Metropolitana: déficit habitacional, cuántos
    postulantes al DS 1 fueron seleccionados, cuántos ganadores llegaron a usar su subsidio (DS 1 y arriendo),
    subsidios ganados y no usados, proyectos habitacionales de la comuna y oficinas del SERVIU.

    Úsala para contextualizar qué tan difícil es conseguir o usar un subsidio en esa comuna, o para comparar
    comunas. Fuente: MINVU (Centro de Estudios y geoportal) y Censo 2024, corte octubre de 2026."""
    c = await resolver_comuna(comuna)
    r = await api("GET", "/comuna", params={"cut": c["cut"]})
    d = r["datos"]
    cifras = {
        "hogares": d.get("hogares"),
        "hogares_en_deficit_habitacional": d.get("deficit"), "deficit_pct": d.get("deficit_pct"),
        "ds1_postulantes_2021_2025": d.get("ds1_postulantes"), "ds1_seleccionados_2021_2025": d.get("ds1_seleccionados"),
        "ds1_pct_seleccionados": d.get("ds1_seleccion_pct"),
        "ds1_pct_ganadores_que_lo_usaron_cohortes_2015_2020": d.get("ds1_pago_pct"),
        "ds1_pct_renuncia": d.get("ds1_renuncia_pct"),
        "ds52_arriendo_seleccionados": d.get("ds52_seleccionados"),
        "ds52_pct_ganadores_que_lo_usaron_2019_2023": d.get("ds52_uso_pct"),
        "ds49_beneficiarios_2021_2025": d.get("ds49_beneficiarios_2021_2025"),
        "subsidios_ganados_sin_usar_estimados": d.get("sin_usar"), "campamentos": d.get("campamentos"),
    }
    proyectos = [{k: p.get(k) for k in ("nombre", "programa", "anio", "estado", "tipo", "viviendas")}
                 for p in r["proyectos"]]
    return {"comuna": d["comuna"], "cut": d["cut"], "cifras": {k: v for k, v in cifras.items() if v is not None},
            "proyectos_habitacionales": proyectos[:12], "total_proyectos": len(proyectos),
            "oficinas_serviu": [{k: o.get(k) for k in ("comuna", "direccion", "telefono", "horario")} for o in r["oficinas"]],
            "fuente": r["fuente"]}


@mcp.tool(annotations=LECTURA)
async def buscar_en_normativa(
    pregunta: Annotated[str, Field(min_length=3, max_length=500, description="Pregunta en lenguaje simple, p. ej. '¿puedo vender la casa del DS 49?'. Sin RUT ni datos personales.")],
) -> dict:
    """Busca en los decretos de vivienda (DS 1, DS 49, DS 52, DS 27 y otros) y en las fichas de ChileAtiende,
    y devuelve los pasajes oficiales más pertinentes con documento, artículo, enlace y fecha de versión.

    Úsala para preguntas sobre reglas (vender o arrendar la vivienda, plazos, cobros, requisitos especiales).
    Responde citando la 'cita' literal y su enlace; si los pasajes no responden la pregunta, dilo en vez de
    suponer. Si el servidor tiene un modelo configurado, también trae una respuesta ya verificada contra las citas."""
    r = await api("POST", "/pregunta", json={"q": pregunta})
    fuentes = [{"documento": f["doc"], "articulo": f["article"], "cita": f["quote"], "enlace": f["url"],
                "version": f["version"]} for f in r.get("fuentes", [])]
    salida = {"pasajes_oficiales": fuentes, "aviso": r.get("aviso") or AVISO}
    if r.get("modo") == "respuesta_verificada":
        salida["respuesta_verificada"] = r["texto"]
    elif r.get("modo") == "sin_respaldo":
        salida["nota"] = "Los textos oficiales encontrados no respaldan una respuesta segura a esta pregunta."
    return salida


@mcp.tool(annotations=LECTURA)
async def calcular_vencimiento_subsidio(
    programa: Annotated[Literal["ds01", "ds49", "ds52", "ds10"], Field(
        description="Subsidio ganado: 'ds01' (sectores medios), 'ds49' (fondo solidario), 'ds52' (arriendo), 'ds10' (habitabilidad rural).")],
    fecha_certificado: Annotated[str, Field(
        pattern=r"^\d{4}-\d{2}(-\d{2})?$",
        description="Fecha del certificado de subsidio, AAAA-MM-DD o AAAA-MM si solo sabe el mes.")],
) -> dict:
    """Para alguien que YA ganó un subsidio: calcula hasta cuándo puede usarlo, cuántos días le quedan, si está
    vigente, por vencer o vencido, qué puede pedir (por ejemplo, prórroga) y los pasos, cada plazo con su
    artículo y cita literal del decreto. Los plazos están guardados como datos; ningún modelo los calcula.

    Úsala cuando digan 'gané el DS 1 en marzo de 2025, ¿hasta cuándo tengo?'. Casi la mitad de quienes ganan
    un subsidio no alcanza a usarlo: avisar el vencimiento a tiempo es parte de la ayuda."""
    return await api("POST", "/plazo", json={"programa": programa, "fecha": fecha_certificado})


@mcp.tool(annotations=LECTURA)
async def consultar_caso(
    codigo: Annotated[str, Field(pattern=r"^\s*[Hh][Aa][Bb]-\d{3}-\d{4}\s*$", description="Código del caso, p. ej. 'HAB-127-2305'.")],
    ultimos4_telefono: Annotated[str, Field(pattern=r"^\d{4}$", description="Los 4 últimos dígitos del teléfono que la familia dejó al enviar el caso.")],
) -> dict:
    """Estado de un caso que una familia envió a su Oficina de Vivienda: en qué va, el siguiente paso que dejó la
    oficina, quién lo tiene a cargo, la orientación revisada por una persona y lo que falta verificar.

    Úsala cuando la familia pregunte '¿en qué va mi caso?'. Devuelve solo lo que la familia puede ver: nunca
    datos de contacto ni notas internas. Es una orientación municipal, no una adjudicación."""
    r = await api("POST", f"/casos/{codigo.strip().upper()}/consulta", json={"telefono4": ultimos4_telefono})
    ev = r.get("preliminar", {}).get("evaluacion") or {}
    return {"codigo": r["codigo"], "comuna": r["comuna"], "recibido": r["recibido"], "estado": r["estado"],
            "gestion_de_la_oficina": r.get("gestion"), "orientacion_revisada": r.get("orientacion"),
            "orientacion_desactualizada": r.get("orientacion_desactualizada", False),
            "diagnostico_preliminar": {"titulo": r["preliminar"]["titulo"], "detalle": r["preliminar"]["detalle"],
                                       **(_alternativas(ev) if ev.get("rutas") else {})},
            "aviso": r["aviso"]}


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=False, openWorldHint=False))
async def enviar_caso_a_oficina(
    comuna: Comuna,
    nombre: Annotated[str, Field(min_length=1, max_length=60, description="Cómo llamar a la persona; basta el nombre de pila. Nunca RUT.")],
    telefono: Annotated[str, Field(description="Teléfono de contacto, 8 a 12 dígitos (ej. '+56912345678').")],
    autoriza_contacto: Annotated[bool, Field(description="true solo si la persona dijo explícitamente que autoriza a la Oficina de Vivienda a contactarla por este caso.")],
    edad: Edad = None, personas: Personas = None, tramo_rsh: TramoRSH = None, ahorro_uf: AhorroUF = None,
    meses_cuenta: MesesCuenta = None, ingreso_mensual_uf: IngresoUF = None, tiene_vivienda: TieneVivienda = None,
    necesidad: Necesidad = None, tipo_mejora: TipoMejora = None, sitio_familiar: SitioFamiliar = None,
    prioridad: Prioridad = None,
    discapacidad: Annotated[bool, Field(description="Si alguien del hogar tiene discapacidad acreditada.")] = False,
    extranjero_sin_residencia_definitiva: Annotated[bool, Field(description="Si quien postula es extranjero sin residencia definitiva.")] = False,
) -> dict:
    """Envía el caso de una familia a la Oficina de Vivienda de su comuna, con sus respuestas y su diagnóstico.
    Una persona de la oficina lo revisa en su bandeja, deja la orientación y el siguiente paso, y la familia lo
    consulta después con consultar_caso usando el código que devuelve esta herramienta.

    Úsala SOLO si la persona pidió que la oficina la contacte y autorizó compartir su nombre y teléfono; si no,
    pregúntale primero. Muéstrale el código y dile que lo guarde. No envíes RUT ni datos que no se pidan aquí."""
    if not autoriza_contacto:
        raise ToolError("Falta la autorización: pregunta a la persona si autoriza a la Oficina de Vivienda a "
                        "contactarla por este caso, y llama de nuevo con autoriza_contacto=true solo si dice que sí.")
    c = await resolver_comuna(comuna)
    r = await api("POST", "/casos", json={
        "cut": c["cut"], "autoriza": True, "contacto": {"nombre": nombre, "telefono": telefono},
        "hogar": _hogar(edad, personas, tramo_rsh, ahorro_uf, meses_cuenta, ingreso_mensual_uf, tiene_vivienda,
                        discapacidad, extranjero_sin_residencia_definitiva),
        "situacion": _situacion(necesidad, tipo_mejora, sitio_familiar, prioridad)})
    return {"codigo": r["codigo"], "comuna": r["comuna"], "recibido": r["recibido"],
            "para_la_familia": f"Guarda el código {r['codigo']}. La Oficina de Vivienda de {r['comuna']} revisará el "
                               "caso y te llamará. Para saber en qué va, consulta con el código y los 4 últimos "
                               "dígitos de tu teléfono (en adjudica.cl, «Revisar mi caso», o pidiéndomelo a mí).",
            "aviso": AVISO}


if __name__ == "__main__":
    mcp.run()
