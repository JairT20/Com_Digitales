# Laboratorio de Comunicaciones Digitales — Punto 2: Modulaciones Analógicas, Digitales y Análisis Espectral de Señal de Voz

Este repositorio contiene la implementación integral, simulación matemática, explorador interactivo y análisis de señales correspondiente al **Punto 2 del Laboratorio de Comunicaciones Digitales**.

El laboratorio aborda el procesamiento de señales de audio de voz humana, su acondicionamiento espectral mediante filtrado pasabanda, modulación en alta frecuencia (1 MHz), comparación simultánea entre modulaciones analógicas y digitales en los dominios del tiempo y la frecuencia, y la descomposición/reconstrucción armónica utilizando la Transformada Rápida de Fourier (FFT).

---

## Estructura del Repositorio

| Archivo | Descripción |
|---|---|
| [`dsp_engine.py`](dsp_engine.py) | Motor modular de procesamiento digital de señales (DSP): filtrado Butterworth, modulaciones AM/FM/PM/ASK/FSK/PSK y transformadas FFT. |
| [`punto_2.py`](punto_2.py) | Script principal de simulación y generación de figuras de alta resolución, compatible con entornos CLI locales y Google Colab / Jupyter. |
| [`app.py`](app.py) | Aplicación gráfica interactiva en tiempo real (GUI flotante en CustomTkinter) con soporte de grabación (3s), reproducción y análisis espectral. |
| [`run.sh`](run.sh) | Launcher ejecutable en Bash que activa el entorno virtual y lanza la GUI interactiva. |
| [`Prueba.wav`](Prueba.wav) | Archivo de audio de voz de entrada (mono/estéreo normalizado, 3 segundos a 44.1 kHz). |
| [`generar_informe_sena.py`](generar_informe_sena.py) | Generador automatizado de informe técnico en PDF bajo lineamientos APA 7 utilizando ReportLab. |
| [`informe_carlosama.typ`](informe_carlosama.typ) | Fuente en Typst para compilación de informes técnicos de alta tipografía. |
| [`requirements.txt`](requirements.txt) | Especificación exacta de dependencias del entorno de Python. |
| [`.gitignore`](.gitignore) | Reglas de exclusión de Git para entornos virtuales, cachés y archivos de audio intermedios. |

---

## Fundamentos Teóricos y Resultados Visuales

### 1. Filtrado Pasabanda y Modulación AM a 1 MHz

- **Acondicionamiento de Voz:** Se aplica un filtro pasabanda Butterworth de orden 4 con frecuencias de corte entre $300\text{ Hz}$ y $10\text{ kHz}$ (con énfasis en la banda telefónica estándar de $300\text{ Hz} - 4\text{ kHz}$).
- **Sobre-muestreo para Portadora de RF:** Para modular una portadora de $f_c = 1\text{ MHz}$ sin aliasing y cumpliendo el criterio de Nyquist-Shannon ($f_s \ge 2 f_{max}$), la señal moduladora de voz se interpola a una tasa de muestreo de $f_{s,\text{rf}} = 20\text{ MHz}$ (20 muestras por ciclo de portadora).
- **Ecuación de Modulación AM:**
  $$s_{\text{AM}}(t) = [1 + m \cdot m(t)] \cdot A_c \cos(2\pi f_c t)$$
  donde $m = 0.8$ es el índice de modulación para evitar sobremodulación ($m \le 1.0$).

![Modulación AM a 1 MHz](fig1_am_1mhz.png)

*Figura 1: (Superior) Señal de voz filtrada en el dominio del tiempo. (Medio) Detalle de la portadora pura sinusoidal de 1.0 MHz en una ventana de 5 µs. (Inferior) Señal modulada en amplitud con envolventes superior e inferior delimitando la variación de amplitud.*

---

### 2. Comparativa en el Dominio del Tiempo (Analógicas vs. Digitales)

Se compara el comportamiento temporal de una ventana crítica de voz ($20\text{ ms}$) contra modulaciones de portadora a $10\text{ kHz}$:

- **Analógicas:**
  - **AM ($m=0.8$):** La envolvente sigue la forma exacta de la señal moduladora $m(t)$.
  - **FM ($k_f = 4\text{ kHz}$):** La frecuencia instantánea varía en proporción directa a la amplitud de la voz.
  - **PM ($k_p = 2.0\text{ rad}$):** La fase instantánea se desfasa según la amplitud instantánea de $m(t)$.
- **Digitales:**
  - **PCM / Bits:** Señal de voz cuantizada y binarizada en pulsos lógicos rectangulares.
  - **ASK (OOK):** Conmutación de amplitud (portadora presente para bit 1, ausencia para bit 0).
  - **FSK:** Conmutación de frecuencia ($10\text{ kHz}$ para bit 1, $5\text{ kHz}$ para bit 0).
  - **PSK (BPSK):** Inversión de fase de $180^\circ$ ($\pi\text{ rad}$) en cada transición de bit.

![Comparativa en el Dominio del Tiempo](fig2_modulaciones_comparativa.png)

