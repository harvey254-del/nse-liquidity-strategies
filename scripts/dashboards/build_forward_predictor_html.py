"""
Builds the standalone, interactive 15-Year Forward Macro Predictor Dashboard (2026 - 2041).
Output: D:\gs-quant\nse_forward_predictor.html
"""

import os
import json
import numpy as np
import pandas as pd

BASE_DIR = r"D:\gs-quant"
DATA_JSON_PATH = os.path.join(BASE_DIR, "forward_15yr_simulation.json")
HTML_OUT_PATH = os.path.join(BASE_DIR, "nse_forward_predictor.html")

with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
    sim_data = json.load(f)

# Convert simulation data to JSON string for embedding
embedded_json = json.dumps(sim_data)

html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>NSE 15-Year Macro-Quantitative Forward Predictor (2026 – 2041)</title>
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
        radial-gradient(ellipse at 15% 10%, rgba(0, 242, 254, 0.06) 0%, transparent 50%),
        radial-gradient(ellipse at 85% 90%, rgba(99, 102, 241, 0.06) 0%, transparent 50%);
    }}

    header {{
      background: rgba(14, 19, 31, 0.85);
      backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--border-subtle);
      padding: 1rem 2rem;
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
      background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%);
      color: #07090e;
      font-weight: 800;
      font-size: 1.1rem;
      padding: 0.4rem 0.8rem;
      border-radius: 8px;
      letter-spacing: 0.5px;
      box-shadow: 0 0 20px rgba(0, 242, 254, 0.3);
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
      gap: 1rem;
    }}

    .nav-btn {{
      background: rgba(255, 255, 255, 0.06);
      border: 1px solid var(--border-subtle);
      color: var(--text-main);
      padding: 0.45rem 0.9rem;
      border-radius: 8px;
      font-size: 0.85rem;
      font-family: var(--font-ui);
      font-weight: 500;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      cursor: pointer;
      transition: all 0.2s ease;
    }}

    .nav-btn:hover {{
      background: rgba(0, 242, 254, 0.15);
      border-color: var(--accent-cyan);
      color: var(--accent-cyan);
    }}

    .currency-pill {{
      display: flex;
      background: rgba(0, 0, 0, 0.4);
      border: 1px solid var(--border-subtle);
      border-radius: 8px;
      padding: 2px;
    }}

    .currency-opt {{
      padding: 0.35rem 0.75rem;
      font-size: 0.75rem;
      font-weight: 600;
      border-radius: 6px;
      cursor: pointer;
      color: var(--text-muted);
      transition: all 0.2s;
    }}

    .currency-opt.active {{
      background: var(--accent-cyan);
      color: #07090e;
    }}

    .dashboard-grid {{
      padding: 1.5rem 2rem;
      display: flex;
      flex-direction: column;
      gap: 1.5rem;
      max-width: 1750px;
      margin: 0 auto;
    }}

    /* Scenario Selector Banner */
    .scenario-bar {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 1rem;
    }}

    .scenario-tab {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 1rem 1.25rem;
      cursor: pointer;
      transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
      position: relative;
      overflow: hidden;
    }}

    .scenario-tab::before {{
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 3px;
      background: transparent;
      transition: background 0.2s;
    }}

    .scenario-tab:hover {{
      border-color: rgba(255, 255, 255, 0.2);
      transform: translateY(-2px);
    }}

    .scenario-tab.active {{
      border-color: var(--tab-color);
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
      background: rgba(20, 29, 48, 0.95);
    }}

    .scenario-tab.active::before {{
      background: var(--tab-color);
    }}

    .scenario-title {{
      font-weight: 700;
      font-size: 0.95rem;
      display: flex;
      align-items: center;
      gap: 0.5rem;
      color: var(--text-main);
    }}

    .scenario-desc {{
      font-size: 0.75rem;
      color: var(--text-muted);
      margin-top: 0.35rem;
      line-height: 1.35;
    }}

    .scenario-stat {{
      margin-top: 0.75rem;
      font-family: var(--font-mono);
      font-size: 0.8rem;
      font-weight: 700;
      color: var(--tab-color);
    }}

    /* KPI Row */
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
      opacity: 0.6;
    }}

    .kpi-label {{
      font-size: 0.75rem;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--text-muted);
      font-weight: 600;
    }}

    .kpi-val {{
      font-family: var(--font-mono);
      font-size: 1.45rem;
      font-weight: 700;
      margin: 0.4rem 0 0.2rem 0;
      color: var(--text-main);
    }}

    .kpi-sub {{
      font-size: 0.75rem;
      color: var(--text-muted);
      font-family: var(--font-mono);
    }}

    /* Main Chart Area */
    .main-stage {{
      display: grid;
      grid-template-columns: 3.2fr 1fr;
      gap: 1.25rem;
    }}

    .chart-container {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 1.25rem;
      display: flex;
      flex-direction: column;
      position: relative;
    }}

    .chart-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 0.75rem;
    }}

    .chart-title-box h3 {{
      font-size: 1.05rem;
      font-weight: 700;
    }}

    .chart-title-box p {{
      font-size: 0.75rem;
      color: var(--text-muted);
    }}

    .strategy-legend {{
      display: flex;
      gap: 0.75rem;
      flex-wrap: wrap;
    }}

    .legend-chip {{
      display: flex;
      align-items: center;
      gap: 0.4rem;
      font-size: 0.75rem;
      font-weight: 600;
      padding: 0.25rem 0.6rem;
      background: rgba(255, 255, 255, 0.05);
      border-radius: 6px;
      cursor: pointer;
      user-select: none;
      transition: all 0.2s;
    }}

    .legend-chip.inactive {{
      opacity: 0.35;
      text-decoration: line-through;
    }}

    .legend-dot {{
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

    /* Simulation Control Bar */
    .timeline-ctrl {{
      background: rgba(14, 19, 31, 0.9);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      padding: 0.75rem 1.25rem;
      margin-top: 1rem;
      display: flex;
      align-items: center;
      gap: 1.25rem;
    }}

    .ctrl-btn {{
      background: rgba(0, 242, 254, 0.12);
      border: 1px solid var(--border-glow);
      color: var(--accent-cyan);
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

    .ctrl-btn:hover {{
      background: var(--accent-cyan);
      color: #07090e;
    }}

    .slider-track {{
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
      background: var(--accent-cyan);
      box-shadow: 0 0 10px var(--accent-cyan);
      cursor: pointer;
    }}

    .current-date-badge {{
      font-family: var(--font-mono);
      font-size: 0.85rem;
      font-weight: 700;
      color: var(--accent-cyan);
      min-width: 105px;
    }}

    /* Right Side Panels */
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
      font-size: 0.85rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      color: var(--text-muted);
      margin-bottom: 0.85rem;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .mc-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.75rem;
      font-family: var(--font-mono);
    }}

    .mc-table th {{
      text-align: right;
      padding: 0.35rem 0.25rem;
      color: var(--text-muted);
      border-bottom: 1px solid var(--border-subtle);
    }}

    .mc-table th:first-child {{
      text-align: left;
    }}

    .mc-table td {{
      padding: 0.45rem 0.25rem;
      text-align: right;
      border-bottom: 1px solid rgba(255, 255, 255, 0.04);
    }}

    .mc-table td:first-child {{
      text-align: left;
      font-family: var(--font-ui);
      font-weight: 600;
    }}

    /* Crisis Event Timeline List */
    .event-item {{
      display: flex;
      align-items: flex-start;
      gap: 0.75rem;
      padding: 0.5rem 0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.04);
    }}

    .event-badge {{
      font-family: var(--font-mono);
      font-size: 0.7rem;
      font-weight: 700;
      padding: 0.2rem 0.4rem;
      border-radius: 4px;
      background: rgba(244, 63, 94, 0.15);
      color: var(--accent-rose);
      white-space: nowrap;
    }}

    .event-content {{
      font-size: 0.75rem;
      line-height: 1.35;
    }}

    .event-content strong {{
      color: var(--text-main);
      display: block;
    }}

    .event-content span {{
      color: var(--text-muted);
    }}
  </style>
</head>
<body>

  <header>
    <div class="brand-area">
      <div class="logo-badge">NSE 2041</div>
      <div class="title-group">
        <h1>15-Year Forward Predictive Alpha & Stress Simulator</h1>
        <p>Dynamic 4-State Markov Regime-Switching Model | Horizon: October 2026 – September 2041</p>
      </div>
    </div>
    <div class="nav-actions">
      <div class="currency-pill">
        <div class="currency-opt active" id="btnNominal">Nominal KES</div>
        <div class="currency-opt" id="btnReal">Real (CPI Adj)</div>
        <div class="currency-opt" id="btnUSD">USD ($)</div>
      </div>
      <a href="nse_derivatives_arena.html" class="nav-btn" style="border-color: var(--accent-emerald); color: var(--accent-emerald);">
        <span>⚡ NEXT Derivatives (2019–2026)</span>
      </a>
      <a href="nse_quant_dashboard.html" class="nav-btn">
        <span>← Historical Lab (2008–2026)</span>
      </a>
    </div>
  </header>

  <main class="dashboard-grid">

    <!-- Scenario Selector Cards -->
    <section class="scenario-bar">
      <div class="scenario-tab active" data-scenario="A_LION" style="--tab-color: #00f2fe;">
        <div class="scenario-title">🦁 Scenario A: East African Lion</div>
        <div class="scenario-desc">Tech & regional trade super-cycle; SCOM Ethiopia 45% EBITDA; T-Bills settle to 9.0%.</div>
        <div class="scenario-stat">Sovereign-Trend: KES 13.7M | SCOM: KES 11.2M</div>
      </div>

      <div class="scenario-tab" data-scenario="B_BASE" style="--tab-color: #10b981;">
        <div class="scenario-title">⚖️ Scenario B: Base Case Reality</div>
        <div class="scenario-desc">Normal 5-year election cycles (2027, 2032, 2037); 1 debt pinch; T-Bills average 11.4%.</div>
        <div class="scenario-stat">Sovereign-Trend: KES 6.84M | SCOM: KES 533K</div>
      </div>

      <div class="scenario-tab" data-scenario="C_DEBT_STAGFLATION" style="--tab-color: #f59e0b;">
        <div class="scenario-title">⚡ Scenario C: Sovereign Debt Trap</div>
        <div class="scenario-desc">Prolonged Eurobond rollover stress; T-Bills 14.5%–18.0%; equity multiple collapse.</div>
        <div class="scenario-stat">Sovereign-Trend: KES 8.17M | SCOM: KES 294</div>
      </div>

      <div class="scenario-tab" data-scenario="D_DUAL_CRISIS" style="--tab-color: #f43f5e;">
        <div class="scenario-title">🌪️ Scenario D: Dual Crisis Stress</div>
        <div class="scenario-desc">Global stagflation + severe Horn of Africa drought + contested election; KES slides.</div>
        <div class="scenario-stat">Sovereign-Trend: KES 20.2M | SCOM: KES 452</div>
      </div>
    </section>

    <!-- Top KPI Cards -->
    <section class="kpi-row">
      <div class="kpi-card" style="--card-accent: var(--accent-cyan);">
        <div class="kpi-label">Sovereign-Trend (Champion)</div>
        <div class="kpi-val" id="kpiSovTrend">KES 1,000,000</div>
        <div class="kpi-sub" id="kpiSovTrendCAGR">CAGR: 19.1% | Sharpe: 0.99</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-emerald);">
        <div class="kpi-label">Sovereign-Basket (70/30)</div>
        <div class="kpi-val" id="kpiSovBasket">KES 1,000,000</div>
        <div class="kpi-sub" id="kpiSovBasketCAGR">CAGR: 13.8% | Sharpe: 0.79</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-amber);">
        <div class="kpi-label">Kenya 91-Day T-Bills</div>
        <div class="kpi-val" id="kpiTBills">KES 1,000,000</div>
        <div class="kpi-sub" id="kpiTBillsCAGR">Zero Volatility | CAGR: 10.7%</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-purple);">
        <div class="kpi-label">Safaricom Buy & Hold</div>
        <div class="kpi-val" id="kpiScomBH">KES 1,000,000</div>
        <div class="kpi-sub" id="kpiScomBHCAGR">CAGR: 17.5% | Max DD: -78.1%</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-rose);">
        <div class="kpi-label">Macro FX & Inflation</div>
        <div class="kpi-val" id="kpiMacro">132.5 KES/$</div>
        <div class="kpi-sub" id="kpiMacroSub">Inflation: +0.0% | Normal</div>
      </div>
    </section>

    <!-- Main Chart & Sidebar -->
    <section class="main-stage">
      <div class="chart-container">
        <div class="chart-header">
          <div class="chart-title-box">
            <h3 id="chartScenarioName">Scenario A: East African Lion (Tech & Trade Boom)</h3>
            <p>15-Year Projected Equity Curves (Log Scale, Starting Capital KES 1,000,000)</p>
          </div>
          <div class="strategy-legend">
            <div class="legend-chip" data-strat="sov_trend">
              <span class="legend-dot" style="background: #00f2fe;"></span> Sovereign-Trend
            </div>
            <div class="legend-chip" data-strat="sov_basket">
              <span class="legend-dot" style="background: #10b981;"></span> Sovereign-Basket
            </div>
            <div class="legend-chip" data-strat="tbills">
              <span class="legend-dot" style="background: #f59e0b;"></span> Kenya T-Bills
            </div>
            <div class="legend-chip" data-strat="scom_bh">
              <span class="legend-dot" style="background: #c084fc;"></span> Safaricom B&H
            </div>
            <div class="legend-chip" data-strat="eqw_bh">
              <span class="legend-dot" style="background: #6366f1;"></span> Equal-Weight
            </div>
          </div>
        </div>

        <div class="canvas-wrap">
          <canvas id="forwardCanvas"></canvas>
        </div>

        <!-- Simulation Controls -->
        <div class="timeline-ctrl">
          <button class="ctrl-btn" id="btnPlay">▶ Play</button>
          <button class="ctrl-btn" id="btnReset">↺ Reset</button>
          <div class="slider-track">
            <input type="range" id="timeSlider" min="0" max="119" value="0">
            <div class="current-date-badge" id="currentDateDisplay">2026-10-01</div>
          </div>
        </div>
      </div>

      <!-- Right Column Panels -->
      <div class="side-stack">
        <!-- 1,000 Monte Carlo Quantiles -->
        <div class="panel-box">
          <h4>1,000 Monte Carlo Distribution <span>(15 Yrs)</span></h4>
          <table class="mc-table">
            <thead>
              <tr>
                <th>Strategy</th>
                <th>5th Pct</th>
                <th>Median</th>
                <th>95th Pct</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td style="color: #00f2fe;">Sov-Trend</td>
                <td>162K</td>
                <td style="color: #00f2fe; font-weight: 700;">2.13M</td>
                <td style="color: #00f2fe;">28.2M</td>
              </tr>
              <tr>
                <td style="color: #10b981;">Sov-Basket</td>
                <td>163K</td>
                <td style="color: #10b981; font-weight: 700;">2.14M</td>
                <td style="color: #10b981;">29.9M</td>
              </tr>
              <tr>
                <td style="color: #f59e0b;">T-Bills (Roll)</td>
                <td>4.96M</td>
                <td style="color: #f59e0b; font-weight: 700;">5.59M</td>
                <td>6.49M</td>
              </tr>
              <tr>
                <td style="color: #c084fc;">SCOM B&H</td>
                <td style="color: #f43f5e;">523</td>
                <td style="color: #f43f5e;">200K</td>
                <td>13.9M</td>
              </tr>
              <tr>
                <td style="color: #f43f5e;">AI Friction Bleed</td>
                <td style="color: #f43f5e;">0</td>
                <td style="color: #f43f5e;">0</td>
                <td>32</td>
              </tr>
            </tbody>
          </table>
          <div style="margin-top: 0.75rem; font-size: 0.75rem; color: var(--text-muted); line-height: 1.4;">
            <strong style="color: var(--accent-cyan);">Prob(Sov-Trend > SCOM B&H): 89.4%</strong><br>
            Prob(SCOM B&H Drawdown > 50%): <span style="color: #f43f5e;">99.6%</span>
          </div>
        </div>

        <!-- Macro Shock Timeline -->
        <div class="panel-box">
          <h4>Macro Catalysts & Stress Points</h4>
          <div class="event-item">
            <div class="event-badge">2027</div>
            <div class="event-content">
              <strong>Kenya General Election</strong>
              <span>FII capital flight; T-Bills spike to 12.5%; trend exit shelters capital.</span>
            </div>
          </div>
          <div class="event-item">
            <div class="event-badge">2030</div>
            <div class="event-content">
              <strong>Eurobond Refinancing Cliff</strong>
              <span>External debt rollover; sovereign liquidity squeeze pushes yields to 16.5%.</span>
            </div>
          </div>
          <div class="event-item">
            <div class="event-badge">2032</div>
            <div class="event-content">
              <strong>Succession Election</strong>
              <span>Pre-election equity multiple contraction; rapid post-election rally.</span>
            </div>
          </div>
          <div class="event-item">
            <div class="event-badge">2037</div>
            <div class="event-content">
              <strong>General Election & Climate Shift</strong>
              <span>Horn of Africa drought cycle; food inflation reaches 12%.</span>
            </div>
          </div>
        </div>
      </div>
    </section>

  </main>

  <script>
    // Embedded Data
    const SIM_DATA = {embedded_json};

    let currentScenario = "A_LION";
    let currentIndex = 0;
    let isPlaying = false;
    let playInterval = null;
    let currencyMode = "nominal"; // "nominal", "real", "usd"

    const activeCurves = {{
      sov_trend: true,
      sov_basket: true,
      tbills: true,
      scom_bh: true,
      eqw_bh: false
    }};

    const COLORS = {{
      sov_trend: "#00f2fe",
      sov_basket: "#10b981",
      tbills: "#f59e0b",
      scom_bh: "#c084fc",
      eqw_bh: "#6366f1"
    }};

    // DOM Elements
    const canvas = document.getElementById("forwardCanvas");
    const ctx = canvas.getContext("2d");
    const slider = document.getElementById("timeSlider");
    const dateDisplay = document.getElementById("currentDateDisplay");
    const btnPlay = document.getElementById("btnPlay");
    const btnReset = document.getElementById("btnReset");
    const chartTitle = document.getElementById("chartScenarioName");

    // KPI Elements
    const kpiSovTrend = document.getElementById("kpiSovTrend");
    const kpiSovTrendCAGR = document.getElementById("kpiSovTrendCAGR");
    const kpiSovBasket = document.getElementById("kpiSovBasket");
    const kpiSovBasketCAGR = document.getElementById("kpiSovBasketCAGR");
    const kpiTBills = document.getElementById("kpiTBills");
    const kpiTBillsCAGR = document.getElementById("kpiTBillsCAGR");
    const kpiScomBH = document.getElementById("kpiScomBH");
    const kpiScomBHCAGR = document.getElementById("kpiScomBHCAGR");
    const kpiMacro = document.getElementById("kpiMacro");
    const kpiMacroSub = document.getElementById("kpiMacroSub");

    // Currency Switcher
    const btnNominal = document.getElementById("btnNominal");
    const btnReal = document.getElementById("btnReal");
    const btnUSD = document.getElementById("btnUSD");

    function setCurrencyMode(mode) {{
      currencyMode = mode;
      btnNominal.classList.toggle("active", mode === "nominal");
      btnReal.classList.toggle("active", mode === "real");
      btnUSD.classList.toggle("active", mode === "usd");
      updateDisplay();
      drawChart();
    }}

    btnNominal.addEventListener("click", () => setCurrencyMode("nominal"));
    btnReal.addEventListener("click", () => setCurrencyMode("real"));
    btnUSD.addEventListener("click", () => setCurrencyMode("usd"));

    // Scenario Switching
    document.querySelectorAll(".scenario-tab").forEach(tab => {{
      tab.addEventListener("click", () => {{
        document.querySelectorAll(".scenario-tab").forEach(t => t.classList.remove("active"));
        tab.classList.add("active");
        currentScenario = tab.dataset.scenario;
        chartTitle.innerText = SIM_DATA.scenarios[currentScenario].name;
        updateDisplay();
        drawChart();
      }});
    }});

    // Legend Toggles
    document.querySelectorAll(".legend-chip").forEach(chip => {{
      chip.addEventListener("click", () => {{
        const strat = chip.dataset.strat;
        activeCurves[strat] = !activeCurves[strat];
        chip.classList.toggle("inactive", !activeCurves[strat]);
        drawChart();
      }});
    }});

    // Formatters
    function formatValue(valKES, stepIdx) {{
      const sc = SIM_DATA.scenarios[currentScenario];
      const usdKes = sc.usd_kes[stepIdx];
      const cpi = sc.cpi[stepIdx] / sc.cpi[0];

      if (currencyMode === "usd") {{
        const valUSD = valKES / usdKes;
        return "$" + Math.round(valUSD).toLocaleString();
      }} else if (currencyMode === "real") {{
        const realKES = valKES / cpi;
        return "KES " + Math.round(realKES).toLocaleString() + " (Real)";
      }} else {{
        return "KES " + Math.round(valKES).toLocaleString();
      }}
    }}

    // Canvas Auto Resize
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

      const sc = SIM_DATA.scenarios[currentScenario];
      const dates = sc.dates;
      const N = dates.length;

      const padLeft = 75;
      const padRight = 30;
      const padTop = 20;
      const padBottom = 45;

      // Coordinate Transforms (Log Scale)
      const minVal = 100; // Floor at KES 100 for log scale
      const maxVal = 35000000; // Ceiling KES 35M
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

      const yTicks = [1000, 10000, 100000, 1000000, 5000000, 10000000, 25000000];
      const yLabels = ["KES 1K", "KES 10K", "KES 100K", "KES 1M (Base)", "KES 5M", "KES 10M", "KES 25M"];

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
      for (let i = 0; i < N; i += 16) {{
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

      // Draw Strategy Curves up to currentIndex
      for (const [strat, active] of Object.entries(activeCurves)) {{
        if (!active || !sc.curves[strat]) continue;
        const vals = sc.curves[strat];
        ctx.strokeStyle = COLORS[strat];
        ctx.lineWidth = strat === "sov_trend" ? 3.5 : 2;
        ctx.beginPath();

        for (let i = 0; i <= currentIndex; i++) {{
          let v = vals[i];
          if (currencyMode === "real") v = v / (sc.cpi[i] / sc.cpi[0]);
          else if (currencyMode === "usd") v = (v / sc.usd_kes[i]) * 132.5; // Scale relative to initial USD
          const x = getX(i);
          const y = getY(v);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }}
        ctx.stroke();

        // End-point glow dot
        const curX = getX(currentIndex);
        let curV = vals[currentIndex];
        if (currencyMode === "real") curV = curV / (sc.cpi[currentIndex] / sc.cpi[0]);
        else if (currencyMode === "usd") curV = (curV / sc.usd_kes[currentIndex]) * 132.5;
        const curY = getY(curV);

        ctx.fillStyle = COLORS[strat];
        ctx.beginPath();
        ctx.arc(curX, curY, 4, 0, Math.PI * 2);
        ctx.fill();
      }}

      // Current Time Vertical Line
      const curX = getX(currentIndex);
      ctx.strokeStyle = "rgba(0, 242, 254, 0.7)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(curX, padTop);
      ctx.lineTo(curX, h - padBottom);
      ctx.stroke();
    }}

    // Live State & KPI Update
    function updateDisplay() {{
      const sc = SIM_DATA.scenarios[currentScenario];
      const date = sc.dates[currentIndex];
      slider.value = currentIndex;
      dateDisplay.innerText = date;

      const sovTrendVal = sc.curves.sov_trend[currentIndex];
      const sovBasketVal = sc.curves.sov_basket[currentIndex];
      const tbillsVal = sc.curves.tbills[currentIndex];
      const scomBHVal = sc.curves.scom_bh[currentIndex];
      const fx = sc.usd_kes[currentIndex];
      const infl = ((sc.cpi[currentIndex] / sc.cpi[0] - 1) * 100).toFixed(1);

      kpiSovTrend.innerText = formatValue(sovTrendVal, currentIndex);
      kpiSovTrendCAGR.innerText = `CAGR: ${{sc.stats.sov_trend.cagr}}% | Sharpe: ${{sc.stats.sov_trend.sharpe}}`;

      kpiSovBasket.innerText = formatValue(sovBasketVal, currentIndex);
      kpiSovBasketCAGR.innerText = `CAGR: ${{sc.stats.sov_basket.cagr}}% | Sharpe: ${{sc.stats.sov_basket.sharpe}}`;

      kpiTBills.innerText = formatValue(tbillsVal, currentIndex);
      kpiTBillsCAGR.innerText = `Zero Vol | CAGR: ${{sc.stats.tbills.cagr}}%`;

      kpiScomBH.innerText = formatValue(scomBHVal, currentIndex);
      kpiScomBHCAGR.innerText = `CAGR: ${{sc.stats.scom_bh.cagr}}% | Max DD: ${{sc.stats.scom_bh.max_dd}}%`;

      kpiMacro.innerText = `${{fx.toFixed(1)}} KES/$`;
      kpiMacroSub.innerText = `Inflation: +${{infl}}% | Macro Active`;
    }}

    // Playback Controls
    function togglePlay() {{
      isPlaying = !isPlaying;
      if (isPlaying) {{
        btnPlay.innerText = "⏸ Pause";
        if (currentIndex >= 119) currentIndex = 0;
        playInterval = setInterval(() => {{
          if (currentIndex < 119) {{
            currentIndex++;
            updateDisplay();
            drawChart();
          }} else {{
            togglePlay();
          }}
        }}, 80);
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

print(f"Successfully generated standalone 15-Year Forward Predictor at: {HTML_OUT_PATH}")
