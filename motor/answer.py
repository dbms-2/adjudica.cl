"""Genera la respuesta con cita textual VERIFICADA. Tres proveedores, llave siempre por variable de entorno.

  PROVIDER=claude   -> ANTHROPIC_API_KEY (o `ant auth login`), SDK oficial `anthropic`
  PROVIDER=inkling  -> INKLING_API_KEY, API compatible con OpenAI en https://inkling.velum.sh/v1
  PROVIDER=mistral  -> MISTRAL_API_KEY, https://api.mistral.ai/v1
  MODE=rag (por defecto: 6 fragmentos recuperados) | MODE=full (corpus completo en el prompt)

Uso: PROVIDER=inkling python answer.py "¿Cuánto ahorro piden para el subsidio de arriendo?"
     python answer.py --selftest      (prueba el verificador sin llamar a ningún modelo)
"""
import json
import os
import re
import sys
import unicodedata

import retrieval as R

FALLBACK = ("No encontré respaldo en los documentos oficiales que tengo para responder eso. "
            "Consulta en tu SERVIU regional, en la OIRS del MINVU o en ChileAtiende (teléfono 101).")
DISCLAIMER = ("Esto es orientación basada en documentos oficiales; no reemplaza la postulación ni la "
              "evaluación del SERVIU. Nunca te pediré RUT ni ClaveÚnica.")
SYSTEM = """Eres un orientador sobre subsidios habitacionales del MINVU (Chile). Reglas:
1. Responde SOLO con lo que dicen los fragmentos entregados. Si no alcanza, pon "sin_respaldo": true.
2. Cada afirmación lleva una cita: copia LITERAL (sin cambiar ni una palabra) de 8 a 40 palabras del fragmento, con su id.
3. Todo monto, porcentaje, plazo o edad que menciones debe aparecer dentro de una cita.
4. Nunca digas que la persona "es elegible" o "va a obtener" el subsidio: di qué requisitos cumple o le faltan.
5. No pidas RUT, ClaveÚnica, dirección exacta ni datos de salud. Si te los dan, no los repitas.
6. Si un fragmento dice "[TABLA EN IMAGEN]" los valores no están en el texto: no los inventes.
7. Lenguaje simple, frases cortas, máximo 120 palabras.
Devuelve solo JSON: {"respuesta": str, "citas": [{"id": str, "cita": str}], "sin_respaldo": bool}"""
SCHEMA = {
    "type": "object",
    "properties": {
        "respuesta": {"type": "string"},
        "citas": {"type": "array", "items": {
            "type": "object", "properties": {"id": {"type": "string"}, "cita": {"type": "string"}},
            "required": ["id", "cita"], "additionalProperties": False}},
        "sin_respaldo": {"type": "boolean"},
    },
    "required": ["respuesta", "citas", "sin_respaldo"], "additionalProperties": False,
}


def squash(text: str) -> str:
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9%,.]+", " ", text).strip()


def verify(result: dict, by_id: dict) -> dict:
    """Devuelve la respuesta solo si TODAS las citas existen literalmente en su fragmento
    y todas las cifras de la respuesta están dentro de alguna cita verificada."""
    if result.get("sin_respaldo") or not result.get("citas"):
        return {"ok": False, "reason": "sin respaldo", "text": FALLBACK, "sources": []}
    quoted, sources = "", []
    for c in result["citas"]:
        chunk = by_id.get(c["id"])
        if chunk is None or len(c["cita"].split()) < 5 or squash(c["cita"]) not in squash(chunk["text"]):
            return {"ok": False, "reason": f"cita no verificable: {c['id']}", "text": FALLBACK, "sources": []}
        quoted += " " + squash(c["cita"])
        sources.append({"doc": chunk["doc_title"], "article": chunk["article"], "url": chunk["url"],
                        "version": chunk["version_date"], "quote": c["cita"]})
    figures = re.findall(r"\d+(?:[.,]\d+)?(?=\s*(?:uf|%|unidades|meses|anos|puntos))", squash(result["respuesta"]))
    loose = [f for f in figures if not re.search(rf"(?<![\d.,]){re.escape(f)}(?![\d])", quoted)]
    if loose:
        return {"ok": False, "reason": f"cifra sin cita: {loose}", "text": FALLBACK, "sources": []}
    if re.search(r"\b(eres|es usted|usted es|seras) elegible\b|\bcalificas\b|te lo van a dar", squash(result["respuesta"])):
        return {"ok": False, "reason": "promete elegibilidad", "text": FALLBACK, "sources": []}
    return {"ok": True, "reason": "", "text": result["respuesta"] + "\n\n" + DISCLAIMER, "sources": sources}


def build_context(chunks) -> str:
    return "\n\n".join(
        f'<fragmento id="{c["id"]}" norma="{c["doc_title"]}" parte="{c["article"]}" version="{c["version_date"]}">\n{c["text"]}\n</fragmento>'
        for c in chunks)


