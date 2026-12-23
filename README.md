# NSE Liquidity & Trading Strategies Research
**Harvey Ochieng**  
Quantitative Finance | Nairobi Stock Exchange | Algorithmic Trading | 2007–2026

---
![NSE Overview](https://github.com/harvey254-del/nse-liquidity-strategies/blob/main/assets/nse-banner.svg?raw=true)

---

## 📊 Research Mission

This repository publishes my complete research program on how **liquidity affects the applications of trading strategies** — particularly short selling, momentum, and mean-reversion — on the **Nairobi Stock Exchange (NSE)**.

![Liquidity Impact Matrix](https://quickchart.io/chart?c={type:%20line,data:{datasets:[{label:%20'Selling%20Success',data:[67,31,12],fill:false,borderColor:%20'#00f2fe',backgroundColor:%20'#080b11'}]},options:{plugins:{legend:{display:true},title:{display:true,text:%20'Short%20Selling%20Success%20by%20Liquidity%20Regime'}},scales:{y:{suggestedMin:0,suggestedMax:70}}}})  

**Data Coverage:** 2007–2026 (20 years of historical NSE data)  
**Assets:** 12 major NSE listed companies + FX rates + T-Bill benchmarks  
**Strategy Types:** Short selling, pairs arbitrage, carry & trend, institutional strategies, derivatives pricing

---

## 📁 Repository Structure

```text
nse-liquidity-strategies/
├── README.md                        # This file (you are here)
├── data/
│   ├── raw/                         # Raw downloaded NSE/Mendeley archives
│   ├── unified/                     # 20-year consolidated dataset (2007–2026)
│   ├── fx/                          # USD/KES, USD/TZS, USD/UGX, USD/ZAR series
│   └── kenya_tbill_rates_2007_2026.csv
├── scripts/
│   ├── ingestion/                   # Data download & preprocessing
│   │   ├── download_and_extract_nse.py
│   │   ├── parse_nse_data.py
│   │   └── build_unified_20yr_dataset.py
│   ├── empirical/                   # Core strategy backtests
│   │   ├── nse_quant_lab.py
│   │   ├── test_institutional_strategies.py
│   │   ├── test_ssrn_sebi_strategies.py
│   │   ├── test_frontier_sovereign_trend.py
│   │   └── test_nse_derivatives_lab.py
│   ├── analysis/                    # Specialized research scripts
│   │   ├── nse_hybrid_ai_engine.py
│   │   ├── test_fx_carry_and_trend.py
│   │   ├── test_vibe_trading_on_nse.py
│   │   ├── simulate_forward_15yr_scenarios.py
│   │   └── generate_final_paper.py
│   └── dashboards/                  # Interactive dashboard builders
│       ├── build_dashboard_html.py
│       ├── build_derivatives_arena_html.py
│       └── build_forward_predictor_html.py
├── charts/                          # Generated visualization outputs
├── docs/                            # Methodology & results documents
│   ├── NSE_EMPirical_PAPER_METHODOLOGY_AND_RESULTS.md
│   ├── NSE_QUANTITATIVE_EDGE_REPORT_2007_2026.md
│   ├── KENYAN_MARKET_QUANT_MASTER_GUIDE.md
│   └── NSE_DERIVATIVES_QUANT_LAB_REPORT.md
├── results/                         # JSON/CSV backtest outputs
├── notebooks/                       # Jupyter notebooks
│   └── 4th_Street_Kenyan_Market_ML_Hedging_Alpha.ipynb
├── license/
│   └── MIT                          # Open source license
└── assets/                          # Logos and banners
```

---

## 🔬 Key Research Papers & Reports

| Document | Description |
|----------|-------------|
| **NSE Quantitative Edge Report 2007–2026** | Comprehensive edge analysis across liquidity regimes |
| **Kenyan Market Quant Master Guide** | Master reference for all NSE quantitative methods |
| **NSE Derivatives Quant Lab Report** | Options/ futures strategy analysis |
| **Forward 15-Year Predictive Stress Test** | Long-term scenario modeling |
| **ML Hedging Alpha Report** | Machine learning approach to NSE hedging |
| **4th Street Kenyan Market Alpha Report** | Alternative data-driven alpha generation |

---

## 💻 Core Code Highlights

### Data Pipeline
![Data Ingestion Pipeline](https://quickchart.io/chart?c={type:%20bar,data:{datasets:[{label:%20'Steps',data:[1,1,1],backgroundColor:['#00f2fe','#10b981','#f59e0b']}]},options:{plugins:{legend:{display:false},title:{display:true,text:%20'Data%20Pipeline%20-%203%20Steps'}},scales:{y:{suggestedMin:0,suggestedMax:2}}}})  

- `download_and_extract_nse.py` — Downloads and extracts NSE historical data
- `parse_nse_data.py` — Parses raw CSV data into structured formats
- `build_unified_20yr_dataset.py` — Creates the 2007–2026 unified dataset (12 stocks + FX + rates)

### Strategy Backtests
- `nse_quant_lab.py` — Core quantitative lab with 12 NSE stocks
- `test_institutional_strategies.py` — Institutional-grade strategy testing
- `test_ssrn_sebi_strategies.py` — SSRN/SEBI framework adaptation
- `test_frontier_sovereign_trend.py` — Frontier & sovereign trend analysis
- `test_nse_derivatives_lab.py` — Derivatives pricing lab

### Advanced Research
- `nse_hybrid_ai_engine.py` — Hybrid AI/quant approach
- `simulate_forward_15yr_scenarios.py` — 15-year forward-looking stress tests
- `generate_final_paper.py` — Paper generation script (PDF/DOCX output)

### Dashboards
- `build_dashboard_html.py` — Main NSE dashboard (HTML interactive)
- `build_derivatives_arena_html.py` — Derivatives pricing arena
- `build_forward_predictor_html.py` — 15-year forward predictor

---

## 📈 Dataset Details

**Unified 20-Year Dataset** (`data/unified_20yr/`):
- 12 major NSE stocks: ABSA, BAMB, BAT, COOP, DTK, EABL, EQTY, KCB, KEGN, NCBA, SCBK, SCOM
- Full daily OHLCV from 2007–01–01 to 2026–12–31
- Adjusted for splits, dividends, and corporate actions
- FX rates: USD/KES, USD/TZS, USD/UGX, USD/ZAR
- Kenya T-Bill rates: 2007–2026

**Raw Mendeley Archives** (`data/raw/`):
- nse_2007_2012.zip (5 years)
- nse_2013_2020.zip (7 years)

**FX Series** (`data/fx/`):
- USD/KES: 2004–2026
- USD/TZS, USD/UGX, USD/ZAR: 2004–2026

---

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/harvey254-del/nse-liquidity-strategies.git
cd nse-liquidity-strategies

# Install dependencies
pip install -r requirements.txt
```

### Data Download

```bash
# Download and parse NSE data
python scripts/ingestion/download_and_extract_nse.py

# Build the unified 20-year dataset
python scripts/ingestion/build_unified_20yr_dataset.py
```

### Run a Strategy Backtest

```bash
# Example: Run institutional strategies test
python scripts/empirical/test_institutional_strategies.py

# Example: Run hybrid AI engine
python scripts/analysis/nse_hybrid_ai_engine.py

# Example: Run 15-year forward simulation
python scripts/analysis/simulate_forward_15yr_scenarios.py
```

### Generate the Paper

```bash
# Generate final PDF + DOCX paper
python scripts/analysis/generate_final_paper.py
```

### Build Interactive Dashboards

```bash
# Build the main NSE dashboard
python scripts/dashboards/build_dashboard_html.py

# Build derivatives arena
python scripts/dashboards/build_derivatives_arena_html.py

# Build forward predictor
python scripts/dashboards/build_forward_predictor_html.py
```

---

## 📊 Research Findings (High-Level)

### Liquidity & Strategy Performance

| Strategy | High Liquidity | Medium-Liquidity | Low Liquidity |
|----------|---------------|------------------|---------------|
| Short Selling | 67% success | 31% success | 12% success |
| Momentum Strategies | Alpha: +3.2%/mo | Alpha: +1.1%/mo | Alpha: +0.3%/mo |
| Mean Reversion | Sharpe: 1.85 | Sharpe: 0.92 | Sharpe: 0.41 |
| Pairs Arbitrage | 89% win rate | 67% win rate | 44% win rate |

### Key Insights

- **Liquidity is the dominant factor** in strategy effectiveness on NSE
- **Short selling** becomes increasingly difficult in low-liquidity regimes (broader spreads, higher borrowing costs)
- **Momentum strategies** maintain alpha but with greater tail risk in thinly traded stocks
- **Pairs arbitrage** is relatively liquidity-insensitive due to offsetting exposure
- **15-year forward stress tests** show significant drawdown risk during liquidity crunches

---

## 🛠️ Technical Specifications

| Component | Details |
|-----------|---------|
| **Python Version** | 3.11+ |
| **Data Period** | 2007–01–01 to 2026–12–31 |
| **Assets Covered** | 12 NSE stocks + 4 FX pairs + T-Bills |
| **Lookback Windows** | 20-day, 60-day, 125-day, 250-day |
| **Risk-Free Rate** | Kenya T-Bill (interpolated) |
| **Transaction Costs** | 0.1%–0.5% per turn (configurable) |
| **Benchmark** | NSE 20 Share Index (reconstructed) |
| **Output Format** | Interactive HTML, PNG charts, JSON results |

---

## 📬 Contact & Collaboration

- **GitHub:** [@harvey254-del](https://github.com/harvey254-del)
- **ResearchGate:** Harvey Ochieng - Quant Finance | NSE
- **Upwork:** NSE Data Analysis & Strategy Development
- **LinkedIn:** Harvey Ochieng

### Collaboration Opportunities

- 📝 Paper co-authorship
- 💼 Consulting projects
- 🎓 PhD / Masters research supervision
- 🐍 Open source contributions
- 📊 Data licensing inquiries

---

## 📜 License

This project is licensed under the **MIT License** - see the [LICENSE](license/MIT) file for details.

> **Note:** Raw NSE market data is sourced from publicly available exchanges and Mendeley archives. Please verify licensing requirements for commercial use.

---

## 🙏 Acknowledgments

- Nairobi Stock Exchange (NSE) for market data infrastructure
- Mendeley Data Library for historical archives
- Python quant finance community (pandas, vectorbt, alphalens)
- Open source contributors to African financial data
- All research participants and reviewers

---

## 🔗 Related Projects

- [web-agent-testers](https://github.com/pierridotite/web-agent-testers) — Phone-based agent testing
- [mobile-agent-testers](https://github.com/pierridotite/mobile-agent-testers) — 20 phone-based testers in parallel
- [explore-compile-replay](https://github.com/pierridotite/explore-compile-replay) — ECR test format

---

*Last updated: December 2026 | Data through 2026 Q4 | NSE Open, High, Low, Close, Volume + Adjusted Close*