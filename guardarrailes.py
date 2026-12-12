# ---------------------------------------------------------------------------
#  GUARDARRAILES: la valla que mantiene el proyecto dentro de la ley.
#  Comprueba que el objetivo (una IP o una red entera) esta dentro de tu
#  lista de objetivos autorizados (config.py). Si no, aborta el programa.
# ---------------------------------------------------------------------------
import ipaddress
from config import OBJETIVOS_AUTORIZADOS, PROPIETARIO


def objetivo_autorizado(ip_texto):
    """True si una IP suelta esta dentro de OBJETIVOS_AUTORIZADOS."""
    try:
        ip = ipaddress.ip_address(ip_texto)
    except ValueError:
        return False

    for red in OBJETIVOS_AUTORIZADOS:
        try:
            if "/" in red:
                if ip in ipaddress.ip_network(red, strict=False):
                    return True
            elif ip == ipaddress.ip_address(red):
                return True
        except ValueError:
            continue
    return False


def red_autorizada(red_texto):
    """True si una red entera (ej. 192.168.56.0/24) esta DENTRO de una
    red autorizada. Asi no puedes barrer una red que no sea tuya."""
    try:
        red = ipaddress.ip_network(red_texto, strict=False)
    except ValueError:
        return False

    for aut in OBJETIVOS_AUTORIZADOS:
        try:
            red_aut = ipaddress.ip_network(aut, strict=False)  # una IP suelta se vuelve /32
            if red.subnet_of(red_aut):
                return True
        except ValueError:
            continue
    return False


def exigir_autorizacion(objetivo):
    """Para una IP suelta: deja pasar si es tuya; si no, corta el programa."""
    if not objetivo_autorizado(objetivo):
        raise SystemExit(
            f"\n[GUARDARRAIL] '{objetivo}' NO esta en tu lista de objetivos autorizados.\n"
            f"Solo puedes escanear tus propias IPs (mira config.py). Abortando.\n"
        )
    print(f"[OK] Objetivo {objetivo} autorizado por {PROPIETARIO}. Continuamos.")


def exigir_autorizacion_red(red):
    """Para una red entera: deja pasar si esta dentro de una red tuya."""
    if not red_autorizada(red):
        raise SystemExit(
            f"\n[GUARDARRAIL] La red '{red}' NO esta dentro de tus redes autorizadas.\n"
            f"Solo puedes barrer redes tuyas (mira config.py). Abortando.\n"
        )
    print(f"[OK] Red {red} autorizada por {PROPIETARIO}. Continuamos.")
