# ---------------------------------------------------------------------------
#  INFORME HTML: genera una pagina .html que abres en el navegador.
#  Es un archivo autonomo (HTML + CSS dentro): doble clic y se ve. Sin servidor.
# ---------------------------------------------------------------------------
from datetime import datetime
from config import PROPIETARIO, PROYECTO, MARCA
from analisis import (identificar_tipo, evaluar_hallazgos, severidad_global,
                      sugerencias_manuales, extra_notas)

# Color de cada nivel de riesgo
COLOR = {"ALTO": "#e5484d", "MEDIO": "#f5a623", "BAJO": "#3b82f6",
         "INFO": "#8b8b8b", "OK": "#30a46c"}


def _esc(texto):
    """Escapa caracteres para que no rompan el HTML."""
    return (str(texto).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _tarjeta_host(host):
    ip = _esc(host["objetivo"])
    puertos = host["recon"].get("puertos", [])
    so = host["recon"].get("so")
    hallazgos = evaluar_hallazgos(host)
    riesgo = severidad_global(hallazgos)
    color = COLOR.get(riesgo, "#8b8b8b")
    tipo = _esc(identificar_tipo(puertos))

    h = []
    h.append(f'<div class="card" style="border-left:6px solid {color}">')
    h.append(f'  <div class="card-head">')
    h.append(f'    <h3>{ip} <span class="tipo">{tipo}</span></h3>')
    h.append(f'    <span class="badge" style="background:{color}">{riesgo}</span>')
    h.append(f'  </div>')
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


def generar_informe_html(red, datos, analisis_ia=None):
    fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
    hosts = datos.get("hosts", [])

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
    H.append(f"<span class='pill' style='background:#394150'>Equipos: {len(hosts)}</span>")
    H.append(f"<span class='pill' style='background:{COLOR['ALTO']}'>Alto: {cuenta['ALTO']}</span>")
    H.append(f"<span class='pill' style='background:{COLOR['MEDIO']}'>Medio: {cuenta['MEDIO']}</span>")
    H.append(f"<span class='pill' style='background:{COLOR['OK']}'>OK: {cuenta['OK']}</span>")
    H.append("</div>")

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
