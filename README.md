# Orquestador de Reconocimiento de Red

**Aplicación de Carpio · Designed by Carpio**

Soy desarrollador web y me metí en la ciberseguridad montando mi propio laboratorio
en casa. Este proyecto nació de una pregunta simple: *"¿qué hay realmente conectado a
mi red y cómo de seguro está?"*. En vez de tirar de una herramienta ya hecha, quise
construir la mía para entender de verdad lo que pasa por debajo.

**Qué hace, en una frase:** barre una red propia, descubre los aparatos que hay vivos,
mira qué tienen abierto, deduce qué son (por sus puertos y por el fabricante de la MAC),
les pone una **nota de seguridad de 0 a 100**, compara con el barrido anterior para
avisar de cambios, y lo deja todo en un informe que se lee de un vistazo.

Es una herramienta **defensiva**: mira e informa, no ataca. Pensada para auditar tu
propia red y aprender cómo funcionan el reconocimiento y la seguridad de redes desde
los cimientos.

> **Qué incluye:** identificación de aparatos por fabricante (MAC), nota de seguridad,
> histórico con detección de cambios, mapa de la red, informes en 4 formatos
> (texto, web, JSON y CSV), análisis opcional con IA y avisos opcionales por Telegram.

---

## Capturas

> Añade aquí tus capturas cuando hagas el escaneo en tu red. Por ejemplo:
> `![Informe en el navegador](capturas/informe.png)`
> (crea una carpeta `capturas/` en el repo y mete ahí las imágenes).

---

## Qué hace, fase por fase

```
  1. DESCUBRIR   ->  barre la red y encuentra las IPs vivas        (nmap -sn)
  2. ESCANEAR    ->  por cada IP, mira puertos, servicios, versiones (nmap -sV)
  3. IDENTIFICAR ->  deduce qué es cada aparato (puertos + fabricante de la MAC)
  4. EVALUAR     ->  marca hallazgos, nivel de riesgo y una nota de 0 a 100
  5. CONSULTAR   ->  busca si las versiones tienen exploits conocidos (searchsploit)
  6. COMPARAR    ->  mira el barrido anterior y detecta qué ha cambiado
  7. INFORMAR    ->  genera informe .md, .html (con mapa), .json y .csv
  8. AVISAR      ->  (opcional) te avisa por Telegram si hay cambios
```

## Qué fallos y aparatos detecta

- **Cámaras IP** (RTSP), y lee el título de su panel web para identificarlas.
- **Impresoras de red** expuestas (puertos de impresión/IPP y SNMP).
- **FTP anónimo** permitido (cualquiera entra sin clave) — lo marca en rojo.
- **SNMP** expuesto (típico con la comunidad por defecto `public`).
- **Paneles web sin HTTPS**, **listados de directorios** abiertos.
- **Certificados TLS** autofirmados o caducados.
- **SMB** con acceso de invitado, bases de datos expuestas, Telnet abierto...
- Y para cada servicio con versión, si tiene **exploits conocidos** (searchsploit).

Todo esto lo saca combinando nmap con sus **scripts básicos (NSE)**, que son seguros
(no agresivos). Cada hallazgo viene con su **nivel de riesgo** y su **remediación**.

Lo que **no** hace, a propósito: no entra en los aparatos, no prueba contraseñas
solo, no explota nada. Cuando detecta un aparato con una puerta de login (SSH,
Telnet, FTP), te **sugiere** el paso manual, pero la decisión y la acción son tuyas
y siempre contra un aparato concreto. (El porqué, más abajo.)

---

## Archivos

| Archivo | Para qué sirve |
| --- | --- |
| `config.py` | Tu configuración. **Lo único que necesitas editar** (tu nombre y tus redes). |
| `guardarrailes.py` | La valla: solo deja escanear redes que estén en tu lista. |
| `herramientas.py` | Envoltorios sobre nmap y searchsploit (puertos, versiones, MAC). |
| `analisis.py` | La "inteligencia": tipo de aparato, hallazgos, riesgo y nota. |
| `historico.py` | Guarda cada barrido y lo compara con el anterior (detecta cambios). |
| `exportar.py` | Vuelca el barrido a CSV. |
| `informe.py` | Genera el informe en Markdown. |
| `informe_html.py` | Genera el informe web (.html) con mapa de red y nota. |
| `ia.py` | Capa opcional de análisis con IA (Claude/OpenAI). |
| `notificaciones.py` | Avisos opcionales por Telegram cuando hay cambios. |
| `orquestador.py` | El director: encadena descubrir → escanear → consultar. |
| `main.py` | El punto de entrada: **esto es lo que ejecutas**. |

---

## Instalación en Kali Linux (desde cero)

Kali es tu máquina atacante (la que ya montaste). Dentro de Kali:

1. **Instala las herramientas** (Kali suele traerlas; este paso lo asegura):
   ```
   sudo apt update
   sudo apt install -y nmap exploitdb python3
   ```
   (`python3` ya viene en Kali; `nmap` y `exploitdb` dan nmap y searchsploit.)

2. **Clona el proyecto** (lo más cómodo si está en GitHub):
   ```
   git clone https://github.com/Carpiox/orquestador-recon.git
   cd orquestador-recon
   ```
   Si lo tienes en un zip en vez de en GitHub, descomprímelo y entra en la carpeta:
   ```
   unzip orquestador-recon.zip
   cd orquestador-recon
   ```

3. **Revisa `config.py`:** tu nombre ya está puesto y la red autorizada es
   `192.168.56.0/24` (tu laboratorio). Si tu red es otra, cámbiala ahí.

4. **Ejecútalo:**
   ```
   python3 main.py
   ```
   (sin argumentos usa la red de `config.py`), o indicando la red:
   ```
   python3 main.py 192.168.56.0/24
   ```

