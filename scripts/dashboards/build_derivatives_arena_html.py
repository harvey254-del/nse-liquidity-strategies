"""
Builds the standalone, interactive NEXT Derivatives Arena Dashboard (2019 - 2026).
Output: D:\gs-quant\nse_derivatives_arena.html
"""

import os
import json

BASE_DIR = r"D:\gs-quant"
DATA_JSON_PATH = os.path.join(BASE_DIR, "nse_derivatives_results.json")
HTML_OUT_PATH = os.path.join(BASE_DIR, "nse_derivatives_arena.html")

with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
    deriv_data = json.load(f)

embedded_json = json.dumps(deriv_data)

html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>NEXT Derivatives Arena — Quantitative Alpha Lab (2019 – 2026)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg-base: #07090e;
      --bg-surface: #0e131f;
      --bg-card: rgba(16, 23, 38, 0.75);
      --border-subtle: rgba(255, 255, 255, 0.08);
      --border-glow: rgba(0, 242, 254, 0.35);
      --accent-cyan: #00f2fe;
      --accent-emerald: #10b981;
      --accent-indigo: #6366f1;
      --accent-purple: #c084fc;
      --accent-amber: #f59e0b;
      --accent-rose: #f43f5e;
      --text-main: #f8fafc;
      --text-muted: #94a3b8;
      --font-ui: 'Outfit', sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    body {{
      background: var(--bg-base);
      color: var(--text-main);
      font-family: var(--font-ui);
      overflow-x: hidden;
      min-height: 100vh;
      background-image: 
        radial-gradient(ellipse at 85% 10%, rgba(16, 185, 129, 0.06) 0%, transparent 50%),
        radial-gradient(ellipse at 15% 90%, rgba(0, 242, 254, 0.06) 0%, transparent 50%);
    }}

    header {{
      background: rgba(14, 19, 31, 0.85);
      backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--border-subtle);
      padding: 0.9rem 2rem;
      position: sticky;
      top: 0;
      z-index: 100;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .brand-area {{
      display: flex;
      align-items: center;
      gap: 1.25rem;
    }}

    .logo-badge {{
      background: linear-gradient(135deg, #10b981 0%, #00f2fe 100%);
      color: #07090e;
      font-weight: 800;
      font-size: 1.1rem;
      padding: 0.4rem 0.8rem;
      border-radius: 8px;
      letter-spacing: 0.5px;
      box-shadow: 0 0 20px rgba(16, 185, 129, 0.3);
    }}

    .title-group h1 {{
      font-size: 1.25rem;
      font-weight: 700;
      letter-spacing: -0.02em;
    }}

    .title-group p {{
      font-size: 0.8rem;
      color: var(--text-muted);
      margin-top: 0.15rem;
    }}

    .nav-actions {{
      display: flex;
      align-items: center;
      gap: 0.75rem;
    }}

    .nav-btn {{
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid var(--border-subtle);
      color: var(--text-main);
      padding: 0.45rem 0.85rem;
      border-radius: 8px;
      font-size: 0.82rem;
      font-family: var(--font-ui);
      font-weight: 600;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 0.4rem;
      cursor: pointer;
      transition: all 0.2s ease;
    }}

    .nav-btn:hover {{
      background: rgba(0, 242, 254, 0.15);
      border-color: var(--accent-cyan);
      color: var(--accent-cyan);
    }}

    .dashboard-grid {{
      padding: 1.5rem 2rem;
      display: flex;
      flex-direction: column;
      gap: 1.5rem;
      max-width: 1750px;
      margin: 0 auto;
    }}

    /* Top KPI Row */
    .kpi-row {{
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 1rem;
    }}

    .kpi-card {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 1.1rem 1.25rem;
      position: relative;
    }}

    .kpi-card::after {{
      content: '';
      position: absolute;
      bottom: 0;
      left: 15%;
      right: 15%;
      height: 2px;
      background: var(--card-accent, var(--accent-cyan));
      opacity: 0.7;
    }}

    .kpi-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .kpi-label {{
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--text-muted);
      font-weight: 600;
    }}

    .tag-badge {{
      font-size: 0.68rem;
      font-weight: 700;
      padding: 0.15rem 0.45rem;
      border-radius: 4px;
      background: rgba(16, 185, 129, 0.15);
      color: var(--accent-emerald);
    }}

    .kpi-val {{
      font-family: var(--font-mono);
      font-size: 1.45rem;
      font-weight: 700;
      margin: 0.4rem 0 0.2rem 0;
      color: var(--text-main);
    }}

    .kpi-sub {{
      font-size: 0.72rem;
      color: var(--text-muted);
      font-family: var(--font-mono);
    }}

    /* Main Stage */
    .main-stage {{
      display: grid;
      grid-template-columns: 3.2fr 1fr;
      gap: 1.25rem;
    }}

    .chart-box {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 1.25rem;
      display: flex;
      flex-direction: column;
    }}

    .chart-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 0.75rem;
    }}

    .chart-head h3 {{
      font-size: 1.05rem;
      font-weight: 700;
    }}

    .chart-head p {{
      font-size: 0.75rem;
      color: var(--text-muted);
    }}

    .strat-toggles {{
      display: flex;
      gap: 0.6rem;
      flex-wrap: wrap;
    }}

    .chip-toggle {{
      display: flex;
      align-items: center;
      gap: 0.4rem;
      font-size: 0.72rem;
      font-weight: 600;
      padding: 0.25rem 0.6rem;
      background: rgba(255, 255, 255, 0.05);
      border: 1px solid var(--border-subtle);
      border-radius: 6px;
      cursor: pointer;
      user-select: none;
      transition: all 0.2s;
    }}

    .chip-toggle.inactive {{
      opacity: 0.35;
      text-decoration: line-through;
    }}

    .chip-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
    }}

    .canvas-wrap {{
      position: relative;
      width: 100%;
      height: 480px;
    }}

    canvas {{
      width: 100%;
      height: 100%;
      display: block;
    }}

    /* Control Bar */
    .control-strip {{
      background: rgba(14, 19, 31, 0.9);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      padding: 0.75rem 1.25rem;
      margin-top: 1rem;
      display: flex;
      align-items: center;
      gap: 1.25rem;
    }}

    .btn-ctrl {{
      background: rgba(16, 185, 129, 0.15);
      border: 1px solid var(--accent-emerald);
      color: var(--accent-emerald);
      border-radius: 8px;
      padding: 0.4rem 0.9rem;
      font-size: 0.8rem;
      font-weight: 700;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 0.4rem;
      transition: all 0.2s;
    }}

    .btn-ctrl:hover {{
      background: var(--accent-emerald);
      color: #07090e;
    }}

    .range-box {{
      flex: 1;
      display: flex;
      align-items: center;
      gap: 1rem;
    }}

    input[type=range] {{
      flex: 1;
      -webkit-appearance: none;
      background: rgba(255, 255, 255, 0.1);
      height: 6px;
      border-radius: 3px;
      outline: none;
    }}

    input[type=range]::-webkit-slider-thumb {{
      -webkit-appearance: none;
      width: 16px;
      height: 16px;
      border-radius: 50%;
      background: var(--accent-emerald);
      box-shadow: 0 0 10px var(--accent-emerald);
      cursor: pointer;
    }}

    .date-indicator {{
      font-family: var(--font-mono);
      font-size: 0.85rem;
      font-weight: 700;
      color: var(--accent-emerald);
      min-width: 105px;
    }}

    /* Right Stack */
    .side-stack {{
      display: flex;
      flex-direction: column;
      gap: 1.25rem;
    }}

    .panel-box {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 1.1rem;
    }}

    .panel-box h4 {{
      font-size: 0.82rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--text-muted);
      margin-bottom: 0.85rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .score-tbl {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.74rem;
      font-family: var(--font-mono);
    }}

    .score-tbl th {{
      text-align: right;
      padding: 0.35rem 0.25rem;
      color: var(--text-muted);
      border-bottom: 1px solid var(--border-subtle);
    }}

    .score-tbl th:first-child {{
      text-align: left;
    }}

    .score-tbl td {{
      padding: 0.45rem 0.25rem;
      text-align: right;
      border-bottom: 1px solid rgba(255, 255, 255, 0.04);
    }}

    .score-tbl td:first-child {{
      text-align: left;
      font-family: var(--font-ui);
      font-weight: 600;
    }}

    /* Derivatives Contract Specs */
    .contract-spec-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 0.6rem;
      font-size: 0.74rem;
    }}

    .spec-item {{
      background: rgba(255, 255, 255, 0.03);
      padding: 0.5rem 0.75rem;
      border-radius: 6px;
      border: 1px solid rgba(255, 255, 255, 0.05);
    }}

    .spec-item span {{
      color: var(--text-muted);
      display: block;
      font-size: 0.68rem;
    }}

    .spec-item strong {{
      color: var(--accent-cyan);
      font-family: var(--font-mono);
      font-size: 0.8rem;
    }}
  </style>
