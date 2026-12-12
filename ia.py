# ---------------------------------------------------------------------------
#  IA: capa opcional que manda el resultado del barrido a un modelo de IA
#  (Claude de Anthropic u OpenAI) y devuelve un RESUMEN EJECUTIVO en espanol.
#
#  Es OPCIONAL: si no configuras tu API en el archivo .env, el programa
#  funciona igual y simplemente se salta este paso.
#
#  OJO: este paso necesita INTERNET (a diferencia del escaneo). Si tu Kali
#  esta en host-only no tiene salida; ponla en NAT para usar la IA.
# ---------------------------------------------------------------------------
import os
import json
import urllib.request
import urllib.error

from analisis import identificar_tipo, evaluar_hallazgos, severidad_global


def _pedir(url, cuerpo, headers):
    """Hace la peticion HTTP y devuelve el JSON. Si la API responde con un
    error (4xx/5xx), lee el cuerpo y lo muestra para saber QUE paso de verdad."""
    req = urllib.request.Request(url, data=cuerpo, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", "replace")
        try:
            j = json.loads(detalle)
            msg = j.get("error", {}).get("message", detalle)
        except Exception:
            msg = detalle
        raise RuntimeError(f"la API respondio {e.code}: {msg[:300]}")


def _cargar_env(ruta=".env"):
    """Lee el archivo .env (clave=valor por linea). Sin librerias externas."""
    datos = {}
    if os.path.exists(ruta):
        for linea in open(ruta, encoding="utf-8"):
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue
            k, v = linea.split("=", 1)
            datos[k.strip()] = v.strip().strip('"').strip("'")
    # Las variables de entorno reales tienen prioridad
    for k in ("PROVEEDOR_IA", "API_KEY", "MODELO_IA"):
        if os.environ.get(k):
            datos[k] = os.environ[k]
    return datos


def _resumen_para_ia(datos):
    """Convierte el barrido en un texto compacto para mandarselo a la IA."""
    lineas = []
    for h in datos.get("hosts", []):
        puertos = h["recon"].get("puertos", [])
        nums = ", ".join(str(p["puerto"]) for p in puertos) or "ninguno"
        hall = evaluar_hallazgos(h)
        lineas.append(f"- {h['objetivo']} ({identificar_tipo(puertos)}, "
                      f"riesgo {severidad_global(hall)}): puertos {nums}")
        for sev, desc, _rem in hall:
            lineas.append(f"    [{sev}] {desc}")
    return "\n".join(lineas) or "Sin equipos."


def _prompt(resumen):
    return (
        "Eres un analista de ciberseguridad. Lo siguiente es el resultado de un "
        "reconocimiento de una red DOMESTICA PROPIA, hecho con fines educativos. "
        "Redacta en espanol, claro y practico:\n"
        "1) El riesgo general de la red en una frase.\n"
        "2) Los 3 problemas mas importantes a corregir y por que.\n"
        "3) Un plan de accion ordenado (primero esto, luego esto).\n\n"
        "HALLAZGOS:\n" + resumen)


def _anthropic(clave, modelo, prompt):
    cuerpo = json.dumps({
        "model": modelo,
        "max_tokens": 2000,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    resp = _pedir(
        "https://api.anthropic.com/v1/messages", cuerpo,
        {"x-api-key": clave, "anthropic-version": "2023-06-01",
         "content-type": "application/json"})
    # La respuesta trae una lista de bloques; juntamos TODOS los de texto
    # (si viniera partida en varios, asi no se corta).
    texto = "".join(b.get("text", "") for b in resp.get("content", [])
                    if b.get("type") == "text")
    if texto.strip():
        return texto
    raise RuntimeError("la API no devolvio texto. Respuesta: " + json.dumps(resp)[:300])


def _openai(clave, modelo, prompt):
    cuerpo = json.dumps({
        "model": modelo,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    resp = _pedir(
        "https://api.openai.com/v1/chat/completions", cuerpo,
        {"Authorization": "Bearer " + clave,
         "content-type": "application/json"})
    opciones = resp.get("choices", [])
    if opciones and opciones[0].get("message", {}).get("content"):
        return opciones[0]["message"]["content"]
    raise RuntimeError("la API no devolvio texto. Respuesta: " + json.dumps(resp)[:300])


def analizar_con_ia(datos):
    """Devuelve el analisis de la IA (texto) o None si la IA no esta configurada."""
    env = _cargar_env()
    proveedor = env.get("PROVEEDOR_IA", "").lower()
    clave = env.get("API_KEY", "")
    modelo = env.get("MODELO_IA", "")

    if not proveedor or not clave:
        return None  # IA desactivada: no hay API configurada en .env
    if not modelo:
        return "(IA: define MODELO_IA en el archivo .env para activar el analisis.)"

    prompt = _prompt(_resumen_para_ia(datos))
    try:
        if proveedor == "anthropic":
            return _anthropic(clave, modelo, prompt)
        if proveedor == "openai":
            return _openai(clave, modelo, prompt)
        return f"(IA: proveedor '{proveedor}' no reconocido. Usa 'anthropic' u 'openai'.)"
    except Exception as e:
        return ("(No se pudo generar el analisis con IA. Comprueba tu API y que "
                f"Kali tenga internet. Detalle: {e})")
