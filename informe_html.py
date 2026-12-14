# ---------------------------------------------------------------------------
#  INFORME HTML: genera una pagina .html que abres en el navegador.
#  Es un archivo autonomo (HTML + CSS dentro): doble clic y se ve. Sin servidor.
# ---------------------------------------------------------------------------
import math
from datetime import datetime
from config import PROPIETARIO, PROYECTO, MARCA
from analisis import (identificar_tipo, evaluar_hallazgos, severidad_global,
                      sugerencias_manuales, extra_notas, puntuar_host, puntuar_red)

# Color de cada nivel de riesgo
COLOR = {"ALTO": "#e5484d", "MEDIO": "#f5a623", "BAJO": "#3b82f6",
         "INFO": "#8b8b8b", "OK": "#30a46c"}


def _color_nota(nota):
    """Color segun la nota de seguridad (verde alto, rojo bajo)."""
    if nota >= 85:
        return COLOR["OK"]
    if nota >= 60:
        return COLOR["BAJO"]
    if nota >= 40:
        return COLOR["MEDIO"]
    return COLOR["ALTO"]


def _esc(texto):
    """Escapa caracteres para que no rompan el HTML."""
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _tarjeta_host(host):
    ip = _esc(host["objetivo"])
    recon = host["recon"]
    puertos = recon.get("puertos", [])
    so = recon.get("so")
    vendor = recon.get("vendor")
    mac = recon.get("mac")
    hallazgos = evaluar_hallazgos(host)
    riesgo = severidad_global(hallazgos)
    color = COLOR.get(riesgo, "#8b8b8b")
    tipo = _esc(identificar_tipo(puertos, vendor))
    nota = puntuar_host(host)
    cnota = _color_nota(nota)

    h = []
    h.append(f'<div class="card" style="border-left:6px solid {color}">')
    h.append(f'  <div class="card-head">')
    h.append(f'    <h3>{ip} <span class="tipo">{tipo}</span></h3>')
    h.append(f'    <span class="nota" style="background:{cnota}">{nota}/100</span>')
    h.append(f'    <span class="badge" style="background:{color}">{riesgo}</span>')
    h.append(f'  </div>')
    if mac:
        fab = f" &middot; {_esc(vendor)}" if vendor else ""
        h.append(f'  <p class="so">MAC: {_esc(mac)}{fab}</p>')
    if so:
        h.append(f'  <p class="so">Sistema operativo estimado: {_esc(so)}</p>')

    if puertos:
        h.append('  <table><thead><tr><th>Puerto</th><th>Servicio</th>'
                 '<th>Producto</th><th>Version</th></tr></thead><tbody>')
        for p in puertos:
            h.append(f'    <tr><td>{p["puerto"]}/{_esc(p["protocolo"])}</td>'
                     f'<td>{_esc(p["servicio"])}</td>'
                     f'<td>{_esc(p["producto"] or "-")}</td>'
                     f'<td>{_esc(p["version"] or "-")}</td></tr>')
        h.append('  </tbody></table>')
    else:
        h.append('  <p class="vacio">Sin puertos abiertos (aparato bien cerrado).</p>')

    notas = extra_notas(host)
    if notas:
        h.append('  <h4>Informacion extra</h4><ul class="sug">')
        for n in notas:
            h.append(f'    <li>{_esc(n)}</li>')
        h.append('  </ul>')

    if hallazgos:
        h.append('  <h4>Hallazgos</h4><ul class="hallazgos">')
        for sev, desc, rem in hallazgos:
            c = COLOR.get(sev, "#8b8b8b")
            h.append(f'    <li><span class="sev" style="background:{c}">{sev}</span> '
                     f'{_esc(desc)}<br><em>Remediacion: {_esc(rem)}</em></li>')
        h.append('  </ul>')

    sugerencias = sugerencias_manuales(host)
    if sugerencias:
        h.append('  <h4>Siguiente paso (manual, lo decides tu)</h4><ul class="sug">')
        for s in sugerencias:
            h.append(f'    <li>{_esc(s)}</li>')
        h.append('  </ul>')

    h.append('</div>')
    return "\n".join(h)


