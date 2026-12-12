# ---------------------------------------------------------------------------
#  ORQUESTADOR: el "director de orquesta".
#  Modo RED: descubre que aparatos hay vivos y, por cada uno, encadena
#  escaneo -> busqueda de vulnerabilidades conocidas.
# ---------------------------------------------------------------------------
from herramientas import escaneo_nmap, buscar_exploits, descubrir_hosts


def analizar_host(ip, profundo=None):
    """Escaneo completo de un aparato: puertos + vulnerabilidades conocidas."""
    resultado = {"objetivo": ip}
    recon = escaneo_nmap(ip, profundo=profundo)
    resultado["recon"] = recon

    vulnerabilidades = []
    for p in recon.get("puertos", []):
        if p["producto"]:
            termino = f"{p['producto']} {p['version']}".strip()
            info = buscar_exploits(termino)
            if info.get("resultados"):
                vulnerabilidades.append({
                    "servicio": termino,
                    "exploits_conocidos": info["resultados"],
                })
    resultado["vulnerabilidades_conocidas"] = vulnerabilidades
    return resultado


def orquestar_red(red, profundo=None):
    """MODO RED: descubre aparatos vivos y analiza cada uno.
    Automatiza lo que hacias a mano: barrer, ver que responde, ir a por cada uno."""
    descubrimiento = descubrir_hosts(red)
    if descubrimiento.get("error"):
        return {"red": red, "error": descubrimiento["error"], "hosts": []}

    resultados = []
    vivos = descubrimiento.get("hosts", [])
    modo = "PROFUNDO" if profundo else "normal"
    print(f"[>] {len(vivos)} equipo(s) vivo(s) encontrado(s). Analizando uno a uno (modo {modo})...")
    for ip in vivos:
        print(f"    -> {ip}")
        resultados.append(analizar_host(ip, profundo=profundo))
    return {"red": red, "hosts": resultados}