</head>
<body>

  <header>
    <div class="brand-area">
      <div class="logo-badge">NEXT 2026</div>
      <div class="title-group">
        <h1>NSE Derivatives Market (NEXT) Quantitative Arena</h1>
        <p>Single Stock Futures, Symmetrical Shorting, & Portable Alpha | July 2019 – September 2026</p>
      </div>
    </div>
    <div class="nav-actions">
      <a href="nse_quant_dashboard.html" class="nav-btn">
        <span>🏛️ Historical Lab (2008–2026)</span>
      </a>
      <a href="nse_forward_predictor.html" class="nav-btn">
        <span>🔮 15-Yr Predictor (2026–2041)</span>
      </a>
    </div>
  </header>

  <main class="dashboard-grid">

    <!-- KPI Row -->
    <section class="kpi-row">
      <div class="kpi-card" style="--card-accent: var(--accent-emerald);">
        <div class="kpi-header">
          <span class="kpi-label">NEXT Portable Alpha</span>
          <span class="tag-badge">DERIVATIVES CHAMPION</span>
        </div>
        <div class="kpi-val" id="kpiPortable">KES 1,000,000</div>
        <div class="kpi-sub" id="kpiPortableSub">Gain: +0.0% | CAGR: 21.38% | Sharpe: 1.00</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-purple);">
        <div class="kpi-header">
          <span class="kpi-label">NEXT Synthetic Put</span>
          <span class="tag-badge" style="color: var(--accent-purple); background: rgba(192, 132, 252, 0.15);">CRASH HEDGE</span>
        </div>
        <div class="kpi-val" id="kpiPut">KES 1,000,000</div>
        <div class="kpi-sub" id="kpiPutSub">Terminal: KES 2.47M | DD Cut to -41.8%</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-cyan);">
        <div class="kpi-header">
          <span class="kpi-label">Symmetrical Long/Short</span>
          <span class="tag-badge" style="color: var(--accent-cyan); background: rgba(0, 242, 254, 0.15);">PROFIT CRASHES</span>
        </div>
        <div class="kpi-val" id="kpiLS">KES 1,000,000</div>
        <div class="kpi-sub" id="kpiLSSub">Terminal: KES 1.93M | 0.18% Fee</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-amber);">
        <div class="kpi-header">
          <span class="kpi-label">Kenya 91-Day T-Bills</span>
          <span class="tag-badge" style="color: var(--accent-amber); background: rgba(245, 158, 11, 0.15);">SOVEREIGN BENCH</span>
        </div>
        <div class="kpi-val" id="kpiTBills">KES 1,000,000</div>
        <div class="kpi-sub" id="kpiTBillsSub">Terminal: KES 2.07M | Zero Volatility</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-rose);">
        <div class="kpi-header">
          <span class="kpi-label">SCOM Spot Buy & Hold</span>
          <span class="tag-badge" style="color: var(--accent-rose); background: rgba(244, 63, 94, 0.15);">-74% DRAWDOWN</span>
        </div>
        <div class="kpi-val" id="kpiSpot">KES 1,000,000</div>
        <div class="kpi-sub" id="kpiSpotSub">Terminal: KES 1.27M | Destroyed by Bear</div>
      </div>
    </section>

    <!-- Main Stage -->
    <section class="main-stage">
      <div class="chart-box">
        <div class="chart-head">
          <div>
            <h3>NEXT Equity Curves & The 2021–2024 Bear Market Defense</h3>
            <p>1,804 Trading Days (July 2019 to September 2026) | Starting Capital: KES 1,000,000</p>
          </div>
          <div class="strat-toggles">
            <div class="chip-toggle" data-strat="next_portable">
              <span class="chip-dot" style="background: #10b981;"></span> Portable Alpha
            </div>
            <div class="chip-toggle" data-strat="next_protected">
              <span class="chip-dot" style="background: #c084fc;"></span> Synthetic Put
            </div>
            <div class="chip-toggle" data-strat="next_ls_trend">
              <span class="chip-dot" style="background: #00f2fe;"></span> Long/Short
            </div>
            <div class="chip-toggle" data-strat="kenya_tbills">
              <span class="chip-dot" style="background: #f59e0b;"></span> 91-Day T-Bills
            </div>
            <div class="chip-toggle" data-strat="spot_sovereign_trend">
              <span class="chip-dot" style="background: #6366f1;"></span> Spot Sov-Trend
            </div>
            <div class="chip-toggle" data-strat="scom_spot_bh">
              <span class="chip-dot" style="background: #f43f5e;"></span> Spot B&H
            </div>
          </div>
        </div>

        <div class="canvas-wrap">
          <canvas id="derivCanvas"></canvas>
        </div>

        <div class="control-strip">
          <button class="btn-ctrl" id="btnPlay">▶ Play</button>
          <button class="btn-ctrl" id="btnReset">↺ Reset</button>
          <div class="range-box">
            <input type="range" id="timeSlider" min="0" max="149" value="0">
            <div class="date-indicator" id="currentDateDisplay">2019-07-01</div>
          </div>
        </div>
      </div>

      <!-- Right Column -->
      <div class="side-stack">
        <!-- Scoreboard Table -->
        <div class="panel-box">
          <h4>NEXT Scoreboard (2019 – 2026)</h4>
          <table class="score-tbl">
            <thead>
              <tr>
                <th>Strategy</th>
                <th>CAGR</th>
                <th>Sharpe</th>
                <th>Max DD</th>
                <th>Terminal</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td style="color: #10b981;">Portable Alpha</td>
                <td>21.38%</td>
                <td style="color: #10b981; font-weight: 700;">1.00</td>
                <td>-29.6%</td>
                <td style="color: #10b981; font-weight: 700;">3.99M</td>
              </tr>
              <tr>
                <td style="color: #c084fc;">Synthetic Put</td>
                <td>13.46%</td>
                <td>0.70</td>
                <td>-41.8%</td>
                <td>2.47M</td>
              </tr>
              <tr>
                <td style="color: #f59e0b;">91-D T-Bills</td>
                <td>10.69%</td>
                <td>51.0</td>
                <td>0.0%</td>
                <td>2.07M</td>
              </tr>
              <tr>
                <td style="color: #00f2fe;">Long/Short</td>
                <td>9.62%</td>
                <td>0.47</td>
                <td>-46.1%</td>
                <td>1.93M</td>
              </tr>
              <tr>
                <td style="color: #6366f1;">Spot Sov-Trend</td>
                <td>6.65%</td>
                <td>0.40</td>
                <td>-43.9%</td>
                <td>1.57M</td>
              </tr>
              <tr>
                <td style="color: #f43f5e;">Spot B&H</td>
                <td>3.56%</td>
                <td>0.26</td>
                <td style="color: #f43f5e; font-weight: 700;">-74.1%</td>
                <td>1.27M</td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- Contract Specifications & Margin Mechanics -->
        <div class="panel-box">
          <h4>NEXT Contract Architecture</h4>
          <div class="contract-spec-grid">
            <div class="spec-item">
              <span>Lot Size</span>
              <strong>1,000 Shares</strong>
            </div>
            <div class="spec-item">
              <span>Initial Margin</span>
              <strong>15.0% (~KES 5.4K)</strong>
            </div>
            <div class="spec-item">
              <span>Futures Fee</span>
              <strong>0.18% (vs 1.6% Spot)</strong>
            </div>
            <div class="spec-item">
              <span>Settlement</span>
              <strong>Cash (VWAP Expiry)</strong>
            </div>
          </div>
          <div style="margin-top: 0.85rem; font-size: 0.72rem; color: var(--text-muted); line-height: 1.45;">
            <strong style="color: var(--accent-emerald);">The Portable Alpha Secret:</strong><br>
            By posting only 15% margin for 100% equity exposure, the remaining 85% cash collateral earns <strong>10%–16% in Kenya T-Bills</strong>, generating <strong>+KES 2.42M</strong> in excess alpha over spot investing.
          </div>
        </div>
      </div>
    </section>

  </main>

  <script>
    const DATA = {embedded_json};
    let currentIndex = 0;
    let isPlaying = false;
    let playInterval = null;

    const activeStrategies = {{
      next_portable: true,
      next_protected: true,
      next_ls_trend: false,
      kenya_tbills: true,
      spot_sovereign_trend: false,
      scom_spot_bh: true
    }};

    // DOM Elements
    const canvas = document.getElementById("derivCanvas");
    const ctx = canvas.getContext("2d");
    const slider = document.getElementById("timeSlider");
    const dateDisplay = document.getElementById("currentDateDisplay");
    const btnPlay = document.getElementById("btnPlay");
    const btnReset = document.getElementById("btnReset");

    // KPI Elements
    const kpiPortable = document.getElementById("kpiPortable");
    const kpiPortableSub = document.getElementById("kpiPortableSub");
    const kpiPut = document.getElementById("kpiPut");
    const kpiPutSub = document.getElementById("kpiPutSub");
    const kpiLS = document.getElementById("kpiLS");
    const kpiLSSub = document.getElementById("kpiLSSub");
    const kpiTBills = document.getElementById("kpiTBills");
    const kpiTBillsSub = document.getElementById("kpiTBillsSub");
    const kpiSpot = document.getElementById("kpiSpot");
    const kpiSpotSub = document.getElementById("kpiSpotSub");

    function formatKES(val) {{
      return "KES " + Math.round(val).toLocaleString();
    }}

    // Toggle Chips
    document.querySelectorAll(".chip-toggle").forEach(chip => {{
      chip.addEventListener("click", () => {{
        const strat = chip.dataset.strat;
        activeStrategies[strat] = !activeStrategies[strat];
        chip.classList.toggle("inactive", !activeStrategies[strat]);
        drawChart();
      }});
    }});

    // Auto Canvas Resize
    function resizeCanvas() {{
      const rect = canvas.getBoundingClientRect();
      canvas.width = rect.width * window.devicePixelRatio;
      canvas.height = rect.height * window.devicePixelRatio;
      ctx.scale(window.devicePixelRatio, window.devicePixelRatio);
      drawChart();
    }}
    window.addEventListener("resize", resizeCanvas);

    // Draw Log-Scale Canvas Chart
    function drawChart() {{
      const rect = canvas.getBoundingClientRect();
      const w = rect.width;
      const h = rect.height;
      ctx.clearRect(0, 0, w, h);

      const dates = DATA.timeline;
      const N = dates.length;

      const padLeft = 70;
      const padRight = 30;
      const padTop = 20;
      const padBottom = 45;

      const minVal = 500000;
      const maxVal = 4500000;
      const logMin = Math.log10(minVal);
      const logMax = Math.log10(maxVal);

      function getX(i) {{
        return padLeft + (i / (N - 1)) * (w - padLeft - padRight);
      }}

      function getY(v) {{
        const clamped = Math.max(minVal, Math.min(maxVal, v));
        const norm = (Math.log10(clamped) - logMin) / (logMax - logMin);
        return h - padBottom - norm * (h - padTop - padBottom);
      }}

      // Background Grid Lines
      ctx.font = "10px 'JetBrains Mono', monospace";
      ctx.textAlign = "right";
      ctx.fillStyle = "#64748b";
      ctx.strokeStyle = "rgba(255, 255, 255, 0.05)";
      ctx.lineWidth = 1;

      const yTicks = [600000, 800000, 1000000, 1500000, 2000000, 3000000, 4000000];
      const yLabels = ["KES 600K", "KES 800K", "KES 1M (Base)", "KES 1.5M", "KES 2.0M", "KES 3.0M", "KES 4.0M"];

      yTicks.forEach((tick, idx) => {{
        const y = getY(tick);
        ctx.beginPath();
        ctx.moveTo(padLeft, y);
        ctx.lineTo(w - padRight, y);
        ctx.stroke();
        ctx.fillText(yLabels[idx], padLeft - 10, y + 3);
      }});

      // Timeline Year Markers
      ctx.textAlign = "center";
      for (let i = 0; i < N; i += 21) {{
        const x = getX(i);
        const yr = dates[i].substring(0, 4);
        ctx.beginPath();
        ctx.moveTo(x, padTop);
        ctx.lineTo(x, h - padBottom);
        ctx.stroke();
        ctx.fillText(yr, x, h - padBottom + 20);
      }}

      // Baseline starting capital KES 1M dashed line
      const base1MY = getY(1000000);
      ctx.strokeStyle = "rgba(255, 255, 255, 0.25)";
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.moveTo(padLeft, base1MY);
      ctx.lineTo(w - padRight, base1MY);
      ctx.stroke();
      ctx.setLineDash([]);

      // Draw Curves up to currentIndex
      for (const [key, strat] of Object.entries(DATA.strategies)) {{
        if (!activeStrategies[key]) continue;
        const vals = strat.values;
        ctx.strokeStyle = strat.color;
        ctx.lineWidth = key === "next_portable" ? 3.5 : 2;
        ctx.beginPath();

        for (let i = 0; i <= currentIndex; i++) {{
          const x = getX(i);
          const y = getY(vals[i]);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }}
        ctx.stroke();

        // Glow end-point dot
        const endX = getX(currentIndex);
        const endY = getY(vals[currentIndex]);
        ctx.fillStyle = strat.color;
        ctx.beginPath();
        ctx.arc(endX, endY, 4, 0, Math.PI * 2);
        ctx.fill();
      }}

      // Current Time Vertical Marker Line
      const curX = getX(currentIndex);
      ctx.strokeStyle = "rgba(16, 185, 129, 0.7)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(curX, padTop);
      ctx.lineTo(curX, h - padBottom);
      ctx.stroke();
    }}

    // Update Display State
    function updateDisplay() {{
      const date = DATA.timeline[currentIndex];
      slider.value = currentIndex;
      dateDisplay.innerText = date;

      const pVal = DATA.strategies.next_portable.values[currentIndex];
      const putVal = DATA.strategies.next_protected.values[currentIndex];
      const lsVal = DATA.strategies.next_ls_trend.values[currentIndex];
      const tbVal = DATA.strategies.kenya_tbills.values[currentIndex];
      const spVal = DATA.strategies.scom_spot_bh.values[currentIndex];

      kpiPortable.innerText = formatKES(pVal);
      const pGain = ((pVal / 1000000 - 1) * 100).toFixed(1);
      kpiPortableSub.innerText = `Gain: ${{pGain >= 0 ? '+' : ''}}${{pGain}}% | CAGR: 21.38% | Sharpe: 1.00`;

      kpiPut.innerText = formatKES(putVal);
      const putGain = ((putVal / 1000000 - 1) * 100).toFixed(1);
      kpiPutSub.innerText = `Gain: ${{putGain >= 0 ? '+' : ''}}${{putGain}}% | Max DD: -41.8%`;

      kpiLS.innerText = formatKES(lsVal);
      const lsGain = ((lsVal / 1000000 - 1) * 100).toFixed(1);
      kpiLSSub.innerText = `Gain: ${{lsGain >= 0 ? '+' : ''}}${{lsGain}}% | Short SCOM Crash`;

      kpiTBills.innerText = formatKES(tbVal);
      kpiTBillsSub.innerText = `Terminal: ${{formatKES(tbVal)}} | Zero Vol Baseline`;

      kpiSpot.innerText = formatKES(spVal);
      const spGain = ((spVal / 1000000 - 1) * 100).toFixed(1);
      kpiSpotSub.innerText = `Gain: ${{spGain >= 0 ? '+' : ''}}${{spGain}}% | Suffered -74% Drop`;
    }}

    // Playback Controls
    function togglePlay() {{
      isPlaying = !isPlaying;
      if (isPlaying) {{
        btnPlay.innerText = "⏸ Pause";
        if (currentIndex >= 149) currentIndex = 0;
        playInterval = setInterval(() => {{
          if (currentIndex < 149) {{
            currentIndex++;
            updateDisplay();
            drawChart();
          }} else {{
            togglePlay();
          }}
        }}, 65);
      }} else {{
        btnPlay.innerText = "▶ Play";
        clearInterval(playInterval);
      }}
    }}

    btnPlay.addEventListener("click", togglePlay);
    btnReset.addEventListener("click", () => {{
      if (isPlaying) togglePlay();
      currentIndex = 0;
      updateDisplay();
      drawChart();
    }});

    slider.addEventListener("input", (e) => {{
      if (isPlaying) togglePlay();
      currentIndex = parseInt(e.target.value);
      updateDisplay();
      drawChart();
    }});

    // Initialize
    resizeCanvas();
    updateDisplay();
  </script>
</body>
</html>
'''

with open(HTML_OUT_PATH, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Successfully generated standalone NEXT Derivatives Arena at: {HTML_OUT_PATH}")
