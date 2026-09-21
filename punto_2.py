# -*- coding: utf-8 -*-
"""Punto 2: Modulaciones Analógicas y Digitales sobre Señal de Voz.

Compatible para ejecución local (Python CLI) y Google Colab / Jupyter.
Contenido:
1. Filtrado pasabanda y modulación AM con portadora de 1 MHz.
2. Comparativa simultánea de modulaciones analógicas (AM, FM, PM)
   y digitales (ASK, FSK, PSK) en el DOMINIO DEL TIEMPO y DE LA FRECUENCIA.
3. Análisis espectral (FFT), síntesis selectiva de armónicos
   y panel interactivo (widgets) para seleccionar armónicos y analizar modulaciones.
"""

import os
import sys
import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly
from scipy.fft import fft, ifft, fftfreq
from scipy.signal import find_peaks

# =============================================================================
# 1. CARGA Y PREPROCESAMIENTO DE AUDIO (3 SEGUNDOS)
# =============================================================================
nombre_archivo = "Prueba.wav"
rutas_posibles = [
    nombre_archivo,
    f"/content/{nombre_archivo}",
    f"/content/drive/MyDrive/{nombre_archivo}",
    f"/content/drive/MyDrive/Comunicaciones_digitales/punto_2/{nombre_archivo}"
]

ruta_encontrada = None
for r in rutas_posibles:
    if os.path.exists(r):
        ruta_encontrada = r
        break

if ruta_encontrada is None:
    raise FileNotFoundError(
        f"No se encontró '{nombre_archivo}'. Ubícalo en la carpeta local, "
        "en '/content/' o monta Google Drive."
    )

fs_audio, audio_raw = wavfile.read(ruta_encontrada)

# Convertir a mono si la señal es estéreo
if audio_raw.ndim > 1:
    audio = audio_raw.mean(axis=1)
else:
    audio = audio_raw.astype(float)

# Normalización de la señal de entrada [-1, 1]
audio = audio / np.max(np.abs(audio))
duracion = len(audio) / fs_audio
t_audio = np.linspace(0, duracion, len(audio), endpoint=False)

print(f"-> Audio cargado: {duracion:.2f} s | Frecuencia de muestreo: {fs_audio} Hz")

# Filtro pasabanda de voz (300 Hz a 10 kHz)
f_nyq = fs_audio / 2
f_low = 300
f_high = min(10000, f_nyq - 100)
sos = butter(4, [f_low, f_high], btype='bandpass', fs=fs_audio, output='sos')
audio_filtrado = sosfilt(sos, audio)
audio_norm = audio_filtrado / np.max(np.abs(audio_filtrado))

# =============================================================================
# 2. MODULACIÓN AM CON PORTADORA DE 1 MHz
# =============================================================================
fc_rf = 1_000_000       # 1 MHz
fs_rf = 20_000_000      # 20 MHz (20 muestras por ciclo de portadora)
duracion_win_rf = 0.002 # Ventana de 2 ms en el centro para visualización

