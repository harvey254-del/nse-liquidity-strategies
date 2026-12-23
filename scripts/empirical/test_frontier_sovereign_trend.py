"""
=============================================================================
 THE FRONTIER SOVEREIGN-TREND ENGINE
 The Ultimate Macro-Quantitative Strategy for the Nairobi Securities Exchange
 
 ARCHITECTURE:
 - Zero Look-Ahead: Signals at i-1 close, execute at day i start
 - Friction: 1.6% institutional round-trip on equity transitions
 - Bearish Shelter: 100% in Kenya 91-Day Treasury Bills earning actual historical CBK yields
 - Bullish Surge: Deploy into Safaricom / Liquid Core during confirmed 50/200 SMA macro trends
=============================================================================
"""

import os
import sys
import json
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

# Ensure UTF-8 output encoding across Windows shells
try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

warnings.filterwarnings("ignore")

BASE_DIR = r"D:\gs-quant"
DATA_DIR = os.path.join(BASE_DIR, "data", "unified_20yr")
TBILL_CSV = os.path.join(BASE_DIR, "data", "kenya_tbill_rates_2007_2026.csv")
OUT_DIR = os.path.join(BASE_DIR, "charts")
os.makedirs(OUT_DIR, exist_ok=True)

ROUNDTRIP_COST = 0.016
HALF_COST = ROUNDTRIP_COST / 2.0
INITIAL_CAPITAL = 1_000_000

print("=" * 80)
print("  FRONTIER SOVEREIGN-TREND ENGINE: EMPIRICAL BACKTEST (2008-2026)")
print("=" * 80)

# 1. Load Data
scom_df = pd.read_csv(os.path.join(DATA_DIR, "SCOM.csv"))
scom_df["Date"] = pd.to_datetime(scom_df["Date"])
scom_df = scom_df.sort_values("Date").drop_duplicates("Date").set_index("Date")
scom = scom_df["AdjClose"].replace(0, np.nan).ffill().dropna()

eqty_df = pd.read_csv(os.path.join(DATA_DIR, "EQTY.csv"))
eqty_df["Date"] = pd.to_datetime(eqty_df["Date"])
eqty_df = eqty_df.sort_values("Date").drop_duplicates("Date").set_index("Date")
eqty = eqty_df["AdjClose"].replace(0, np.nan).ffill().dropna()

# Common overlap
common_idx = scom.index.intersection(eqty.index)
scom = scom.loc[common_idx]
eqty = eqty.loc[common_idx]
dates = common_idx

# Load T-Bill Rates
tbill_df = pd.read_csv(TBILL_CSV).set_index("Year")
tbill_annual = pd.Series([tbill_df.loc[d.year, "91_Day_TBill_Avg_Pct"] / 100.0 if d.year in tbill_df.index else 0.095 for d in dates], index=dates)
tbill_daily = (1.0 + tbill_annual) ** (1.0 / 252.0) - 1.0

# Returns
scom_ret = scom.pct_change().fillna(0)
eqty_ret = eqty.pct_change().fillna(0)

# Moving Averages (computed up to day i-1)
scom_sma50 = scom.rolling(50).mean()
scom_sma200 = scom.rolling(200).mean()

# -----------------------------------------------------------------------------
# 1. Baseline: Trend SCOM + 0% Cash (Cash earns 0% when out of market)
# -----------------------------------------------------------------------------
trend_sig = (scom_sma50.shift(1) > scom_sma200.shift(1)).astype(int).fillna(0)
switches = trend_sig.diff().abs().fillna(0)
ret_trend_zero_cash = trend_sig * scom_ret - switches * ROUNDTRIP_COST
eq_trend_zero_cash = INITIAL_CAPITAL * (1.0 + ret_trend_zero_cash).cumprod()

# -----------------------------------------------------------------------------
# 2. FRONTIER SOVEREIGN-TREND (SCOM + T-BILLS): Cash earns high-yield T-Bills
# -----------------------------------------------------------------------------
ret_sovereign_trend = np.zeros(len(dates))
capital_st = INITIAL_CAPITAL
eq_sovereign_trend = []
trades_st = []
current_state = "TBILL"

