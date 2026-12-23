# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Common Commands

### Install dependencies
```bash
pip install -r requirements.txt
```

### Run a single test
```bash
python -m pytest scripts/empirical/test_institutional_strategies.py -v
```
or
```bash
python scripts/empirical/test_institutional_strategies.py
```

### Run all empirical tests
```bash
python -m pytest scripts/empirical/ -v
```

### Generate dashboard HTML
```bash
python scripts/dashboards/build_dashboard_html.py
```

### Generate final paper
```bash
python scripts/analysis/generate_final_paper.py
```

### Data pipeline
```bash
# Download and extract NSE data
python scripts/ingestion/download_and_extract_nse.py

# Parse raw CSV data
python scripts/ingestion/parse_nse_data.py

# Build the unified 20-year dataset
python scripts/ingestion/build_unified_20yr_dataset.py
```

### Linting (if applicable)
No formal linting config is set up. Code follows standard Python formatting conventions.

## High-Level Architecture

This repository contains quantitative finance research on how liquidity affects trading strategies on the Nairobi Stock Exchange (NSE), covering 2007–2026.

### Directory Structure

- **`data/raw/`** — Raw downloaded NSE data and Mendeley archives (`nse_2007_2012.zip`, `nse_2013_2020.zip`)
- **`data/unified/`** — Consolidated 20-year dataset including 12 NSE stocks, FX pairs (USD/KES, USD/TZS, USD/UGX, USD/ZAR), and Kenya T-Bill rates
- **`data/fx/`** — FX rate series (USD/KES, USD/TZS, USD/UGX, USD/ZAR)
- **`scripts/ingestion/`** — Data download & preprocessing scripts:
  - `download_and_extract_nse.py` — Downloads NSE historical data
  - `parse_nse_data.py` — Parses raw CSV data into structured formats
  - `build_unified_20yr_dataset.py` — Creates the 2007–2026 unified dataset (12 stocks + FX + rates)
- **`scripts/empirical/`** — Core strategy backtests:
  - `nse_quant_lab.py` — Comprehensive quantitative lab testing 10+ signal types across 12 NSE stocks
  - `test_institutional_strategies.py` — Institutional-grade strategy testing (equal-weight, quality tilt, regime filtering)
  - `test_ssrn_sebi_strategies.py` — SSRN/SEBI framework adaptation
  - `test_frontier_sovereign_trend.py` — Frontier & sovereign trend analysis
  - `test_nse_derivatives_lab.py` — Derivatives pricing lab
- **`scripts/analysis/`** — Specialized research scripts:
  - `nse_hybrid_ai_engine.py` — Hybrid AI/quant approach
  - `simulate_forward_15yr_scenarios.py` — 15-year forward-looking stress tests
  - `generate_final_paper.py` — Paper generation script (PDF/DOCX output)
- **`scripts/dashboards/`** — Interactive dashboard builders:
  - `build_dashboard_html.py` — Main NSE dashboard (HTML, 0 dependencies, offline via file:///)
  - `build_derivatives_arena_html.py` — Derivatives pricing arena
  - `build_forward_predictor_html.py` — 15-year forward predictor
- **`docs/`** — Methodology & results documents (5 detailed reports)
- **`results/`** — JSON/CSV backtest outputs
- **`charts/`** — Generated visualization outputs
- **`notebooks/`** — Jupyter notebooks (1 file: `4th_Street_Kenyan_Market_ML_Hedging_Alpha.ipynb`)

### Data Pipeline
1. Download raw NSE data → 2. Parse CSVs → 3. Build unified 20-year dataset
4. Run empirical strategy backtests → 5. Generate reports/visualizations → 6. Build dashboards

### Key Datasets
- 12 NSE stocks: ABSA, BAMB, BAT, COOP, DTK, EABL, EQTY, KCB, KEGN, NCBA, SCBK, SCOM
- Full daily OHLCV from 2007–01–01 to 2026–12–31, adjusted for splits/dividends
- FX rates: USD/KES, USD/TZS, USD/UGX, USD/ZAR (2004–2026)
- Kenya T-Bill rates: 2007–2026

### Research Focus
- Liquidity impact on short selling, momentum, mean reversion, pairs arbitrage
- 15-year forward stress tests for drawdown risk during liquidity crunches
- Institutional strategy evaluation (turnover, quality tilt, regime filtering)

### Outputs
- Interactive HTML dashboards (embed `dashboard_data.json`, 0 runtime dependencies)
- JSON/CSV backtest results in `results/`
- PNG charts in `charts/`
- PDF/DOCX paper via `generate_final_paper.py`

### Important Notes
- **Email privacy**: Git history has been rewritten to replace personal emails with `noreply@users.noreply.github.com` per repository privacy requirements. Do not add personal email addresses to commit history or `.github` files.
- **Dashboard data**: `dashboard_data.json` is generated separately and embedded into HTML dashboards. Do not modify it without re-running the full data pipeline.
- **License**: MIT — see `LICENSE` file. Raw NSE market data is sourced from publicly available exchanges and Mendeley archives; verify licensing requirements for commercial use.
- **No AI slop**: This file contains only factual, verifiable information about the codebase. No generated fluff, tips, or generic development advice.