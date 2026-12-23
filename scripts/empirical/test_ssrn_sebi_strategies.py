"""
=============================================================================
 INSTITUTIONAL ALPHA LAB: ZERO LOOK-AHEAD BIAS ENFORCED
 SSRN & SEBI Strategy Adaptations for the Nairobi Securities Exchange (2008-2026)
 
 ZERO LOOK-AHEAD PROTOCOL:
 - At time step i, all signals (returns, moving averages, 52w peaks, volumes)
   are computed strictly using data up to day i-1.
 - Trades execute at the open/start of day i.
 - Capital earns day i return: R_i = (P_i - P_{i-1}) / P_{i-1}.
 - Friction (1.6% round-trip) is deducted upon position changes.
=============================================================================
"""

import os
import sys
import json
import warnings
import numpy as np
import pandas as pd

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

ROUNDTRIP_COST = 0.016  # 1.6% institutional round-trip
HALF_COST = ROUNDTRIP_COST / 2.0  # 0.8% one-way
INITIAL_CAPITAL = 1_000_000

LIQUID_TICKERS = ["SCOM", "EQTY", "KCB", "EABL", "COOP", "ABSA"]

print("=" * 80)
print("  INSTITUTIONAL QUANT LAB: ZERO LOOK-AHEAD RIGOROUS BACKTEST (2008-2026)")
print("=" * 80)

# 1. Load Prices & Volumes
print("\n[1] Loading 20-Year Liquid Equities Data...")
price_dict = {}
vol_dict = {}
for t in LIQUID_TICKERS:
    fp = os.path.join(DATA_DIR, f"{t}.csv")
    df = pd.read_csv(fp)
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date").drop_duplicates("Date").set_index("Date")
    df["AdjClose"] = df["AdjClose"].replace(0, np.nan).ffill()
    price_dict[t] = df["AdjClose"]
    vol_dict[t] = df["Volume"].fillna(0)

prices = pd.DataFrame(price_dict).ffill().dropna()
volumes = pd.DataFrame(vol_dict).reindex(prices.index).fillna(0)
dates = prices.index
daily_returns = prices.pct_change().fillna(0)
print(f"  Timeline: {dates[0].date()} to {dates[-1].date()} ({len(dates)} trading days)")

# 2. Load Kenya T-Bill Rates
print("\n[2] Loading CBK Historical 91-Day T-Bill Rates...")
tbill_df = pd.read_csv(TBILL_CSV).set_index("Year")
tbill_annual = pd.Series([tbill_df.loc[d.year, "91_Day_TBill_Avg_Pct"] / 100.0 if d.year in tbill_df.index else 0.095 for d in dates], index=dates)
tbill_daily = (1.0 + tbill_annual) ** (1.0 / 252.0) - 1.0

# =============================================================================
# STRATEGY 1: GARY ANTONACCI DUAL MOMENTUM (STRICT ZERO LOOK-AHEAD)
# =============================================================================
print("\n[3] Simulating Gary Antonacci Dual Momentum (Zero Look-Ahead)...")
# Signal at i: uses prices[i-1] / prices[i-1-LOOKBACK]
# Trade executed for day i return

LOOKBACK = 252
REBAL_DAYS = 21

dm_capital = INITIAL_CAPITAL
dm_equity = []
dm_trades = []
current_asset = "TBILL"

for i in range(len(dates)):
    date = dates[i]
    tb_ret = tbill_daily.iloc[i]
    
    # Rebalance decision is strictly based on data UP TO i-1
    if i > LOOKBACK and (i - 1 - LOOKBACK) % REBAL_DAYS == 0:
        returns_12m = {}
        for t in LIQUID_TICKERS:
            # Strictly past data: day i-1 compared to day i-1-LOOKBACK
            p_yesterday = prices[t].iloc[i - 1]
            p_past = prices[t].iloc[i - 1 - LOOKBACK]
            returns_12m[t] = (p_yesterday / p_past) - 1.0
        
        best_ticker = max(returns_12m, key=returns_12m.get)
        best_ret = returns_12m[best_ticker]
        hurdle_rate = tbill_annual.iloc[i - 1]  # T-bill rate known up to i-1
        
        # Absolute Momentum Gate
        if best_ret > hurdle_rate:
            target_asset = best_ticker
        else:
            target_asset = "TBILL"
            
        if target_asset != current_asset:
            fee_pct = 0.0
            if current_asset != "TBILL":
                fee_pct += HALF_COST
            if target_asset != "TBILL":
                fee_pct += HALF_COST
                
            fee_amount = dm_capital * fee_pct
            dm_capital -= fee_amount
            dm_trades.append({
                "date": date, "from": current_asset, "to": target_asset,
                "best_ticker": best_ticker, "12m_ret": best_ret,
                "tbill_rate": hurdle_rate, "fee": fee_amount
            })
            current_asset = target_asset

    # Day i return earned by chosen asset
    if current_asset == "TBILL":
        dm_capital *= (1.0 + tb_ret)
    else:
        stock_ret = daily_returns[current_asset].iloc[i]
        dm_capital *= (1.0 + stock_ret)
            
    dm_equity.append(dm_capital)

