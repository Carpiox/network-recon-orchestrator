# ---------------------------------------------------------------------------
#  CONFIGURACION del Orquestador de Reconocimiento de Red
#  Edita este archivo para personalizarlo. Es lo unico que necesitas tocar.
# ---------------------------------------------------------------------------

# Tu marca: sale en el banner, en los informes y en el pie.
PROPIETARIO = "Carpio"
PROYECTO = "Orquestador de Reconocimiento de Red"
MARCA = "Aplicacion de Carpio  ·  Designed by Carpio"

# -------------------------- EL GUARDARRAIL ---------------------------------
#  SOLO se permite escanear redes/IPs dentro de esta lista.
#  Pon aqui UNICAMENTE redes o IPs TUYAS. Si intentas barrer algo que no
#  este aqui dentro, el programa se niega y aborta.
# ---------------------------------------------------------------------------
OBJETIVOS_AUTORIZADOS = [
    "192.168.56.0/24",   # tu red host-only del laboratorio
    # "192.168.1.0/24",  # <- descomenta SOLO si quieres barrer tu propia wifi de casa
]

# Red que se escanea si ejecutas sin indicar ninguna.
RED_POR_DEFECTO = "192.168.56.0/24"

# -------------------------- Opciones del escaneo ---------------------------
NMAP_TIMEOUT = 600                 # segundos maximos por aparato (modo normal)
PUERTOS = ["--top-ports", "1000"]  # modo normal: los 1000 puertos mas comunes

# Scripts basicos de nmap (NSE): dan MUCHA mas info sin ser agresivos
# (titulos de webs, FTP anonimo, certificados TLS, impresoras, SMB, SNMP...).
# Es un poco mas lento pero merece la pena. No necesita sudo.
SCRIPTS_NSE = True

# --------------------------- MODO PROFUNDO ---------------------------------
#  Se activa con  'python3 main.py --profundo'  o poniendo esto en True.
#  Que cambia respecto al normal:
#    - Mira los 65535 puertos TCP (no solo los 1000 mas comunes).
#    - Lanza mas scripts de reconocimiento: las categorias "default" y "safe".
#    - Intenta detectar el sistema operativo del aparato (-O).
#  Es bastante mas lento y la deteccion de SO necesita 'sudo'.
#
#  QUE ES "safe" (esto respondia a tu duda de "no agresivo"):
#    nmap clasifica sus scripts por categorias. Los "safe" estan disenados
#    para SOLO mirar y preguntar de forma educada: NO intentan tumbar el
#    aparato, ni explotarlo, ni meterle datos raros. Lo contrario serian los
#    "intrusive"/"dos"/"exploit", que SI pueden colgar un cacharro fragil.
#    Este orquestador usa a proposito solo "default" y "safe".
ESCANEO_PROFUNDO = False
PUERTOS_PROFUNDO = ["-p-"]            # todos los puertos TCP
SCRIPTS_PROFUNDO = "default,safe"     # NUNCA intrusive/dos/exploit
NMAP_TIMEOUT_PROFUNDO = 1800          # el profundo tarda mas: 30 min por aparato

# -------------------------- Historial --------------------------------------
#  Carpeta donde se guardan los barridos para poder COMPARAR con los
#  anteriores (detectar aparatos y puertos nuevos). No la subas a GitHub:
#  el .gitignore ya la excluye.
HISTORIAL_DIR = "historial"
