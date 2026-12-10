# -*- coding: utf-8 -*-
"""Local Interactive Web Server for Digital Communications Laboratory (Lab 2).

Supports 5-second voice recording, WAV loading, and frozen-frame interactive
exploration aligned with Laboratorio 2:
  1. Transmitter & AWGN Channel (AM / FM / PM modulation)
  2. Receiver & Demodulation (FFT spectrum, recovered waveform, audible RX)
  3. Spectral Analysis & Additive Harmonic Synthesis (0 to 10 harmonics, default 5)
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
from scipy.signal import hilbert, resample_poly

import dsp_engine as dsp

BASE_DIR = Path(__file__).resolve().parent
WEB_DIR = BASE_DIR / "web"
DEFAULT_WAV = BASE_DIR / "assets" / "audio" / "Prueba.wav"
if not DEFAULT_WAV.exists():
    DEFAULT_WAV = BASE_DIR / "Prueba.wav"

app = FastAPI(title="Laboratorio 2 DSP Interactivo")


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

    def get_window_at(self, pos_pct: float = 50.0, win_seconds: float = 0.06) -> tuple[int, np.ndarray, np.ndarray, float, float, int]:
        """Return (fs, full_audio, window_slice, duration_s, pos_s, start_idx)."""
        with self.lock:
            fs = self.fs
            buf = self.audio.copy()

        n_total = len(buf)
        duration_s = n_total / fs if fs > 0 else 0.0
        if n_total == 0:
            empty = np.zeros(int(win_seconds * fs), dtype=float)
            return fs, empty, empty, 0.0, 0.0, 0

        n_win = min(n_total, max(256, int(win_seconds * fs)))
        pos_clamped = max(0.0, min(100.0, pos_pct)) / 100.0
        max_start = max(0, n_total - n_win)
        start = int(round(pos_clamped * max_start))
        end = start + n_win
        win = buf[start:end].copy()
        pos_s = start / fs
        return fs, buf, win, duration_s, pos_s, start


state = AudioDemoState()


def _downsample(arr: np.ndarray, max_points: int = 420) -> list[float]:
    if len(arr) <= max_points:
        return [round(float(x), 5) for x in arr]
    idx = np.linspace(0, len(arr) - 1, max_points, dtype=int)
    return [round(float(arr[i]), 5) for i in idx]


def _emulate_channel_and_demod(
    voice_norm: np.ndarray,
    fs: int,
    mode: str,
    m_am: float,
    kf: float,
    kp: float,
    sigma: float,
    pm_err_deg: float,
    f_low: float,
    f_high: float,
) -> np.ndarray:
    """Modulate full voice into AM/FM/PM, add AWGN noise, and demodulate at RX."""
    fs_sim = fs * 2
    fc_sim = 12000.0
    m_up = resample_poly(voice_norm, 2, 1)
    t = np.linspace(0, len(m_up) / fs_sim, len(m_up), endpoint=False)
    noise = np.random.default_rng(42).normal(0.0, sigma, len(t)) if sigma > 0 else 0.0

    if mode == "AM":
        tx = (1.0 + m_am * m_up) * np.cos(2 * np.pi * fc_sim * t)
        tx_rx = tx + noise
        dem_raw = np.abs(hilbert(tx_rx)) - 1.0
    elif mode == "FM":
        tx = np.cos(2 * np.pi * fc_sim * t + 2 * np.pi * kf * np.cumsum(m_up) / fs_sim)
        tx_rx = tx + noise
        ph = np.unwrap(np.angle(hilbert(tx_rx)))
        dem_raw = np.diff(ph, prepend=ph[0]) - (2 * np.pi * fc_sim / fs_sim)
    else:
        tx = np.cos(2 * np.pi * fc_sim * t + kp * m_up)
        tx_rx = tx + noise
        err_rad = np.deg2rad(pm_err_deg)
        dem_raw = np.angle(hilbert(tx_rx) * np.exp(-1j * (2 * np.pi * fc_sim * t + err_rad)))

    demod = dsp.filter_voice_bandpass(resample_poly(dem_raw, 1, 2), fs, f_low=f_low, f_high=f_high)
    return demod[: len(voice_norm)]


def compute_analysis_frame(params: dict[str, Any]) -> dict[str, Any]:
    """Compute TX+Channel and RX+Demodulation payload for the active instant."""
    f_low = float(params.get("f_low", 300))
    f_high = max(f_low + 300.0, float(params.get("f_high", 10000)))
    mode = str(params.get("mode", "AM")).upper()
    if mode not in ("AM", "FM", "PM"):
        mode = "AM"
    m_am = float(params.get("m_am", 0.8))
    kf = float(params.get("kf", 4000))
    kp = float(params.get("kp", 2.0))
    fc_vis = float(params.get("fc_vis", 10000))
    noise_sigma = float(params.get("noise", 0.0))
    pm_err = float(params.get("pm_err", 0.0))
    pos_pct = float(params.get("pos_pct", 50.0))

    fs, full_audio, win_raw, duration_s, pos_s, start_idx = state.get_window_at(pos_pct=pos_pct, win_seconds=0.06)

    win_filt = dsp.filter_voice_bandpass(win_raw, fs, f_low=f_low, f_high=f_high)
    rms = float(np.sqrt(np.mean(win_filt**2)))
    f_voice, p_voice = dsp.compute_spectrum_normalized(win_filt, fs, n_fft=4096, max_f=5000)
    peak_hz = float(f_voice[int(np.argmax(p_voice))] * 1000.0) if len(p_voice) > 0 else 0.0

    # Pure 1 MHz RF carrier detail (5 us)
    rf = dsp.compute_am_rf(win_filt, fs, m_am=m_am)

    # TX + Channel (20 ms, scaled 3 kHz visual carrier so internal cycles are visible)
    dur_env = 0.020
    n_env_in = min(len(win_filt), max(64, int(dur_env * fs)))
    fs_env = 60_000
    gcd_e = int(np.gcd(fs_env, fs))
    m_env = resample_poly(win_filt[:n_env_in], fs_env // gcd_e, fs // gcd_e)[: int(dur_env * fs_env)]
    max_e = float(np.max(np.abs(m_env)))
    if max_e > 0:
        m_env = m_env / max_e
    t_env_s = np.linspace(0, len(m_env) / fs_env, len(m_env), endpoint=False)
    fc_vis_tx = 3000.0
    noise_vis = np.random.default_rng(42).normal(0.0, noise_sigma, len(t_env_s)) if noise_sigma > 0 else 0.0

    if mode == "AM":
        tx_vis = (1.0 + m_am * m_env) * np.cos(2 * np.pi * fc_vis_tx * t_env_s) + noise_vis
        env_sup = 1.0 + m_am * m_env
        env_inf = -(1.0 + m_am * m_env)
    elif mode == "FM":
        tx_vis = np.cos(2 * np.pi * fc_vis_tx * t_env_s + 2 * np.pi * (kf * 0.25) * (np.cumsum(m_env) / fs_env)) + noise_vis
        env_sup = []
        env_inf = []
    else:
        tx_vis = np.cos(2 * np.pi * fc_vis_tx * t_env_s + kp * m_env) + noise_vis
        env_sup = []
        env_inf = []

    # RX Spectrum (0 - 22 kHz at fc_vis)
    fs_vis = 200_000
    n_vis_in = min(len(win_filt), max(64, int(dur_env * fs)))
    gcd_v = int(np.gcd(fs_vis, fs))
    m_vis = resample_poly(win_filt[:n_vis_in], fs_vis // gcd_v, fs // gcd_v)[: int(dur_env * fs_vis)]
    max_m = float(np.max(np.abs(m_vis)))
    if max_m > 0:
        m_vis = m_vis / max_m
    t_vis = np.linspace(0, len(m_vis) / fs_vis, len(m_vis), endpoint=False)
    c_t = np.cos(2 * np.pi * fc_vis * t_vis)

    if mode == "AM":
        s_spec = (1.0 + m_am * m_vis) * c_t
    elif mode == "FM":
        s_spec = np.cos(2 * np.pi * fc_vis * t_vis + 2 * np.pi * kf * (np.cumsum(m_vis) / fs_vis))
    else:
        s_spec = np.cos(2 * np.pi * fc_vis * t_vis + kp * m_vis)

    _, rx_spec = dsp.compute_spectrum_normalized(s_spec, fs_vis, max_f=22000)

    # RX Recovered voice (60 ms window at pos_pct)
    full_filt = dsp.filter_voice_bandpass(full_audio, fs, f_low=f_low, f_high=f_high)
    p95 = float(np.percentile(np.abs(full_filt), 95)) or 1.0
    voice_demo = np.clip(full_filt / p95, -1.0, 1.0)
    demod_full = _emulate_channel_and_demod(
        voice_demo, fs, mode, m_am, kf, kp, noise_sigma, pm_err, f_low, f_high
    )
    n_60 = len(win_filt)
    orig_60 = voice_demo[start_idx : start_idx + n_60]
    rec_60 = demod_full[start_idx : start_idx + n_60]

    bw_voice = max(0.0, f_high - f_low)
    bw_am = 2.0 * min(f_high, 5000.0)
    bw_fm_carson = 2.0 * (kf + min(f_high, 5000.0))

    return {
        "meta": {
            "source": state.source_name,
            "mode": mode,
            "fs": fs,
            "duration_s": round(duration_s, 2),
            "pos_s": round(pos_s, 3),
            "pos_pct": round(pos_pct, 1),
            "rms": round(rms, 4),
            "peak_hz": round(peak_hz, 1),
            "overmodulated": mode == "AM" and m_am > 1.0,
            "bw_voice_hz": round(bw_voice, 0),
            "bw_am_hz": round(bw_am, 0),
            "bw_fm_carson_hz": round(bw_fm_carson, 0),
        },
        "overview": {
            "wave": _downsample(full_audio, 480),
        },
        "voice": {
            "raw": _downsample(win_raw, 360),
            "filt": _downsample(win_filt, 360),
            "fft_mag": _downsample(p_voice, 260),
        },
        "tx": {
            "carrier_5us": _downsample(rf["portadora_5us"], 120),
            "signal": _downsample(tx_vis, 420),
            "env_sup": _downsample(env_sup, 420) if len(env_sup) else [],
            "env_inf": _downsample(env_inf, 420) if len(env_inf) else [],
        },
        "rx": {
            "fft_mag": _downsample(rx_spec, 280),
            "orig_60": _downsample(orig_60, 360),
            "rec_60": _downsample(rec_60, 360),
        },
    }


def _wav_response(audio: np.ndarray, fs: int) -> Response:
    buf = io.BytesIO()
    max_val = float(np.max(np.abs(audio)))
    norm = audio / max_val if max_val > 0 else audio
    audio_int16 = np.clip(norm * 32767, -32768, 32767).astype(np.int16)
    wavfile.write(buf, fs, audio_int16)
    return Response(content=buf.getvalue(), media_type="audio/wav")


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


@app.get("/api/audio/wav")
async def get_active_audio_wav() -> Response:
    with state.lock:
        fs = state.fs
        audio = state.audio.copy()
    return _wav_response(audio, fs)


@app.get("/api/audio/snippet")
async def get_audio_snippet(pos_pct: float = 50.0, dur_s: float = 0.5) -> Response:
    fs, _, win, _, _, _ = state.get_window_at(pos_pct=pos_pct, win_seconds=dur_s)
    return _wav_response(win, fs)


@app.get("/api/audio/filtered")
async def get_filtered_audio(f_low: float = 300, f_high: float = 10000) -> Response:
    with state.lock:
        fs = state.fs
        audio = state.audio.copy()
    norm = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    return _wav_response(norm, fs)


@app.get("/api/audio/demodulated")
async def get_demodulated_audio(
    mode: str = "AM",
    f_low: float = 300,
    f_high: float = 10000,
    m_am: float = 0.8,
    kf: float = 4000,
    kp: float = 2.0,
    noise: float = 0.0,
    pm_err: float = 0.0,
) -> Response:
    mode = mode.upper() if mode.upper() in ("AM", "FM", "PM") else "AM"
    with state.lock:
        fs = state.fs
        audio = state.audio.copy()
    f_high = max(f_low + 300.0, f_high)
    full_filt = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    p95 = float(np.percentile(np.abs(full_filt), 95)) or 1.0
    voice_demo = np.clip(full_filt / p95, -1.0, 1.0)
    demod = await asyncio.to_thread(
        _emulate_channel_and_demod,
        voice_demo,
        fs,
        mode,
        m_am,
        kf,
        kp,
        noise,
        pm_err,
        f_low,
        f_high,
    )
    return _wav_response(demod, fs)


@app.get("/api/harmonics")
async def get_harmonics(f_low: float = 300, f_high: float = 10000, top_n: int = 5) -> JSONResponse:
    top_n = max(0, min(10, int(top_n)))
    with state.lock:
        fs = state.fs
        audio = state.audio.copy()

    norm = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    harm = dsp.analyze_harmonics(norm, fs, top_n=max(1, top_n))
    mask_5k = harm["frecuencias"] <= 5000
    fft_freqs = harm["frecuencias"][mask_5k]
    fft_mag = harm["magnitud"][mask_5k]
    max_mag = float(np.max(fft_mag)) if len(fft_mag) > 0 and np.max(fft_mag) > 0 else 1.0

    items = []
    if top_n > 0:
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
    top_n = max(0, min(10, int(payload.get("top_n", 5))))
    selected = [int(i) for i in payload.get("selected", list(range(1, top_n + 1)))]
    delayed = [int(i) for i in payload.get("delayed", [])]
    delay_ms = float(payload.get("delay_ms", 0.0))
    ancho_hz = max(2.0, min(150.0, float(payload.get("ancho_hz", 10.0))))
    f_low = float(payload.get("f_low", 300))
    f_high = float(payload.get("f_high", 10000))

    with state.lock:
        fs = state.fs
        audio = state.audio.copy()

    norm = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    if top_n == 0 or len(selected) == 0:
        synth = np.zeros_like(norm)
    else:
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
    selected: str = "1,2,3,4,5",
    delayed: str = "",
    delay_ms: float = 0.0,
    ancho_hz: float = 10.0,
    f_low: float = 300,
    f_high: float = 10000,
    top_n: int = 5,
) -> Response:
    top_n = max(0, min(10, int(top_n)))
    ancho_hz = max(2.0, min(150.0, float(ancho_hz)))
    sel_list = [int(x) for x in selected.split(",") if x.strip().isdigit()]
    del_list = [int(x) for x in delayed.split(",") if x.strip().isdigit()]

    with state.lock:
        fs = state.fs
        audio = state.audio.copy()

    norm = dsp.filter_voice_bandpass(audio, fs, f_low=f_low, f_high=f_high)
    if top_n == 0 or len(sel_list) == 0:
        synth = np.zeros_like(norm)
    else:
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

    return _wav_response(synth, fs)


app.mount("/static", StaticFiles(directory=str(WEB_DIR)), name="static")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
