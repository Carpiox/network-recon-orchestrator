# ---------------------------------------------------------------------------
#  HERRAMIENTAS: envoltorios sobre las herramientas reales (nmap, searchsploit).
#  Aqui NO hay nada ofensivo: solo se escanea (mirar) y se consulta una base
#  LOCAL de vulnerabilidades conocidas. No se descarga ni se ejecuta nada.
# ---------------------------------------------------------------------------
import subprocess
import shutil
import json
import xml.etree.ElementTree as ET

from config import (NMAP_TIMEOUT, PUERTOS, ESCANEO_PROFUNDO, SCRIPTS_NSE,
                    PUERTOS_PROFUNDO, SCRIPTS_PROFUNDO, NMAP_TIMEOUT_PROFUNDO)


def hay_herramienta(nombre):
    """True si el comando existe en el sistema."""
    return shutil.which(nombre) is not None


def descubrir_hosts(red):
    """Barrido de red: encuentra que IPs estan vivas (nmap -sn).
    Es lo que hacias a mano para descubrir aparatos antes de ir a por uno."""
    if not hay_herramienta("nmap"):
        return {"error": "nmap no esta instalado", "instalar": "sudo apt install nmap"}

    cmd = ["nmap", "-sn", "-oX", "-", red]
    try:
        salida = subprocess.run(cmd, capture_output=True, text=True, timeout=NMAP_TIMEOUT)
    except subprocess.TimeoutExpired:
        return {"error": "nmap tardo demasiado en el barrido (timeout)"}

    return _parsear_hosts_xml(salida.stdout)


def _parsear_hosts_xml(xml_texto):
    hosts = []
    try:
        raiz = ET.fromstring(xml_texto)
    except ET.ParseError:
        return {"error": "no se pudo leer la salida de nmap", "hosts": []}
    for host in raiz.findall("host"):
        estado = host.find("status")
        if estado is None or estado.get("state") != "up":
            continue
        for a in host.findall("address"):
            if a.get("addrtype") == "ipv4":
                hosts.append(a.get("addr"))
                break
    return {"hosts": hosts}


def escaneo_nmap(objetivo, profundo=None):
    """Escaneo de un aparato: puertos, servicios, versiones (y SO si procede).

    profundo=None  -> usa lo que diga config.ESCANEO_PROFUNDO
    profundo=True  -> todos los puertos TCP + scripts "default,safe" + SO
    profundo=False -> rapido: top 1000 puertos + scripts basicos
    En ambos casos los scripts son NO agresivos (solo miran, no atacan).
    """
    if not hay_herramienta("nmap"):
        return {"error": "nmap no esta instalado", "instalar": "sudo apt install nmap"}

    if profundo is None:
        profundo = ESCANEO_PROFUNDO

    cmd = ["nmap", "-sV", "-T4"]
    if profundo:
        cmd += list(PUERTOS_PROFUNDO)            # todos los puertos TCP
        cmd += ["--script", SCRIPTS_PROFUNDO]    # mas scripts, solo "default,safe"
        cmd += ["-O"]                            # deteccion de SO (requiere sudo)
        timeout = NMAP_TIMEOUT_PROFUNDO
    else:
        cmd += list(PUERTOS)                     # top 1000
        if SCRIPTS_NSE:
            cmd += ["-sC"]                       # scripts basicos (no agresivos)
        timeout = NMAP_TIMEOUT

    cmd += ["-oX", "-", objetivo]

    try:
        salida = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"error": "nmap tardo demasiado (timeout)"}

    return _parsear_nmap_xml(salida.stdout)


def _parsear_nmap_xml(xml_texto):
    try:
        raiz = ET.fromstring(xml_texto)
    except ET.ParseError:
        return {"error": "no se pudo leer la salida de nmap", "puertos": [], "so": None,
                "mac": None, "vendor": None}

    puertos = []
    so = None
    mac = None
    vendor = None
    for host in raiz.findall("host"):
        # MAC y fabricante (solo aparece si ejecutas nmap con sudo en tu red local)
        for a in host.findall("address"):
            if a.get("addrtype") == "mac":
                mac = a.get("addr")
                vendor = a.get("vendor")
        osmatch = host.find("./os/osmatch")
        if osmatch is not None:
            so = osmatch.get("name")
        for port in host.findall("./ports/port"):
            estado = port.find("state")
            if estado is None or estado.get("state") != "open":
                continue
            servicio = port.find("service")
            scripts = {}
            for s in port.findall("script"):
                scripts[s.get("id")] = (s.get("output") or "").strip()
            puertos.append({
                "puerto": int(port.get("portid")),
                "protocolo": port.get("protocol"),
                "servicio": servicio.get("name") if servicio is not None else "?",
                "producto": (servicio.get("product") if servicio is not None else "") or "",
                "version": (servicio.get("version") if servicio is not None else "") or "",
                "scripts": scripts,   # resultados de los scripts NSE de ESE puerto
            })
    return {"puertos": puertos, "so": so, "mac": mac, "vendor": vendor}


def buscar_exploits(termino):
    """Consulta searchsploit (base LOCAL de exploits conocidos). Solo informativo.
    NO descarga ni ejecuta nada: solo dice si existen exploits para una version."""
    if not hay_herramienta("searchsploit"):
        return {"error": "searchsploit no instalado", "instalar": "sudo apt install exploitdb"}

    termino = termino.strip()[:80]
    if not termino:
        return {"resultados": []}
    try:
        salida = subprocess.run(["searchsploit", "--json", termino],
                                capture_output=True, text=True, timeout=60)
        datos = json.loads(salida.stdout or "{}")
        resultados = [r.get("Title") for r in datos.get("RESULTS_EXPLOIT", [])][:5]
        return {"resultados": resultados}
    except Exception:
        return {"resultados": []}
