#!/usr/bin/env python3
# ---------------------------------------------------------------------------
#  MAIN: el punto de entrada. Esto es lo que ejecutas.
#
#  Barre TODA una red, descubre los aparatos vivos, escanea cada uno,
#  identifica cuales son camaras, evalua su riesgo y genera un informe.
#
#  Uso:
#     python3 main.py                      (usa la red de config.py)
#     python3 main.py 192.168.56.0/24      (le indicas la red)
#     python3 main.py --profundo           (escaneo profundo: todos los puertos)
#     sudo python3 main.py 192.168.56.0/24 --profundo   (profundo + deteccion de SO)
# ---------------------------------------------------------------------------
import sys
import json

from config import PROYECTO, PROPIETARIO, RED_POR_DEFECTO, MARCA, ESCANEO_PROFUNDO
from guardarrailes import exigir_autorizacion_red
from orquestador import orquestar_red
from informe import generar_informe_red
from informe_html import generar_informe_html
from ia import analizar_con_ia


def banner():
    print("=" * 64)
    print(f"  {PROYECTO}")
    print(f"  {MARCA}")
    print("  Uso educativo. Solo redes propias, en laboratorio aislado.")
    print("=" * 64)


def main():
    banner()

    # Argumentos: la red (opcional) y el flag --profundo (opcional, en cualquier orden)
    args = sys.argv[1:]
    profundo = ("--profundo" in args) or ESCANEO_PROFUNDO
    args = [a for a in args if a != "--profundo"]
    red = args[0] if args else RED_POR_DEFECTO

    print(f"[i] Red objetivo: {red}")
    if profundo:
        print("[i] Modo PROFUNDO activado: todos los puertos TCP + mas scripts (safe) + SO.")
        print("[i] Es mas lento. La deteccion de SO necesita 'sudo' (si no, nmap la ignora).")

    # El guardarrail: si la red no esta dentro de las tuyas, aqui se corta todo.
    exigir_autorizacion_red(red)

    print(f"[>] Barriendo {red} para descubrir equipos ...")
    datos = orquestar_red(red, profundo=profundo)

    # Analisis con IA (opcional: solo si has configurado tu API en .env)
    ia_texto = analizar_con_ia(datos)
    if ia_texto:
        print("[i] Analisis con IA generado.")

    # Informe en Markdown (para leer y para el portafolio)
    informe = generar_informe_red(red, datos, ia_texto)
    base = "informe_red_" + red.replace("/", "_").replace(".", "_")
    with open(base + ".md", "w", encoding="utf-8") as f:
        f.write(informe)
    # Datos en crudo en JSON (util para automatizar o para una futura web)
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)
    # Informe visual en HTML (abrelo en el navegador con doble clic)
    with open(base + ".html", "w", encoding="utf-8") as f:
        f.write(generar_informe_html(red, datos, ia_texto))

    print("\n" + informe)
    print(f"\n[OK] Informe (texto):   {base}.md")
    print(f"[OK] Datos (JSON):      {base}.json")
    print(f"[OK] Informe (web):     {base}.html   <- abrelo en el navegador")


if __name__ == "__main__":
    main()