Verás el informe en pantalla y guardado en cuatro formatos: `informe_red_...md`
(texto), `...html` (web, con mapa de red y nota), `...json` (datos en crudo) y
`...csv` (para Excel/LibreOffice). Además, cada barrido se guarda en la carpeta
`historial/` para poder compararlo con el siguiente.

### Modo profundo

Por defecto el escaneo es rápido (los 1000 puertos más comunes). Con `--profundo`
hace un análisis mucho más completo:

```
python3 main.py --profundo
sudo python3 main.py 192.168.56.0/24 --profundo
```

Qué añade el modo profundo:

- Mira **los 65535 puertos TCP**, no solo los 1000 habituales.
- Lanza **más scripts** de reconocimiento (categorías `default` y `safe`).
- Intenta **detectar el sistema operativo** del aparato (`-O`, necesita `sudo`).

Es más lento (puede tardar minutos por aparato). También puedes dejarlo fijo en
`config.py` con `ESCANEO_PROFUNDO = True`.

> **¿Qué es eso de scripts "no agresivos"?** nmap agrupa sus scripts por categorías.
> Los `safe` están hechos para **solo mirar y preguntar con educación**: no intentan
> tumbar el aparato ni explotarlo ni meterle datos raros. Lo contrario serían los
> `intrusive`, `dos` o `exploit`, que sí pueden colgar un cacharro frágil. Este
> proyecto usa **a propósito** solo `default` y `safe`, para que puedas pasarlo por
> tu red sin miedo a dejar pillada una cámara.

---

## Histórico y avisos de cambios

Cada vez que lanzas un barrido, el programa lo guarda y lo **compara con el anterior**
de esa misma red. En el informe verás una sección *"Cambios desde el último barrido"*
que te dice si ha aparecido un **aparato nuevo**, si alguno ha **abierto un puerto**
nuevo o si ha desaparecido. Así el proyecto pasa de ser una foto suelta a **vigilar**
tu red.

Si quieres que te **avise por Telegram** cuando haya cambios (sin estar pendiente),
rellena `TELEGRAM_TOKEN` y `TELEGRAM_CHAT_ID` en tu `.env` (el `.env.ejemplo` explica
cómo sacarlos). Si los dejas vacíos, no pasa nada: simplemente no envía avisos.

---

## La capa de IA (opcional)

El orquestador puede mandar sus hallazgos a un modelo de IA (Claude u OpenAI) y
pedirle un **resumen ejecutivo**: riesgo general, los 3 problemas más importantes
y un plan de acción. Es opcional y muy barato (céntimos o menos por ejecución).

Para activarla:

1. Copia la plantilla y rellénala con tu clave:
   ```
   cp .env.ejemplo .env
   nano .env
   ```
   Pon tu `PROVEEDOR_IA` (`anthropic` u `openai`), tu `API_KEY` y tu `MODELO_IA`.
2. Ejecuta normal: `python3 main.py`. Si hay API configurada, el informe incluirá
   el análisis de la IA arriba del todo.

> **Dos avisos:** (1) este paso necesita **internet**, así que si tu Kali está en
> host-only (sin salida), ponla un momento en NAT para usar la IA. (2) El archivo
> `.env` lleva tu clave: **nunca lo subas a GitHub** (el `.gitignore` ya lo excluye).

Si no configuras nada, el programa funciona igual pero sin este resumen.

---

## El guardarraíl (muy importante)

El programa **solo** escanea redes que estén dentro de `OBJETIVOS_AUTORIZADOS`
(en `config.py`). Si intentas barrer cualquier otra, se niega y aborta. Esto es
lo que mantiene el proyecto dentro de la ley: añade ahí **solo redes tuyas**.

---

## Sobre "probar a entrar" (por qué es manual)

El orquestador llega hasta **detectar e informar**: te dice "este aparato es una
cámara, tiene Telnet abierto, riesgo alto". El paso de **probar credenciales** para
entrar lo dejamos **manual y por aparato** (te sugiere el comando de Hydra, pero no
lo lanza él). Motivo: una herramienta que barre una red entera y además entra sola
en todo lo que encuentra es, en la práctica, un arma de intrusión masiva; y la única
barrera sería este archivo de config. Manteniéndolo en "detectar + sugerir", es una
herramienta de **auditoría** legítima y un gran proyecto de portafolio, y tú sigues
practicando el login a mano contra tus propios objetivos, como ya sabes hacer.

---

## Ideas para ampliarlo (hoja de ruta para tu portafolio)

Ya hecho en esta versión final:

- ✅ **Modo profundo de detección:** todos los puertos TCP + más scripts `safe` + SO.
- ✅ **Fingerprint por fabricante:** usa la MAC para identificar el aparato (cámara, router, IoT...).
- ✅ **Nota de seguridad** (0-100) por aparato y de la red entera.
- ✅ **Histórico y comparación:** detecta aparatos y puertos nuevos respecto al barrido anterior.
- ✅ **Mapa de red** en el informe HTML.
- ✅ **Export a CSV** además de JSON/MD/HTML.
- ✅ **Avisos por Telegram** (opcional) cuando hay cambios.

Siguientes pasos para seguir creciendo:

- **Escaneo UDP:** añadir `-sU` sobre los puertos UDP más comunes (DNS, SNMP, etc.).
- **Correlación de CVEs:** cruzar la versión de cada servicio con una base de CVEs.
- **Panel web:** una web (tu terreno) donde ver todos los barridos y su histórico.
- **Barrido programado:** un `cron` que lo lance solo cada X y te avise de novedades.

---

*Parte de mi laboratorio de ciberseguridad. Todo sobre redes propias y aisladas.*
