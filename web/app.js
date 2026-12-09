(() => {
  const params = {
    f_low: 300,
    f_high: 10000,
    m_am: 0.8,
    kf: 4000,
    kp: 2.0,
    fc_vis: 10000,
    zoom_ms: 3.0,
    pos_pct: 50.0,
  };

  let activeTab = "am";
  let latestFrame = null;
  let harmData = null;
  let pendingFetch = false;
  let queuedFetch = false;

  const $ = (id) => document.getElementById(id);

  // ---------------------------------------------------------------------------
  // Canvas Flat Plotter (Dark Gray Grid + Crisp White / Gray Curves)
  // ---------------------------------------------------------------------------
  function drawSeries(canvasId, seriesList, options = {}) {
    const canvas = $(canvasId);
    if (!canvas) return;

    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(260, Math.floor(rect.width));
    const h = Math.max(60, Math.floor(rect.height));

    if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
      canvas.width = w * dpr;
      canvas.height = h * dpr;
    }

    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    // Flat dark background
    ctx.fillStyle = "#141414";
    ctx.fillRect(0, 0, w, h);

    // Flat basic grid texture
    ctx.strokeStyle = "#242424";
    ctx.lineWidth = 1;
    const cols = options.gridCols || 8;
    const rows = options.gridRows || 4;
    for (let i = 1; i < cols; i++) {
      const x = Math.round((w / cols) * i) + 0.5;
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, h);
      ctx.stroke();
    }
    for (let j = 1; j < rows; j++) {
      const y = Math.round((h / rows) * j) + 0.5;
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(w, y);
      ctx.stroke();
    }

    if (!options.unipolar) {
      ctx.strokeStyle = "#363636";
      ctx.beginPath();
      ctx.moveTo(0, Math.round(h / 2) + 0.5);
      ctx.lineTo(w, Math.round(h / 2) + 0.5);
      ctx.stroke();
    }

    let yMin = options.yMin !== undefined ? options.yMin : -1.1;
    let yMax = options.yMax !== undefined ? options.yMax : 1.1;

    const padX = 8;
    const padY = 8;
    const plotW = w - padX * 2;
    const plotH = h - padY * 2;

    for (const s of seriesList) {
      const arr = s.data;
      if (!arr || arr.length < 2) continue;

      ctx.save();
      ctx.strokeStyle = s.color || "#ffffff";
      ctx.lineWidth = s.width || 1.5;
      if (s.dashed) ctx.setLineDash([5, 4]);

      ctx.beginPath();
      for (let i = 0; i < arr.length; i++) {
        const x = padX + (i / (arr.length - 1)) * plotW;
        const normY = (arr[i] - yMin) / (yMax - yMin || 1);
        const y = padY + (1 - Math.max(0, Math.min(1, normY))) * plotH;
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.restore();
    }

    if (options.cursorPct !== undefined) {
      const cx = Math.round(padX + (options.cursorPct / 100) * plotW) + 0.5;
      ctx.strokeStyle = "#ffffff";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(cx, 0);
      ctx.lineTo(cx, h);
      ctx.stroke();
    }

    if (options.markers && options.markers.length > 0) {
      ctx.font = '10px "Roboto Mono", monospace';
      for (const mk of options.markers) {
        const mx = padX + (mk.xPct / 100) * plotW;
        const normY = (mk.y - yMin) / (yMax - yMin || 1);
        const my = padY + (1 - Math.max(0, Math.min(1, normY))) * plotH;
        ctx.fillStyle = mk.active ? "#ffffff" : "#6e6e6e";
        ctx.fillRect(mx - 2.5, my - 2.5, 5, 5);
        if (mk.active) {
          ctx.fillText(mk.label, mx + 4, Math.max(12, my - 4));
        }
      }
    }

    if (options.xLabel) {
      ctx.fillStyle = "#8a8a8a";
      ctx.font = '11px "Roboto Mono", monospace';
      ctx.fillText(options.xLabel, w - ctx.measureText(options.xLabel).width - 8, h - 6);
    }
  }

  // ---------------------------------------------------------------------------
  // Dynamic Explanation Panel
  // ---------------------------------------------------------------------------
  function updateExplanation(meta) {
    const titleEl = $("exp-title");
    const bodyEl = $("exp-body");
    const formEl = $("exp-formula");
    const bwEl = $("exp-bw");

    if (activeTab === "am") {
      titleEl.textContent = "Filtrado Pasabanda y Modulación AM (1 MHz)";
      if (meta && meta.overmodulated) {
        bodyEl.textContent =
          "ATENCIÓN: Con m > 1.0 ocurre sobremodulación. La envolvente se invierte y cruza por cero, generando distorsión en la detección de envolvente.";
      } else {
        bodyEl.textContent =
          "El filtro Butterworth de orden 4 aísla la voz entre f_low y f_high. Con m ≤ 1.0, la envolvente de la portadora RF sigue fielmente a la voz sin inversión de fase.";
      }
      formEl.textContent = `s_AM(t) = [1 + ${params.m_am.toFixed(2)} · m(t)] · cos(2π · 1 MHz · t)`;
      bwEl.textContent = `B_voz = ${(params.f_high - params.f_low).toFixed(0)} Hz | B_AM ≈ ${meta ? meta.bw_am_hz : 2 * params.f_high} Hz`;
    } else if (activeTab === "analog") {
      titleEl.textContent = "Comparativa Analógica: AM vs. FM vs. PM";
      bodyEl.textContent =
        "AM varía la amplitud; FM varía la frecuencia según la integral de la voz (mayor inmunidad al ruido); PM varía la fase directamente con la amplitud instantánea.";
      formEl.textContent = `FM: Δf = ${params.kf} Hz | PM: kp = ${params.kp.toFixed(2)} rad | fc = ${(params.fc_vis / 1000).toFixed(1)} kHz`;
      bwEl.textContent = `Carson FM: B ≈ ${meta ? meta.bw_fm_carson_hz : 2 * (params.kf + 5000)} Hz`;
    } else if (activeTab === "digital") {
      titleEl.textContent = "Modulaciones Digitales sobre Trama PCM";
      bodyEl.textContent =
        "La ventana de voz se cuantiza en 16 bits PCM. ASK enciende/apaga la portadora; FSK alterna entre f_c y f_c/2; BPSK invierte 180° la fase en cada cambio de bit.";
      formEl.textContent = `ASK: d(t)cos(ωt) | FSK: f1=${(params.fc_vis / 1000).toFixed(1)}kHz, f0=${(params.fc_vis / 2000).toFixed(1)}kHz | PSK: ±cos(ωt)`;
      bwEl.textContent = `Rb = ${meta ? meta.rb_bps : 800} bps | B_min ≈ ${meta ? meta.rb_bps * 2 : 1600} Hz`;
    } else if (activeTab === "harmonics") {
      titleEl.textContent = "Análisis FFT y Síntesis Aditiva de Fourier";
      bodyEl.textContent =
        "La FFT descompone la voz en sus 10 armónicos principales. Al activar subconjuntos y aplicar retardo a los pares, podés escuchar cómo cambia el timbre y la fase.";
      formEl.textContent = "s_rec(t) = Σ A_k · cos(2π f_k t + φ_k - ω_k τ)";
      bwEl.textContent = `Top 10 picos en [0 – 5000 Hz]`;
    }
  }

  function playAudioUrl(url) {
    const audioEl = $("voice-audio");
    audioEl.src = url;
    audioEl.play();
  }

  function updateSidebarFocus() {
    document.querySelectorAll(".control-group[data-tabs]").forEach((group) => {
      const allowed = group.dataset.tabs.split(",");
      if (allowed.includes(activeTab)) {
        group.classList.remove("dimmed");
      } else {
        group.classList.add("dimmed");
      }
    });
  }

  // ---------------------------------------------------------------------------
  // Render Frozen Demo Frame
  // ---------------------------------------------------------------------------
  function renderFrame(frame) {
    latestFrame = frame;
    const { meta, overview, voice, rf_am, modulations } = frame;

    $("stat-source").textContent = meta.source;
    $("stat-pos").textContent = `${meta.pos_s.toFixed(2)} s / ${meta.duration_s.toFixed(2)} s`;
    $("stat-rms").textContent = meta.rms.toFixed(4);
    $("stat-peak").textContent = `${meta.peak_hz.toFixed(0)} Hz`;
    $("stat-bw-voice").textContent = `${meta.bw_voice_hz.toFixed(0)} Hz`;
    $("lbl-filtered-range").textContent = `Pasabanda activo: ${params.f_low} Hz – ${params.f_high} Hz`;
    $("lbl-am-demod").textContent = meta.overmodulated
      ? `Detección de envolvente |1 + m·m(t)| (m = ${params.m_am.toFixed(2)} — DISTORSIÓN)`
      : `Detección de envolvente |1 + m·m(t)| (m = ${params.m_am.toFixed(2)})`;

    if (meta.overmodulated) {
      $("badge-overmod").classList.remove("hidden");
    } else {
      $("badge-overmod").classList.add("hidden");
    }

    drawSeries(
      "cv-overview",
      [{ data: overview.wave, color: "#9a9a9a", width: 1.0 }],
      { gridCols: 10, gridRows: 2, cursorPct: params.pos_pct, xLabel: `${meta.duration_s.toFixed(1)} s` }
    );

    updateExplanation(meta);

    if (activeTab === "am") {
      drawSeries("cv-voice-time", [
        { data: voice.raw, color: "#8e8e93", width: 1.0 },
        { data: voice.filt, color: "#4ade80", width: 1.6 },
      ], { xLabel: "60 ms" });

      drawSeries("cv-voice-fft", [
        { data: voice.fft_mag, color: "#facc15", width: 1.6 },
      ], { unipolar: true, yMin: 0, yMax: 1.08, xLabel: "0 - 5 kHz" });

      drawSeries("cv-rf-carrier", [
        { data: rf_am.carrier_5us, color: "#f59e0b", width: 1.6 },
      ], { xLabel: "5 µs" });

      const envMax = Math.max(1.2, 1.0 + params.m_am + 0.15);
      drawSeries("cv-rf-am", [
        { data: rf_am.signal, color: "#fb7185", width: 1.0 },
        { data: rf_am.env_sup, color: "#ffffff", width: 1.5, dashed: true },
        { data: rf_am.env_inf, color: "#ffffff", width: 1.5, dashed: true },
      ], { yMin: -envMax, yMax: envMax, xLabel: "2 ms" });
    } else if (activeTab === "analog") {
      const envMax = Math.max(1.2, 1.0 + params.m_am + 0.15);
      drawSeries("cv-am-time", [
        { data: modulations.s_am, color: "#fb7185", width: 1.4 },
        { data: modulations.m_t, color: "#4ade80", width: 1.2, dashed: true },
      ], { yMin: -envMax, yMax: envMax, xLabel: `${params.zoom_ms} ms` });

      drawSeries("cv-am-fft", [
        { data: modulations.p_am, color: "#fb7185", width: 1.6 },
      ], { unipolar: true, yMin: 0, yMax: 1.08, xLabel: "0 - 22 kHz" });

      drawSeries("cv-fm-time", [
        { data: modulations.s_fm, color: "#2dd4bf", width: 1.4 },
      ], { xLabel: `${params.zoom_ms} ms` });

      drawSeries("cv-fm-fft", [
        { data: modulations.p_fm, color: "#2dd4bf", width: 1.6 },
      ], { unipolar: true, yMin: 0, yMax: 1.08, xLabel: "0 - 22 kHz" });

      drawSeries("cv-pm-time", [
        { data: modulations.s_pm, color: "#c084fc", width: 1.4 },
      ], { xLabel: `${params.zoom_ms} ms` });

      drawSeries("cv-pm-fft", [
        { data: modulations.p_pm, color: "#c084fc", width: 1.6 },
      ], { unipolar: true, yMin: 0, yMax: 1.08, xLabel: "0 - 22 kHz" });
    } else if (activeTab === "digital") {
      $("digital-bits").textContent = meta.bits;

      drawSeries("cv-ask-time", [
        { data: modulations.bits, color: "#facc15", width: 1.2, dashed: true },
        { data: modulations.s_ask, color: "#fb923c", width: 1.4 },
      ], { xLabel: `${params.zoom_ms} ms` });

      drawSeries("cv-ask-fft", [
        { data: modulations.p_ask, color: "#fb923c", width: 1.6 },
      ], { unipolar: true, yMin: 0, yMax: 1.08, xLabel: "0 - 22 kHz" });

      drawSeries("cv-fsk-time", [
        { data: modulations.bits, color: "#facc15", width: 1.2, dashed: true },
        { data: modulations.s_fsk, color: "#4ade80", width: 1.4 },
      ], { xLabel: `${params.zoom_ms} ms` });

      drawSeries("cv-fsk-fft", [
        { data: modulations.p_fsk, color: "#4ade80", width: 1.6 },
      ], { unipolar: true, yMin: 0, yMax: 1.08, xLabel: "0 - 22 kHz" });

      drawSeries("cv-psk-time", [
        { data: modulations.bits, color: "#facc15", width: 1.2, dashed: true },
        { data: modulations.s_psk, color: "#e879f9", width: 1.4 },
      ], { xLabel: `${params.zoom_ms} ms` });

      drawSeries("cv-psk-fft", [
        { data: modulations.p_psk, color: "#e879f9", width: 1.6 },
      ], { unipolar: true, yMin: 0, yMax: 1.08, xLabel: "0 - 22 kHz" });
    }
  }

  async function requestAnalysis() {
    if (pendingFetch) {
      queuedFetch = true;
      return;
    }
    pendingFetch = true;
    try {
      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(params),
      });
      const frame = await res.json();
      renderFrame(frame);
    } finally {
      pendingFetch = false;
      if (queuedFetch) {
        queuedFetch = false;
        requestAnalysis();
      }
    }
  }

  // ---------------------------------------------------------------------------
  // Sliders Binding
  // ---------------------------------------------------------------------------
  const sliders = [
    ["sl-flow", "val-flow", "f_low", (v) => `${v} Hz`],
    ["sl-fhigh", "val-fhigh", "f_high", (v) => `${v} Hz`],
    ["sl-mam", "val-mam", "m_am", (v) => Number(v).toFixed(2)],
    ["sl-kf", "val-kf", "kf", (v) => `${v} Hz`],
    ["sl-kp", "val-kp", "kp", (v) => `${Number(v).toFixed(2)} rad`],
    ["sl-fc", "val-fc", "fc_vis", (v) => `${(Number(v) / 1000).toFixed(1)} kHz`],
    ["sl-zoom", "val-zoom", "zoom_ms", (v) => `${Number(v).toFixed(1)} ms`],
    ["sl-pos", "val-pos-pct", "pos_pct", (v) => `${Number(v).toFixed(0)}%`],
  ];

  for (const [id, valId, key, fmt] of sliders) {
    $(id).addEventListener("input", (e) => {
      const val = parseFloat(e.target.value);
      params[key] = val;
      if (key === "f_low" && params.f_low >= params.f_high - 200) {
        params.f_high = Math.min(15000, params.f_low + 500);
        $("sl-fhigh").value = params.f_high;
        $("val-fhigh").textContent = `${params.f_high} Hz`;
      }
      $(valId).textContent = fmt(val);
      requestAnalysis();
    });
  }

  // ---------------------------------------------------------------------------
  // Tabs & Source Controls
  // ---------------------------------------------------------------------------
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-content").forEach((c) => c.classList.remove("active"));
      btn.classList.add("active");
      activeTab = btn.dataset.tab;
      $(`tab-${activeTab}`).classList.add("active");
      updateSidebarFocus();
      if (latestFrame) renderFrame(latestFrame);
      if (activeTab === "harmonics" && !harmData) {
        loadHarmonics();
      }
    });
  });

  $("btn-src-wav").addEventListener("click", async () => {
    await fetch("/api/source/wav-default", { method: "POST" });
    $("btn-src-wav").classList.add("btn-active");
    $("btn-src-rec").classList.remove("btn-active");
    harmData = null;
    await requestAnalysis();
    if (activeTab === "harmonics") loadHarmonics();
  });

  $("btn-src-rec").addEventListener("click", async () => {
    const btn = $("btn-src-rec");
    btn.disabled = true;
    let sec = 5;
    btn.textContent = `Grabando (${sec}s)...`;
    const timer = setInterval(() => {
      sec -= 1;
      if (sec > 0) btn.textContent = `Grabando (${sec}s)...`;
    }, 1000);

    try {
      const res = await fetch("/api/source/record?duration_s=5", { method: "POST" });
      const data = await res.json();
      if (data.ok) {
        $("btn-src-rec").classList.add("btn-active");
        $("btn-src-wav").classList.remove("btn-active");
        harmData = null;
        await requestAnalysis();
        if (activeTab === "harmonics") loadHarmonics();
      } else {
        alert(`No se pudo grabar: ${data.message}`);
      }
    } finally {
      clearInterval(timer);
      btn.disabled = false;
      btn.textContent = "Grabar 5s";
    }
  });

  $("input-wav").addEventListener("change", async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("file", file);
    await fetch("/api/source/upload", { method: "POST", body: fd });
    $("btn-src-wav").classList.remove("btn-active");
    $("btn-src-rec").classList.remove("btn-active");
    harmData = null;
    await requestAnalysis();
    if (activeTab === "harmonics") loadHarmonics();
  });

  $("btn-play-voice").addEventListener("click", () => {
    playAudioUrl(`/api/audio/wav?t=${Date.now()}`);
  });

  $("btn-play-snippet").addEventListener("click", () => {
    playAudioUrl(`/api/audio/snippet?pos_pct=${params.pos_pct}&dur_s=0.5&t=${Date.now()}`);
  });

  $("btn-play-filtered").addEventListener("click", () => {
    playAudioUrl(`/api/audio/filtered?f_low=${params.f_low}&f_high=${params.f_high}&t=${Date.now()}`);
  });

  $("btn-play-am-demod").addEventListener("click", () => {
    playAudioUrl(`/api/audio/am-demod?f_low=${params.f_low}&f_high=${params.f_high}&m_am=${params.m_am}&t=${Date.now()}`);
  });

  $("btn-play-pcm").addEventListener("click", () => {
    playAudioUrl(`/api/audio/pcm?f_low=${params.f_low}&f_high=${params.f_high}&bits=4&t=${Date.now()}`);
  });

  // ---------------------------------------------------------------------------
  // Harmonics Explorer
  // ---------------------------------------------------------------------------
  function drawHarmonicsFFT(selectedSet) {
    if (!harmData) return;
    const maxMag = Math.max(...harmData.fft_mag, 0.001);
    const normMag = harmData.fft_mag.map((v) => v / maxMag);
    const markers = harmData.harmonics.map((h) => ({
      xPct: h.x_pct,
      y: h.mag_norm,
      label: `H${h.index}`,
      active: selectedSet.has(h.index),
    }));
    drawSeries("cv-harm-fft", [{ data: normMag, color: "#facc15", width: 1.6 }], {
      unipolar: true,
      yMin: 0,
      yMax: 1.08,
      xLabel: "0 - 5 kHz",
      markers,
    });
  }

  function updateHarmonicsSummary(selected) {
    if (!harmData) return;
    const total = harmData.detected_count;
    const freqs = harmData.harmonics.map((h) => h.freq_hz);
    const rangeStr = freqs.length > 0 ? ` | Rango: ${Math.min(...freqs).toFixed(0)} Hz – ${Math.max(...freqs).toFixed(0)} Hz` : "";
    $("harm-summary-text").textContent = `Armónicos detectados: ${total} (pedidos: ${harmData.requested_n}) | Activos para síntesis: ${selected.length} / ${total}${rangeStr}`;
  }

  async function loadHarmonics() {
    const topN = parseInt($("sl-harm-n").value, 10) || 10;
    const res = await fetch(`/api/harmonics?f_low=${params.f_low}&f_high=${params.f_high}&top_n=${topN}`);
    harmData = await res.json();

    const container = $("harmonics-checks");
    container.innerHTML = "";
    for (const h of harmData.harmonics) {
      const item = document.createElement("div");
      item.className = "harm-item";
      item.innerHTML = `
        <label>
          <input type="checkbox" class="harm-cb" value="${h.index}" checked />
          <span>H${h.index}</span>
        </label>
        <span class="harm-freq">${h.freq_hz.toFixed(0)} Hz</span>
      `;
      container.appendChild(item);
    }

    container.querySelectorAll(".harm-cb").forEach((cb) => {
      cb.addEventListener("change", synthesizeHarmonics);
    });

    await synthesizeHarmonics();
  }

  function getSelectedHarmonics() {
    return Array.from(document.querySelectorAll(".harm-cb:checked")).map((el) => Number(el.value));
  }

  async function synthesizeHarmonics() {
    const topN = parseInt($("sl-harm-n").value, 10) || 10;
    const anchoHz = parseFloat($("sl-ancho-hz").value) || 10;
    const selected = getSelectedHarmonics();
    const delayMs = parseFloat($("sl-delay").value);
    const delayed = delayMs > 0 ? selected.filter((i) => i % 2 === 0) : [];

    updateHarmonicsSummary(selected);
    drawHarmonicsFFT(new Set(selected));

    const res = await fetch("/api/harmonics/synthesize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        selected,
        delayed,
        delay_ms: delayMs,
        ancho_hz: anchoHz,
        f_low: params.f_low,
        f_high: params.f_high,
        top_n: topN,
      }),
    });
    const data = await res.json();
    drawSeries("cv-harm-time", [
      { data: data.orig, color: "#8e8e93", width: 1.1 },
      { data: data.synth, color: "#4ade80", width: 1.6 },
    ], { xLabel: "40 ms" });
  }

  $("btn-harm-refresh").addEventListener("click", loadHarmonics);
  $("sl-harm-n").addEventListener("input", (e) => {
    $("val-harm-n").textContent = e.target.value;
    loadHarmonics();
  });
  $("btn-harm-all").addEventListener("click", () => {
    document.querySelectorAll(".harm-cb").forEach((cb) => (cb.checked = true));
    synthesizeHarmonics();
  });
  $("btn-harm-none").addEventListener("click", () => {
    document.querySelectorAll(".harm-cb").forEach((cb) => (cb.checked = false));
    synthesizeHarmonics();
  });
  $("btn-harm-135").addEventListener("click", () => {
    document.querySelectorAll(".harm-cb").forEach((cb) => {
      cb.checked = [1, 3, 5].includes(Number(cb.value));
    });
    synthesizeHarmonics();
  });
  $("sl-delay").addEventListener("input", (e) => {
    $("val-delay").textContent = `${Number(e.target.value).toFixed(1)} ms`;
    synthesizeHarmonics();
  });
  $("sl-ancho-hz").addEventListener("input", (e) => {
    $("val-ancho-hz").textContent = `${e.target.value} Hz`;
    synthesizeHarmonics();
  });
  $("btn-harm-play").addEventListener("click", () => {
    const topN = parseInt($("sl-harm-n").value, 10) || 10;
    const anchoHz = parseFloat($("sl-ancho-hz").value) || 10;
    const selected = getSelectedHarmonics().join(",");
    const delayMs = parseFloat($("sl-delay").value);
    const delayed = delayMs > 0 ? getSelectedHarmonics().filter((i) => i % 2 === 0).join(",") : "";
    const url = `/api/harmonics/wav?selected=${encodeURIComponent(selected)}&delayed=${encodeURIComponent(delayed)}&delay_ms=${delayMs}&ancho_hz=${anchoHz}&f_low=${params.f_low}&f_high=${params.f_high}&top_n=${topN}&t=${Date.now()}`;
    const audioEl = $("harm-audio");
    audioEl.src = url;
    audioEl.play();
  });

  updateSidebarFocus();
  requestAnalysis();
})();