def _mapa_svg(red, hosts):
    """Dibuja un mapa simple de la red: la red en el centro y cada aparato
    alrededor, coloreado por su riesgo. SVG puro, sin librerias ni internet."""
    if not hosts:
        return ""
    W, H = 860, 440
    cx, cy = W // 2, H // 2
    R = 160
    n = len(hosts)
    s = [f'<svg viewBox="0 0 {W} {H}" width="100%" style="max-width:860px">']
    # lineas del centro a cada aparato
    posiciones = []
    for i, hst in enumerate(hosts):
        ang = 2 * math.pi * i / n - math.pi / 2
        x = cx + R * math.cos(ang)
        y = cy + R * math.sin(ang)
        posiciones.append((x, y, hst))
        s.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.0f}" y2="{y:.0f}" '
                 'stroke="#2a2f3a" stroke-width="2"/>')
    # nodo central (la red / el router)
    s.append(f'<circle cx="{cx}" cy="{cy}" r="34" fill="#394150" stroke="#555c6b" stroke-width="2"/>')
    s.append(f'<text x="{cx}" y="{cy-2}" text-anchor="middle" fill="#fff" '
             'font-size="12" font-weight="700">RED</text>')
    s.append(f'<text x="{cx}" y="{cy+13}" text-anchor="middle" fill="#cfd3d8" '
             f'font-size="10">{_esc(red)}</text>')
    # nodos de cada aparato
    for x, y, hst in posiciones:
        riesgo = severidad_global(evaluar_hallazgos(hst))
        color = COLOR.get(riesgo, "#8b8b8b")
        ultimo = _esc(hst["objetivo"].split(".")[-1])
        tipo = _esc(identificar_tipo(hst["recon"].get("puertos", []),
                                     hst["recon"].get("vendor")))
        s.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="22" fill="{color}" '
                 'stroke="#0f1115" stroke-width="2"/>')
        s.append(f'<text x="{x:.0f}" y="{y+4:.0f}" text-anchor="middle" fill="#fff" '
                 f'font-size="12" font-weight="700">.{ultimo}</text>')
        # etiqueta del tipo, un poco mas lejos del centro
        ty = y - 32 if y < cy else y + 40
        s.append(f'<text x="{x:.0f}" y="{ty:.0f}" text-anchor="middle" fill="#9aa0a6" '
                 f'font-size="10">{tipo}</text>')
    s.append('</svg>')
    return "\n".join(s)


def _seccion_cambios(cambios):
    """Tarjeta que resume que ha cambiado desde el barrido anterior."""
    if not cambios:
        return ("<div class='card' style='border-left:6px solid #394150'>"
                "<h3>Cambios desde el ultimo barrido</h3>"
                "<p class='so'>Es el primer barrido de esta red: no hay con que comparar todavia.</p>"
                "</div>")
    if not cambios.get("hay_cambios"):
        return ("<div class='card' style='border-left:6px solid #30a46c'>"
                "<h3>Cambios desde el ultimo barrido</h3>"
                "<p class='so'>Sin cambios: la red esta igual que la ultima vez.</p></div>")

    L = ["<div class='card' style='border-left:6px solid #f5a623'>",
         "  <h3>Cambios desde el ultimo barrido</h3><ul class='hallazgos'>"]
    for ip in cambios["nuevos"]:
        L.append(f"    <li><span class='sev' style='background:{COLOR['MEDIO']}'>NUEVO</span> "
                 f"Aparato nuevo en la red: {_esc(ip)}</li>")
    for ip in cambios["desaparecidos"]:
        L.append(f"    <li><span class='sev' style='background:#394150'>SE FUE</span> "
                 f"Aparato que ya no esta: {_esc(ip)}</li>")
    for ip, c in cambios["cambios_puerto"].items():
        if c["abiertos"]:
            ps = ", ".join(str(p) for p in c["abiertos"])
            L.append(f"    <li><span class='sev' style='background:{COLOR['ALTO']}'>+PUERTO</span> "
                     f"{_esc(ip)} tiene puertos NUEVOS abiertos: {ps}</li>")
        if c["cerrados"]:
            ps = ", ".join(str(p) for p in c["cerrados"])
            L.append(f"    <li><span class='sev' style='background:{COLOR['OK']}'>-PUERTO</span> "
                     f"{_esc(ip)} ha cerrado: {ps}</li>")
    L.append("  </ul></div>")
    return "\n".join(L)