*Figura 2: Comparativa paralela en el tiempo de la señal moduladora analógica y el tren de bits PCM frente a las seis modulaciones fundamentales.*

---

### 3. Comparativa en el Dominio de la Frecuencia (Espectros FFT)

La densidad espectral de magnitud de cada modulación revela la distribución del ancho de banda y la dispersión energética:

- **AM:** Portadora discreta centrada en $10\text{ kHz}$ más dos bandas laterales simétricas que replican el espectro de la voz en banda base. Ancho de banda: $B_{\text{AM}} = 2 B_m$.
- **FM:** Ensanchamiento de banda según la regla de Carson: $B_{\text{FM}} = 2(\Delta f + f_m)$, generando múltiples pares de bandas laterales de Bessel.
- **PM:** Dispersión espectral similar a FM angular, dependiente del ancho de banda de la derivada de la fase.
- **ASK:** Convolución del pulso rectangular con la portadora, resultando en una función sinc centrada en $10\text{ kHz}$.
- **FSK:** Dos picos dominantes de tipo sinc centrados en las dos frecuencias de señalización ($5\text{ kHz}$ y $10\text{ kHz}$).
- **PSK:** Espectro continuo tipo sinc centrado en $10\text{ kHz}$ sin portadora residual aislada de DC en el centro cuando la probabilidad de bits es equiprobable.

![Comparativa en el Dominio de la Frecuencia](fig2_espectros_modulaciones.png)

*Figura 3: Espectro de magnitud normalizado para las señales en banda base y cada uno de los esquemas modulados.*

---

### 4. Análisis Espectral (FFT) y Síntesis Selectiva de Armónicos

Mediante la Transformada Rápida de Fourier (FFT) y algoritmos de detección de picos (`find_peaks`), se identifican los armónicos fundamentales de mayor energía que componen el timbre de la voz:

- Extracción de componentes sinusoidales individuales: $s_k(t) = A_k \cos(2\pi f_k t + \phi_k)$.
- Reconstrucción acumulativa por síntesis aditiva de Fourier para evaluar inteligibilidad y correlación acústica.

![Análisis Espectral y Armónicos](fig3_espectro_armonicos.png)

### 5. Interfaz Gráfica Interactiva (Laboratorio Flotante - CustomTkinter)

El proyecto incluye un entorno interactivo en tiempo real ([`app.py`](app.py) / [`run.sh`](run.sh)) desarrollado sobre CustomTkinter con capacidades avanzadas de laboratorio:
- **Modo Flotante:** Opción *Always-on-Top* para operar en paralelo con guías de laboratorio o editores.
- **Grabación y Carga de Audio:** Captura en vivo de 3 segundos mediante `sounddevice` o importación de pistas `.wav`.
- **Explorador Interactivo de Armónicos:** Permite activar/desactivar armónicos detectados, aplicar retardos temporales ajustables (ej. 3.0 ms) y reproducir la señal sintetizada al instante.
- **Visualizador Espectral Multimodulación:** Inspección interactiva de formas de onda y densidades espectrales para AM, FM, PM, ASK, FSK y PSK.

![Interfaz - Modulación AM](gui_app_preview.png)

*Figura 5: Panel de filtrado pasabanda y modulación de alta frecuencia a 1 MHz.*

![Interfaz - Síntesis de Armónicos](gui_app_armonicos.png)

*Figura 6: Explorador y sintetizador interactivo de armónicos con controles de retardo temporal y reproducción de audio.*

![Interfaz - Modulaciones Analógicas](gui_app_analogicas.png)

*Figura 7: Comparativa interactiva de señales moduladoras y espectros para modulación angular y de amplitud.*

![Interfaz - Modulaciones Digitales](gui_app_digitales.png)

*Figura 8: Comparativa interactiva de tren de bits PCM y modulaciones por desplazamiento (ASK, FSK, PSK).*

---

## Instalación y Ejecución

### Prerrequisitos
- Python 3.10 o superior
- Linux / macOS / Windows con librerías de audio de sistema (`libportaudio2` o equivalente para Tkinter/sounddevice)

### Configuración del Entorno
```bash
# Clonar el repositorio
git clone https://github.com/JairT20/IOT.git
cd IOT

# Crear y activar entorno virtual
python3 -m venv .venv
source .venv/bin/activate

# Instalar dependencias exactas
pip install -r requirements.txt
```

### Ejecutar Simulación Completa (Generación de Gráficas y Audios)
```bash
python punto_2.py
```
Este comando generará:
- Las figuras en alta resolución: `fig1_am_1mhz.png`, `fig2_modulaciones_comparativa.png`, `fig2_espectros_modulaciones.png` y `fig3_espectro_armonicos.png`.
- Las pistas de audio aisladas por armónicos: `armonico_1.wav`, `armonico_3.wav`, `armonico_5.wav`, `armonicos_combinados_1_3_5.wav` y `voz_10_armonicos.wav`.

### Ejecutar GUI Interactivas (Laboratorio Flotante)
```bash
./run.sh
# O directamente:
python app.py
```

### Generación de Informe en PDF (APA 7)
```bash
python generar_informe_sena.py
```
