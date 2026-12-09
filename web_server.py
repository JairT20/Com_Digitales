# -*- coding: utf-8 -*-
"""Local Interactive Web Server for Digital Communications Laboratory (Punto 2).

Supports 5-second voice recording, WAV loading, and frozen-frame interactive
exploration with position scrubbing and live DSP parameter recalculation.
"""

from __future__ import annotations

import asyncio
import io
import os
import threading
from pathlib import Path
from typing import Any

import numpy as np
import sounddevice as sd
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from scipy.io import wavfile
from scipy.signal import resample_poly

import dsp_engine as dsp

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"
DEFAULT_WAV = BASE_DIR / "assets" / "audio" / "Prueba.wav"
if not DEFAULT_WAV.exists():
    DEFAULT_WAV = BASE_DIR / "Prueba.wav"

app = FastAPI(title="Laboratorio DSP Interactivo - Punto 2")


class AudioDemoState:
    """Thread-safe container for the active recorded/loaded audio buffer."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.fs: int = 44100
        self.audio: np.ndarray = np.zeros(44100 * 3, dtype=float)
        self.source_name: str = "Prueba.wav"
        self.is_recording: bool = False

        if DEFAULT_WAV.exists():
            self.load_wav_path(str(DEFAULT_WAV))

    def load_wav_path(self, path: str) -> None:
        fs, audio, _ = dsp.load_audio_data(path)
        with self.lock:
            self.fs = int(fs)
            self.audio = audio
            self.source_name = os.path.basename(path)

    def load_wav_bytes(self, data: bytes, filename: str) -> None:
        fs, raw = wavfile.read(io.BytesIO(data))
        fs, audio, _ = dsp.load_audio_data((fs, raw))
        with self.lock:
            self.fs = int(fs)
            self.audio = audio
            self.source_name = filename

    def record_seconds(self, duration_s: float = 5.0) -> tuple[bool, str]:
        with self.lock:
            if self.is_recording:
                return False, "Ya hay una grabación en curso"
            self.is_recording = True

        try:
            fs_rec = 44100
            n_samples = int(duration_s * fs_rec)
            rec = sd.rec(n_samples, samplerate=fs_rec, channels=1, dtype="float32")
            sd.wait()
            mono = rec[:, 0].astype(float)
            max_val = float(np.max(np.abs(mono)))
            if max_val > 0:
                mono = mono / max_val
            with self.lock:
                self.fs = fs_rec
                self.audio = mono
                self.source_name = f"Grabación ({int(duration_s)}s)"
            return True, "Grabación completada"
        except Exception as exc:  # pragma: no cover - hardware dependent
            return False, str(exc)
        finally:
            with self.lock:
                self.is_recording = False

    def get_window_at(self, pos_pct: float = 50.0, win_seconds: float = 0.06) -> tuple[int, np.ndarray, np.ndarray, float, float]:
        """Return (fs, full_audio, window_slice, duration_s, pos_s)."""
        with self.lock:
            fs = self.fs
            buf = self.audio.copy()

        n_total = len(buf)
        duration_s = n_total / fs if fs > 0 else 0.0
        if n_total == 0:
            empty = np.zeros(int(win_seconds * fs), dtype=float)
            return fs, empty, empty, 0.0, 0.0

        n_win = min(n_total, max(256, int(win_seconds * fs)))
        pos_clamped = max(0.0, min(100.0, pos_pct)) / 100.0
        max_start = max(0, n_total - n_win)
        start = int(round(pos_clamped * max_start))
        end = start + n_win
        win = buf[start:end].copy()
        pos_s = start / fs
        return fs, buf, win, duration_s, pos_s


state = AudioDemoState()


def _downsample(arr: np.ndarray, max_points: int = 420) -> list[float]:
    if len(arr) <= max_points:
        return [round(float(x), 5) for x in arr]
    idx = np.linspace(0, len(arr) - 1, max_points, dtype=int)
    return [round(float(arr[i]), 5) for i in idx]


def compute_analysis_frame(params: dict[str, Any]) -> dict[str, Any]:
    """Compute DSP payload for the selected time instant and modulation parameters."""
    f_low = float(params.get("f_low", 300))
    f_high = float(params.get("f_high", 10000))
    m_am = float(params.get("m_am", 0.8))
    kf = float(params.get("kf", 4000))
    kp = float(params.get("kp", 2.0))
    fc_vis = float(params.get("fc_vis", 10000))
    zoom_ms = float(params.get("zoom_ms", 3.0))
    pos_pct = float(params.get("pos_pct", 50.0))

    fs, full_audio, win_raw, duration_s, pos_s = state.get_window_at(pos_pct=pos_pct, win_seconds=0.06)

    # Filter active window
    win_filt = dsp.filter_voice_bandpass(win_raw, fs, f_low=f_low, f_high=f_high)
    rms = float(np.sqrt(np.mean(win_filt**2)))

    # 1. RF AM (1 MHz) over 2 ms slice
    dur_rf = 0.002
    n_rf_in = min(len(win_filt), max(32, int(dur_rf * fs)))
    rf_slice = win_filt[:n_rf_in]
    fs_rf = 20_000_000
    fc_rf = 1_000_000
    gcd_rf = int(np.gcd(fs_rf, fs))
    mod_rf = resample_poly(rf_slice, fs_rf // gcd_rf, fs // gcd_rf)
    n_rf = len(mod_rf)
    t_rf = np.linspace(0, n_rf / fs_rf, n_rf, endpoint=False)
    carrier_rf = np.cos(2 * np.pi * fc_rf * t_rf)
    s_am_rf = (1.0 + m_am * mod_rf) * carrier_rf
    env_sup = 1.0 + m_am * mod_rf
    env_inf = -(1.0 + m_am * mod_rf)
    n_5us = min(int(fs_rf * 5e-6), n_rf)

    # 2. Modulations (AM, FM, PM, ASK, FSK, PSK) on 20 ms window
    dur_vis = 0.020
    fs_vis = 200_000
    n_vis_in = min(len(win_filt), max(64, int(dur_vis * fs)))
    vis_slice = win_filt[:n_vis_in]
    gcd_vis = int(np.gcd(fs_vis, fs))
    m_vis = resample_poly(vis_slice, fs_vis // gcd_vis, fs // gcd_vis)
    n_vis = min(len(m_vis), int(dur_vis * fs_vis))
    m_t = m_vis[:n_vis]
    max_m = np.max(np.abs(m_t))
    if max_m > 0:
        m_t = m_t / max_m

    t_vis = np.linspace(0, len(m_t) / fs_vis, len(m_t), endpoint=False)
    c_t = np.cos(2 * np.pi * fc_vis * t_vis)

    s_am = (1.0 + m_am * m_t) * c_t
    m_int = np.cumsum(m_t) / fs_vis
    s_fm = np.cos(2 * np.pi * fc_vis * t_vis + 2 * np.pi * kf * m_int)
    s_pm = np.cos(2 * np.pi * fc_vis * t_vis + kp * m_t)

    # Digital (16-bit PCM stream)
    n_bits = 16
    step = max(1, len(m_t) // (n_bits // 4))
    muestras_sub = m_t[::step][: n_bits // 4]
    ptp_val = float(np.ptp(m_t)) or 1e-6
    pcm_levels = ((muestras_sub - np.min(m_t)) / (ptp_val + 1e-6) * 15).astype(int)
    bits_list = [np.binary_repr(int(np.clip(val, 0, 15)), width=4) for val in pcm_levels]
    stream_bits = np.array([int(b) for cadena in bits_list for b in cadena])
    if len(np.unique(stream_bits)) <= 1 or len(stream_bits) == 0:
        stream_bits = np.array([1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 1, 0])

    muestras_por_bit = max(1, len(m_t) // len(stream_bits))
    bits_signal = np.repeat(stream_bits, muestras_por_bit)[: len(m_t)]
    if len(bits_signal) < len(m_t):
        bits_signal = np.pad(bits_signal, (0, len(m_t) - len(bits_signal)), mode="edge")

    s_ask = bits_signal * c_t
    f1 = fc_vis
    f0 = fc_vis / 2.0
    s_fsk = np.where(bits_signal == 1, np.cos(2 * np.pi * f1 * t_vis), np.cos(2 * np.pi * f0 * t_vis))
    s_psk = np.where(bits_signal == 1, c_t, np.cos(2 * np.pi * fc_vis * t_vis + np.pi))

    n_zoom = min(len(m_t), max(40, int((zoom_ms / 1000.0) * fs_vis)))

    f_khz, p_m = dsp.compute_spectrum_normalized(m_t, fs_vis, max_f=22000)
    _, p_am = dsp.compute_spectrum_normalized(s_am, fs_vis, max_f=22000)
    _, p_fm = dsp.compute_spectrum_normalized(s_fm, fs_vis, max_f=22000)
    _, p_pm = dsp.compute_spectrum_normalized(s_pm, fs_vis, max_f=22000)
    _, p_bit = dsp.compute_spectrum_normalized(bits_signal, fs_vis, max_f=22000)
    _, p_ask = dsp.compute_spectrum_normalized(s_ask, fs_vis, max_f=22000)
    _, p_fsk = dsp.compute_spectrum_normalized(s_fsk, fs_vis, max_f=22000)
    _, p_psk = dsp.compute_spectrum_normalized(s_psk, fs_vis, max_f=22000)

    f_voice, p_voice = dsp.compute_spectrum_normalized(win_filt, fs, n_fft=4096, max_f=5000)
    peak_hz = float(f_voice[int(np.argmax(p_voice))] * 1000.0) if len(p_voice) > 0 else 0.0

    bw_voice = max(0.0, f_high - f_low)
    bw_am = 2.0 * min(f_high, 5000.0)
    bw_fm_carson = 2.0 * (kf + min(f_high, 5000.0))
    rb_bps = len(stream_bits) / dur_vis

    return {
        "meta": {
            "source": state.source_name,
            "fs": fs,
            "duration_s": round(duration_s, 2),
            "pos_s": round(pos_s, 3),
            "pos_pct": round(pos_pct, 1),
            "rms": round(rms, 4),
            "peak_hz": round(peak_hz, 1),
            "overmodulated": m_am > 1.0,
            "bw_voice_hz": round(bw_voice, 0),
            "bw_am_hz": round(bw_am, 0),
            "bw_fm_carson_hz": round(bw_fm_carson, 0),
            "rb_bps": round(rb_bps, 0),
            "bits": "".join(str(int(b)) for b in stream_bits),
        },
        "overview": {
            "wave": _downsample(full_audio, 480),
        },
        "voice": {
            "t_ms": _downsample(np.linspace(0, len(win_filt) / fs * 1000.0, len(win_filt), endpoint=False), 360),
            "raw": _downsample(win_raw, 360),
            "filt": _downsample(win_filt, 360),
            "fft_khz": _downsample(f_voice, 260),
            "fft_mag": _downsample(p_voice, 260),
        },
        "rf_am": {
            "t_ms": _downsample(t_rf * 1e3, 420),
            "signal": _downsample(s_am_rf, 420),
            "env_sup": _downsample(env_sup, 420),
            "env_inf": _downsample(env_inf, 420),
            "t_5us": _downsample(t_rf[:n_5us] * 1e6, 120),
            "carrier_5us": _downsample(carrier_rf[:n_5us], 120),
        },
        "modulations": {
            "t_zoom_ms": _downsample(t_vis[:n_zoom] * 1e3, 380),
            "m_t": _downsample(m_t[:n_zoom], 380),
            "s_am": _downsample(s_am[:n_zoom], 380),
            "s_fm": _downsample(s_fm[:n_zoom], 380),
            "s_pm": _downsample(s_pm[:n_zoom], 380),
            "bits": _downsample(bits_signal[:n_zoom], 380),
            "s_ask": _downsample(s_ask[:n_zoom], 380),
            "s_fsk": _downsample(s_fsk[:n_zoom], 380),
            "s_psk": _downsample(s_psk[:n_zoom], 380),
            "f_khz": _downsample(f_khz, 280),
            "p_m": _downsample(p_m, 280),
            "p_am": _downsample(p_am, 280),
            "p_fm": _downsample(p_fm, 280),
            "p_pm": _downsample(p_pm, 280),
            "p_bit": _downsample(p_bit, 280),
            "p_ask": _downsample(p_ask, 280),
            "p_fsk": _downsample(p_fsk, 280),
            "p_psk": _downsample(p_psk, 280),
        },
    }


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(WEB_DIR / "index.html")


@app.post("/api/analyze")
async def analyze_endpoint(payload: dict[str, Any]) -> JSONResponse:
    frame = await asyncio.to_thread(compute_analysis_frame, payload)
    return JSONResponse(frame)


@app.post("/api/source/wav-default")
async def use_default_wav() -> JSONResponse:
    if DEFAULT_WAV.exists():
        state.load_wav_path(str(DEFAULT_WAV))
    return JSONResponse({"ok": True, "source": state.source_name})


@app.post("/api/source/record")
async def record_audio(duration_s: float = 5.0) -> JSONResponse:
    ok, msg = await asyncio.to_thread(state.record_seconds, duration_s)
    return JSONResponse({"ok": ok, "message": msg, "source": state.source_name})


@app.post("/api/source/upload")
async def upload_wav(file: UploadFile = File(...)) -> JSONResponse:
    raw = await file.read()
    state.load_wav_bytes(raw, file.filename or "audio.wav")
    return JSONResponse({"ok": True, "source": state.source_name})


def _wav_response(audio: np.ndarray, fs: int) -> Response:
    buf = io.BytesIO()
    max_val = float(np.max(np.abs(audio)))
    norm = audio / max_val if max_val > 0 else audio
    audio_int16 = np.clip(norm * 32767, -32768, 32767).astype(np.int16)
    wavfile.write(buf, fs, audio_int16)
    return Response(content=buf.getvalue(), media_type="audio/wav")


@app.get("/api/audio/wav")
async def get_active_audio_wav() -> Response:
    with state.lock:
        fs = state.fs
        audio = state.audio.copy()
    return _wav_response(audio, fs)


@app.get("/api/audio/snippet")
async def get_audio_snippet(pos_pct: float = 50.0, dur_s: float = 0.5) -> Response:
    fs, _, win, _, _ = state.get_window_at(pos_pct=pos_pct, win_seconds=dur_s)
    return _wav_response(win, fs)


@app.get("/api/audio/filtered")
async def get_filtered_audio(f_low: float = 300, f_high: float = 10000) -> Response:
    with state.lock:
        fs = state.fs
        audio = state.audio.copy()
    norm = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    return _wav_response(norm, fs)


@app.get("/api/audio/am-demod")
async def get_am_demod_audio(f_low: float = 300, f_high: float = 10000, m_am: float = 0.8) -> Response:
    with state.lock:
        fs = state.fs
        audio = state.audio.copy()
    norm = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    # Ideal envelope detector: |1 + m * m(t)| - DC. Overmodulation (m > 1) rectifies negative peaks.
    env = np.abs(1.0 + m_am * norm)
    demod = env - float(np.mean(env))
    return _wav_response(demod, fs)


@app.get("/api/audio/pcm")
async def get_pcm_audio(f_low: float = 300, f_high: float = 10000, bits: int = 4) -> Response:
    with state.lock:
        fs = state.fs
        audio = state.audio.copy()
    norm = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    levels = max(2, (1 << max(1, min(8, bits))) - 1)
    ptp_val = float(np.ptp(norm)) or 1e-6
    min_val = float(np.min(norm))
    q = np.round((norm - min_val) / ptp_val * levels) / levels
    quantized = q * 2.0 - 1.0
    quantized = quantized - float(np.mean(quantized))
    return _wav_response(quantized, fs)


@app.get("/api/harmonics")
async def get_harmonics(f_low: float = 300, f_high: float = 10000, top_n: int = 10) -> JSONResponse:
    top_n = max(1, min(50, int(top_n)))
    with state.lock:
        fs = state.fs
        audio = state.audio.copy()

    norm = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    harm = dsp.analyze_harmonics(norm, fs, top_n=top_n)
    mask_5k = harm["frecuencias"] <= 5000
    fft_freqs = harm["frecuencias"][mask_5k]
    fft_mag = harm["magnitud"][mask_5k]
    max_mag = float(np.max(fft_mag)) if len(fft_mag) > 0 and np.max(fft_mag) > 0 else 1.0

    items = [
        {
            "index": i + 1,
            "freq_hz": round(float(f), 2),
            "magnitude": round(float(m), 5),
            "mag_norm": round(float(m / max_mag), 4),
            "x_pct": round(float(min(100.0, max(0.0, (f / 5000.0) * 100.0))), 2),
        }
        for i, (f, m) in enumerate(zip(harm["freq_armonicos"], harm["mag_armonicos"]))
    ]
    return JSONResponse(
        {
            "harmonics": items,
            "detected_count": len(items),
            "requested_n": top_n,
            "fft_freqs": _downsample(fft_freqs, 420),
            "fft_mag": _downsample(fft_mag, 420),
            "fs": fs,
        }
    )


@app.post("/api/harmonics/synthesize")
async def synthesize_harmonics_endpoint(payload: dict[str, Any]) -> JSONResponse:
    top_n = max(1, min(50, int(payload.get("top_n", 10))))
    selected = [int(i) for i in payload.get("selected", list(range(1, top_n + 1)))]
    delayed = [int(i) for i in payload.get("delayed", [])]
    delay_ms = float(payload.get("delay_ms", 0.0))
    ancho_hz = max(2.0, min(200.0, float(payload.get("ancho_hz", 10.0))))
    f_low = float(payload.get("f_low", 300))
    f_high = float(payload.get("f_high", 10000))

    with state.lock:
        fs = state.fs
        audio = state.audio.copy()

    norm = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    harm = dsp.analyze_harmonics(norm, fs, top_n=top_n)
    synth = dsp.synthesize_harmonics(
        selected,
        harm["picos_ordenados"],
        harm["yf"],
        harm["N"],
        fs,
        ancho_hz=ancho_hz,
        delayed_indices=delayed,
        delay_ms=delay_ms,
    )

    n_40ms = min(len(synth), int(0.040 * fs))
    t_40ms = np.linspace(0, n_40ms / fs * 1000.0, n_40ms, endpoint=False)
    return JSONResponse(
        {
            "t_ms": _downsample(t_40ms, 380),
            "orig": _downsample(norm[:n_40ms], 380),
            "synth": _downsample(synth[:n_40ms], 380),
            "selected": selected,
            "delayed": delayed,
            "delay_ms": delay_ms,
        }
    )


@app.get("/api/harmonics/wav")
async def get_synthesized_wav(
    selected: str = "1,2,3,4,5,6,7,8,9,10",
    delayed: str = "",
    delay_ms: float = 0.0,
    ancho_hz: float = 10.0,
    f_low: float = 300,
    f_high: float = 10000,
    top_n: int = 10,
) -> Response:
    top_n = max(1, min(50, int(top_n)))
    ancho_hz = max(2.0, min(200.0, float(ancho_hz)))
    sel_list = [int(x) for x in selected.split(",") if x.strip().isdigit()]
    del_list = [int(x) for x in delayed.split(",") if x.strip().isdigit()]

    with state.lock:
        fs = state.fs
        audio = state.audio.copy()

    norm = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    harm = dsp.analyze_harmonics(norm, fs, top_n=top_n)
    synth = dsp.synthesize_harmonics(
        sel_list,
        harm["picos_ordenados"],
        harm["yf"],
        harm["N"],
        fs,
        ancho_hz=ancho_hz,
        delayed_indices=del_list,
        delay_ms=delay_ms,
    )

    buf = io.BytesIO()
    audio_int16 = np.clip(synth * 32767, -32768, 32767).astype(np.int16)
    wavfile.write(buf, fs, audio_int16)
    return Response(content=buf.getvalue(), media_type="audio/wav")


app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
