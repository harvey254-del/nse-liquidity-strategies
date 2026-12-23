"""
Builds the complete standalone interactive NSE Quant Lab Dashboard.
Embeds dashboard_data.json directly so it works offline via file:/// with 0 dependencies.
"""

import os
import json

BASE_DIR = r"D:\gs-quant"
DATA_JSON_PATH = os.path.join(BASE_DIR, "dashboard_data.json")
HTML_OUT_PATH = os.path.join(BASE_DIR, "nse_quant_dashboard.html")

with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
    json_data = f.read()

html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>NSE Quantitative Alpha & Backtesting Command Center</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Outfit:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg-base: #080b11;
      --bg-surface: #0f1623;
      --bg-card: rgba(19, 28, 45, 0.7);
      --border-subtle: rgba(255, 255, 255, 0.08);
      --border-glow: rgba(0, 242, 254, 0.3);
      --accent-cyan: #00f2fe;
      --accent-emerald: #10b981;
      --accent-indigo: #6366f1;
      --accent-purple: #c084fc;
      --accent-amber: #f59e0b;
      --accent-rose: #f43f5e;
      --text-main: #f1f5f9;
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
      display: flex;
      flex-direction: column;
      background-image: 
        radial-gradient(circle at 15% 10%, rgba(99, 102, 241, 0.12) 0%, transparent 40%),
        radial-gradient(circle at 85% 85%, rgba(0, 242, 254, 0.08) 0%, transparent 45%);
    }}

    header {{
      padding: 16px 28px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid var(--border-subtle);
      background: rgba(15, 22, 35, 0.85);
      backdrop-filter: blur(16px);
      position: sticky;
      top: 0;
      z-index: 100;
    }}

    .brand-block {{
      display: flex;
      align-items: center;
      gap: 14px;
    }}

    .logo-badge {{
      width: 42px;
      height: 42px;
      border-radius: 12px;
      background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%);
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 0 20px rgba(0, 242, 254, 0.4);
      font-weight: 800;
      color: #050b14;
      font-size: 20px;
    }}

    .brand-text h1 {{
      font-size: 20px;
      font-weight: 700;
      letter-spacing: -0.5px;
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .live-tag {{
      font-size: 11px;
      font-weight: 600;
      padding: 2px 8px;
      border-radius: 20px;
      background: rgba(16, 185, 129, 0.15);
      color: var(--accent-emerald);
      border: 1px solid rgba(16, 185, 129, 0.3);
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}

    .live-dot {{
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--accent-emerald);
      box-shadow: 0 0 8px var(--accent-emerald);
      animation: pulse 1.8s infinite;
    }}

    @keyframes pulse {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.4; transform: scale(0.85); }}
    }}

    .brand-text p {{
      font-size: 13px;
      color: var(--text-muted);
    }}

    /* PLAYBACK CONTROLLER BAR */
    .controls-panel {{
      display: flex;
      align-items: center;
      gap: 16px;
      background: rgba(25, 36, 56, 0.6);
      padding: 8px 18px;
      border-radius: 16px;
      border: 1px solid var(--border-subtle);
    }}

    .btn {{
      background: #1e293b;
      color: var(--text-main);
      border: 1px solid var(--border-subtle);
      padding: 8px 14px;
      border-radius: 10px;
      font-family: var(--font-ui);
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
    }}

    .btn:hover {{
      background: #2d3b52;
      border-color: rgba(255, 255, 255, 0.2);
      transform: translateY(-1px);
    }}

    .btn-primary {{
      background: linear-gradient(135deg, #00f2fe 0%, #0284c7 100%);
      color: #030a16;
      border: none;
      box-shadow: 0 4px 14px rgba(0, 242, 254, 0.3);
    }}

    .btn-primary:hover {{
      background: linear-gradient(135deg, #38bdf8 0%, #0369a1 100%);
      box-shadow: 0 6px 20px rgba(0, 242, 254, 0.5);
    }}

    .speed-pills {{
      display: flex;
      gap: 4px;
      background: #0f172a;
      padding: 3px;
      border-radius: 8px;
      border: 1px solid var(--border-subtle);
    }}

    .speed-btn {{
      background: transparent;
      border: none;
      color: var(--text-muted);
      font-family: var(--font-mono);
      font-size: 12px;
      padding: 4px 10px;
      border-radius: 6px;
      cursor: pointer;
      font-weight: 600;
      transition: all 0.15s ease;
    }}

    .speed-btn.active {{
      background: #0284c7;
      color: #fff;
      box-shadow: 0 0 10px rgba(2, 132, 199, 0.5);
    }}

    .scrubber-container {{
      display: flex;
      align-items: center;
      gap: 12px;
      min-width: 240px;
    }}

    .scrubber-slider {{
      flex: 1;
      accent-color: var(--accent-cyan);
      cursor: pointer;
      height: 6px;
    }}

    .date-display {{
      font-family: var(--font-mono);
      font-size: 13px;
      font-weight: 600;
      color: var(--accent-cyan);
      min-width: 95px;
      text-align: right;
    }}

    /* MAIN LAYOUT */
    main {{
      padding: 24px 28px;
      display: flex;
      flex-direction: column;
      gap: 22px;
      flex: 1;
    }}

    /* KPI METRIC CARDS */
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 16px;
    }}

    .kpi-card {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 16px;
      padding: 18px 20px;
      backdrop-filter: blur(12px);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
      overflow: hidden;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }}

    .kpi-card:hover {{
      transform: translateY(-2px);
      border-color: rgba(255, 255, 255, 0.18);
    }}

    .kpi-card::before {{
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 3px;
      background: var(--card-accent, var(--accent-cyan));
    }}

    .kpi-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
    }}

    .kpi-label {{
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      color: var(--text-muted);
      font-weight: 600;
    }}

    .kpi-value {{
      font-family: var(--font-mono);
      font-size: 26px;
      font-weight: 700;
      color: var(--text-main);
      margin-bottom: 4px;
    }}

    .kpi-subtext {{
      font-size: 12px;
      color: var(--text-muted);
      display: flex;
      align-items: center;
      gap: 6px;
    }}

    .tag-positive {{ color: var(--accent-emerald); font-weight: 600; }}
    .tag-negative {{ color: var(--accent-rose); font-weight: 600; }}

    /* CHARTS SPLIT SECTION */
    .chart-section {{
      display: grid;
      grid-template-columns: 2.8fr 1fr;
      gap: 20px;
    }}

    .panel-box {{
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 18px;
      padding: 22px;
      backdrop-filter: blur(12px);
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}

    .panel-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .panel-title {{
      font-size: 16px;
      font-weight: 700;
      letter-spacing: -0.3px;
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .canvas-container {{
      position: relative;
      width: 100%;
      height: 480px;
      background: rgba(10, 15, 26, 0.7);
      border-radius: 12px;
      border: 1px solid rgba(255, 255, 255, 0.05);
      overflow: hidden;
    }}

    canvas {{
      display: block;
      width: 100%;
      height: 100%;
    }}

    /* STRATEGY TOGGLE PILLS */
    .strat-toggles {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      padding-top: 4px;
    }}

    .toggle-chip {{
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 6px 14px;
      background: rgba(255, 255, 255, 0.04);
      border: 1px solid var(--border-subtle);
      border-radius: 24px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      user-select: none;
      transition: all 0.2s ease;
    }}

    .toggle-chip:hover {{
      background: rgba(255, 255, 255, 0.08);
    }}

    .toggle-chip.active {{
      background: rgba(255, 255, 255, 0.1);
      border-color: var(--chip-color, var(--accent-cyan));
      box-shadow: 0 0 12px rgba(var(--chip-rgb), 0.25);
    }}

    .chip-dot {{
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--chip-color, var(--accent-cyan));
    }}

    /* LIVE FEED & TRADE TICKER */
    .feed-container {{
      display: flex;
      flex-direction: column;
      gap: 10px;
      height: 480px;
      overflow-y: auto;
      padding-right: 4px;
    }}

    .feed-container::-webkit-scrollbar {{
      width: 5px;
    }}
    .feed-container::-webkit-scrollbar-thumb {{
      background: rgba(255, 255, 255, 0.15);
      border-radius: 4px;
    }}

    .trade-item {{
      background: rgba(15, 23, 42, 0.85);
      border: 1px solid var(--border-subtle);
      border-left: 3px solid var(--accent-cyan);
      border-radius: 10px;
      padding: 12px 14px;
      display: flex;
      flex-direction: column;
      gap: 6px;
      font-size: 12px;
      transition: all 0.2s ease;
    }}

    .trade-item.win {{ border-left-color: var(--accent-emerald); }}
    .trade-item.drain {{ border-left-color: var(--accent-rose); }}
    .trade-item.shelter {{ border-left-color: var(--accent-purple); }}

    .trade-item-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .trade-ticker {{
      font-family: var(--font-mono);
      font-weight: 700;
      color: var(--text-main);
      font-size: 13px;
    }}

    .trade-badge {{
      font-size: 10px;
      font-weight: 700;
      padding: 2px 6px;
      border-radius: 6px;
      background: rgba(255, 255, 255, 0.08);
      font-family: var(--font-mono);
    }}

    .trade-desc {{
      color: var(--text-muted);
      font-size: 11px;
      line-height: 1.4;
    }}

    /* SCOREBOARD TABLE */
    .scoreboard-table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      text-align: left;
    }}

    .scoreboard-table th {{
      color: var(--text-muted);
      font-weight: 600;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.8px;
      padding: 10px 14px;
      border-bottom: 1px solid var(--border-subtle);
    }}

    .scoreboard-table td {{
      padding: 12px 14px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.04);
      font-family: var(--font-mono);
      font-size: 13px;
    }}

    .scoreboard-table tr:hover td {{
      background: rgba(255, 255, 255, 0.03);
    }}

    .strat-cell {{
      font-family: var(--font-ui) !important;
      font-weight: 600;
      color: var(--text-main);
      display: flex;
      align-items: center;
      gap: 10px;
    }}

    .terminal-val {{
      font-weight: 700;
      color: var(--accent-cyan);
    }}

    /* BOTTOM ROW: LIQUIDITY CHASM & FRICTION LAB */
    .bottom-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }}

    .bar-row {{
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 10px;
      font-size: 12px;
    }}

    .bar-name {{
      width: 60px;
      font-family: var(--font-mono);
      font-weight: 700;
    }}

    .bar-track {{
      flex: 1;
      height: 10px;
      background: rgba(255, 255, 255, 0.05);
      border-radius: 6px;
      overflow: hidden;
    }}

    .bar-fill {{
      height: 100%;
      border-radius: 6px;
      background: linear-gradient(90deg, #00f2fe, #38bdf8);
      transition: width 0.5s ease;
    }}

    .bar-val {{
      width: 90px;
      font-family: var(--font-mono);
      color: var(--text-muted);
      text-align: right;
    }}

    /* FRICTION SANDBOX CONTROLLER */
    .sandbox-box {{
      display: flex;
      flex-direction: column;
      gap: 16px;
    }}

    .slider-group {{
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}

    .slider-label {{
      display: flex;
      justify-content: space-between;
      font-size: 13px;
      color: var(--text-muted);
    }}

    .slider-val-highlight {{
      font-family: var(--font-mono);
      font-weight: 700;
      color: var(--accent-cyan);
    }}

    /* TICKER TAPE BAR */
    .ticker-tape {{
      background: rgba(10, 14, 22, 0.95);
      border-top: 1px solid var(--border-subtle);
      padding: 10px 28px;
      display: flex;
      gap: 36px;
      overflow-x: auto;
      font-family: var(--font-mono);
      font-size: 13px;
    }}

    .tape-item {{
      display: flex;
      align-items: center;
      gap: 10px;
      white-space: nowrap;
    }}

    .tape-sym {{
      font-weight: 700;
      color: var(--text-main);
    }}

    .tape-price {{
      color: var(--accent-cyan);
      font-weight: 600;
    }}

    .tape-vol {{
      font-size: 11px;
      color: var(--text-muted);
    }}
  </style>
</head>
<body>

  <!-- HEADER -->
  <header>
    <div class="brand-block">
      <div class="logo-badge">α</div>
      <div class="brand-text">
        <h1>NSE Quant Lab — Alpha Command Center <span class="live-tag"><span class="live-dot"></span>20-YR BACKTEST REPLAY</span></h1>
        <p>Frontier Market Quantitative Laboratory | Nairobi Securities Exchange (2008–2026)</p>
      </div>
    </div>

    <!-- CONTROLS -->
    <div class="controls-panel">
      <button id="btnPlayPause" class="btn btn-primary">
        <span id="playIcon">▶</span> <span id="playLabel">Play</span>
      </button>
      <button id="btnReset" class="btn">⏮ Start</button>
      <button id="btnEnd" class="btn">⏭ End</button>

      <div class="speed-pills">
        <button class="speed-btn" data-speed="1">1x</button>
        <button class="speed-btn active" data-speed="5">5x</button>
        <button class="speed-btn" data-speed="25">25x</button>
        <button class="speed-btn" data-speed="100">Max</button>
      </div>

      <div class="scrubber-container">
        <input type="range" id="timelineSlider" class="scrubber-slider" min="0" max="1113" value="0">
        <div id="currentDateDisplay" class="date-display">2008-11-13</div>
      </div>

      <a href="nse_derivatives_arena.html" class="btn" style="background: rgba(16, 185, 129, 0.15); border: 1px solid var(--accent-emerald); color: var(--accent-emerald); text-decoration: none; font-weight: 700; white-space: nowrap;">
        ⚡ NEXT Derivatives (2019–2026) →
      </a>
      <a href="nse_forward_predictor.html" class="btn" style="background: rgba(0, 242, 254, 0.15); border: 1px solid var(--accent-cyan); color: var(--accent-cyan); text-decoration: none; font-weight: 700; white-space: nowrap;">
        🔮 15-Yr Predictor (2026–2041) →
      </a>
    </div>
  </header>

  <!-- MAIN BODY -->
  <main>
    <!-- KPI CARDS -->
    <div class="kpi-grid">
      <div class="kpi-card" style="--card-accent: var(--accent-cyan);">
        <div class="kpi-header">
          <span class="kpi-label">Current Timeline & Regime</span>
          <span id="kpiRegimeBadge" class="live-tag" style="background: rgba(0, 242, 254, 0.15); color: #00f2fe; border-color: rgba(0, 242, 254, 0.3);">
            Market Initialization
          </span>
        </div>
        <div id="kpiCurrentDate" class="kpi-value">2008-11-13</div>
        <div class="kpi-subtext">Step <span id="kpiStep">0</span> of 1,114 | 18.2 Years Total</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-cyan);">
        <div class="kpi-header">
          <span class="kpi-label">Sovereign-Trend (SCOM + T-Bills)</span>
          <span class="tag-positive" style="color: #00f2fe;">NEW CHAMPION: KES 20.1M</span>
        </div>
        <div id="kpiSovTrendEquity" class="kpi-value">KES 1,000,000</div>
        <div class="kpi-subtext" id="kpiSovTrendGain">Gain: +0.0% | Sharpe: 1.01 | CAGR: 18.03%</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-emerald);">
        <div class="kpi-header">
          <span class="kpi-label">Sovereign-Basket (70/30 + T-Bills)</span>
          <span class="tag-positive">Best Risk-Adj: Sharpe 1.16</span>
        </div>
        <div id="kpiSovBasketEquity" class="kpi-value">KES 1,000,000</div>
        <div class="kpi-subtext" id="kpiSovBasketGain">Gain: +0.0% | Max DD: -32.2%</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-amber);">
        <div class="kpi-header">
          <span class="kpi-label">Kenya 91-Day T-Bills</span>
          <span class="tag-positive" style="color: var(--accent-amber);">9.15% p.a. Zero Vol</span>
        </div>
        <div id="kpiTBillEquity" class="kpi-value">KES 1,000,000</div>
        <div class="kpi-subtext" id="kpiTBillGain">Terminal: KES 4.84M | Crash Shelter</div>
      </div>

      <div class="kpi-card" style="--card-accent: var(--accent-rose);">
        <div class="kpi-header">
          <span class="kpi-label">Trend SCOM (0% Cash Baseline)</span>
          <span class="tag-positive" style="color: #6366f1;">KES 11.9M (Cash Earns 0%)</span>
        </div>
        <div id="kpiTrendEquity" class="kpi-value">KES 1,000,000</div>
        <div class="kpi-subtext" id="kpiTrendGain">Sovereign-Trend adds +69% more wealth!</div>
      </div>
    </div>

    <!-- MAIN CHART & TRADE FEED -->
    <div class="chart-section">
      <div class="panel-box">
        <div class="panel-header">
          <div class="panel-title">
            <span>📈 Multi-Strategy Equity Growth Curves (Log Scale, Net of 1.6% Friction)</span>
          </div>
          <div style="font-size: 12px; color: var(--text-muted); font-family: var(--font-mono);">
            Initial Capital: KES 1,000,000
          </div>
        </div>

        <div class="canvas-container">
          <canvas id="mainChart"></canvas>
        </div>

        <!-- STRATEGY TOGGLES -->
        <div class="strat-toggles" id="stratToggles">
          <!-- Dynamically populated -->
        </div>
      </div>

      <!-- LIVE TRADE FEED -->
      <div class="panel-box">
        <div class="panel-header">
          <div class="panel-title">⚡ Trade & Signal Feed</div>
          <span class="live-tag">REAL TIME</span>
        </div>
        <div class="feed-container" id="tradeFeed">
          <!-- Dynamically populated as time advances -->
        </div>
      </div>
    </div>

    <!-- BOTTOM ROW: SCOREBOARD & LIQUIDITY MATRIX -->
    <div class="bottom-grid">
      <!-- SCOREBOARD -->
      <div class="panel-box">
        <div class="panel-header">
          <div class="panel-title">🏆 20-Year Grand Strategy Scoreboard (Empirical Ranking)</div>
        </div>
        <table class="scoreboard-table">
          <thead>
            <tr>
              <th>Strategy</th>
              <th>CAGR</th>
              <th>Sharpe</th>
              <th>Max DD</th>
              <th>Terminal (1M KES)</th>
            </tr>
          </thead>
          <tbody id="scoreboardBody">
            <!-- Dynamically populated -->
          </tbody>
        </table>
      </div>

      <!-- LIQUIDITY & FRICTION SANDBOX -->
      <div class="panel-box sandbox-box">
        <div class="panel-header">
          <div class="panel-title">💧 Amihud Illiquidity & Zero-Volume Days</div>
          <span style="font-size: 12px; color: var(--text-muted);">Frontier Market Microstructure</span>
        </div>
        <div id="liquidityBars">
          <!-- Dynamically populated -->
        </div>
        <div style="margin-top: 8px; padding: 12px; border-radius: 8px; background: rgba(239, 68, 68, 0.08); border: 1px solid rgba(239, 68, 68, 0.2); font-size: 12px; color: #fca5a5; line-height: 1.5;">
          <strong>Why High-Frequency AI Bleeds Out:</strong> In the bottom 5 stocks, 28% to 43% of trading days have <em>zero trades</em>. Frequent portfolio churn incurs 160 bps bid-ask/brokerage friction on every trade, destroying KES 1.25M in capital over time!
        </div>
      </div>
    </div>
  </main>

  <!-- LIVE TICKER TAPE -->
  <div class="ticker-tape" id="tickerTape">
    <!-- Dynamically populated with current day prices -->
  </div>

  <script>
    // Embedded 20-Year Dataset
    const DATA = {json_data};

    // State Variables
    let currentIndex = 0;
    let isPlaying = false;
    let playSpeed = 5;
    let animFrame = null;
    let lastTickTime = 0;

    // Strategy Visibility Toggles
    const activeStrategies = {{
      sovereign_trend: true,
      sovereign_basket: true,
      trend_scom: true,
      risk_parity: false,
      equal_weight: false,
      kenya_tbill: true,
      scom_bh: false,
      eqty_bh: false,
      hybrid_ai: false,
      jane_street: false,
      dual_momentum: false,
      hwang_52w: false
    }};

    // DOM Elements
    const canvas = document.getElementById("mainChart");
    const ctx = canvas.getContext("2d");
    const btnPlayPause = document.getElementById("btnPlayPause");
    const playIcon = document.getElementById("playIcon");
    const playLabel = document.getElementById("playLabel");
    const btnReset = document.getElementById("btnReset");
    const btnEnd = document.getElementById("btnEnd");
    const slider = document.getElementById("timelineSlider");
    const dateDisplay = document.getElementById("currentDateDisplay");
    const kpiDate = document.getElementById("kpiCurrentDate");
    const kpiStep = document.getElementById("kpiStep");
    const kpiRegimeBadge = document.getElementById("kpiRegimeBadge");
    const kpiSovTrendEquity = document.getElementById("kpiSovTrendEquity");
    const kpiSovTrendGain = document.getElementById("kpiSovTrendGain");
    const kpiSovBasketEquity = document.getElementById("kpiSovBasketEquity");
    const kpiSovBasketGain = document.getElementById("kpiSovBasketGain");
    const kpiTBillEquity = document.getElementById("kpiTBillEquity");
    const kpiTBillGain = document.getElementById("kpiTBillGain");
    const kpiTrendEquity = document.getElementById("kpiTrendEquity");
    const kpiTrendGain = document.getElementById("kpiTrendGain");
    const stratToggles = document.getElementById("stratToggles");
    const tradeFeed = document.getElementById("tradeFeed");
    const scoreboardBody = document.getElementById("scoreboardBody");
    const liquidityBars = document.getElementById("liquidityBars");
    const tickerTape = document.getElementById("tickerTape");

    // Initialize Canvas Resizing
    function resizeCanvas() {{
      const rect = canvas.getBoundingClientRect();
      canvas.width = rect.width * window.devicePixelRatio;
      canvas.height = rect.height * window.devicePixelRatio;
      ctx.scale(window.devicePixelRatio, window.devicePixelRatio);
      drawChart();
    }}
    window.addEventListener("resize", resizeCanvas);

    // Format Currency Helper
    function formatKES(val) {{
      return "KES " + Math.round(val).toLocaleString();
    }}

    // Setup Strategy Toggle Chips
    function setupToggles() {{
      stratToggles.innerHTML = "";
      for (const [key, strat] of Object.entries(DATA.strategies)) {{
        const chip = document.createElement("div");
        chip.className = `toggle-chip ${{activeStrategies[key] ? 'active' : ''}}`;
        chip.style.setProperty("--chip-color", strat.color);
        chip.innerHTML = `<span class="chip-dot"></span> ${{strat.name}}`;
        chip.addEventListener("click", () => {{
          activeStrategies[key] = !activeStrategies[key];
          chip.classList.toggle("active", activeStrategies[key]);
          drawChart();
        }});
        stratToggles.appendChild(chip);
      }}
    }}

    // Setup Scoreboard
    function setupScoreboard() {{
      scoreboardBody.innerHTML = "";
      const sorted = Object.values(DATA.strategies).sort((a, b) => b.sharpe - a.sharpe);
      sorted.forEach(s => {{
        const row = document.createElement("tr");
        row.innerHTML = `
          <td>
            <div class="strat-cell">
              <span class="chip-dot" style="background: ${{s.color}}"></span>
              ${{s.name}}
            </div>
          </td>
          <td style="color: ${{s.cagr >= 0 ? '#10b981' : '#f43f5e'}}">${{s.cagr.toFixed(2)}}%</td>
          <td>${{s.sharpe.toFixed(2)}}</td>
          <td style="color: #f43f5e">${{s.max_dd.toFixed(2)}}%</td>
          <td class="terminal-val">${{formatKES(s.terminal)}}</td>
        `;
        scoreboardBody.appendChild(row);
      }});
    }}

    // Setup Liquidity Bars
    function setupLiquidity() {{
      liquidityBars.innerHTML = "";
      DATA.amihud_ranking.slice(0, 7).forEach(item => {{
        const row = document.createElement("div");
        row.className = "bar-row";
        const widthPct = Math.min(100, item.zero_vol_pct * 2.2);
        const color = item.tier.includes("Ultra") ? "#00f2fe" : (item.tier.includes("Core") ? "#38bdf8" : "#f43f5e");
        row.innerHTML = `
          <div class="bar-name">${{item.ticker}}</div>
          <div class="bar-track">
            <div class="bar-fill" style="width: ${{widthPct}}%; background: ${{color}};"></div>
          </div>
          <div class="bar-val">${{item.zero_vol_pct}}% Zero-Vol</div>
        `;
        liquidityBars.appendChild(row);
      }});
    }}

    // Draw Log-Scale Multi-Strategy Chart
    function drawChart() {{
      const rect = canvas.getBoundingClientRect();
      const w = rect.width;
      const h = rect.height;
      ctx.clearRect(0, 0, w, h);

      const padLeft = 70;
      const padRight = 30;
      const padTop = 30;
      const padBottom = 40;
      const chartW = w - padLeft - padRight;
      const chartH = h - padTop - padBottom;

      // Min/Max for Log Scale
      const minLog = Math.log10(500); // KES 500 floor
      const maxLog = Math.log10(15000000); // KES 15M ceiling

      function getY(val) {{
        const clamped = Math.max(500, val);
        const logV = Math.log10(clamped);
        const ratio = (logV - minLog) / (maxLog - minLog);
        return padTop + chartH * (1 - ratio);
      }}

      function getX(idx) {{
        return padLeft + (idx / (DATA.timeline.length - 1)) * chartW;
      }}

      // Draw Grid & Labels
      ctx.strokeStyle = "rgba(255, 255, 255, 0.05)";
      ctx.lineWidth = 1;
      const gridVals = [1000, 10000, 100000, 1000000, 5000000, 12000000];
      ctx.fillStyle = "rgba(148, 163, 184, 0.7)";
      ctx.font = "11px 'JetBrains Mono', monospace";
      ctx.textAlign = "right";

      gridVals.forEach(v => {{
        const y = getY(v);
        ctx.beginPath();
        ctx.moveTo(padLeft, y);
        ctx.lineTo(w - padRight, y);
        ctx.stroke();
        let label = v >= 1000000 ? (v / 1000000) + "M" : (v / 1000) + "k";
        if (v === 1000000) label = "1M (Base)";
        ctx.fillText(label, padLeft - 10, y + 4);
      }});

      // Timeline Year Markers
      ctx.textAlign = "center";
      for (let y = 2009; y <= 2026; y += 3) {{
        const yearStr = y + "-";
        const idx = DATA.timeline.findIndex(d => d.startsWith(yearStr));
        if (idx !== -1) {{
          const x = getX(idx);
          ctx.beginPath();
          ctx.moveTo(x, padTop);
          ctx.lineTo(x, h - padBottom);
          ctx.stroke();
          ctx.fillText(y, x, h - padBottom + 20);
        }}
      }}

      // Baseline starting capital dotted line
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
        ctx.lineWidth = key === "sovereign_trend" ? 3.5 : (key === "sovereign_basket" ? 2.5 : 2);
        ctx.beginPath();

        for (let i = 0; i <= currentIndex; i++) {{
          const x = getX(i);
          const y = getY(vals[i]);
          if (i === 0) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }}
        ctx.stroke();

        // Glow end-point dot
        if (currentIndex < vals.length) {{
          const endX = getX(currentIndex);
          const endY = getY(vals[currentIndex]);
          ctx.fillStyle = strat.color;
          ctx.beginPath();
          ctx.arc(endX, endY, 4, 0, Math.PI * 2);
          ctx.fill();
        }}
      }}

      // Current Time Vertical Marker Line
      const curX = getX(currentIndex);
      ctx.strokeStyle = "rgba(0, 242, 254, 0.8)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(curX, padTop);
      ctx.lineTo(curX, h - padBottom);
      ctx.stroke();
    }}

    // Update Live State / Text / KPIs
    function updateState() {{
      const date = DATA.timeline[currentIndex];
      slider.value = currentIndex;
      dateDisplay.innerText = date;
      kpiDate.innerText = date;
      kpiStep.innerText = currentIndex;

      // Update KPIs – Sovereign-Trend Champion
      const sovTrendVal = DATA.strategies.sovereign_trend ? DATA.strategies.sovereign_trend.values[currentIndex] : 1000000;
      const sovBasketVal = DATA.strategies.sovereign_basket ? DATA.strategies.sovereign_basket.values[currentIndex] : 1000000;
      const tBillVal = DATA.strategies.kenya_tbill ? DATA.strategies.kenya_tbill.values[currentIndex] : 1000000;
      const trendVal = DATA.strategies.trend_scom ? DATA.strategies.trend_scom.values[currentIndex] : 1000000;

      kpiSovTrendEquity.innerText = formatKES(sovTrendVal);
      const sovTrendGain = ((sovTrendVal / 1000000 - 1) * 100).toFixed(1);
      kpiSovTrendGain.innerText = `Gain: ${{sovTrendGain >= 0 ? '+' : ''}}${{sovTrendGain}}% | CAGR: 18.03% | Sharpe: 1.01`;

      kpiSovBasketEquity.innerText = formatKES(sovBasketVal);
      const sovBasketGain = ((sovBasketVal / 1000000 - 1) * 100).toFixed(1);
      kpiSovBasketGain.innerText = `Gain: ${{sovBasketGain >= 0 ? '+' : ''}}${{sovBasketGain}}% | Sharpe: 1.16`;

      kpiTBillEquity.innerText = formatKES(tBillVal);
      kpiTBillGain.innerText = `Terminal: ${{formatKES(tBillVal)}} | Zero Vol Crash Shelter`;

      kpiTrendEquity.innerText = formatKES(trendVal);
      const trendGain = ((trendVal / 1000000 - 1) * 100).toFixed(1);
      kpiTrendGain.innerText = `Gain: ${{trendGain >= 0 ? '+' : ''}}${{trendGain}}% | Sov-Trend adds +${{((sovTrendVal/trendVal - 1)*100).toFixed(0)}}%`;

      // Market Regime Badge
      const yr = parseInt(date.substring(0, 4));
      if (yr >= 2008 && yr <= 2011) {{
        kpiRegimeBadge.innerText = "Early Frontier Boom & Crash";
        kpiRegimeBadge.style.color = "#38bdf8";
      }} else if (yr >= 2012 && yr <= 2018) {{
        kpiRegimeBadge.innerText = "SCOM Super-Bull Momentum";
        kpiRegimeBadge.style.color = "#10b981";
      }} else if (yr >= 2019 && yr <= 2021) {{
        kpiRegimeBadge.innerText = "COVID-19 Volatility Surge";
        kpiRegimeBadge.style.color = "#f59e0b";
      }} else if (yr >= 2022 && yr <= 2023) {{
        kpiRegimeBadge.innerText = "FX Devaluation & Bear Market";
        kpiRegimeBadge.style.color = "#f43f5e";
      }} else {{
        kpiRegimeBadge.innerText = "Eurobond Relief Recovery";
        kpiRegimeBadge.style.color = "#c084fc";
      }}

      // Update Ticker Tape
      tickerTape.innerHTML = "";
      DATA.tickers.forEach(t => {{
        const p = DATA.prices[t][currentIndex];
        const v = DATA.volumes[t][currentIndex];
        const item = document.createElement("div");
        item.className = "tape-item";
        item.innerHTML = `
          <span class="tape-sym">${{t}}</span>
          <span class="tape-price">KES ${{p.toFixed(2)}}</span>
          <span class="tape-vol">${{v.toLocaleString()}} shs</span>
        `;
        tickerTape.appendChild(item);
      }});

      // Update Trade Feed up to current date
      updateTradeFeed(date);

      // Redraw Canvas
      drawChart();
    }}

    function updateTradeFeed(currentDate) {{
      tradeFeed.innerHTML = "";
      const pastTrades = DATA.trade_log.filter(t => t.date <= currentDate);
      if (pastTrades.length === 0) {{
        tradeFeed.innerHTML = '<div style="color: var(--text-muted); font-size: 12px; padding: 20px; text-align: center;">Replay started. Awaiting first signal event...</div>';
        return;
      }}

      pastTrades.slice().reverse().forEach(t => {{
        const el = document.createElement("div");
        let cls = "trade-item";
        if (t.tag === "WIN" || t.tag === "ALPHA GEN") cls += " win";
        else if (t.tag === "FEE DRAIN" || t.tag === "CHURN") cls += " drain";
        else cls += " shelter";

        el.className = cls;
        el.innerHTML = `
          <div class="trade-item-head">
            <span class="trade-ticker">${{t.ticker}} — ${{t.action}} @ KES ${{t.price.toFixed(2)}}</span>
            <span class="trade-badge">${{t.tag}}</span>
          </div>
          <div class="trade-desc">
            <div><strong>${{t.strategy}}:</strong> ${{t.reason}}</div>
            <div style="font-family: var(--font-mono); font-size: 10px; color: rgba(255,255,255,0.4); margin-top: 2px;">Date: ${{t.date}}</div>
          </div>
        `;
        tradeFeed.appendChild(el);
      }});
    }}

    // Animation Loop
    function loop(timestamp) {{
      if (!lastTickTime) lastTickTime = timestamp;
      const elapsed = timestamp - lastTickTime;

      const stepInterval = Math.max(16, 250 / playSpeed);
      if (elapsed > stepInterval) {{
        currentIndex += 1;
        if (currentIndex >= DATA.timeline.length) {{
          currentIndex = DATA.timeline.length - 1;
          stopPlaying();
        }}
        updateState();
        lastTickTime = timestamp;
      }}

      if (isPlaying) {{
        animFrame = requestAnimationFrame(loop);
      }}
    }}

    function startPlaying() {{
      isPlaying = true;
      playIcon.innerText = "⏸";
      playLabel.innerText = "Pause";
      lastTickTime = 0;
      animFrame = requestAnimationFrame(loop);
    }}

    function stopPlaying() {{
      isPlaying = false;
      playIcon.innerText = "▶";
      playLabel.innerText = "Play";
      if (animFrame) cancelAnimationFrame(animFrame);
    }}

    // Event Listeners
    btnPlayPause.addEventListener("click", () => {{
      if (isPlaying) stopPlaying();
      else {{
        if (currentIndex >= DATA.timeline.length - 1) currentIndex = 0;
        startPlaying();
      }}
    }});

    btnReset.addEventListener("click", () => {{
      stopPlaying();
      currentIndex = 0;
      updateState();
    }});

    btnEnd.addEventListener("click", () => {{
      stopPlaying();
      currentIndex = DATA.timeline.length - 1;
      updateState();
    }});

    slider.addEventListener("input", (e) => {{
      stopPlaying();
      currentIndex = parseInt(e.target.value);
      updateState();
    }});

    document.querySelectorAll(".speed-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".speed-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        playSpeed = parseInt(btn.dataset.speed);
      }});
    }});

    // Initialize Everything
    setupToggles();
    setupScoreboard();
    setupLiquidity();
    resizeCanvas();
    updateState();

  </script>
</body>
</html>
'''

with open(HTML_OUT_PATH, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Successfully generated standalone dashboard at: {HTML_OUT_PATH}")