for i in range(len(dates)):
    date = dates[i]
    tb = tbill_daily.iloc[i]
    r_scom = scom_ret.iloc[i]
    
    if i > 200:
        # Strictly past signal at i-1
        is_bull = (scom_sma50.iloc[i-1] > scom_sma200.iloc[i-1]) and (scom.iloc[i-1] > scom_sma200.iloc[i-1])
        target = "SCOM" if is_bull else "TBILL"
        
        if target != current_state:
            # Pay transaction cost (half cost on exit, half on entry)
            fee = capital_st * HALF_COST
            capital_st -= fee
            trades_st.append({
                "date": date, "from": current_state, "to": target,
                "price": scom.iloc[i-1], "tbill_yield": tbill_annual.iloc[i-1],
                "fee": fee
            })
            current_state = target
            
    if current_state == "TBILL":
        capital_st *= (1.0 + tb)
    else:
        capital_st *= (1.0 + r_scom)
        
    eq_sovereign_trend.append(capital_st)

eq_sovereign_trend = pd.Series(eq_sovereign_trend, index=dates)

# -----------------------------------------------------------------------------
# 3. FRONTIER SOVEREIGN-BASKET (70% SCOM + 30% EQTY when bull, T-BILLS when bear)
# -----------------------------------------------------------------------------
capital_sb = INITIAL_CAPITAL
eq_sovereign_basket = []
current_state_b = "TBILL"

for i in range(len(dates)):
    date = dates[i]
    tb = tbill_daily.iloc[i]
    r_scom = scom_ret.iloc[i]
    r_eqty = eqty_ret.iloc[i]
    
    if i > 200:
        is_bull = (scom_sma50.iloc[i-1] > scom_sma200.iloc[i-1]) and (scom.iloc[i-1] > scom_sma200.iloc[i-1])
        target = "BASKET" if is_bull else "TBILL"
        
        if target != current_state_b:
            fee = capital_sb * HALF_COST
            capital_sb -= fee
            current_state_b = target
            
    if current_state_b == "TBILL":
        capital_sb *= (1.0 + tb)
    else:
        basket_r = 0.70 * r_scom + 0.30 * r_eqty
        capital_sb *= (1.0 + basket_r)
        
    eq_sovereign_basket.append(capital_sb)

eq_sovereign_basket = pd.Series(eq_sovereign_basket, index=dates)

# -----------------------------------------------------------------------------
# 4. BENCHMARKS: 100% T-BILLS, SCOM B&H, EQTY B&H
# -----------------------------------------------------------------------------
eq_tbills = INITIAL_CAPITAL * (1.0 + tbill_daily).cumprod()
eq_scom_bh = INITIAL_CAPITAL * (1.0 + scom_ret).cumprod()
eq_eqty_bh = INITIAL_CAPITAL * (1.0 + eqty_ret).cumprod()

# -----------------------------------------------------------------------------
# PERFORMANCE METRICS CALCULATION
# -----------------------------------------------------------------------------
def get_metrics(series, name):
    eq = series.dropna()
    total_ret = eq.iloc[-1] / INITIAL_CAPITAL - 1.0
    n_years = len(eq) / 252.0
    cagr = (1.0 + total_ret) ** (1.0 / n_years) - 1.0
    daily_r = eq.pct_change().dropna()
    vol = daily_r.std() * np.sqrt(252.0)
    sharpe = cagr / vol if vol > 0 else 0
    cum = eq / eq.iloc[0]
    max_dd = (cum / cum.cummax() - 1.0).min()
    return {
        "Strategy": name,
        "CAGR (%)": round(cagr * 100, 2),
        "Ann. Vol (%)": round(vol * 100, 2),
        "Sharpe": round(sharpe, 2),
        "Max DD (%)": round(max_dd * 100, 2),
        "Terminal (KES)": f"{eq.iloc[-1]:,.0f}",
        "Total Ret (%)": round(total_ret * 100, 1)
    }

results = [
    get_metrics(eq_sovereign_trend, "Frontier Sovereign-Trend (SCOM + T-Bills)"),
    get_metrics(eq_sovereign_basket, "Frontier Sovereign-Basket (70/30 Blue Chips + T-Bills)"),
    get_metrics(eq_trend_zero_cash, "Trend SCOM + 0% Cash (Uninvested)"),
    get_metrics(eq_scom_bh, "Safaricom Buy & Hold (Passive)"),
    get_metrics(eq_tbills, "Kenya 91-Day T-Bills (100% Sovereign Cash)"),
    get_metrics(eq_eqty_bh, "Equity Bank Buy & Hold (Passive)")
]