def call_claude(context: str, question: str) -> dict:
    import anthropic

    client = anthropic.Anthropic()  # lee ANTHROPIC_API_KEY o el perfil de `ant auth login`
    response = client.beta.messages.create(
        model=os.environ.get("CLAUDE_MODEL", "claude-opus-5-5"),
        max_tokens=4000,
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
        # el corpus va en `system` con cache: en MODE=full la segunda consulta paga lectura de caché, no entrada completa
        system=[{"type": "text", "text": SYSTEM},
                {"type": "text", "text": context, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": question}],
    )
    if response.stop_reason == "refusal":
        return {"respuesta": "", "citas": [], "sin_respaldo": True}
    return json.loads(next(b.text for b in response.content if b.type == "text"))


def call_openai_compatible(base_url: str, key_env: str, model: str, context: str, question: str) -> dict:
    from openai import OpenAI

    client = OpenAI(base_url=base_url, api_key=os.environ[key_env])
    response = client.chat.completions.create(
        model=model, temperature=0, response_format={"type": "json_object"},
        messages=[{"role": "system", "content": SYSTEM + "\n\nFRAGMENTOS:\n" + context},
                  {"role": "user", "content": question}],
    )
    raw = response.choices[0].message.content
    return json.loads(raw[raw.find("{"): raw.rfind("}") + 1])


def ask(question: str) -> dict:
    chunks = R.load_chunks()
    by_id = {c["id"]: c for c in chunks}
    if os.environ.get("MODE", "rag") == "full":
        selected = chunks  # ~960 mil caracteres: solo para ventanas de 1 M de tokens
    else:
        bm = R.Bm25(chunks)
        order = R.rank(bm.scores(R.expand(question)), R.program_mask(chunks, question))[:6]
        if R.program_mask(chunks, question) is not None:  # red de seguridad si el filtro enrutó mal
            order += [i for i in R.rank(bm.scores(R.expand(question)))[:2] if i not in order]
        selected = [chunks[i] for i in order]
    context = build_context(selected)
    provider = os.environ.get("PROVIDER", "inkling")
    try:
        if provider == "claude":
            raw = call_claude(context, question)
        elif provider == "mistral":
            raw = call_openai_compatible("https://api.mistral.ai/v1", "MISTRAL_API_KEY",
                                         os.environ.get("MISTRAL_MODEL", "mistral-large-latest"), context, question)
        else:
            raw = call_openai_compatible("https://inkling.velum.sh/v1", "INKLING_API_KEY",
                                         os.environ.get("INKLING_MODEL", "inkling-2-mini"), context, question)
    except Exception as exc:  # la demo nunca se cae: sin modelo, se muestran los fragmentos con su enlace
        return {"ok": False, "reason": f"modelo no disponible ({type(exc).__name__})", "text": FALLBACK,
                "sources": [{"doc": c["doc_title"], "article": c["article"], "url": c["url"],
                             "version": c["version_date"], "quote": c["text"][:240]} for c in selected[:3]]}
    return verify(raw, by_id)


def selftest():
    chunks = R.load_chunks()
    by_id = {c["id"]: c for c in chunks}
    cid = next(c["id"] for c in chunks if c["doc"] == "ca29888" and "4 Unidades de Fomento" in c["text"])
    good_quote = re.search(r"Acreditar un ahorro[^.]*4 Unidades de Fomento \(UF\)[^.,]*", by_id[cid]["text"]).group(0)
    cases = {
        "cita literal correcta": ({"respuesta": "Para el subsidio de arriendo debes acreditar un ahorro mínimo de 4 UF.",
                                   "citas": [{"id": cid, "cita": good_quote}], "sin_respaldo": False}, True),
        "cita parafraseada": ({"respuesta": "Necesitas 4 UF de ahorro.",
                               "citas": [{"id": cid, "cita": "El postulante debe demostrar que tiene cuatro UF ahorradas en el banco"}],
                               "sin_respaldo": False}, False),
        "cifra que no está en la cita": ({"respuesta": "Necesitas 10 UF de ahorro.",
                                          "citas": [{"id": cid, "cita": good_quote}], "sin_respaldo": False}, False),
        "id de fragmento inventado": ({"respuesta": "Necesitas 4 UF.", "citas": [{"id": "ds99-1-0", "cita": good_quote}],
                                       "sin_respaldo": False}, False),
        "promete elegibilidad": ({"respuesta": "Con 4 UF eres elegible para el subsidio.",
                                  "citas": [{"id": cid, "cita": good_quote}], "sin_respaldo": False}, False),
        "sin citas": ({"respuesta": "Sí, puedes postular.", "citas": [], "sin_respaldo": False}, False),
        "el modelo declara que no sabe": ({"respuesta": "", "citas": [], "sin_respaldo": True}, False),
    }
    passed = 0
    for name, (raw, expected) in cases.items():
        out = verify(raw, by_id)
        passed += out["ok"] == expected
        print(f"  {'OK  ' if out['ok'] == expected else 'FALLA'} {name:32s} -> aceptada={out['ok']} {out['reason']}")
    print(f"{passed}/{len(cases)} casos del verificador correctos")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    else:
        out = ask(" ".join(sys.argv[1:]))
        print(out["text"])
        for s in out["sources"]:
            print(f'  - {s["doc"]}, {s["article"]} (versión {s["version"]}): "{s["quote"][:160]}" {s["url"]}')
        if not out["ok"]:
            print("  [motivo]", out["reason"])
