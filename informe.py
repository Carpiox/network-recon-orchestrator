# ---------------------------------------------------------------------------
#  INFORME: convierte el barrido de red en un informe claro en Markdown.
# ---------------------------------------------------------------------------
from datetime import datetime
from config import PROPIETARIO, PROYECTO, MARCA
from analisis import (identificar_tipo, evaluar_hallazgos, severidad_global,
                      sugerencias_manuales, extra_notas)


def _detalle_host(host):
    L = []
    ip = host["objetivo"]
    puertos = host["recon"].get("puertos", [])
    so = host["recon"].get("so")
    hallazgos = evaluar_hallazgos(host)

    L.append(f"### {ip} — {identificar_tipo(puertos)}  (riesgo: {severidad_global(hallazgos)})")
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


def generar_informe_red(red, datos, analisis_ia=None):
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

    L.append(f"Equipos vivos encontrados: **{len(hosts)}**")
    L.append("")

    if analisis_ia:
        L.append("## Analisis con IA")
        L.append("")
        L.append(analisis_ia)
        L.append("")
    L.append("| IP | Tipo | Puertos abiertos | Riesgo |")
    L.append("| --- | --- | --- | --- |")
    for h in hosts:
        puertos = h["recon"].get("puertos", [])
        nums = ", ".join(str(p["puerto"]) for p in puertos) or "ninguno"
        tipo = identificar_tipo(puertos)
        riesgo = severidad_global(evaluar_hallazgos(h))
        L.append(f"| {h['objetivo']} | {tipo} | {nums} | {riesgo} |")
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