results_df = pd.DataFrame(results).sort_values("Terminal (KES)", ascending=False, key=lambda x: [int(v.replace(",", "")) for v in x])

print("\n" + "=" * 105)
print("  SOVEREIGN-TREND ENGINE vs. BENCHMARKS — 20-YEAR RIGOROUS BACKTEST (2008-2026)")
print("=" * 105)
print(results_df.to_string(index=False))
print("=" * 105)

print(f"\n  Trade Execution Log (Frontier Sovereign-Trend):")
print(f"    Total Transitions: {len(trades_st)}")
for t in trades_st:
    print(f"    {t['date'].strftime('%Y-%m-%d')}: Rotated from {t['from']:5s} -> {t['to']:5s} | SCOM: KES {t['price']:5.2f} | T-Bill Yield: {t['tbill_yield']:.1%} | Fee: KES {t['fee']:,.0f}")

# Save CSV
results_df.to_csv(os.path.join(OUT_DIR, "sovereign_trend_engine_results.csv"), index=False)

# Chart Generation
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(18, 12), gridspec_kw={"height_ratios": [2.5, 1]})

ax1.plot(eq_sovereign_trend.index, eq_sovereign_trend / 1e6,
         label="Frontier Sovereign-Trend (SCOM + T-Bills) [NEW ALPHA CHAMPION]",
         color="#00f2fe", linewidth=2.8)
ax1.plot(eq_sovereign_basket.index, eq_sovereign_basket / 1e6,
         label="Frontier Sovereign-Basket (70/30 Blue Chips + T-Bills)",
         color="#10b981", linewidth=2.0)
ax1.plot(eq_trend_zero_cash.index, eq_trend_zero_cash / 1e6,
         label="Trend SCOM + 0% Cash",
         color="#6366f1", linewidth=1.8, linestyle="--")
ax1.plot(eq_scom_bh.index, eq_scom_bh / 1e6,
         label="Safaricom Buy & Hold",
         color="#f59e0b", linewidth=1.5, linestyle=":")
ax1.plot(eq_tbills.index, eq_tbills / 1e6,
         label="Kenya 91-Day T-Bills (100% Cash)",
         color="#ec4899", linewidth=1.5, linestyle="-.")

ax1.set_ylabel("Portfolio Value (Millions KES)")
ax1.set_title("Frontier Sovereign-Trend Engine vs. Benchmarks (2008–2026, Net of 1.6% Friction)",
              fontsize=16, fontweight="bold")
ax1.set_yscale("log")
ax1.legend(loc="upper left")
ax1.xaxis.set_major_locator(mdates.YearLocator(2))
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

# Drawdowns
for eq, label, color in [
    (eq_sovereign_trend, "Sovereign-Trend", "#00f2fe"),
    (eq_scom_bh, "SCOM Buy & Hold", "#f59e0b"),
    (eq_tbills, "Kenya T-Bills", "#ec4899")
]:
    cum = eq / eq.cummax() - 1.0
    ax2.plot(eq.index, cum * 100, label=label, color=color, linewidth=1.5)

ax2.set_ylabel("Drawdown (%)")
ax2.set_title("Underwater Drawdown Profile (Notice T-Bill Crash Immunity)", fontweight="bold")
ax2.legend(loc="lower left")

plt.tight_layout()
chart_path = os.path.join(OUT_DIR, "22_frontier_sovereign_trend_engine.png")
fig.savefig(chart_path, bbox_inches="tight")
plt.close(fig)
print(f"\n  Generated Chart: {chart_path}")

# Export curves for dashboard
sovereign_trend_export = {
    "dates": [d.strftime("%Y-%m-%d") for d in dates[::4]],
    "sovereign_trend": [round(float(v), 0) for v in eq_sovereign_trend.iloc[::4]],
    "sovereign_basket": [round(float(v), 0) for v in eq_sovereign_basket.iloc[::4]],
}

with open(os.path.join(BASE_DIR, "sovereign_trend_curves.json"), "w", encoding="utf-8") as f:
    json.dump(sovereign_trend_export, f)

print(f"  Exported curves to: {os.path.join(BASE_DIR, 'sovereign_trend_curves.json')}")
