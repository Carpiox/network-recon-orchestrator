# Orquestador de Reconocimiento de Red

**Aplicación de Carpio · Designed by Carpio**

Proyecto personal de **Carpio** para aprender ciberseguridad.

Barre **toda una red propia** (tu laboratorio), descubre qué aparatos hay vivos,
escanea cada uno, identifica cuáles parecen **cámaras**, detecta qué tienen abierto,
evalúa el **riesgo** de cada aparato y genera un **informe**. Todo de forma
**defensiva y autorizada**: mira e informa, no ataca.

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
  3. IDENTIFICAR ->  deduce qué es cada aparato (¿cámara? ¿router? ¿NAS?)
  4. EVALUAR     ->  marca hallazgos de seguridad y nivel de riesgo
  5. CONSULTAR   ->  busca si las versiones tienen exploits conocidos (searchsploit)
  6. INFORMAR    ->  genera un informe .md y los datos en .json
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
| `herramientas.py` | Envoltorios sobre nmap y searchsploit. |
| `analisis.py` | La "inteligencia": identifica el tipo, los hallazgos y el riesgo. |
| `orquestador.py` | El director: encadena descubrir → escanear → consultar. |
| `informe.py` | Genera el informe en Markdown. |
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

2. **Copia el proyecto a Kali.** Descomprime la carpeta `orquestador-recon` dentro
   de tu Kali, por ejemplo en tu carpeta personal. Si lo tienes en un zip:
   ```
   unzip orquestador-recon.zip
   ```

3. **Entra en la carpeta:**
   ```
   cd orquestador-recon
   ```

4. **Revisa `config.py`:** tu nombre ya está puesto y la red autorizada es
   `192.168.56.0/24` (tu laboratorio). Si tu red es otra, cámbiala ahí.

5. **Ejecútalo:**
   ```
   python3 main.py
   ```
   (sin argumentos usa la red de `config.py`), o indicando la red:
   ```
   python3 main.py 192.168.56.0/24
   ```

Verás el informe en pantalla y guardado en `informe_red_...md`, `...json` y `...html`.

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

Este proyecto está pensado para crecer. Siguientes pasos naturales:

- ✅ **Modo profundo de detección:** todos los puertos TCP + más scripts `safe` + SO. *(hecho)*
- **Escaneo UDP:** añadir `-sU` sobre los puertos UDP más comunes (DNS, SNMP, etc.).
- **Más huellas de aparatos:** reconocer modelos/marcas concretas de cámara.
- **Histórico:** guardar cada barrido y **comparar** con el anterior para detectar
  cambios ("ha aparecido un puerto nuevo en la cámara").
- **Exportar** a CSV además de JSON.
- **Panel web:** una pequeña web (tu terreno) donde ver todos los barridos juntos.

---

*Parte de mi laboratorio de ciberseguridad. Todo sobre redes propias y aisladas.*
"# network-recon-orchestrator" 