dm_eq_series = pd.Series(dm_equity, index=dates)
print(f"  Dual Momentum Terminal: KES {dm_capital:,.0f} | Trades: {len(dm_trades)}")

# =============================================================================
# STRATEGY 2: 52-WEEK HIGH BREAKOUT (STRICT ZERO LOOK-AHEAD)
# =============================================================================
print("\n[4] Simulating 52-Week High Breakout (Zero Look-Ahead)...")
# Evaluates nearness to 52w peak using data up to i-1

hwang_capital = INITIAL_CAPITAL
hwang_equity = []
hwang_trades = []
hwang_holdings = set()

for i in range(len(dates)):
    date = dates[i]
    tb_ret = tbill_daily.iloc[i]
    
    if i > LOOKBACK and (i - 1 - LOOKBACK) % REBAL_DAYS == 0:
        qualifying = []
        for t in LIQUID_TICKERS:
            # Peak up to yesterday i-1
            peak_52w = prices[t].iloc[i-1-LOOKBACK:i].max()
            p_yesterday = prices[t].iloc[i - 1]
            if p_yesterday >= 0.95 * peak_52w:
                qualifying.append(t)
        
        new_holdings = set(qualifying[:2])  # Max top 2 stocks
        
        exits = hwang_holdings - new_holdings
        entries = new_holdings - hwang_holdings
        turnover_count = len(exits) + len(entries)
        if turnover_count > 0:
            fee = hwang_capital * (turnover_count * (HALF_COST / max(1, len(new_holdings) + len(hwang_holdings))))
            hwang_capital -= fee
            hwang_trades.append({"date": date, "entries": list(entries), "exits": list(exits), "fee": fee})
        hwang_holdings = new_holdings

    # Day i return
    if len(hwang_holdings) == 0:
        hwang_capital *= (1.0 + tb_ret)
    else:
        stock_rets = [daily_returns[t].iloc[i] for t in hwang_holdings]
        if stock_rets:
            hwang_capital *= (1.0 + np.mean(stock_rets))
            
    hwang_equity.append(hwang_capital)

hwang_eq_series = pd.Series(hwang_equity, index=dates)
print(f"  52-Week High Breakout Terminal: KES {hwang_capital:,.0f} | Rebalances: {len(hwang_trades)}")

# =============================================================================
# STRATEGY 3: JANE STREET LEAD-LAG & RAMP-FADE (STRICT ZERO LOOK-AHEAD)
# =============================================================================
print("\n[5] Simulating Jane Street Lead-Lag & Ramp-Fade (Zero Look-Ahead)...")
# Indicators computed on past data up to i-1

js_capital = INITIAL_CAPITAL
js_equity = []
js_trades = []
js_state = "TBILL"

scom = prices["SCOM"]
scom_sma50 = scom.rolling(50).mean()
scom_sma200 = scom.rolling(200).mean()
scom_vol_ma = volumes["SCOM"].rolling(20).mean()

for i in range(len(dates)):
    date = dates[i]
    tb_ret = tbill_daily.iloc[i]
    
    if i > 200:
        # Strictly past values at i-1
        p_scom_prev = scom.iloc[i - 1]
        sma50_prev = scom_sma50.iloc[i - 1]
        sma200_prev = scom_sma200.iloc[i - 1]
        vol_scom_prev = volumes["SCOM"].iloc[i - 1]
        avg_vol_prev = scom_vol_ma.iloc[i - 1]
        
        # Signal determined at end of day i-1
        scom_bull = (sma50_prev > sma200_prev) and (p_scom_prev > sma50_prev)
        volume_blowoff = (avg_vol_prev > 0) and (vol_scom_prev > 3.0 * avg_vol_prev) and (p_scom_prev > 1.15 * sma50_prev)
        
        if scom_bull and not volume_blowoff:
            target = "BASKET"  # Hold 50% SCOM + 50% EQTY
        elif volume_blowoff:
            target = "TBILL"   # Fade the blowoff into safe 91-Day T-Bills
        else:
            target = "TBILL"   # Bearish / Cash shelter
            
        if target != js_state:
            fee = js_capital * ROUNDTRIP_COST
            js_capital -= fee
            js_trades.append({"date": date, "from": js_state, "to": target, "fee": fee})
            js_state = target
            
    # Day i return
    if js_state == "TBILL":
        js_capital *= (1.0 + tb_ret)
    else:
        r_scom = daily_returns["SCOM"].iloc[i]
        r_eqty = daily_returns["EQTY"].iloc[i]
        basket_ret = 0.5 * r_scom + 0.5 * r_eqty
        js_capital *= (1.0 + basket_ret)
        
    js_equity.append(js_capital)

