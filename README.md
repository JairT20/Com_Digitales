# Laboratorio de Comunicaciones Digitales — Punto 2 (Dashboard Web Interactivo)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/JairT20/Com_Digitales/blob/laboratorios/notebooks/Laboratorio_Com_Digitales_Punto_2.ipynb)

Aplicación web local interactiva para el análisis, modulación y síntesis de señales de voz correspondiente al **Punto 2 del Laboratorio de Comunicaciones Digitales**.

Está diseñada en modo demostración (audio congelado con selector de instante y recálculo inmediato al mover parámetros), con reproducción de audio procesado en cada pestaña, tema gris oscuro con tipografía Roboto y curvas codificadas por color según cada parámetro.

---

## Estructura del Repositorio

```text
Com_Digitales/
├── dsp_engine.py              # Motor modular de procesamiento digital de señales (DSP)
├── web_server.py              # Servidor FastAPI (análisis, grabación 5s y endpoints de audio)
├── run_web.sh                 # Launcher en Bash para iniciar el servidor web local
├── requirements.txt           # Dependencias de Python
├── assets/
│   └── audio/
│       └── Prueba.wav         # Audio de voz de referencia (44.1 kHz)
├── docs/
│   └── screenshots/           # Capturas de las 4 ventanas de la interfaz web
│       ├── web_tab1_am.png
│       ├── web_tab2_analogicas.png
│       ├── web_tab3_digitales.png
│       └── web_tab4_armonicos.png
├── notebooks/
│   └── Laboratorio_Com_Digitales_Punto_2.ipynb  # Cuaderno interactivo paso a paso para Google Colab
└── web/
    ├── index.html             # Estructura de las 4 pestañas y panel explicativo
    ├── styles.css             # Tema plano gris oscuro, blancos y swatches de parámetros
    └── app.js                 # Gráficas Canvas 2D, controles y reproducción de audio
```

---

## Controles Generales de Demostración

- **Fuentes de audio**: Permite usar `Prueba.wav`, cargar cualquier archivo `.wav` o grabar **5 segundos** desde el micrófono (`Grabar 5s`).
- **Selector de instante**: La gráfica superior muestra la grabación completa con un cursor vertical y un slider (`0% – 100%`) para fijar la ventana de `60 ms` sobre la sílaba o tramo que se desea explicar, además del botón **Escuchar instante (0.5 s)**.
- **Parámetros codificados por color**: Cada control lateral (`f_low`, `f_high`, `m`, `k_f`, `k_p`, `f_c`) tiene un indicador de color vinculado a su curva en las gráficas y se atenúa automáticamente cuando no aplica a la pestaña activa.
- **Panel "¿Qué está pasando?"**: Actualiza en vivo la explicación física, la ecuación activa y el ancho de banda estimado.

---

## Las 3 Ventanas del Laboratorio 2

### 1. Transmisor & Canal (`AM` / `FM` / `PM`)
- **Cómo funciona**: Aplica el filtro pasabanda Butterworth de orden 4 (`f_low` – `f_high`) sobre la ventana seleccionada, calcula su espectro FFT (`0 – 5 kHz`), genera la portadora RF pura de `1.0 MHz` (`5 µs`) y modula la señal en **AM** (`m`), **FM** (`k_f`) o **PM** (`k_p`) sumando ruido blanco gaussiano **AWGN (`σ`)** en el canal.
- **Qué se puede observar y escuchar**: Comparar señal cruda vs. filtrada, observar la sobremodulación en AM cuando $m > 1.0$, el cambio de densidad de ciclos en FM/PM y reproducir la voz filtrada antes de transmitir.

![Ventana 1 - Voz y AM](docs/screenshots/web_tab1_am.png)

---

### 2. Receptor & Demodulación
- **Cómo funciona**: Recibe la señal modulada y contaminada por el canal desde la pestaña 1, muestra su **Espectro FFT (`0 – 22 kHz`)** (con regla de Carson en FM) y ejecuta el receptor correspondiente (detector de envolvente para AM, discriminador de fase para FM, demodulador coherente con ajuste **`Fase Rx PM (°)`** para PM).
- **Qué se puede observar y escuchar**: Comparar la onda original vs. demodulada (`60 ms`) y escuchar con **Escuchar voz demodulada** la distorsión por sobremodulación en AM, la inmunidad al ruido en FM y el efecto de perder sincronización de fase en PM.

![Ventana 2 - Modulaciones Analógicas](docs/screenshots/web_tab2_analogicas.png)

---

### 3. Armónicos & Síntesis (`0` a `10`)
- **Cómo funciona**: Calcula la FFT sobre la grabación filtrada, inicia con los primeros **5 armónicos** (`Armónicos (N)` configurable de `0` a `10`), los marca sobre el espectro amarillo y reconstruye la señal por síntesis aditiva (`Ancho pico` `5 – 150 Hz`, retardo opcional en armónicos pares).
- **Qué se puede observar y escuchar**: Comparar el **audio original** contra el **audio recuperado** con `N` armónicos y analizar por qué con rendijas estrechas (`10 Hz`) y pocos armónicos estacionarios la reconstrucción suena metálica.

![Ventana 3 - Armónicos y Síntesis](docs/screenshots/web_tab4_armonicos.png)

---

## Instalación y Ejecución

### Prerrequisitos
- Python 3.10 o superior
- Librerías de audio del sistema (`portaudio` / `libportaudio2` para `sounddevice`)

### Configuración del entorno
```bash
git clone -b laboratorios https://github.com/JairT20/Com_Digitales.git
cd Com_Digitales

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Iniciar el dashboard web
```bash
chmod +x run_web.sh
./run_web.sh
```
Luego abrir en el navegador: `http://127.0.0.1:8000`

### Ejecutar en Google Colab (Paso a Paso, sin instalar nada)
Puedes abrir y ejecutar el cuaderno interactivo directamente en Google Colab desde cualquier navegador:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/JairT20/Com_Digitales/blob/laboratorios/notebooks/Laboratorio_Com_Digitales_Punto_2.ipynb)

- Enlace directo: https://colab.research.google.com/github/JairT20/Com_Digitales/blob/laboratorios/notebooks/Laboratorio_Com_Digitales_Punto_2.ipynb
- **Pasos**:
  1. Abre el enlace e inicia sesión con tu cuenta de Google.
  2. Ejecuta las celdas en orden desde el **Paso 0** (clona el repositorio automáticamente).
  3. En el **Paso 1**, usa **Grabar 5 segundos (Micrófono)** (Opción A) o sube tu archivo `.wav`/`.mp3`/`.m4a`/`.ogg` con **Subir audio** (Opción B).
  4. Si deseas conservar una copia editable, selecciona **Archivo → Guardar una copia en Drive**.
