# ---------------------------------------------------------------------------
#  INFORME: convierte el barrido de red en un informe claro en Markdown.
# ---------------------------------------------------------------------------
from datetime import datetime
from config import PROPIETARIO, PROYECTO, MARCA
from analisis import (identificar_tipo, evaluar_hallazgos, severidad_global,
                      sugerencias_manuales, extra_notas, puntuar_host, puntuar_red)


def _seccion_cambios(cambios):
    """Resumen en Markdown de lo que ha cambiado desde el barrido anterior."""
    L = ["## Cambios desde el ultimo barrido", ""]
    if not cambios:
        L.append("Es el primer barrido de esta red: no hay con que comparar todavia.")
        return "\n".join(L)
    if not cambios.get("hay_cambios"):
        L.append("Sin cambios: la red esta igual que la ultima vez.")
        return "\n".join(L)
    for ip in cambios["nuevos"]:
        L.append(f"- **NUEVO** aparato en la red: {ip}")
    for ip in cambios["desaparecidos"]:
        L.append(f"- **SE FUE** aparato que ya no esta: {ip}")
    for ip, c in cambios["cambios_puerto"].items():
        if c["abiertos"]:
            L.append(f"- **+PUERTO** {ip} abrio: {', '.join(str(p) for p in c['abiertos'])}")
        if c["cerrados"]:
            L.append(f"- **-PUERTO** {ip} cerro: {', '.join(str(p) for p in c['cerrados'])}")
    return "\n".join(L)


def _detalle_host(host):
    L = []
    ip = host["objetivo"]
    recon = host["recon"]
    puertos = recon.get("puertos", [])
    so = recon.get("so")
    vendor = recon.get("vendor")
    mac = recon.get("mac")
    hallazgos = evaluar_hallazgos(host)

    L.append(f"### {ip} — {identificar_tipo(puertos, vendor)}  "
             f"(riesgo: {severidad_global(hallazgos)} · nota: {puntuar_host(host)}/100)")
    if mac:
        L.append(f"*MAC:* {mac}" + (f" ({vendor})" if vendor else ""))
    if so:
        L.append(f"*Sistema operativo estimado:* {so}")
    L.append("")

    if not puertos:
        L.append("Sin puertos abiertos (aparato bien cerrado).")
        return "\n".join(L)

    L.append("| Puerto | Servicio | Producto | Version |")
    L.append("| --- | --- | --- | --- |")
    for p in puertos:
        L.append(f"| {p['puerto']}/{p['protocolo']} | {p['servicio']} "
                 f"| {p['producto'] or '-'} | {p['version'] or '-'} |")
    L.append("")

    notas = extra_notas(host)
    if notas:
        L.append("**Informacion extra:**")
        L.append("")
        for n in notas:
            L.append(f"- {n}")
        L.append("")

    if hallazgos:
        L.append("**Hallazgos de seguridad:**")
        L.append("")
        for sev, desc, rem in hallazgos:
            L.append(f"- `{sev}` {desc}")
            L.append(f"  - *Remediacion:* {rem}")
        L.append("")

    sugerencias = sugerencias_manuales(host)
    if sugerencias:
        L.append("**Siguiente paso (MANUAL — lo decides y lo haces tu):**")
        L.append("")
        for s in sugerencias:
            L.append(f"- {s}")
        L.append("")
    return "\n".join(L)


def generar_informe_red(red, datos, analisis_ia=None, cambios=None):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    L = []
    L.append(f"# Informe de reconocimiento de red — {red}")
    L.append("")
    L.append(f"- **Proyecto:** {PROYECTO}")
    L.append(f"- **Auditor:** {PROPIETARIO}")
    L.append(f"- **Fecha:** {fecha}")
    L.append("- **Alcance:** red propia, en laboratorio aislado y autorizado")
    L.append("")

    if datos.get("error"):
        L.append(f"> Error en el barrido: {datos['error']}")
        return "\n".join(L)

    hosts = datos.get("hosts", [])
    L.append("## Resumen")
    L.append("")
    if not hosts:
        L.append("No se encontro ningun equipo vivo en la red.")
        return "\n".join(L)

    L.append(f"- Equipos vivos encontrados: **{len(hosts)}**")
    L.append(f"- Nota de seguridad de la red: **{puntuar_red(datos)}/100**")
    L.append("")

    L.append(_seccion_cambios(cambios))
    L.append("")

    if analisis_ia:
        L.append("## Analisis con IA")
        L.append("")
        L.append(analisis_ia)
        L.append("")
    L.append("| IP | Tipo | Puertos abiertos | Riesgo | Nota |")
    L.append("| --- | --- | --- | --- | --- |")
    for h in hosts:
        puertos = h["recon"].get("puertos", [])
        nums = ", ".join(str(p["puerto"]) for p in puertos) or "ninguno"
        tipo = identificar_tipo(puertos, h["recon"].get("vendor"))
        riesgo = severidad_global(evaluar_hallazgos(h))
        L.append(f"| {h['objetivo']} | {tipo} | {nums} | {riesgo} | {puntuar_host(h)}/100 |")
    L.append("")
    L.append("---")
    L.append("")
    L.append("## Detalle por equipo")
    L.append("")
    for h in hosts:
        L.append(_detalle_host(h))
        L.append("")
        L.append("---")
        L.append("")

    L.append("## Recomendaciones generales (lado defensivo)")
    L.append("")
    L.append("- Cambiar toda contrasena por defecto de cada aparato.")
    L.append("- Cerrar Telnet y cualquier servicio que no se use.")
    L.append("- Actualizar firmware/software de los servicios con version antigua.")
    L.append("- Aislar las camaras y el IoT en una red separada de los equipos importantes.")
    L.append("")
    L.append("---")
    L.append(f"*{MARCA}*")
    return "\n".join(L)
