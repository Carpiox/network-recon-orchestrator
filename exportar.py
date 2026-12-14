# ---------------------------------------------------------------------------
#  EXPORTAR: vuelca el barrido a CSV (para abrir en Excel/LibreOffice o
#  integrarlo con otras herramientas). Una fila por aparato.
# ---------------------------------------------------------------------------
import csv

from analisis import (identificar_tipo, evaluar_hallazgos, severidad_global,
                      puntuar_host)


def exportar_csv(ruta, datos):
    hosts = datos.get("hosts", [])
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["IP", "Tipo", "Fabricante", "Puertos abiertos",
                    "Riesgo", "Nota", "Hallazgos"])
        for h in hosts:
            recon = h.get("recon", {})
            puertos = recon.get("puertos", [])
            nums = ", ".join(str(p["puerto"]) for p in puertos) or "ninguno"
            vendor = recon.get("vendor") or ""
            tipo = identificar_tipo(puertos, vendor)
            hallazgos = evaluar_hallazgos(h)
            riesgo = severidad_global(hallazgos)
            nota = puntuar_host(h)
            desc = " | ".join(f"[{s}] {d}" for s, d, _ in hallazgos)
            w.writerow([h["objetivo"], tipo, vendor, nums, riesgo, nota, desc])
    return ruta
