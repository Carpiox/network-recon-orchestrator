# ---------------------------------------------------------------------------
#  HISTORICO: guarda cada barrido con fecha y lo compara con el anterior.
#  Asi el orquestador deja de ser una foto suelta y pasa a VIGILAR la red:
#  te dice que ha cambiado desde la ultima vez (aparatos y puertos nuevos).
# ---------------------------------------------------------------------------
import os
import json
import glob
from datetime import datetime

from config import HISTORIAL_DIR


def _slug(red):
    return red.replace("/", "_").replace(".", "_")


def _snapshots(red):
    """Lista ordenada (del mas viejo al mas nuevo) de barridos guardados de esa red."""
    patron = os.path.join(HISTORIAL_DIR, f"{_slug(red)}_*.json")
    return sorted(glob.glob(patron))


def cargar_anterior(red):
    """Devuelve el ULTIMO barrido guardado de esa red (el anterior a este), o None.
    Hay que llamarlo ANTES de guardar el nuevo."""
    archivos = _snapshots(red)
    if not archivos:
        return None
    try:
        with open(archivos[-1], encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def guardar(red, datos):
    """Guarda este barrido en el historial con la fecha en el nombre."""
    os.makedirs(HISTORIAL_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = os.path.join(HISTORIAL_DIR, f"{_slug(red)}_{ts}.json")
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)
    return ruta


def _puertos_de(host):
    return {p["puerto"] for p in host.get("recon", {}).get("puertos", [])}


def comparar(anterior, actual):
    """Compara dos barridos y devuelve que ha cambiado. None si no hay anterior."""
    if not anterior:
        return None

    ant = {h["objetivo"]: h for h in anterior.get("hosts", [])}
    act = {h["objetivo"]: h for h in actual.get("hosts", [])}

    nuevos = sorted(set(act) - set(ant))
    desaparecidos = sorted(set(ant) - set(act))

    cambios_puerto = {}
    for ip in sorted(set(act) & set(ant)):
        antes, ahora = _puertos_de(ant[ip]), _puertos_de(act[ip])
        abiertos = sorted(ahora - antes)   # puertos que ANTES no estaban
        cerrados = sorted(antes - ahora)   # puertos que se han cerrado
        if abiertos or cerrados:
            cambios_puerto[ip] = {"abiertos": abiertos, "cerrados": cerrados}

    hay = bool(nuevos or desaparecidos or cambios_puerto)
    return {
        "hay_cambios": hay,
        "nuevos": nuevos,
        "desaparecidos": desaparecidos,
        "cambios_puerto": cambios_puerto,
    }
