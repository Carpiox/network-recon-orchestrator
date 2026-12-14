# ---------------------------------------------------------------------------
#  NOTIFICACIONES (OPCIONAL): avisa por Telegram SOLO cuando el historico
#  detecta cambios en la red (aparato o puerto nuevo, etc.). Asi el
#  orquestador deja de ser algo que ejecutas y pasa a VIGILAR por ti.
#
#  Es opcional: si no pones TELEGRAM_TOKEN y TELEGRAM_CHAT_ID en .env,
#  simplemente no hace nada.
# ---------------------------------------------------------------------------
import json
import urllib.request
import urllib.error

from ia import _cargar_env   # reutilizamos el mismo lector de .env


def _mensaje(red, cambios):
    L = [f"Cambios en la red {red}:"]
    for ip in cambios["nuevos"]:
        L.append(f"- NUEVO aparato: {ip}")
    for ip in cambios["desaparecidos"]:
        L.append(f"- Ya no esta: {ip}")
    for ip, c in cambios["cambios_puerto"].items():
        if c["abiertos"]:
            L.append(f"- {ip} abrio puertos: {', '.join(str(p) for p in c['abiertos'])}")
        if c["cerrados"]:
            L.append(f"- {ip} cerro puertos: {', '.join(str(p) for p in c['cerrados'])}")
    return "\n".join(L)


def notificar_telegram(red, cambios):
    """Devuelve un texto de estado (o None si Telegram no esta configurado)."""
    env = _cargar_env()
    token = env.get("TELEGRAM_TOKEN", "")
    chat = env.get("TELEGRAM_CHAT_ID", "")
    if not token or not chat:
        return None  # no configurado: no hacemos nada
    if not cambios or not cambios.get("hay_cambios"):
        return "sin cambios que notificar"

    cuerpo = json.dumps({"chat_id": chat, "text": _mensaje(red, cambios)}).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=cuerpo, headers={"content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            r.read()
        return "aviso enviado por Telegram"
    except urllib.error.HTTPError as e:
        return f"error de Telegram ({e.code}): revisa el token y el chat_id"
    except Exception as e:
        return f"no se pudo avisar por Telegram: {e}"
