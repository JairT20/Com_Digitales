# -*- coding: utf-8 -*-
"""DSP Engine for Digital Communications Laboratory (Punto 2).

Provides modular signal processing routines for voice audio filtering,
analog/digital modulations, and Fourier harmonic analysis.
"""

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt, resample_poly, find_peaks
from scipy.fft import fft, ifft, fftfreq


def load_audio_data(source, target_fs=None):
    """Load audio from filename or numpy array, ensuring mono normalized format."""
    if isinstance(source, str):
        fs, raw = wavfile.read(source)
    elif isinstance(source, tuple):
        fs, raw = source
    else:
        raise ValueError("Invalid audio source")

    if raw.ndim > 1:
        audio = raw.mean(axis=1)
    else:
        audio = raw.astype(float)

    max_val = np.max(np.abs(audio))
    if max_val > 0:
        audio = audio / max_val

    duracion = len(audio) / fs
    t = np.linspace(0, duracion, len(audio), endpoint=False)
    return fs, audio, t


def filter_voice_bandpass(audio, fs, f_low=300, f_high=10000):
    """Apply 4th order Butterworth bandpass filter (300 Hz - 10 kHz)."""
    f_nyq = fs / 2
    f_high_eff = min(f_high, f_nyq - 100)
    if f_high_eff <= f_low:
        f_high_eff = f_nyq - 50
        f_low = max(50, f_high_eff - 200)

    sos = butter(4, [f_low, f_high_eff], btype='bandpass', fs=fs, output='sos')
    audio_filt = sosfilt(sos, audio)
    max_val = np.max(np.abs(audio_filt))
    if max_val > 0:
        audio_norm = audio_filt / max_val
    else:
        audio_norm = audio_filt
    return audio_norm