# Optimización de memoria: recortar la ventana de audio ANTES de remuestrear a RF
idx_centro = len(audio_norm) // 2
n_muestras_win_audio = int(duracion_win_rf * fs_audio)
idx_inicio = idx_centro - (n_muestras_win_audio // 2)
idx_fin = idx_inicio + n_muestras_win_audio
audio_win_base = audio_norm[idx_inicio:idx_fin]

# Remuestreo polinomial a tasa de RF únicamente para la ventana seleccionada
up_rf = int(fs_rf)
down_rf = int(fs_audio)
gcd_rf = np.gcd(up_rf, down_rf)
moduladora_rf = resample_poly(audio_win_base, up_rf // gcd_rf, down_rf // gcd_rf)

t_rf = np.linspace(0, len(moduladora_rf) / fs_rf, len(moduladora_rf), endpoint=False)
portadora_rf = np.cos(2 * np.pi * fc_rf * t_rf)

# Modulación AM con índice m = 0.8
m_am = 0.8
s_am_rf = (1 + m_am * moduladora_rf) * portadora_rf
envolvente_sup = 1 + m_am * moduladora_rf
envolvente_inf = -(1 + m_am * moduladora_rf)

# Gráfica 1: Portadora de 1 MHz y Modulación AM
fig1, axs1 = plt.subplots(3, 1, figsize=(11, 8))

axs1[0].plot(t_audio, audio_norm, color='tab:blue')
axs1[0].set_title("1. Señal de Voz Filtrada Completa (300 Hz - 10 kHz)")
axs1[0].set_ylabel("Amplitud")
axs1[0].set_xlabel("Tiempo (s)")
axs1[0].grid(True)

muestras_5us = int(fs_rf * 5e-6)
axs1[1].plot(t_rf[:muestras_5us] * 1e6, portadora_rf[:muestras_5us], color='tab:orange', marker='.', markersize=4)
axs1[1].set_title(f"2. Detalle de Portadora RF pura de {fc_rf/1e6:.1f} MHz (Ventana de 5 µs)")
axs1[1].set_ylabel("Amplitud")
axs1[1].set_xlabel("Tiempo (µs)")
axs1[1].grid(True)

axs1[2].plot(t_rf * 1e3, s_am_rf, color='tab:green', linewidth=0.6, label="Voz modulada (1 MHz)")
axs1[2].plot(t_rf * 1e3, envolvente_sup, 'r--', linewidth=1.2, label="Envolvente superior")
axs1[2].plot(t_rf * 1e3, envolvente_inf, 'r--', linewidth=1.2, label="Envolvente inferior")
axs1[2].set_title("3. Modulación AM con Portadora de 1 MHz (Ventana de 2 ms)")
axs1[2].set_ylabel("Amplitud")
axs1[2].set_xlabel("Tiempo (ms)")
axs1[2].legend(loc="upper right")
axs1[2].grid(True)

plt.tight_layout()
fig1.savefig("fig1_am_1mhz.png", dpi=150)
print("-> Gráfica 1 generada (fig1_am_1mhz.png).")

# =============================================================================
# 3. COMPARATIVA INTEGRAL: AM, ASK, FM, FSK, PM, PSK
# =============================================================================
duracion_vis = 0.020   # Ventana de 20 ms para óptima resolución en tiempo y frecuencia
fc_vis = 10_000        # 10 kHz
fs_vis = 200_000       # 200 kHz

# Recorte de 20 ms centrado del audio base
n_win_20ms = int(duracion_vis * fs_audio)
idx_ini_20 = idx_centro - (n_win_20ms // 2)
audio_base_20ms = audio_norm[idx_ini_20 : idx_ini_20 + n_win_20ms]

up_vis = int(fs_vis)
down_vis = int(fs_audio)
gcd_vis = np.gcd(up_vis, down_vis)
m_vis_full = resample_poly(audio_base_20ms, up_vis // gcd_vis, down_vis // gcd_vis)

n_muestras_vis = int(duracion_vis * fs_vis)
m_t = m_vis_full[:n_muestras_vis]
m_t = m_t / np.max(np.abs(m_t))
t_vis = np.linspace(0, duracion_vis, n_muestras_vis, endpoint=False)
c_t = np.cos(2 * np.pi * fc_vis * t_vis)

# --- Modulaciones Analógicas ---
s_am = (1 + 0.8 * m_t) * c_t

kf = 4_000
m_int = np.cumsum(m_t) / fs_vis
s_fm = np.cos(2 * np.pi * fc_vis * t_vis + 2 * np.pi * kf * m_int)

kp = 2.0
s_pm = np.cos(2 * np.pi * fc_vis * t_vis + kp * m_t)

# --- Modulaciones Digitales (16 bits en 20 ms -> cada bit dura 1.25 ms = 12.5 ciclos de portadora) ---
n_bits = 16
muestras_sub = m_t[::len(m_t) // (n_bits // 4)][:n_bits // 4]
pcm_levels = np.int_((muestras_sub - np.min(m_t)) / (np.ptp(m_t) + 1e-6) * 15)
bits_list = [np.binary_repr(val, width=4) for val in pcm_levels]
stream_bits = np.array([int(b) for cadena in bits_list for b in cadena])
if len(np.unique(stream_bits)) == 1:
    stream_bits = np.array([1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 0])

muestras_por_bit = n_muestras_vis // len(stream_bits)
bits_signal = np.repeat(stream_bits, muestras_por_bit)[:n_muestras_vis]
t_dig = t_vis

# 1. ASK
s_ask = bits_signal * c_t

# 2. FSK (Bit 1: 10 kHz, Bit 0: 5 kHz)
f1 = fc_vis
f0 = fc_vis / 2
s_fsk = np.where(bits_signal == 1,
                 np.cos(2 * np.pi * f1 * t_dig),
                 np.cos(2 * np.pi * f0 * t_dig))

# 3. PSK (Desfase de 180°)
s_psk = np.where(bits_signal == 1,
                 c_t,
                 np.cos(2 * np.pi * fc_vis * t_dig + np.pi))

# Función auxiliar para calcular densidad espectral normalizada (0 a 20 kHz)
def obtener_espectro_normalizado(signal, fs_rate, n_fft=8192):
    w = np.hanning(len(signal))
    Y = np.fft.fft(signal * w, n=n_fft)
    freqs = np.fft.fftfreq(n_fft, 1 / fs_rate)
    pos = (freqs >= 0) & (freqs <= 20_000)
    mag = np.abs(Y[pos])
    return freqs[pos] / 1e3, mag / np.max(mag)

# Ventana de 3 ms para visualizar los ciclos temporales con máxima claridad
muestras_zoom = int(0.003 * fs_vis)
t_zoom_ms = t_vis[:muestras_zoom] * 1e3

# -----------------------------------------------------------------------------
# Gráfica 2A: Comparativa en el DOMINIO DEL TIEMPO (4x2)
# -----------------------------------------------------------------------------
fig2, axs2 = plt.subplots(4, 2, figsize=(14, 11), sharex=True)

# Columna 1: Analógicas
axs2[0, 0].plot(t_zoom_ms, m_t[:muestras_zoom], color='blue')
axs2[0, 0].set_title("Voz Analógica Moduladora (m(t))")
axs2[0, 0].set_ylabel("Amplitud")
axs2[0, 0].grid(True)

axs2[1, 0].plot(t_zoom_ms, s_am[:muestras_zoom], color='green')
axs2[1, 0].set_title("AM - Amplitud Modulada (m = 0.8)")
axs2[1, 0].set_ylabel("Amplitud")
axs2[1, 0].grid(True)

axs2[2, 0].plot(t_zoom_ms, s_fm[:muestras_zoom], color='red')
axs2[2, 0].set_title("FM - Frecuencia Modulada (kf = 4 kHz)")
axs2[2, 0].set_ylabel("Amplitud")
axs2[2, 0].grid(True)

axs2[3, 0].plot(t_zoom_ms, s_pm[:muestras_zoom], color='purple')
axs2[3, 0].set_title("PM - Fase Modulada (kp = 2.0 rad)")
axs2[3, 0].set_ylabel("Amplitud")
axs2[3, 0].set_xlabel("Tiempo (ms)")
axs2[3, 0].grid(True)

# Columna 2: Digitales
axs2[0, 1].step(t_zoom_ms, bits_signal[:muestras_zoom], color='black', where='post')
axs2[0, 1].set_title("Voz Digitalizada - PCM (Tren de Bits)")
axs2[0, 1].set_ylabel("Nivel Lógico")
axs2[0, 1].set_ylim([-0.2, 1.2])
axs2[0, 1].grid(True)

axs2[1, 1].plot(t_zoom_ms, s_ask[:muestras_zoom], color='darkorange')
axs2[1, 1].set_title("ASK - Amplitude Shift Keying")
axs2[1, 1].set_ylabel("Amplitud")
axs2[1, 1].grid(True)

axs2[2, 1].plot(t_zoom_ms, s_fsk[:muestras_zoom], color='saddlebrown')
axs2[2, 1].set_title("FSK - Frequency Shift Keying (10 kHz / 5 kHz)")
axs2[2, 1].set_ylabel("Amplitud")
axs2[2, 1].grid(True)

axs2[3, 1].plot(t_zoom_ms, s_psk[:muestras_zoom], color='magenta')
axs2[3, 1].set_title("PSK - Phase Shift Keying (Inversión 180°)")
axs2[3, 1].set_ylabel("Amplitud")
axs2[3, 1].set_xlabel("Tiempo (ms)")
axs2[3, 1].grid(True)

plt.tight_layout()
fig2.savefig("fig2_modulaciones_comparativa.png", dpi=150)
print("-> Gráfica 2A generada (fig2_modulaciones_comparativa.png).")

# -----------------------------------------------------------------------------
# Gráfica 2B: Comparativa en el DOMINIO DE LA FRECUENCIA / ESPECTRO (4x2)
# -----------------------------------------------------------------------------
fig2b, axs2b = plt.subplots(4, 2, figsize=(14, 11), sharex=True)

f_khz, p_m = obtener_espectro_normalizado(m_t, fs_vis)
_, p_am = obtener_espectro_normalizado(s_am, fs_vis)
_, p_fm = obtener_espectro_normalizado(s_fm, fs_vis)
_, p_pm = obtener_espectro_normalizado(s_pm, fs_vis)

_, p_bit = obtener_espectro_normalizado(bits_signal, fs_vis)
_, p_ask = obtener_espectro_normalizado(s_ask, fs_vis)
_, p_fsk = obtener_espectro_normalizado(s_fsk, fs_vis)
_, p_psk = obtener_espectro_normalizado(s_psk, fs_vis)

# Espectros Analógicos
axs2b[0, 0].plot(f_khz, p_m, color='blue')
axs2b[0, 0].set_title("Espectro de la Voz (Banda Base: 300 Hz - 4 kHz)")
axs2b[0, 0].set_ylabel("Magnitud")
axs2b[0, 0].grid(True)

axs2b[1, 0].plot(f_khz, p_am, color='green')
axs2b[1, 0].set_title("Espectro AM: Portadora (10 kHz) + Bandas Laterales Simétricas")
axs2b[1, 0].set_ylabel("Magnitud")
axs2b[1, 0].grid(True)

axs2b[2, 0].plot(f_khz, p_fm, color='red')
axs2b[2, 0].set_title("Espectro FM: Ensanchamiento de Ancho de Banda (Regla de Carson)")
axs2b[2, 0].set_ylabel("Magnitud")
axs2b[2, 0].grid(True)

axs2b[3, 0].plot(f_khz, p_pm, color='purple')
axs2b[3, 0].set_title("Espectro PM: Distribución Espectral por Desfase")
axs2b[3, 0].set_ylabel("Magnitud")
axs2b[3, 0].set_xlabel("Frecuencia (kHz)")
axs2b[3, 0].grid(True)

# Espectros Digitales
axs2b[0, 1].plot(f_khz, p_bit, color='black')
axs2b[0, 1].set_title("Espectro Bits PCM: Respuesta tipo Sinc en Banda Base")
axs2b[0, 1].set_ylabel("Magnitud")
axs2b[0, 1].grid(True)

axs2b[1, 1].plot(f_khz, p_ask, color='darkorange')
axs2b[1, 1].set_title("Espectro ASK: Lóbulos Sinc centrados en 10 kHz")
axs2b[1, 1].set_ylabel("Magnitud")
axs2b[1, 1].grid(True)

axs2b[2, 1].plot(f_khz, p_fsk, color='saddlebrown')
axs2b[2, 1].set_title("Espectro FSK: Dos Lóbulos Centrados en 5 kHz y 10 kHz")
axs2b[2, 1].set_ylabel("Magnitud")
axs2b[2, 1].grid(True)

axs2b[3, 1].plot(f_khz, p_psk, color='magenta')
axs2b[3, 1].set_title("Espectro PSK: Sinc centrado en 10 kHz (Sin portadora de DC)")
axs2b[3, 1].set_ylabel("Magnitud")
axs2b[3, 1].set_xlabel("Frecuencia (kHz)")
axs2b[3, 1].grid(True)

plt.tight_layout()
fig2b.savefig("fig2_espectros_modulaciones.png", dpi=150)
print("-> Gráfica 2B generada (fig2_espectros_modulaciones.png).")

# =============================================================================
# 4. ANÁLISIS ESPECTRAL Y SÍNTESIS SELECTIVA DE ARMÓNICOS
# =============================================================================
N = len(audio_norm)
yf = fft(audio_norm)
xf = fftfreq(N, 1 / fs_audio)

pos_mask = xf >= 0
frecuencias = xf[pos_mask]
magnitud = np.abs(yf[pos_mask]) / N

# Detección de los 10 primeros armónicos principales
distancia_min = max(1, int(30 * N / fs_audio))
max_voice_idx = np.searchsorted(frecuencias, 5000)
mag_search = magnitud[:max_voice_idx]

picos, _ = find_peaks(mag_search, distance=distancia_min, height=np.max(mag_search) * 0.015)
if len(picos) < 10:
    picos_extra, _ = find_peaks(mag_search, distance=max(1, int(15 * N / fs_audio)))
    if len(picos_extra) > 0:
        picos = np.unique(np.concatenate([picos, picos_extra]))

n_sel = min(10, len(picos))
picos_ordenados = np.sort(picos[np.argsort(magnitud[picos])[-n_sel:]])

freq_armonicos = frecuencias[picos_ordenados]
mag_armonicos = magnitud[picos_ordenados]

print("\n--- 10 Armónicos Principales Detectados ---")
for i, (f, m) in enumerate(zip(freq_armonicos, mag_armonicos), 1):
    print(f"  Armónico {i}: {f:.2f} Hz | Magnitud: {m:.4f}")

def sintetizar_armonicos(indices_1based, picos_ord, yf_orig, n_samples, fs, ancho_hz=10, delayed_indices=None, delay_ms=0.0):
    """Sintetiza la señal en el tiempo permitiendo simular retardo por armónico."""
    if delayed_indices is None:
        delayed_indices = []

    delay_samples = int(round((delay_ms / 1000.0) * fs))
    ancho_bins = max(1, int(ancho_hz * n_samples / fs))
    audio_rec = np.zeros(n_samples, dtype=float)

    for idx_num in indices_1based:
        if idx_num < 1 or idx_num > len(picos_ord):
            continue
        p_idx = picos_ord[idx_num - 1]
        i_min = max(0, p_idx - ancho_bins)
        i_max = min(n_samples // 2, p_idx + ancho_bins)

        yf_harm = np.zeros_like(yf_orig, dtype=complex)
        yf_harm[i_min:i_max] = yf_orig[i_min:i_max]
        yf_harm[n_samples - i_max : n_samples - i_min] = yf_orig[n_samples - i_max : n_samples - i_min]

        s_harm = np.real(ifft(yf_harm))

        # Simulación de retardo causal
        if idx_num in delayed_indices and delay_samples != 0:
            s_harm_del = np.zeros_like(s_harm)
            if delay_samples > 0 and delay_samples < n_samples:
                s_harm_del[delay_samples:] = s_harm[:-delay_samples]
            elif delay_samples < 0 and -delay_samples < n_samples:
                s_harm_del[:delay_samples] = s_harm[-delay_samples:]
            else:
                s_harm_del = s_harm
            s_harm = s_harm_del

        audio_rec += s_harm

    max_val = np.max(np.abs(audio_rec))
    if max_val > 0:
        audio_rec = audio_rec / max_val
    return audio_rec

def guardar_wav(nombre, audio_data, fs):
    audio_int16 = np.clip(audio_data * 32767, -32768, 32767).astype(np.int16)
    wavfile.write(nombre, fs, audio_int16)
    print(f"-> Archivo guardado: {nombre}")

# Selección por defecto para ejecución CLI / estática
armonicos_seleccionados_default = [1, 3, 5]

for k in armonicos_seleccionados_default:
    guardar_wav(f"armonico_{k}.wav", sintetizar_armonicos([k], picos_ordenados, yf, N, fs_audio), fs_audio)

audio_combo_default = sintetizar_armonicos(armonicos_seleccionados_default, picos_ordenados, yf, N, fs_audio)
guardar_wav(f"armonicos_combinados_{'_'.join(map(str, armonicos_seleccionados_default))}.wav", audio_combo_default, fs_audio)

# Síntesis completa de los 10 armónicos sin retardo y con retardo en pares
audio_10_armonicos = sintetizar_armonicos(list(range(1, len(picos_ordenados) + 1)), picos_ordenados, yf, N, fs_audio)
guardar_wav("voz_10_armonicos.wav", audio_10_armonicos, fs_audio)

audio_10_arm_retardados = sintetizar_armonicos(
    list(range(1, len(picos_ordenados) + 1)),
    picos_ordenados,
    yf,
    N,
    fs_audio,
    delayed_indices=[2, 4, 6, 8, 10],
    delay_ms=3.0
)
guardar_wav("voz_10_armonicos_retardo_3ms.wav", audio_10_arm_retardados, fs_audio)

# Gráfica 3 estática
dur_win_arm = 0.015
n_win_arm = int(dur_win_arm * fs_audio)
idx_arm_0 = N // 2
idx_arm_1 = idx_arm_0 + n_win_arm
t_win_arm_ms = np.linspace(0, dur_win_arm * 1e3, n_win_arm, endpoint=False)

fig3, axs3 = plt.subplots(2 + len(armonicos_seleccionados_default), 1, figsize=(11, 2.4 * (2 + len(armonicos_seleccionados_default))))
axs3[0].plot(frecuencias, magnitud, color='gray', alpha=0.5, label='Espectro Completo')
for i, (f, m) in enumerate(zip(freq_armonicos, mag_armonicos), 1):
    tag = " [SELECCIONADO]" if i in armonicos_seleccionados_default else ""
    color_fmt = 'ro' if i in armonicos_seleccionados_default else 'b^'
    line_fmt = 'r-' if i in armonicos_seleccionados_default else 'b:'
    axs3[0].stem([f], [m], linefmt=line_fmt, markerfmt=color_fmt, basefmt=' ', label=f'Armónico {i} ({f:.1f} Hz){tag}')

axs3[0].set_title("Espectro de Fourier (FFT) y Armónicos Seleccionados")
axs3[0].set_xlabel("Frecuencia (Hz)")
axs3[0].set_ylabel("Magnitud")
axs3[0].set_xlim(0, 4000)
axs3[0].grid(True)
axs3[0].legend(loc="upper right", fontsize=8)

colores_indiv = ['darkorange', 'purple', 'green', 'brown', 'magenta']
for idx_p, k in enumerate(armonicos_seleccionados_default):
    sig_indiv = sintetizar_armonicos([k], picos_ordenados, yf, N, fs_audio)
    axs3[1 + idx_p].plot(t_win_arm_ms, sig_indiv[idx_arm_0:idx_arm_1], color=colores_indiv[idx_p % len(colores_indiv)])
    axs3[1 + idx_p].set_title(f"Armónico {k} Individual ({freq_armonicos[k-1]:.1f} Hz) - Ventana 15 ms")
    axs3[1 + idx_p].set_ylabel("Amplitud")
    axs3[1 + idx_p].grid(True)

axs3[-1].plot(t_win_arm_ms, audio_combo_default[idx_arm_0:idx_arm_1], color='crimson', linewidth=1.5)
axs3[-1].set_title(f"Superposición Combinada de Armónicos {armonicos_seleccionados_default} - Ventana 15 ms")
axs3[-1].set_xlabel("Tiempo (ms)")
axs3[-1].set_ylabel("Amplitud")
axs3[-1].grid(True)

plt.tight_layout()
fig3.savefig("fig3_espectro_armonicos.png", dpi=150)
print("-> Gráfica 3 generada (fig3_espectro_armonicos.png).")

# =============================================================================
# 5. PANEL INTERACTIVO DUAL PARA GOOGLE COLAB / JUPYTER
# =============================================================================
def mostrar_interfaz_colab():
    """Construye un panel interactivo dual con pestañas para armónicos y modulaciones."""
    try:
        import ipywidgets as widgets
        from IPython.display import display, clear_output, Audio
        from IPython import get_ipython

        if get_ipython() is None:
            return

        print("\n" + "=" * 70)
        print("    LABORATORIO INTERACTIVO: SELECCIÓN DE ARMÓNICOS Y MODULACIONES")
        print("=" * 70)

        # -------------------------------------------------------------
        # PESTAÑA 1: EXPLORADOR DE ARMÓNICOS
        # -------------------------------------------------------------
        cb_armonicos = [
            widgets.Checkbox(
                value=(i + 1 in [1, 3, 5]),
                description=f"Armónico {i+1} ({freq_armonicos[i]:.1f} Hz)",
                indent=False
            )
            for i in range(len(freq_armonicos))
        ]

        cb_libre = widgets.Checkbox(value=False, description="Activar Tono Libre (frecuencia variable)", indent=False)
        slider_freq = widgets.IntSlider(
            value=int(freq_armonicos[0]),
            min=50,
            max=4000,
            step=25,
            description="Frecuencia:",
            continuous_update=False
        )

        out_armonicos = widgets.Output()

        def actualizar_armonicos(*args):
            with out_armonicos:
                clear_output(wait=True)
                activos = [i + 1 for i, cb in enumerate(cb_armonicos) if cb.value]
                senales = []
                etiquetas = []

                if len(activos) > 0:
                    sig_voz = sintetizar_armonicos(activos, picos_ordenados, yf, N, fs_audio)
                    senales.append(sig_voz)
                    etiquetas.append(f"Armónicos voz: {activos}")

                if cb_libre.value:
                    f_ton = slider_freq.value
                    sig_tono = np.sin(2 * np.pi * f_ton * t_audio)
                    senales.append(sig_tono)
                    etiquetas.append(f"Tono libre ({f_ton} Hz)")

                if len(senales) == 0:
                    print("⚠️ Selecciona al menos un armónico para visualizar y escuchar.")
                    return

                audio_res = np.sum(senales, axis=0)
                audio_res = audio_res / np.max(np.abs(audio_res))

                yf_res = fft(audio_res)
                mag_res = np.abs(yf_res[pos_mask]) / N

                fig_int, (ax_esp, ax_ond) = plt.subplots(2, 1, figsize=(11, 6))

                ax_esp.plot(frecuencias, mag_res, color='tab:red', linewidth=1.5)
                ax_esp.set_title(f"Espectro en Vivo: {' + '.join(etiquetas)}")
                ax_esp.set_xlabel("Frecuencia (Hz)")
                ax_esp.set_ylabel("Magnitud")
                ax_esp.set_xlim(0, 4000)
                ax_esp.grid(True)

                ax_ond.plot(t_win_arm_ms, audio_res[idx_arm_0:idx_arm_1], color='tab:blue', linewidth=1.2)
                ax_ond.set_title("Forma de Onda en el Tiempo (Ventana de 15 ms)")
                ax_ond.set_xlabel("Tiempo (ms)")
                ax_ond.set_ylabel("Amplitud")
                ax_ond.grid(True)

                plt.tight_layout()
                plt.show()

                print("🎧 Escuchar resultado:")
                display(Audio(audio_res, rate=fs_audio, autoplay=False))

        for cb in cb_armonicos:
            cb.observe(actualizar_armonicos, names='value')
        cb_libre.observe(actualizar_armonicos, names='value')
        slider_freq.observe(actualizar_armonicos, names='value')

        tab1_controles = widgets.HBox([
            widgets.VBox([widgets.HTML("<b>Armónicos Extraídos de la Voz:</b>")] + cb_armonicos),
            widgets.VBox([widgets.HTML("<b>Tono Libre / Frecuencia Variable:</b>"), cb_libre, slider_freq])
        ], layout=widgets.Layout(border='1px solid #ddd', padding='10px'))

        tab1 = widgets.VBox([tab1_controles, out_armonicos])

        # -------------------------------------------------------------
        # PESTAÑA 2: ANALIZADOR DE MODULACIONES (TIEMPO + ESPECTRO)
        # -------------------------------------------------------------
        mapa_modulaciones = {
            "AM - Amplitud Modulada": (s_am, p_am, "s(t) = [1 + m·m(t)] cos(2π fc t)", "B = 2·B_voz ≈ 8 kHz", "Radiodifusión comercial, aviación VHF"),
            "FM - Frecuencia Modulada": (s_fm, p_fm, "s(t) = cos(2π fc t + 2π kf ∫m(τ)dτ)", "B ≈ 2(Δf + B_voz) (Carson)", "Radio FM comercial, alta inmunidad al ruido"),
            "PM - Fase Modulada": (s_pm, p_pm, "s(t) = cos(2π fc t + kp·m(t))", "B ≈ 2(kp + 1) B_voz", "Sistemas de telemetría, moduladores indirectos"),
            "ASK - Amplitude Shift Keying": (s_ask, p_ask, "s(t) = d(t) cos(2π fc t)", "B ≈ 2·Rb", "Mandos a distancia RF (433 MHz), RFID"),
            "FSK - Frequency Shift Keying": (s_fsk, p_fsk, "s(t) = cos(2π f_i t)", "B ≈ |f1 - f0| + 2·Rb", "Módems de baja velocidad, telemetría marina"),
            "PSK - Phase Shift Keying": (s_psk, p_psk, "s(t) = cos(2π fc t + π·d(t))", "B ≈ 2·Rb", "Wi-Fi (BPSK), Bluetooth, telefonía móvil 4G/5G")
        }

        dropdown_mod = widgets.Dropdown(
            options=list(mapa_modulaciones.keys()),
            value="AM - Amplitud Modulada",
            description="Modulación:",
            style={'description_width': 'initial'},
            layout=widgets.Layout(width='420px')
        )

        out_mod = widgets.Output()

        def actualizar_analizador_mod(*args):
            with out_mod:
                clear_output(wait=True)
                nombre_mod = dropdown_mod.value
                senal_t, espectro_f, formula, bw, app = mapa_modulaciones[nombre_mod]

                fig_m, (ax_t, ax_f) = plt.subplots(1, 2, figsize=(13, 4.5))

                # Gráfica Temporal
                ax_t.plot(t_zoom_ms, senal_t[:muestras_zoom], color='tab:blue', linewidth=1.2)
                ax_t.set_title(f"Dominio del Tiempo: {nombre_mod}")
                ax_t.set_xlabel("Tiempo (ms)")
                ax_t.set_ylabel("Amplitud")
                ax_t.grid(True)

                # Gráfica Frecuencial
                ax_f.plot(f_khz, espectro_f, color='tab:red', linewidth=1.5)
                ax_f.axvline(fc_vis / 1e3, color='black', linestyle='--', alpha=0.6, label=f"fc = {fc_vis/1e3:.0f} kHz")
                ax_f.set_title(f"Dominio de la Frecuencia (Espectro Centrado)")
                ax_f.set_xlabel("Frecuencia (kHz)")
                ax_f.set_ylabel("Magnitud Normalizada")
                ax_f.set_xlim(0, 20)
                ax_f.legend(loc="upper right")
                ax_f.grid(True)

                plt.tight_layout()
                plt.show()

                display(widgets.HTML(f"""
                <div style='background-color:#f8f9fa; border-left:4px solid #007bff; padding:10px 15px; margin-top:5px;'>
                    <p style='margin:2px 0;'><b>Fórmula Matemática:</b> <code>{formula}</code></p>
                    <p style='margin:2px 0;'><b>Ancho de Banda Estimado:</b> <code>{bw}</code></p>
                    <p style='margin:2px 0;'><b>Aplicación en Telecomunicaciones:</b> {app}</p>
                </div>
                """))

        dropdown_mod.observe(actualizar_analizador_mod, names='value')
        tab2 = widgets.VBox([widgets.HBox([dropdown_mod]), out_mod], layout=widgets.Layout(padding='10px'))

        # Armar pestañas
        tabs = widgets.Tab(children=[tab1, tab2])
        tabs.set_title(0, "1. Síntesis y Espectro de Armónicos")
        tabs.set_title(1, "2. Analizador de Modulaciones (Tiempo y Espectro)")

        display(tabs)
        actualizar_armonicos()
        actualizar_analizador_mod()

    except ImportError:
        print("-> ipywidgets no está disponible en este entorno CLI (se ejecuta en modo estático).")

mostrar_interfaz_colab()
plt.show()