# ---------------------------------------------------------------------------
#  ANALISIS: la "inteligencia" del orquestador (por reglas).
#  A partir de los puertos y de los scripts de nmap, deduce: que tipo de
#  aparato es, que fallos/malas configuraciones tiene, su nivel de riesgo,
#  notas utiles, y que paso MANUAL podrias dar.
# ---------------------------------------------------------------------------

FIRMAS = {
    21: "FTP (transferencia de archivos)",
    22: "SSH (acceso remoto cifrado)",
    23: "Telnet (acceso remoto SIN cifrar, tipico de IoT viejo)",
    25: "SMTP (correo)",
    53: "DNS",
    80: "Web de administracion (HTTP)",
    161: "SNMP (gestion de red, tipico en impresoras y routers)",
    443: "Web de administracion (HTTPS)",
    445: "Comparticion de archivos Windows (SMB)",
    515: "Impresora (LPD)",
    548: "Comparticion de archivos Apple (NAS)",
    554: "Camara IP: stream de video RTSP",
    631: "Impresora (IPP)",
    1900: "UPnP (descubrimiento de dispositivos)",
    3306: "Base de datos MySQL",
    5060: "Telefono IP / VoIP (SIP)",
    5432: "Base de datos PostgreSQL",
    8080: "Panel de administracion (HTTP alternativo)",
    8554: "Camara IP: stream RTSP alternativo",
    9100: "Impresora (impresion directa JetDirect)",
}

SERVICIOS_LOGIN = {21: "ftp", 22: "ssh", 23: "telnet"}

# Pistas por FABRICANTE (sale de la MAC cuando escaneas con sudo). Cuando los
# puertos no cantan claro que aparato es, el fabricante suele delatarlo.
PISTAS_FABRICANTE = [
    ("netvue", "Camara IP (Netvue)"),
    ("hangzhou hikvision", "Camara IP (Hikvision)"),
    ("dahua", "Camara IP (Dahua)"),
    ("reolink", "Camara IP (Reolink)"),
    ("shenzhen bilian", "Dispositivo IoT (modulo WiFi Bilian)"),
    ("tuya", "Dispositivo IoT (Tuya)"),
    ("espressif", "Dispositivo IoT (ESP/Espressif)"),
    ("sonoff", "Dispositivo IoT (Sonoff)"),
    ("raspberry", "Raspberry Pi"),
    ("amazon", "Dispositivo Amazon (Echo/Fire)"),
    ("google", "Dispositivo Google (Nest/Chromecast)"),
    ("xiaomi", "Dispositivo Xiaomi"),
    ("sonos", "Altavoz Sonos"),
    ("tp-link", "Equipo de red (TP-Link)"),
    ("avm", "Router (AVM/FRITZ!Box)"),
    ("apple", "Dispositivo Apple"),
    ("samsung", "Dispositivo Samsung"),
    ("hon hai", "Dispositivo (Foxconn)"),
]


def es_camara(puertos):
    return any(p["puerto"] in (554, 8554) for p in puertos)


def identificar_por_fabricante(vendor):
    """Devuelve una etiqueta de aparato segun el fabricante de la MAC, o None."""
    if not vendor:
        return None
    v = vendor.lower()
    for clave, etiqueta in PISTAS_FABRICANTE:
        if clave in v:
            return etiqueta
    return None


def identificar_tipo(puertos, vendor=None):
    """Que tipo de aparato es. Primero mira puertos que cantan claro; si no,
    tira del fabricante (MAC); si tampoco, se queda en algo generico."""
    nums = {p["puerto"] for p in puertos}
    # Señales FUERTES por puerto (mandan sobre el fabricante)
    if nums & {554, 8554}:
        return "Camara IP"
    if nums & {9100, 631, 515}:
        return "Impresora de red"
    if 5060 in nums:
        return "Telefono IP (VoIP)"
    if nums & {445, 548}:
        return "Equipo Windows / NAS"
    if nums & {3306, 5432}:
        return "Servidor de base de datos"
    # Señales DEBILES: aqui el fabricante de la MAC ayuda muchisimo
    por_fab = identificar_por_fabricante(vendor)
    if por_fab:
        return por_fab
    if nums & {80, 443, 8080}:
        return "Equipo con panel web"
    if nums & {22, 23}:
        return "Equipo con acceso remoto"
    if not nums:
        return "Sin puertos abiertos"
    return "Equipo de proposito general"


def _todos_los_scripts(puertos):
    """Junta los resultados de scripts de todos los puertos: {id: output}."""
    todos = {}
    for p in puertos:
        for sid, out in p.get("scripts", {}).items():
            todos[sid] = out
    return todos


