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

## Las 4 Ventanas del Laboratorio

### 1. Voz & AM (1 MHz)
- **Cómo funciona**: Aplica un filtro pasabanda Butterworth de orden 4 (`f_low` – `f_high`) sobre la ventana seleccionada, calcula su espectro FFT (`0 – 5 kHz`), genera la portadora RF de `1.0 MHz` (`5 µs`) y la señal AM modulada con índice `m` (`2 ms`).
- **Qué se puede observar y escuchar**: Comparar la señal cruda (gris) frente a la voz filtrada (verde), verificar la aparición de **sobremodulación** cuando $m > 1.0$ (inversión de la envolvente blanca punteada) y oír el recorte real del filtro con **Escuchar voz filtrada**.

![Ventana 1 - Voz y AM](docs/screenshots/web_tab1_am.png)

---

### 2. Modulaciones Analógicas (AM / FM / PM)
- **Cómo funciona**: Toma una ventana de `20 ms` remuestreada a `200 kHz` y calcula simultáneamente AM ($m$), FM ($k_f$) y PM ($k_p$) alrededor de la portadora visual `f_c`, junto con sus espectros FFT (`0 – 22 kHz`) y el ancho de banda estimado por la regla de Carson.
- **Qué se puede observar y escuchar**: En AM (rosa) la envolvente sigue la amplitud de la voz; en FM (turquesa) cambia la densidad de ciclos manteniendo amplitud constante y ensanchando el espectro al subir `k_f`; en PM (violeta) los saltos de fase siguen la amplitud instantánea. El botón **Escuchar demodulada** simula un detector de envolvente $|1 + m \cdot m(t)|$, permitiendo escuchar la distorsión cuando $m > 1.0$.

![Ventana 2 - Modulaciones Analógicas](docs/screenshots/web_tab2_analogicas.png)

---

### 3. Modulaciones Digitales (ASK / FSK / PSK)
- **Cómo funciona**: Cuantiza la ventana de voz en una trama PCM de **16 bits** (amarillo punteado) y modula la portadora visual `f_c` en amplitud (**ASK** naranja), frecuencia (**FSK** verde) y fase (**BPSK** magenta).
- **Qué hace `Portadora vis. (f_c)` en esta ventana**:
  - En **ASK** y **PSK**: fija la frecuencia central de la portadora (desplaza su lóbulo sinc en el espectro y modifica cuántos ciclos entran por bit en la gráfica temporal).
  - En **FSK**: define las dos frecuencias de señalización: $f_1 = f_c$ (bit `1`) y $f_0 = f_c / 2$ (bit `0`), por lo que al mover `f_c` los dos picos espectrales se desplazan y cambia su separación ($\Delta f = f_c / 2$).
- **Qué se puede observar y escuchar**: Conmutación encendido/apagado en ASK, cambio de frecuencia en FSK, inversión de fase de $180^\circ$ en PSK y el ruido de cuantización al pulsar **Escuchar PCM (4 bits)**.

![Ventana 3 - Modulaciones Digitales](docs/screenshots/web_tab3_digitales.png)

---

### 4. Armónicos & Síntesis de Fourier
- **Cómo funciona**: Calcula la FFT sobre la grabación filtrada, detecta los `N` picos armónicos principales (`1` a `50` mediante `Armónicos (N)`), los marca sobre el espectro amarillo y reconstruye la señal por síntesis aditiva tomando una banda `Ancho pico` (`5` a `150 Hz`) alrededor de cada pico, con retardo opcional sobre los armónicos pares.
- **Qué se puede observar y escuchar**: Con pocos armónicos y `Ancho pico = 10 Hz` se escucha un timbre metálico/estacionario (se pierden consonantes y formantes); al aumentar `N` (ej. `30–50`) y ensanchar `Ancho pico` (`60–100 Hz`), la onda sintetizada (verde) se aproxima a la original (gris) y la voz recupera inteligibilidad al pulsar **Reproducir síntesis**.

![Ventana 4 - Armónicos y Síntesis](docs/screenshots/web_tab4_armonicos.png)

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
