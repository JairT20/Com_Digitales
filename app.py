# -*- coding: utf-8 -*-
"""Interactive Floating Window Application for Digital Communications Laboratory.

Provides audio recording (3s), filtering, analog/digital modulations,
and an interactive harmonic explorer with audio synthesis and playback.
"""

import os
import sys
import time
import threading
import numpy as np
import sounddevice as sd
import customtkinter as ctk
from tkinter import filedialog, messagebox

import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

import dsp_engine as dsp

# Set styling
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")
plt.style.use("dark_background")


class FloatingLabApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Laboratorio DSP - Modulaciones & Análisis de Voz (Punto 2)")
        self.geometry("1240x820")
        self.minsize(980, 650)

        # Default floating state
        self.is_topmost = True
        self.attributes("-topmost", True)

        # Audio state
        self.fs_audio = 44100
        self.audio_raw = None
        self.audio_norm = None
        self.current_filename = "Prueba.wav"
        self.is_recording = False
        self.harm_data = None
        self.synth_audio = None

        self._build_ui()

        # Load default audio if it exists
        if os.path.exists(self.current_filename):
            self.load_audio_file(self.current_filename)

    def _build_ui(self):
        # -------------------------------------------------------------
        # Top Header & Controls Bar
        # -------------------------------------------------------------
        self.top_frame = ctk.CTkFrame(self, corner_radius=10)
        self.top_frame.pack(fill="x", padx=12, pady=(10, 6))

        # Title & Floating toggle
        self.header_title = ctk.CTkLabel(
            self.top_frame,
            text="📡 Laboratorio de Comunicaciones Digitales",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.header_title.pack(side="left", padx=14, pady=8)

        self.float_switch = ctk.CTkSwitch(
            self.top_frame,
            text="Ventana Flotante (Always-on-Top)",
            command=self.toggle_floating,
            font=ctk.CTkFont(size=12)
        )
        self.float_switch.select()
        self.float_switch.pack(side="right", padx=14, pady=8)

        # -------------------------------------------------------------
        # Audio Control Bar
        # -------------------------------------------------------------
        self.action_bar = ctk.CTkFrame(self, corner_radius=8)
        self.action_bar.pack(fill="x", padx=12, pady=4)

        self.btn_record = ctk.CTkButton(
            self.action_bar,
            text="⏺ Grabar 3s",
            command=self.start_recording_thread,
            fg_color="#c0392b",
            hover_color="#e74c3c",
            width=130,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.btn_record.pack(side="left", padx=(10, 6), pady=8)

        self.btn_load = ctk.CTkButton(
            self.action_bar,
            text="📁 Cargar WAV",
            command=self.browse_audio_file,
            width=120
        )
        self.btn_load.pack(side="left", padx=6, pady=8)

        self.btn_play_orig = ctk.CTkButton(
            self.action_bar,
            text="▶ Escuchar Voz",
            command=self.play_original_audio,
            fg_color="#27ae60",
            hover_color="#2ecc71",
            width=130
        )
        self.btn_play_orig.pack(side="left", padx=6, pady=8)

        self.btn_stop = ctk.CTkButton(
            self.action_bar,
            text="⏹ Detener",
            command=self.stop_playback,
            fg_color="#7f8c8d",
            hover_color="#95a5a6",
            width=90
        )
        self.btn_stop.pack(side="left", padx=6, pady=8)

        self.lbl_status = ctk.CTkLabel(
            self.action_bar,
            text="Listo. Esperando audio...",
            font=ctk.CTkFont(size=12, slant="italic"),
            text_color="#bdc3c7"
        )
        self.lbl_status.pack(side="left", padx=16, pady=8)

        # -------------------------------------------------------------
        # Tab View for DSP Experiments
        # -------------------------------------------------------------
        self.tabview = ctk.CTkTabview(self, corner_radius=10)
        self.tabview.pack(fill="both", expand=True, padx=12, pady=(4, 10))

        self.tab_am = self.tabview.add("1. Filtro & AM (1 MHz)")
        self.tab_analog = self.tabview.add("2. Modulaciones Analógicas")
        self.tab_digital = self.tabview.add("3. Modulaciones Digitales")
        self.tab_harmonics = self.tabview.add("4. Síntesis de Armónicos")

        self._setup_harmonics_tab()

    def _setup_harmonics_tab(self):
        # Split into controls on left and plot on right
        self.harm_split = ctk.CTkFrame(self.tab_harmonics, fg_color="transparent")
        self.harm_split.pack(fill="both", expand=True)

        # Left control column
        self.harm_ctrl_col = ctk.CTkFrame(self.harm_split, width=320, corner_radius=8)
        self.harm_ctrl_col.pack(side="left", fill="y", padx=(6, 6), pady=6)
        self.harm_ctrl_col.pack_propagate(False)

        lbl_h_title = ctk.CTkLabel(
            self.harm_ctrl_col,
            text="Selección de 10 Armónicos",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        lbl_h_title.pack(padx=10, pady=(10, 4))

        # Quick action buttons for selection
        quick_frame = ctk.CTkFrame(self.harm_ctrl_col, fg_color="transparent")
        quick_frame.pack(fill="x", padx=8, pady=(0, 4))

        btn_all = ctk.CTkButton(
            quick_frame, text="Todos", width=65, height=24,
            command=self.select_all_harmonics, font=ctk.CTkFont(size=11)
        )
        btn_all.pack(side="left", padx=2)

        btn_none = ctk.CTkButton(
            quick_frame, text="Ninguno", width=65, height=24,
            fg_color="#7f8c8d", hover_color="#95a5a6",
            command=self.clear_all_harmonics, font=ctk.CTkFont(size=11)
        )
        btn_none.pack(side="left", padx=2)

        btn_pairs = ctk.CTkButton(
            quick_frame, text="Pares Retardo", width=95, height=24,
            fg_color="#d35400", hover_color="#e67e22",
            command=self.set_even_delays, font=ctk.CTkFont(size=11)
        )
        btn_pairs.pack(side="left", padx=2)

        # Header for columns: Armónico / Retardo
        hdr_frame = ctk.CTkFrame(self.harm_ctrl_col, fg_color="transparent")
        hdr_frame.pack(fill="x", padx=12, pady=(2, 2))
        lbl_c1 = ctk.CTkLabel(hdr_frame, text="Armónico (Activo)", font=ctk.CTkFont(size=11, weight="bold"))
        lbl_c1.pack(side="left")
        lbl_c2 = ctk.CTkLabel(hdr_frame, text="⏱️ Retardo", font=ctk.CTkFont(size=11, weight="bold"), text_color="#f39c12")
        lbl_c2.pack(side="right", padx=6)

        self.harm_checkboxes = []
        self.harm_vars = []
        self.harm_delay_vars = []
        self.harm_delay_cbs = []

        # Scrollable container for the 10 harmonics
        self.harm_scroll = ctk.CTkScrollableFrame(self.harm_ctrl_col, fg_color="transparent", height=210)
        self.harm_scroll.pack(fill="both", expand=True, padx=4, pady=2)

        # Delay Simulation Settings Frame
        delay_box = ctk.CTkFrame(self.harm_ctrl_col, corner_radius=6)
        delay_box.pack(fill="x", padx=8, pady=(4, 4))

        self.lbl_delay_val = ctk.CTkLabel(
            delay_box,
            text="Tiempo de Retardo: 3.0 ms",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#f39c12"
        )
        self.lbl_delay_val.pack(padx=8, pady=(6, 2))

        self.slider_delay = ctk.CTkSlider(
            delay_box,
            from_=0.0,
            to=30.0,
            number_of_steps=60,
            command=self._on_delay_slider_change
        )
        self.slider_delay.set(3.0)
        self.slider_delay.pack(fill="x", padx=10, pady=(2, 6))

        self.btn_synth = ctk.CTkButton(
            self.harm_ctrl_col,
            text="🔄 Sintetizar Selección",
            command=self.apply_harmonic_synthesis,
            width=200,
            fg_color="#2980b9",
            hover_color="#3498db"
        )
        self.btn_synth.pack(padx=10, pady=(4, 3))

        self.btn_play_synth = ctk.CTkButton(
            self.harm_ctrl_col,
            text="🔊 Escuchar Sintetizado",
            command=self.play_synthesized_audio,
            width=200,
            fg_color="#16a085",
            hover_color="#1abc9c"
        )
        self.btn_play_synth.pack(padx=10, pady=3)

        self.btn_save_synth = ctk.CTkButton(
            self.harm_ctrl_col,
            text="💾 Guardar Sintetizado",
            command=self.save_synthesized_audio,
            width=200,
            fg_color="#34495e",
            hover_color="#4b6584"
        )
        self.btn_save_synth.pack(padx=10, pady=(3, 6))

        # Right plot area
        self.harm_plot_frame = ctk.CTkFrame(self.harm_split, fg_color="transparent")
        self.harm_plot_frame.pack(side="right", fill="both", expand=True, padx=(6, 6), pady=6)

    def toggle_floating(self):
        self.is_topmost = self.float_switch.get() == 1
        self.attributes("-topmost", self.is_topmost)

    def start_recording_thread(self):
        if self.is_recording:
            return
        threading.Thread(target=self._record_audio_worker, daemon=True).start()

    def _record_audio_worker(self):
        self.is_recording = True
        self.btn_record.configure(state="disabled", text="⏺ Grabando...")
        self.btn_load.configure(state="disabled")

        duration = 3.0
        fs = 44100

        try:
            for s in [3, 2, 1]:
                self.lbl_status.configure(text=f"🎙️ Grabando voz... {s}s")
                time.sleep(0.3)

            rec_data = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
            sd.wait()

            audio_arr = rec_data.flatten()
            self.lbl_status.configure(text="💾 Guardando archivo Prueba.wav...")
            save_path = os.path.join(os.getcwd(), "Prueba.wav")
            dsp.save_audio_wav(save_path, audio_arr, fs)

            self.current_filename = save_path
            self.load_audio_file(save_path)
            self.lbl_status.configure(text=f"✅ Audio grabado (3s) y procesado correctamente.")
        except Exception as e:
            self.lbl_status.configure(text=f"❌ Error al grabar: {str(e)}")
            messagebox.showerror("Error de Grabación", f"No se pudo grabar audio:\n{str(e)}")
        finally:
            self.is_recording = False
            self.btn_record.configure(state="normal", text="⏺ Grabar 3s")
            self.btn_load.configure(state="normal")

    def browse_audio_file(self):
        fpath = filedialog.askopenfilename(
            title="Seleccionar archivo de voz",
            filetypes=[("Archivos WAV", "*.wav"), ("Todos los archivos", "*.*")]
        )
        if fpath:
            self.current_filename = fpath
            self.load_audio_file(fpath)

    def load_audio_file(self, path):
        try:
            self.fs_audio, self.audio_raw, self.t_audio = dsp.load_audio_data(path)
            dur = len(self.audio_raw) / self.fs_audio
            self.lbl_status.configure(text=f"Cargado: {os.path.basename(path)} ({dur:.2f} s, {self.fs_audio} Hz)")

            # Run DSP pipeline
            self.audio_norm = dsp.filter_voice_bandpass(self.audio_raw, self.fs_audio)
            self.process_and_plot_all()
        except Exception as e:
            messagebox.showerror("Error al cargar audio", f"No se pudo procesar '{path}':\n{str(e)}")

    def process_and_plot_all(self):
        if self.audio_norm is None:
            return

        # 1. AM 1 MHz
        am_data = dsp.compute_am_rf(self.audio_norm, self.fs_audio)
        self._plot_am_tab(am_data)

        # 2 & 3. Modulations
        mods = dsp.compute_all_modulations(self.audio_norm, self.fs_audio)
        self._plot_analog_tab(mods)
        self._plot_digital_tab(mods)

        # 4. Harmonics analysis (top 10)
        self.harm_data = dsp.analyze_harmonics(self.audio_norm, self.fs_audio, top_n=10)
        self._update_harmonics_ui()
        self.apply_harmonic_synthesis()

    def _plot_am_tab(self, am_data):
        for widget in self.tab_am.winfo_children():
            widget.destroy()

        fig, axs = plt.subplots(3, 1, figsize=(10, 6.5), dpi=100)
        fig.patch.set_facecolor('#1e1e1e')

        # Subplot 1
        axs[0].plot(self.t_audio, self.audio_norm, color='#3498db', linewidth=0.8)
        axs[0].set_title("1. Señal de Voz Filtrada Completa (300 Hz - 10 kHz)", color='white', fontsize=10)
        axs[0].set_ylabel("Amplitud", color='white', fontsize=9)
        axs[0].set_xlabel("Tiempo (s)", color='white', fontsize=9)
        axs[0].grid(True, alpha=0.3)

        # Subplot 2
        axs[1].plot(am_data['t_rf_5us'], am_data['portadora_5us'], color='#e67e22', marker='.', markersize=4)
        axs[1].set_title(f"2. Detalle de Portadora RF pura de {am_data['fc_rf']/1e6:.1f} MHz (Ventana 5 µs)", color='white', fontsize=10)
        axs[1].set_ylabel("Amplitud", color='white', fontsize=9)
        axs[1].set_xlabel("Tiempo (µs)", color='white', fontsize=9)
        axs[1].grid(True, alpha=0.3)

        # Subplot 3
        axs[2].plot(am_data['t_rf_ms'], am_data['s_am_rf'], color='#2ecc71', linewidth=0.6, label="Voz modulada AM")
        axs[2].plot(am_data['t_rf_ms'], am_data['envolvente_sup'], 'r--', linewidth=1.1, label="Envolvente sup.")
        axs[2].plot(am_data['t_rf_ms'], am_data['envolvente_inf'], 'r--', linewidth=1.1, label="Envolvente inf.")
        axs[2].set_title("3. Modulación AM con Portadora de 1 MHz (Ventana 2 ms)", color='white', fontsize=10)
        axs[2].set_ylabel("Amplitud", color='white', fontsize=9)
        axs[2].set_xlabel("Tiempo (ms)", color='white', fontsize=9)
        axs[2].legend(loc="upper right", fontsize=8)
        axs[2].grid(True, alpha=0.3)

        for ax in axs:
            ax.tick_params(colors='white', labelsize=8)

        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.tab_am)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def _plot_analog_tab(self, mods):
        for widget in self.tab_analog.winfo_children():
            widget.destroy()

        fig, axs = plt.subplots(4, 2, figsize=(10, 6.8), dpi=100)
        fig.patch.set_facecolor('#1e1e1e')

        t_ms = mods['t_zoom_ms']
        nz = mods['n_zoom']

        # Time Column
        axs[0, 0].plot(t_ms, mods['m_t'][:nz], color='#3498db')
        axs[0, 0].set_title("Voz Moduladora m(t)", color='white', fontsize=9)

        axs[1, 0].plot(t_ms, mods['s_am'][:nz], color='#2ecc71')
        axs[1, 0].set_title("AM (m = 0.8)", color='white', fontsize=9)

        axs[2, 0].plot(t_ms, mods['s_fm'][:nz], color='#e74c3c')
        axs[2, 0].set_title("FM (kf = 4 kHz)", color='white', fontsize=9)

        axs[3, 0].plot(t_ms, mods['s_pm'][:nz], color='#9b59b6')
        axs[3, 0].set_title("PM (kp = 2.0 rad)", color='white', fontsize=9)
        axs[3, 0].set_xlabel("Tiempo (ms)", color='white', fontsize=8)

        # Frequency Column
        f_k = mods['f_khz']
        axs[0, 1].plot(f_k, mods['p_m'], color='#3498db')
        axs[0, 1].set_title("Espectro Voz Banda Base", color='white', fontsize=9)

        axs[1, 1].plot(f_k, mods['p_am'], color='#2ecc71')
        axs[1, 1].set_title("Espectro AM (Portadora + Bandas)", color='white', fontsize=9)

        axs[2, 1].plot(f_k, mods['p_fm'], color='#e74c3c')
        axs[2, 1].set_title("Espectro FM (Regla Carson)", color='white', fontsize=9)

        axs[3, 1].plot(f_k, mods['p_pm'], color='#9b59b6')
        axs[3, 1].set_title("Espectro PM", color='white', fontsize=9)
        axs[3, 1].set_xlabel("Frecuencia (kHz)", color='white', fontsize=8)

        for ax in axs.flat:
            ax.tick_params(colors='white', labelsize=8)
            ax.grid(True, alpha=0.3)

        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.tab_analog)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def _plot_digital_tab(self, mods):
        for widget in self.tab_digital.winfo_children():
            widget.destroy()

        fig, axs = plt.subplots(4, 2, figsize=(10, 6.8), dpi=100)
        fig.patch.set_facecolor('#1e1e1e')

        t_ms = mods['t_zoom_ms']
        nz = mods['n_zoom']

        # Time Column
        axs[0, 0].step(t_ms, mods['bits_signal'][:nz], color='#f1c40f', where='post')
        axs[0, 0].set_title("Bits PCM Digitalizados", color='white', fontsize=9)
        axs[0, 0].set_ylim([-0.2, 1.2])

        axs[1, 0].plot(t_ms, mods['s_ask'][:nz], color='#e67e22')
        axs[1, 0].set_title("ASK (Amplitude Shift Keying)", color='white', fontsize=9)

        axs[2, 0].plot(t_ms, mods['s_fsk'][:nz], color='#1abc9c')
        axs[2, 0].set_title("FSK (10 kHz / 5 kHz)", color='white', fontsize=9)

        axs[3, 0].plot(t_ms, mods['s_psk'][:nz], color='#e91e63')
        axs[3, 0].set_title("PSK (Inversión 180°)", color='white', fontsize=9)
        axs[3, 0].set_xlabel("Tiempo (ms)", color='white', fontsize=8)

        # Frequency Column
        f_k = mods['f_khz']
        axs[0, 1].plot(f_k, mods['p_bit'], color='#f1c40f')
        axs[0, 1].set_title("Espectro Bits PCM (Sinc)", color='white', fontsize=9)

        axs[1, 1].plot(f_k, mods['p_ask'], color='#e67e22')
        axs[1, 1].set_title("Espectro ASK (Centrado 10 kHz)", color='white', fontsize=9)

        axs[2, 1].plot(f_k, mods['p_fsk'], color='#1abc9c')
        axs[2, 1].set_title("Espectro FSK (Dos Lóbulos)", color='white', fontsize=9)

        axs[3, 1].plot(f_k, mods['p_psk'], color='#e91e63')
        axs[3, 1].set_title("Espectro PSK", color='white', fontsize=9)
        axs[3, 1].set_xlabel("Frecuencia (kHz)", color='white', fontsize=8)

        for ax in axs.flat:
            ax.tick_params(colors='white', labelsize=8)
            ax.grid(True, alpha=0.3)

        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.tab_digital)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def _on_delay_slider_change(self, value):
        self.lbl_delay_val.configure(text=f"Tiempo de Retardo: {value:.1f} ms")
        self.apply_harmonic_synthesis()

    def select_all_harmonics(self):
        for v in self.harm_vars:
            v.set(True)
        self.apply_harmonic_synthesis()

    def clear_all_harmonics(self):
        for v in self.harm_vars:
            v.set(False)
        if len(self.harm_vars) > 0:
            self.harm_vars[0].set(True)
        self.apply_harmonic_synthesis()

    def set_even_delays(self):
        for i, d_var in enumerate(self.harm_delay_vars):
            d_var.set((i + 1) % 2 == 0)
        self.apply_harmonic_synthesis()

    def _update_harmonics_ui(self):
        for widget in self.harm_scroll.winfo_children():
            widget.destroy()
        self.harm_checkboxes.clear()
        self.harm_vars.clear()
        self.harm_delay_vars.clear()
        self.harm_delay_cbs.clear()

        if self.harm_data is None:
            return

        freqs = self.harm_data['freq_armonicos']
        mags = self.harm_data['mag_armonicos']

        # Default selection: 1, 2, 3, 4, 5
        default_sel = [1, 2, 3, 4, 5]
        default_del = [2, 4]

        for i, (f, m) in enumerate(zip(freqs, mags), 1):
            row_frame = ctk.CTkFrame(self.harm_scroll, fg_color="transparent")
            row_frame.pack(fill="x", padx=2, pady=1)

            var_sel = ctk.BooleanVar(value=(i in default_sel))
            cb_sel = ctk.CTkCheckBox(
                row_frame,
                text=f"A{i}: {f:.0f} Hz",
                variable=var_sel,
                command=self.apply_harmonic_synthesis,
                font=ctk.CTkFont(size=11),
                width=135
            )
            cb_sel.pack(side="left", padx=2)

            var_del = ctk.BooleanVar(value=(i in default_del))
            cb_del = ctk.CTkCheckBox(
                row_frame,
                text="Retardar",
                variable=var_del,
                command=self.apply_harmonic_synthesis,
                font=ctk.CTkFont(size=11),
                fg_color="#d35400",
                hover_color="#e67e22",
                width=75
            )
            cb_del.pack(side="right", padx=4)

            self.harm_checkboxes.append(cb_sel)
            self.harm_vars.append(var_sel)
            self.harm_delay_vars.append(var_del)
            self.harm_delay_cbs.append(cb_del)

    def apply_harmonic_synthesis(self):
        if self.harm_data is None:
            return

        selected_indices = [
            i + 1 for i, var in enumerate(self.harm_vars) if var.get()
        ]
        if not selected_indices:
            selected_indices = [1]

        delayed_indices = [
            i + 1 for i, (s_var, d_var) in enumerate(zip(self.harm_vars, self.harm_delay_vars))
            if s_var.get() and d_var.get()
        ]

        delay_ms = self.slider_delay.get() if hasattr(self, 'slider_delay') else 3.0

        self.synth_audio = dsp.synthesize_harmonics(
            selected_indices,
            self.harm_data['picos_ordenados'],
            self.harm_data['yf'],
            self.harm_data['N'],
            self.fs_audio,
            delayed_indices=delayed_indices,
            delay_ms=delay_ms
        )

        self._plot_harmonics_tab(selected_indices, delayed_indices, delay_ms)

    def _plot_harmonics_tab(self, selected_indices, delayed_indices, delay_ms):
        for widget in self.harm_plot_frame.winfo_children():
            widget.destroy()

        fig, axs = plt.subplots(2, 1, figsize=(8, 6), dpi=100)
        fig.patch.set_facecolor('#1e1e1e')

        freqs = self.harm_data['frecuencias']
        mag = self.harm_data['magnitud']
        f_arms = self.harm_data['freq_armonicos']
        m_arms = self.harm_data['mag_armonicos']

        # Top Plot: FFT with Peak Stems
        axs[0].plot(freqs, mag, color='#7f8c8d', alpha=0.45, label='Espectro FFT')
        
        legend_norm = False
        legend_del = False
        
        for i, (f, m) in enumerate(zip(f_arms, m_arms), 1):
            if i in selected_indices:
                if i in delayed_indices:
                    lbl = f"Retardado (+{delay_ms:.1f} ms)" if not legend_del else None
                    legend_del = True
                    axs[0].stem([f], [m], linefmt='#e67e22', markerfmt='s', basefmt=' ', label=lbl)
                else:
                    lbl = "Sin Retardo" if not legend_norm else None
                    legend_norm = True
                    axs[0].stem([f], [m], linefmt='#2ecc71', markerfmt='o', basefmt=' ', label=lbl)
            else:
                axs[0].stem([f], [m], linefmt='#4b6584', markerfmt='.', basefmt=' ')

        axs[0].set_title(f"Espectro FFT (10 Armónicos Detectados)", color='white', fontsize=10)
        axs[0].set_xlim(0, 4000)
        axs[0].set_xlabel("Frecuencia (Hz)", color='white', fontsize=8)
        axs[0].set_ylabel("Magnitud", color='white', fontsize=8)
        axs[0].grid(True, alpha=0.3)
        axs[0].legend(loc="upper right", fontsize=8)

        # Bottom Plot: Time-domain window comparison (15 ms)
        dur_win = 0.015
        n_win = int(dur_win * self.fs_audio)
        idx_0 = len(self.audio_norm) // 2
        idx_1 = idx_0 + n_win
        t_ms = np.linspace(0, dur_win * 1e3, n_win, endpoint=False)

        axs[1].plot(t_ms, self.audio_norm[idx_0:idx_1], color='#3498db', alpha=0.45, label='Voz Original')
        lbl_synth = f"Sintetizado ({len(selected_indices)} arm., {len(delayed_indices)} ret.)"
        axs[1].plot(t_ms, self.synth_audio[idx_0:idx_1], color='#e74c3c', linewidth=1.5, label=lbl_synth)

        axs[1].set_title(f"Reconstrucción Temporal (Ventana 15 ms) | Retardo aplicado: {delay_ms:.1f} ms", color='white', fontsize=10)
        axs[1].set_xlabel("Tiempo (ms)", color='white', fontsize=8)
        axs[1].set_ylabel("Amplitud", color='white', fontsize=8)
        axs[1].grid(True, alpha=0.3)
        axs[1].legend(loc="upper right", fontsize=8)

        for ax in axs:
            ax.tick_params(colors='white', labelsize=8)

        fig.tight_layout()
        canvas = FigureCanvasTkAgg(fig, master=self.harm_plot_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def play_original_audio(self):
        if self.audio_norm is not None:
            sd.stop()
            sd.play(self.audio_norm, self.fs_audio)

    def play_synthesized_audio(self):
        if self.synth_audio is not None:
            sd.stop()
            sd.play(self.synth_audio, self.fs_audio)

    def stop_playback(self):
        sd.stop()

    def save_synthesized_audio(self):
        if self.synth_audio is None:
            return
        fname = filedialog.asksaveasfilename(
            defaultextension=".wav",
            filetypes=[("Archivo WAV", "*.wav")],
            initialfile="voz_armonicos_sintetizados.wav"
        )
        if fname:
            dsp.save_audio_wav(fname, self.synth_audio, self.fs_audio)
            messagebox.showinfo("Guardado", f"Audio sintetizado guardado con éxito en:\n{fname}")


if __name__ == "__main__":
    app = FloatingLabApp()
    app.mainloop()