def evaluar_hallazgos(host):
    """Lista de hallazgos: (severidad, descripcion, remediacion)."""
    puertos = host["recon"].get("puertos", [])
    nums = {p["puerto"] for p in puertos}
    scripts = _todos_los_scripts(puertos)
    hallazgos = []

    # --- Por puertos abiertos ---
    if 23 in nums:
        hallazgos.append(("ALTO",
            "Telnet abierto (puerto 23): protocolo sin cifrar, puerta tipica del malware IoT.",
            "Desactivar Telnet y usar SSH en su lugar."))
    if 21 in nums:
        hallazgos.append(("MEDIO",
            "FTP abierto (puerto 21): comprobar si permite acceso anonimo o sin cifrar.",
            "Desactivar FTP o exigir autenticacion y cifrado (SFTP)."))
    if (nums & {80, 8080}) and 443 not in nums:
        hallazgos.append(("MEDIO",
            "Panel web sin HTTPS: las credenciales viajarian en texto claro.",
            "Activar HTTPS en el panel de administracion."))
    if nums & {554, 8554}:
        hallazgos.append(("INFO",
            "Stream RTSP de camara expuesto: comprobar que exige usuario y contrasena.",
            "Proteger el stream de la camara con autenticacion fuerte."))
    if nums & {9100, 631, 515}:
        hallazgos.append(("MEDIO",
            "Impresora expuesta en la red: muchas traen panel sin contrasena y permiten "
            "leer/robar documentos o reconfigurarse.",
            "Poner contrasena al panel de la impresora y limitar su acceso por red."))
    if 161 in nums:
        hallazgos.append(("MEDIO",
            "SNMP expuesto (puerto 161): a menudo con la comunidad por defecto 'public', "
            "que filtra informacion del aparato.",
            "Desactivar SNMP si no se usa, o cambiar la comunidad por defecto."))
    if nums & {3306, 5432}:
        hallazgos.append(("MEDIO",
            "Base de datos accesible por red: no deberia estar expuesta.",
            "Restringir la base de datos a localhost o a la red interna."))
    if 445 in nums:
        hallazgos.append(("INFO",
            "Comparticion de archivos SMB abierta: comprobar que no permite acceso anonimo.",
            "Revisar permisos de las carpetas compartidas y desactivar el acceso invitado."))

    # --- Por resultados de scripts de nmap (malas configuraciones reales) ---
    anon = scripts.get("ftp-anon", "")
    if "Anonymous FTP login allowed" in anon:
        hallazgos.append(("ALTO",
            "FTP ANONIMO permitido: cualquiera entra sin usuario ni contrasena.",
            "Desactivar el acceso anonimo en el servidor FTP."))

    for sid, out in scripts.items():
        if sid.startswith("http") and "Index of /" in out:
            hallazgos.append(("MEDIO",
                "Listado de directorios abierto en el servidor web: expone archivos internos.",
                "Desactivar el listado de directorios (autoindex) en el servidor web."))
            break

    cert = scripts.get("ssl-cert", "")
    if cert and ("self-signed" in cert.lower() or "expired" in cert.lower()):
        hallazgos.append(("BAJO",
            "Certificado TLS autofirmado o caducado: el cifrado no esta bien validado.",
            "Instalar un certificado valido y vigente."))

    smb = scripts.get("smb-security-mode", "") + scripts.get("smb2-security-mode", "")
    if "guest" in smb.lower():
        hallazgos.append(("MEDIO",
            "SMB permite acceso de invitado (guest): posible acceso sin credenciales.",
            "Desactivar la cuenta guest en la comparticion de archivos."))

    return hallazgos


def extra_notas(host):
    """Datos utiles (no fallos) sacados de los scripts: titulo web, SO por SMB..."""
    puertos = host["recon"].get("puertos", [])
    scripts = _todos_los_scripts(puertos)
    notas = []
    titulo = scripts.get("http-title")
    if titulo:
        notas.append(f"Titulo de la web: {titulo}")
    so_smb = scripts.get("smb-os-discovery")
    if so_smb:
        primera = so_smb.splitlines()[0].strip() if so_smb else ""
        if primera:
            notas.append(f"SO detectado por SMB: {primera}")
    return notas


def severidad_global(hallazgos):
    niveles = [h[0] for h in hallazgos]
    if "ALTO" in niveles:
        return "ALTO"
    if "MEDIO" in niveles:
        return "MEDIO"
    if niveles:
        return "BAJO"
    return "OK"


# Penalizacion que resta cada hallazgo a la nota de seguridad (sobre 100).
PESO_RIESGO = {"ALTO": 40, "MEDIO": 15, "BAJO": 5, "INFO": 2, "OK": 0}


def puntuar_host(host):
    """Nota de seguridad de UN aparato (100 = impecable, 0 = fatal)."""
    hallazgos = evaluar_hallazgos(host)
    penalizacion = sum(PESO_RIESGO.get(sev, 0) for sev, _, _ in hallazgos)
    return max(0, 100 - penalizacion)


def puntuar_red(datos):
    """Nota media de seguridad de toda la red."""
    hosts = datos.get("hosts", [])
    if not hosts:
        return 100
    return round(sum(puntuar_host(h) for h in hosts) / len(hosts))


def sugerencias_manuales(host):
    """Pasos MANUALES que TU podrias dar contra ESTE aparato. El orquestador
    NO los ejecuta: solo te los sugiere. La decision y la accion son tuyas."""
    puertos = host["recon"].get("puertos", [])
    ip = host["objetivo"]
    sugerencias = []
    for p in puertos:
        if p["puerto"] in SERVICIOS_LOGIN:
            servicio = SERVICIOS_LOGIN[p["puerto"]]
            sugerencias.append(
                f"Auditar credenciales por defecto en {servicio} (paso manual): "
                f"`hydra -L usuarios.txt -P passwords.txt {ip} {servicio}`")
    if any(p["puerto"] in (80, 8080) for p in puertos):
        sugerencias.append(f"Abrir el panel web en el navegador: http://{ip}")
    return sugerencias