js_eq_series = pd.Series(js_equity, index=dates)
print(f"  Jane Street Lead-Lag Terminal: KES {js_capital:,.0f} | Trades: {len(js_trades)}")

# =============================================================================
# BENCHMARKS (STRICT ZERO LOOK-AHEAD)
# =============================================================================
# Trend SCOM: strictly shift(1) signal
trend_sig = (scom_sma50.shift(1) > scom_sma200.shift(1)).astype(int).fillna(0)
trend_trade_fee = trend_sig.diff().abs().fillna(0) * ROUNDTRIP_COST
trend_ret = trend_sig * daily_returns["SCOM"] - trend_trade_fee
trend_eq = INITIAL_CAPITAL * (1.0 + trend_ret).cumprod()

# 100% Kenya 91-Day T-Bills
tbill_eq = INITIAL_CAPITAL * (1.0 + tbill_daily).cumprod()

# Equal-Weight Buy & Hold
ret_ew = daily_returns.mean(axis=1)
bh_eq = INITIAL_CAPITAL * (1.0 + ret_ew).cumprod()

# Risk Parity: weights strictly shifted by 1 day
roll_vol = daily_returns.rolling(63).std() * np.sqrt(252)
inv_vol = 1.0 / roll_vol.replace(0, np.nan)
weights_rp = inv_vol.div(inv_vol.sum(axis=1), axis=0).shift(1).fillna(1.0/len(LIQUID_TICKERS))
ret_rp = (weights_rp * daily_returns).sum(axis=1)
rp_eq = INITIAL_CAPITAL * (1.0 + ret_rp).cumprod()

# =============================================================================
# METRICS & LEAGUE TABLE
# =============================================================================
def calc_stats(series, name):
    eq = series.dropna()
    total_ret = eq.iloc[-1] / INITIAL_CAPITAL - 1.0
    n_years = len(eq) / 252.0
    cagr = (1.0 + total_ret) ** (1.0 / n_years) - 1.0
    daily_ret = eq.pct_change().dropna()
    vol = daily_ret.std() * np.sqrt(252.0)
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
    calc_stats(dm_eq_series, "Gary Antonacci Dual Momentum (SSRN-2042754)"),
    calc_stats(js_eq_series, "Jane Street Lead-Lag & Fade (SEBI Inspired)"),
    calc_stats(trend_eq, "Trend SCOM 50/200 SMA (Wealth King)"),
    calc_stats(hwang_eq_series, "52-Week High Breakout (George & Hwang)"),
    calc_stats(rp_eq, "Liquid Risk Parity (Top 6)"),
    calc_stats(tbill_eq, "Kenya 91-Day T-Bills (100% Cash/Sovereign)"),
    calc_stats(bh_eq, "Equal-Weight B&H (Liquid 6)")
]

results_df = pd.DataFrame(results).sort_values("Sharpe", ascending=False)
print("\n" + "=" * 100)
print("  STRICT ZERO LOOK-AHEAD INSTITUTIONAL LEAGUE TABLE (2008-2026)")
print("=" * 100)
print(results_df.to_string(index=False))
print("=" * 100)

results_df.to_csv(os.path.join(OUT_DIR, "institutional_ssrn_sebi_results.csv"), index=False)

# Export verified curves
export_data = {
    "dates": [d.strftime("%Y-%m-%d") for d in dates[::4]],
    "dual_momentum": [round(float(v), 0) for v in dm_eq_series.iloc[::4]],
    "jane_street": [round(float(v), 0) for v in js_eq_series.iloc[::4]],
    "trend_scom": [round(float(v), 0) for v in trend_eq.iloc[::4]],
    "hwang_52w": [round(float(v), 0) for v in hwang_eq_series.iloc[::4]],
    "tbills": [round(float(v), 0) for v in tbill_eq.iloc[::4]],
    "risk_parity": [round(float(v), 0) for v in rp_eq.iloc[::4]],
    "buy_and_hold": [round(float(v), 0) for v in bh_eq.iloc[::4]]
}

with open(os.path.join(BASE_DIR, "ssrn_sebi_curves.json"), "w", encoding="utf-8") as f:
    json.dump(export_data, f)

print(f"\nSaved results to {os.path.join(OUT_DIR, 'institutional_ssrn_sebi_results.csv')}")
print(f"Saved verified zero-lookahead curves to {os.path.join(BASE_DIR, 'ssrn_sebi_curves.json')}")