def generar_informe_html(red, datos, analisis_ia=None, cambios=None):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    hosts = datos.get("hosts", [])
    nota_red = puntuar_red(datos)

    # contar riesgos
    cuenta = {"ALTO": 0, "MEDIO": 0, "BAJO": 0, "OK": 0}
    for hst in hosts:
        r = severidad_global(evaluar_hallazgos(hst))
        cuenta[r] = cuenta.get(r, 0) + 1

    css = """
    body{font-family:system-ui,Segoe UI,Arial,sans-serif;background:#0f1115;color:#e6e6e6;margin:0;padding:24px}
    .wrap{max-width:900px;margin:0 auto}
    header h1{margin:0 0 4px}
    .meta{color:#9aa0a6;font-size:14px;margin-bottom:16px}
    .contadores{display:flex;gap:12px;margin:16px 0 24px;flex-wrap:wrap}
    .pill{padding:8px 14px;border-radius:999px;font-weight:600;color:#fff}
    .card{background:#171a21;border-radius:12px;padding:16px 18px;margin-bottom:16px}
    .card-head{display:flex;justify-content:space-between;align-items:center;gap:12px}
    .card-head h3{margin:0;font-size:18px}
    .tipo{color:#9aa0a6;font-weight:400;font-size:14px}
    .badge{color:#fff;padding:3px 12px;border-radius:999px;font-size:13px;font-weight:700}
    .nota{color:#fff;padding:3px 10px;border-radius:999px;font-size:12px;font-weight:700;margin-left:auto;margin-right:8px}
    .so{color:#9aa0a6;font-size:13px;margin:6px 0 10px}
    table{width:100%;border-collapse:collapse;margin:8px 0;font-size:14px}
    th,td{text-align:left;padding:6px 8px;border-bottom:1px solid #262a33}
    th{color:#9aa0a6;font-weight:600}
    h4{margin:14px 0 6px;font-size:14px;color:#cfd3d8}
    ul{margin:4px 0;padding-left:18px}
    .hallazgos li{margin-bottom:8px}
    .sev{color:#fff;padding:1px 8px;border-radius:6px;font-size:11px;font-weight:700;margin-right:6px}
    .sug li{color:#cfd3d8;font-size:14px}
    em{color:#9aa0a6}
    .vacio{color:#9aa0a6}
    footer{color:#6b7280;font-size:12px;margin-top:24px;text-align:center}
    """

    H = []
    H.append("<!DOCTYPE html>")
    H.append('<html lang="es"><head><meta charset="utf-8">')
    H.append('<meta name="viewport" content="width=device-width,initial-scale=1">')
    H.append(f"<title>Informe de red — {_esc(red)}</title>")
    H.append(f"<style>{css}</style></head><body><div class='wrap'>")
    H.append("<header>")
    H.append(f"<h1>Informe de reconocimiento de red</h1>")
    H.append(f"<div class='meta'>Red: <b>{_esc(red)}</b> &middot; Auditor: "
             f"{_esc(PROPIETARIO)} &middot; {fecha} &middot; equipo propio, red aislada</div>")
    H.append("</header>")

    H.append("<div class='contadores'>")
    H.append(f"<span class='pill' style='background:{_color_nota(nota_red)}'>Seguridad: {nota_red}/100</span>")
    H.append(f"<span class='pill' style='background:#394150'>Equipos: {len(hosts)}</span>")
    H.append(f"<span class='pill' style='background:{COLOR['ALTO']}'>Alto: {cuenta['ALTO']}</span>")
    H.append(f"<span class='pill' style='background:{COLOR['MEDIO']}'>Medio: {cuenta['MEDIO']}</span>")
    H.append(f"<span class='pill' style='background:{COLOR['OK']}'>OK: {cuenta['OK']}</span>")
    H.append("</div>")

    # Mapa de la red (solo si hay equipos)
    if hosts:
        H.append("<div class='card'><h3>Mapa de la red</h3>")
        H.append(_mapa_svg(red, hosts))
        H.append("</div>")

    # Que ha cambiado desde el barrido anterior
    H.append(_seccion_cambios(cambios))

    if analisis_ia:
        cuerpo = _esc(analisis_ia).replace("\n", "<br>")
        H.append("<div class='card' style='border-left:6px solid #7c5cff'>")
        H.append("  <h3>Analisis con IA</h3>")
        H.append(f"  <p style='color:#cfd3d8;line-height:1.5'>{cuerpo}</p>")
        H.append("</div>")

    if datos.get("error"):
        H.append(f"<p>Error en el barrido: {_esc(datos['error'])}</p>")
    elif not hosts:
        H.append("<p>No se encontro ningun equipo vivo en la red.</p>")
    else:
        for hst in hosts:
            H.append(_tarjeta_host(hst))

    H.append(f"<footer>{_esc(MARCA)} — generado automaticamente. Uso educativo.</footer>")
    H.append("</div></body></html>")
    return "\n".join(H)