def compute_am_rf(audio_norm, fs_audio, fc_rf=1_000_000, fs_rf=20_000_000, dur_win=0.002, m_am=0.8):
    """Compute AM modulation with 1 MHz RF carrier over a 2 ms center window."""
    idx_centro = len(audio_norm) // 2
    n_muestras_win = int(dur_win * fs_audio)
    idx_inicio = max(0, idx_centro - (n_muestras_win // 2))
    idx_fin = min(len(audio_norm), idx_inicio + n_muestras_win)
    audio_win = audio_norm[idx_inicio:idx_fin]

    up_rf = int(fs_rf)
    down_rf = int(fs_audio)
    gcd_val = np.gcd(up_rf, down_rf)
    moduladora_rf = resample_poly(audio_win, up_rf // gcd_val, down_rf // gcd_val)

    n_rf = len(moduladora_rf)
    t_rf = np.linspace(0, n_rf / fs_rf, n_rf, endpoint=False)
    portadora_rf = np.cos(2 * np.pi * fc_rf * t_rf)

    s_am_rf = (1 + m_am * moduladora_rf) * portadora_rf
    envolvente_sup = 1 + m_am * moduladora_rf
    envolvente_inf = -(1 + m_am * moduladora_rf)

    muestras_5us = min(int(fs_rf * 5e-6), n_rf)

    return {
        't_rf_ms': t_rf * 1e3,
        's_am_rf': s_am_rf,
        'envolvente_sup': envolvente_sup,
        'envolvente_inf': envolvente_inf,
        't_rf_5us': t_rf[:muestras_5us] * 1e6,
        'portadora_5us': portadora_rf[:muestras_5us],
        'fc_rf': fc_rf
    }


def compute_spectrum_normalized(signal, fs_rate, n_fft=8192, max_f=20000):
    """Compute normalized magnitude spectrum using a Hanning window."""
    w = np.hanning(len(signal))
    Y = fft(signal * w, n=n_fft)
    freqs = fftfreq(n_fft, 1 / fs_rate)
    pos = (freqs >= 0) & (freqs <= max_f)
    mag = np.abs(Y[pos])
    max_m = np.max(mag)
    if max_m > 0:
        mag = mag / max_m
    return freqs[pos] / 1e3, mag


def compute_all_modulations(audio_norm, fs_audio, dur_vis=0.020, fc_vis=10000, fs_vis=200000):
    """Compute analog (AM, FM, PM) and digital (ASK, FSK, PSK) modulations."""
    idx_centro = len(audio_norm) // 2
    n_win = int(dur_vis * fs_audio)
    idx_ini = max(0, idx_centro - (n_win // 2))
    idx_fin = min(len(audio_norm), idx_ini + n_win)
    audio_base = audio_norm[idx_ini:idx_fin]

    up_vis = int(fs_vis)
    down_vis = int(fs_audio)
    gcd_vis = np.gcd(up_vis, down_vis)
    m_vis = resample_poly(audio_base, up_vis // gcd_vis, down_vis // gcd_vis)

    n_muestras_vis = int(dur_vis * fs_vis)
    m_t = m_vis[:n_muestras_vis]
    max_m = np.max(np.abs(m_t))
    if max_m > 0:
        m_t = m_t / max_m

    t_vis = np.linspace(0, dur_vis, len(m_t), endpoint=False)
    c_t = np.cos(2 * np.pi * fc_vis * t_vis)

    # Modulaciones Analógicas
    s_am = (1 + 0.8 * m_t) * c_t
    kf = 4000
    m_int = np.cumsum(m_t) / fs_vis
    s_fm = np.cos(2 * np.pi * fc_vis * t_vis + 2 * np.pi * kf * m_int)
    kp = 2.0
    s_pm = np.cos(2 * np.pi * fc_vis * t_vis + kp * m_t)

    # Modulaciones Digitales (16 bits)
    n_bits = 16
    step = max(1, len(m_t) // (n_bits // 4))
    muestras_sub = m_t[::step][:n_bits // 4]
    ptp_val = np.ptp(m_t)
    if ptp_val == 0:
        ptp_val = 1e-6
    pcm_levels = np.int_((muestras_sub - np.min(m_t)) / (ptp_val + 1e-6) * 15)
    bits_list = [np.binary_repr(val, width=4) for val in pcm_levels]
    stream_bits = np.array([int(b) for cadena in bits_list for b in cadena])
    if len(np.unique(stream_bits)) <= 1 or len(stream_bits) == 0:
        stream_bits = np.array([1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 0])

    muestras_por_bit = max(1, len(m_t) // len(stream_bits))
    bits_signal = np.repeat(stream_bits, muestras_por_bit)[:len(m_t)]
    if len(bits_signal) < len(m_t):
        bits_signal = np.pad(bits_signal, (0, len(m_t) - len(bits_signal)), mode='edge')

    # Digital Modulations waveforms
    s_ask = bits_signal * c_t
    f1 = fc_vis
    f0 = fc_vis / 2
    s_fsk = np.where(bits_signal == 1, np.cos(2 * np.pi * f1 * t_vis), np.cos(2 * np.pi * f0 * t_vis))
    s_psk = np.where(bits_signal == 1, c_t, np.cos(2 * np.pi * fc_vis * t_vis + np.pi))

    # Zoom window for time plot (3 ms)
    n_zoom = int(0.003 * fs_vis)
    t_zoom_ms = t_vis[:n_zoom] * 1e3

    # Espectros
    f_khz, p_m = compute_spectrum_normalized(m_t, fs_vis)
    _, p_am = compute_spectrum_normalized(s_am, fs_vis)
    _, p_fm = compute_spectrum_normalized(s_fm, fs_vis)
    _, p_pm = compute_spectrum_normalized(s_pm, fs_vis)

    _, p_bit = compute_spectrum_normalized(bits_signal, fs_vis)
    _, p_ask = compute_spectrum_normalized(s_ask, fs_vis)
    _, p_fsk = compute_spectrum_normalized(s_fsk, fs_vis)
    _, p_psk = compute_spectrum_normalized(s_psk, fs_vis)

    return {
        't_zoom_ms': t_zoom_ms,
        'n_zoom': n_zoom,
        'm_t': m_t,
        's_am': s_am,
        's_fm': s_fm,
        's_pm': s_pm,
        'bits_signal': bits_signal,
        's_ask': s_ask,
        's_fsk': s_fsk,
        's_psk': s_psk,
        'f_khz': f_khz,
        'p_m': p_m,
        'p_am': p_am,
        'p_fm': p_fm,
        'p_pm': p_pm,
        'p_bit': p_bit,
        'p_ask': p_ask,
        'p_fsk': p_fsk,
        'p_psk': p_psk
    }


def analyze_harmonics(audio_norm, fs_audio, top_n=10):
    """Compute FFT, detect harmonic peaks, and prepare synthesis parameters."""
    N = len(audio_norm)
    yf = fft(audio_norm)
    xf = fftfreq(N, 1 / fs_audio)

    pos_mask = xf >= 0
    frecuencias = xf[pos_mask]
    magnitud = np.abs(yf[pos_mask]) / N

    # Limit search to audible voice range (up to 5000 Hz) to avoid high-frequency noise
    max_voice_idx = np.searchsorted(frecuencias, 5000)
    mag_search = magnitud[:max_voice_idx]

    distancia_min = max(1, int(30 * N / fs_audio))
    max_mag = np.max(mag_search) if len(mag_search) > 0 else np.max(magnitud)
    picos, _ = find_peaks(mag_search, distance=distancia_min, height=max_mag * 0.015)

    if len(picos) < top_n:
        picos_extra, _ = find_peaks(mag_search, distance=max(1, int(15 * N / fs_audio)))
        if len(picos_extra) > 0:
            picos = np.unique(np.concatenate([picos, picos_extra]))

    if len(picos) == 0:
        picos = np.array([np.argmax(magnitud)])

    n_sel = min(top_n, len(picos))
    picos_ordenados = np.sort(picos[np.argsort(magnitud[picos])[-n_sel:]])

    freq_armonicos = frecuencias[picos_ordenados]
    mag_armonicos = magnitud[picos_ordenados]

    return {
        'N': N,
        'yf': yf,
        'frecuencias': frecuencias,
        'magnitud': magnitud,
        'picos_ordenados': picos_ordenados,
        'freq_armonicos': freq_armonicos,
        'mag_armonicos': mag_armonicos
    }


def synthesize_harmonics(indices_1based, picos_ord, yf_orig, n_samples, fs, ancho_hz=10, delayed_indices=None, delay_ms=0.0):
    """Synthesize audio time series with optional per-harmonic delay simulation."""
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

        # Apply time delay if harmonic is selected for delay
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


def save_audio_wav(filename, audio_data, fs):
    """Save normalized float audio as standard 16-bit PCM WAV."""
    audio_int16 = np.clip(audio_data * 32767, -32768, 32767).astype(np.int16)
    wavfile.write(filename, fs, audio_int16)
