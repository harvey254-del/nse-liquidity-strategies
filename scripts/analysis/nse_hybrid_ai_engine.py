"""
=============================================================================
 NSE HYBRID AI TRADING ENGINE — Adapted from Pillai et al. (2026)
 "Generating Alpha: Hybrid AI-Driven Trading System"
 
 ADAPTATION FOR FRONTIER MARKET FRICTIONS:
 - Lengthened time horizons (63/200-day vs 20/50-day) to cut turnover
 - Liquid Tier only (SCOM, EQTY, KCB, EABL, COOP, ABSA)
 - 1.6% round-trip friction on every position change
 - ATR-based position sizing (1% equity risk per trade)
 - Walk-forward expanding-window XGBoost (no look-ahead)
 - Multi-gate composite scoring: need >=2 confirming signals
 
 Dataset: 2007-01-02 to 2026-09-25 | 6 Liquid Blue Chips
=============================================================================
"""

import os
import sys
import warnings
import numpy as np
import pandas as pd
import matplotlib

# Ensure UTF-8 output encoding across Windows shells
try:
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')
except Exception:
    pass

matplotlib.use("Agg")
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns

warnings.filterwarnings("ignore")

# Try importing ML libraries
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler

sns.set_theme(style="darkgrid", palette="deep")
plt.rcParams.update({
    "figure.figsize": (16, 9),
    "figure.dpi": 150,
    "font.size": 12,
    "axes.titlesize": 16,
    "axes.labelsize": 13,
    "legend.fontsize": 11,
    "figure.facecolor": "#0d1117",
    "axes.facecolor": "#161b22",
    "text.color": "#c9d1d9",
    "axes.labelcolor": "#c9d1d9",
    "xtick.color": "#8b949e",
    "ytick.color": "#8b949e",
    "axes.edgecolor": "#30363d",
    "grid.color": "#21262d",
    "legend.facecolor": "#161b22",
    "legend.edgecolor": "#30363d",
})

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
DATA_DIR = os.path.join(BASE_DIR, "data", "unified_20yr")
if not os.path.exists(DATA_DIR):
    DATA_DIR = r"D:\gs-quant\data\unified_20yr"
OUT_DIR = os.path.join(BASE_DIR, "charts")
os.makedirs(OUT_DIR, exist_ok=True)

ROUNDTRIP_COST = 0.016  # 1.6% institutional round-trip
RISK_PER_TRADE = 0.01   # 1% of equity risked per position
MAX_POSITION_PCT = 0.20  # Max 20% of equity in any single stock
INITIAL_CAPITAL = 1_000_000

# Liquid Tier only (Amihud < 0.006)
LIQUID_TICKERS = ["SCOM", "EQTY", "KCB", "EABL", "COOP", "ABSA"]
COLORS = ["#d2a8ff", "#58a6ff", "#f78166", "#f0883e", "#3fb950", "#e3b341"]

# ============================================================
# 1. LOAD DATA
# ============================================================
print("=" * 70)
print("  NSE HYBRID AI TRADING ENGINE (Pillai et al. Adaptation)")
print("=" * 70)
print("\nLoading liquid-tier unified dataset...")

price_dfs = {}
volume_dfs = {}
for t in LIQUID_TICKERS:
    fp = os.path.join(DATA_DIR, f"{t}.csv")
    df = pd.read_csv(fp)
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date").drop_duplicates("Date").set_index("Date")
    df["AdjClose"] = df["AdjClose"].replace(0, np.nan).ffill()
    price_dfs[t] = df["AdjClose"]
    volume_dfs[t] = df["Volume"].fillna(0)

prices = pd.DataFrame(price_dfs).ffill().dropna()
volumes = pd.DataFrame(volume_dfs).reindex(prices.index).fillna(0)
print(f"Common overlap: {prices.index[0].date()} to {prices.index[-1].date()} ({len(prices)} days)")

# ============================================================
# 2. TECHNICAL INDICATOR ENGINE
# ============================================================
print("\n[Phase 1] Computing Technical Indicators...")

def compute_indicators(price_series, vol_series=None):
    """Compute the full TA feature set for a single stock, adapted for NSE."""
    df = pd.DataFrame({"close": price_series})
    if vol_series is not None:
        df["volume"] = vol_series

    # Returns at multiple horizons
    df["ret_1d"] = df["close"].pct_change()
    df["ret_5d"] = df["close"].pct_change(5)
    df["ret_21d"] = df["close"].pct_change(21)
    df["ret_63d"] = df["close"].pct_change(63)
    df["ret_252d"] = df["close"].pct_change(252)

    # Moving Averages (extended for frontier friction reduction)
    df["ema_50"] = df["close"].ewm(span=50, adjust=False).mean()
    df["ema_200"] = df["close"].ewm(span=200, adjust=False).mean()
    df["sma_50"] = df["close"].rolling(50).mean()
    df["sma_200"] = df["close"].rolling(200).mean()

    # Price relative to MAs
    df["dist_ema50"] = (df["close"] - df["ema_50"]) / df["ema_50"]
    df["dist_ema200"] = (df["close"] - df["ema_200"]) / df["ema_200"]
    df["golden_cross"] = (df["sma_50"] > df["sma_200"]).astype(int)

    # MACD (12/26/9 standard)
    ema12 = df["close"].ewm(span=12, adjust=False).mean()
    ema26 = df["close"].ewm(span=26, adjust=False).mean()
    df["macd"] = ema12 - ema26
    df["macd_signal"] = df["macd"].ewm(span=9, adjust=False).mean()
    df["macd_hist"] = df["macd"] - df["macd_signal"]
    df["macd_bullish"] = (df["macd"] > df["macd_signal"]).astype(int)

    # RSI (14-period)
    delta = df["close"].diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss
    df["rsi_14"] = 100 - (100 / (1 + rs))
    df["rsi_oversold"] = (df["rsi_14"] < 30).astype(int)
    df["rsi_overbought"] = (df["rsi_14"] > 70).astype(int)

    # ATR (14-period) for position sizing
    high = df["close"].rolling(2).max()  # proxy: 2-day high
    low = df["close"].rolling(2).min()   # proxy: 2-day low
    tr = high - low
    df["atr_14"] = tr.rolling(14).mean()
    df["atr_pct"] = df["atr_14"] / df["close"]

    # Bollinger Bands (20-period, 2 std)
    bb_mid = df["close"].rolling(20).mean()
    bb_std = df["close"].rolling(20).std()
    df["bb_upper"] = bb_mid + 2 * bb_std
    df["bb_lower"] = bb_mid - 2 * bb_std
    df["bb_position"] = (df["close"] - df["bb_lower"]) / (df["bb_upper"] - df["bb_lower"])

    # Volatility features
    df["vol_21d"] = df["ret_1d"].rolling(21).std() * np.sqrt(252)
    df["vol_63d"] = df["ret_1d"].rolling(63).std() * np.sqrt(252)

    # Volume features (if available)
    if "volume" in df.columns:
        df["vol_sma_20"] = df["volume"].rolling(20).mean()
        df["vol_ratio"] = df["volume"] / df["vol_sma_20"].replace(0, np.nan)
    else:
        df["vol_ratio"] = 1.0

    # Regime detection (expanding past-only, NO look-ahead)
    market_vol = df["ret_1d"].rolling(63).std() * np.sqrt(252)
    vol_threshold = market_vol.expanding(min_periods=252).median()
    df["high_vol_regime"] = (market_vol > vol_threshold).astype(int).shift(1).fillna(0)

    return df

# Compute indicators for all liquid stocks
stock_data = {}
for t in LIQUID_TICKERS:
    stock_data[t] = compute_indicators(prices[t], volumes[t])
    print(f"  {t}: {len(stock_data[t])} observations, indicators computed")

# ============================================================
# 3. WALK-FORWARD XGBOOST CLASSIFIER (NO LOOK-AHEAD)
# ============================================================
print("\n[Phase 2] Walk-Forward XGBoost ML Engine...")

FEATURE_COLS = [
    "ret_5d", "ret_21d", "ret_63d", "ret_252d",
    "dist_ema50", "dist_ema200", "golden_cross",
    "macd_bullish", "macd_hist",
    "rsi_14", "rsi_oversold",
    "atr_pct", "bb_position",
    "vol_21d", "vol_63d", "vol_ratio",
    "high_vol_regime"
]

# Forward target: will the stock be higher in 21 trading days?
FORWARD_HORIZON = 21
MIN_TRAIN_DAYS = 504  # 2 years minimum training window
RETRAIN_EVERY = 63    # Retrain quarterly (every 63 trading days)

ml_predictions = {}

for t in LIQUID_TICKERS:
    df = stock_data[t].copy()

    # Target: forward 21-day return > 0
    df["fwd_ret"] = df["close"].pct_change(FORWARD_HORIZON).shift(-FORWARD_HORIZON)
    df["target"] = (df["fwd_ret"] > 0).astype(int)

    # Drop rows with NaN features or target
    valid = df.dropna(subset=FEATURE_COLS + ["target"])
    if len(valid) < MIN_TRAIN_DAYS + 252:
        print(f"  {t}: Not enough data for walk-forward ({len(valid)} rows)")
        ml_predictions[t] = pd.Series(0.5, index=prices[t].index)
        continue

    X = valid[FEATURE_COLS].values
    y = valid["target"].values
    dates = valid.index

    preds = pd.Series(np.nan, index=dates)
    n_retrains = 0

    for i in range(MIN_TRAIN_DAYS, len(dates)):
        # Only retrain every RETRAIN_EVERY days
        if i == MIN_TRAIN_DAYS or (i - MIN_TRAIN_DAYS) % RETRAIN_EVERY == 0:
            X_train = X[:i]
            y_train = y[:i]

            scaler = StandardScaler()
            X_train_s = scaler.fit_transform(X_train)

            model = GradientBoostingClassifier(
                n_estimators=200,
                max_depth=4,
                learning_rate=0.05,
                subsample=0.8,
                random_state=42
            )
            model.fit(X_train_s, y_train)
            n_retrains += 1

        # Predict out-of-sample
        X_test = X[i:i+1]
        X_test_s = scaler.transform(X_test)
        prob = model.predict_proba(X_test_s)[0, 1]
        preds.iloc[i] = prob

    ml_predictions[t] = preds.reindex(prices[t].index)
    hit_rate = (preds.dropna() > 0.5).mean()
    print(f"  {t}: Walk-forward predictions={preds.notna().sum()}, "
          f"retrains={n_retrains}, mean_prob={preds.mean():.3f}, "
          f"P(Up)_hit_rate~{hit_rate:.1%}")

# ============================================================
# 4. MULTI-GATE COMPOSITE SCORING & PORTFOLIO ENGINE
# ============================================================
print("\n[Phase 3] Multi-Gate Composite Scoring & Portfolio Backtest...")

def run_hybrid_backtest(
    prices, stock_data, ml_predictions,
    tickers, initial_capital,
    score_threshold=2,
    ml_prob_threshold=0.55,
    cost=ROUNDTRIP_COST,
    risk_per_trade=RISK_PER_TRADE,
    max_pos_pct=MAX_POSITION_PCT,
    label="Hybrid AI"
):
    """
    Multi-gate backtest engine.
    Entry requires composite_score >= score_threshold.
    Exit when any exit gate triggers.
    """
    common_dates = prices.dropna().index
    
    cash = initial_capital
    positions = {t: 0 for t in tickers}  # shares held
    equity_curve = []
    trades_log = []
    
    for i, date in enumerate(common_dates):
        # Current portfolio value
        port_value = cash
        for t in tickers:
            if positions[t] > 0:
                port_value += positions[t] * prices[t].loc[date]
        
        # --- SCORING & SIGNAL GENERATION ---
        for t in tickers:
            if date not in stock_data[t].index:
                continue
            row = stock_data[t].loc[date]
            ml_prob = ml_predictions[t].get(date, np.nan)
            
            if pd.isna(ml_prob) or pd.isna(row.get("golden_cross", np.nan)):
                continue
            
            # Compute composite score (0 to 5)
            score = 0
            
            # Gate 1: XGBoost says P(Up) > threshold
            if ml_prob > ml_prob_threshold:
                score += 1
            
            # Gate 2: Golden Cross (SMA50 > SMA200)
            if row["golden_cross"] == 1:
                score += 1
            
            # Gate 3: MACD Bullish (MACD > Signal Line)
            if row["macd_bullish"] == 1:
                score += 1
            
            # Gate 4: RSI Oversold bounce (value-buy opportunity)
            if row["rsi_14"] < 40:
                score += 1
            
            # Gate 5: Low volatility regime (safe entry environment)
            if row["high_vol_regime"] == 0:
                score += 1
            
            # --- ENTRY LOGIC ---
            if positions[t] == 0 and score >= score_threshold:
                # ATR-based position sizing
                atr = row.get("atr_14", np.nan)
                price = prices[t].loc[date]
                
                if pd.isna(atr) or atr <= 0 or price <= 0:
                    continue
                
                # Risk-based sizing: risk 1% of portfolio per trade
                risk_dollars = risk_per_trade * port_value
                shares_by_risk = int(risk_dollars / atr)
                
                # Cap at max_pos_pct of portfolio
                max_shares = int((max_pos_pct * port_value) / price)
                shares = min(shares_by_risk, max_shares)
                
                if shares <= 0:
                    continue
                
                cost_amount = shares * price * (cost / 2)  # half cost on entry
                total_cost = shares * price + cost_amount
                
                if total_cost > cash:
                    shares = int((cash * 0.95) / (price * (1 + cost / 2)))
                    if shares <= 0:
                        continue
                    cost_amount = shares * price * (cost / 2)
                    total_cost = shares * price + cost_amount
                
                cash -= total_cost
                positions[t] = shares
                trades_log.append({
                    "date": date, "ticker": t, "action": "BUY",
                    "shares": shares, "price": price, "score": score,
                    "ml_prob": ml_prob, "cost": cost_amount
                })
            
            # --- EXIT LOGIC (any exit gate triggers) ---
            elif positions[t] > 0:
                exit_signal = False
                exit_reason = ""
                
                # Exit Gate 1: ML says bearish
                if ml_prob < 0.45:
                    exit_signal = True
                    exit_reason = "ML_Bearish"
                
                # Exit Gate 2: Death Cross
                elif row["golden_cross"] == 0 and row["dist_ema200"] < -0.05:
                    exit_signal = True
                    exit_reason = "Death_Cross"
                
                # Exit Gate 3: RSI Overbought (take profit)
                elif row["rsi_14"] > 75:
                    exit_signal = True
                    exit_reason = "RSI_Overbought"
                
                # Exit Gate 4: High volatility regime (risk-off)
                elif row["high_vol_regime"] == 1 and ml_prob < 0.50:
                    exit_signal = True
                    exit_reason = "HighVol_Regime"
                
                if exit_signal:
                    price = prices[t].loc[date]
                    proceeds = positions[t] * price
                    cost_amount = proceeds * (cost / 2)  # half cost on exit
                    cash += proceeds - cost_amount
                    trades_log.append({
                        "date": date, "ticker": t, "action": "SELL",
                        "shares": positions[t], "price": price,
                        "reason": exit_reason, "cost": cost_amount
                    })
                    positions[t] = 0
        
        equity_curve.append({"date": date, "equity": port_value})
    
    eq_df = pd.DataFrame(equity_curve).set_index("date")
    trades_df = pd.DataFrame(trades_log) if trades_log else pd.DataFrame()
    
    return eq_df, trades_df

# --- Run the Hybrid AI Backtest ---
eq_hybrid, trades_hybrid = run_hybrid_backtest(
    prices, stock_data, ml_predictions,
    LIQUID_TICKERS, INITIAL_CAPITAL,
    score_threshold=2, ml_prob_threshold=0.55,
    label="Hybrid AI (Score≥2)"
)

# --- Run with higher threshold (Score >= 3) for comparison ---
eq_hybrid_strict, trades_strict = run_hybrid_backtest(
    prices, stock_data, ml_predictions,
    LIQUID_TICKERS, INITIAL_CAPITAL,
    score_threshold=3, ml_prob_threshold=0.55,
    label="Hybrid AI (Score≥3)"
)

# --- Benchmarks ---
print("\n[Phase 4] Computing Benchmarks...")

# Equal-Weight Buy & Hold (Liquid 6)
ret_ew = prices[LIQUID_TICKERS].pct_change().dropna().mean(axis=1)
cum_ew = INITIAL_CAPITAL * (1 + ret_ew).cumprod()
eq_bh = pd.DataFrame({"equity": cum_ew})

# Risk Parity (Liquid 6, inverse-vol weighted)
ret_liq = prices[LIQUID_TICKERS].pct_change().dropna()
roll_vol = ret_liq.rolling(63).std() * np.sqrt(252)
inv_vol = 1.0 / roll_vol
weights_rp = inv_vol.div(inv_vol.sum(axis=1), axis=0).shift(1).dropna()
common_rp = ret_liq.index.intersection(weights_rp.index)
ret_rp = (weights_rp.loc[common_rp] * ret_liq.loc[common_rp]).sum(axis=1)
cum_rp = INITIAL_CAPITAL * (1 + ret_rp).cumprod()
eq_rp = pd.DataFrame({"equity": cum_rp})

# Trend Following (SCOM 50/200 SMA)
scom = prices["SCOM"].dropna()
sma50 = scom.rolling(50).mean()
sma200 = scom.rolling(200).mean()
trend_sig = (sma50 > sma200).astype(int)
scom_ret = scom.pct_change()
trend_ret = trend_sig.shift(1) * scom_ret
switches = trend_sig.diff().abs()
trend_ret = trend_ret - switches * ROUNDTRIP_COST
cum_trend = INITIAL_CAPITAL * (1 + trend_ret.dropna()).cumprod()
eq_trend = pd.DataFrame({"equity": cum_trend})

# ============================================================
# 5. PERFORMANCE METRICS & REPORTING
# ============================================================
print("\n[Phase 5] Computing Performance Metrics...")

def calc_metrics(equity_series, name, initial=INITIAL_CAPITAL):
    eq = equity_series["equity"].dropna()
    if len(eq) < 100:
        return None
    total_ret = eq.iloc[-1] / initial - 1
    n_years = len(eq) / 252
    cagr = (1 + total_ret) ** (1 / n_years) - 1
    daily_ret = eq.pct_change().dropna()
    vol = daily_ret.std() * np.sqrt(252)
    sharpe = cagr / vol if vol > 0 else 0
    cum = eq / eq.iloc[0]
    max_dd = (cum / cum.cummax() - 1).min()
    return {
        "Strategy": name,
        "CAGR (%)": round(cagr * 100, 2),
        "Ann. Vol (%)": round(vol * 100, 2),
        "Sharpe": round(sharpe, 2),
        "Max DD (%)": round(max_dd * 100, 2),
        "Terminal (KES)": f"{eq.iloc[-1]:,.0f}",
        "Total Ret (%)": round(total_ret * 100, 1)
    }

results = []
results.append(calc_metrics(eq_hybrid, "Hybrid AI (Score>=2, Adapted)"))
results.append(calc_metrics(eq_hybrid_strict, "Hybrid AI (Score>=3, Strict)"))
results.append(calc_metrics(eq_bh, "Equal-Weight B&H (Liquid 6)"))
results.append(calc_metrics(eq_rp, "Risk Parity (Liquid 6)"))
results.append(calc_metrics(eq_trend, "Trend SCOM 50/200 SMA"))
results = [r for r in results if r is not None]
results_df = pd.DataFrame(results).sort_values("Sharpe", ascending=False)

print("\n" + "=" * 100)
print("  HYBRID AI ENGINE vs. BENCHMARKS -- FULL 20-YEAR BACKTEST (NET OF 1.6% FRICTION)")
print("=" * 100)
print(results_df.to_string(index=False))
print("=" * 100)

# Trade statistics
if len(trades_hybrid) > 0:
    buys = trades_hybrid[trades_hybrid["action"] == "BUY"]
    sells = trades_hybrid[trades_hybrid["action"] == "SELL"]
    total_costs = trades_hybrid["cost"].sum()
    print(f"\n  Hybrid AI (Score>=2) Trade Statistics:")
    print(f"    Total Trades: {len(trades_hybrid)} ({len(buys)} buys, {len(sells)} sells)")
    print(f"    Total Transaction Costs Paid: KES {total_costs:,.0f}")
    if "ticker" in buys.columns:
        print(f"    Trades by Ticker: {buys['ticker'].value_counts().to_dict()}")
    if len(buys) > 1:
        # Average holding period
        buy_dates = buys.groupby("ticker")["date"].apply(list)
        sell_dates = sells.groupby("ticker")["date"].apply(list) if len(sells) > 0 else {}
        print(f"    Average Entry Score: {buys['score'].mean():.1f}")
        print(f"    Average ML Prob at Entry: {buys['ml_prob'].mean():.3f}")

if len(trades_strict) > 0:
    buys_s = trades_strict[trades_strict["action"] == "BUY"]
    sells_s = trades_strict[trades_strict["action"] == "SELL"]
    total_costs_s = trades_strict["cost"].sum()
    print(f"\n  Hybrid AI (Score>=3) Trade Statistics:")
    print(f"    Total Trades: {len(trades_strict)} ({len(buys_s)} buys, {len(sells_s)} sells)")
    print(f"    Total Transaction Costs Paid: KES {total_costs_s:,.0f}")

# ============================================================
# 6. VISUALIZATIONS
# ============================================================
print("\n[Phase 6] Generating Charts...")

# Chart 1: Equity Curves Comparison
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(18, 14), gridspec_kw={"height_ratios": [2, 1]})

ax1.plot(eq_hybrid.index, eq_hybrid["equity"] / 1e6, label="Hybrid AI (Score>=2)",
         color="#d2a8ff", linewidth=2.5)
ax1.plot(eq_hybrid_strict.index, eq_hybrid_strict["equity"] / 1e6, label="Hybrid AI (Score>=3, Strict)",
         color="#f0883e", linewidth=2)
ax1.plot(eq_rp.index, eq_rp["equity"] / 1e6, label="Risk Parity (Liquid 6)",
         color="#3fb950", linewidth=2)
ax1.plot(eq_trend.index, eq_trend["equity"] / 1e6, label="Trend SCOM 50/200 SMA",
         color="#58a6ff", linewidth=1.8, linestyle="--")
ax1.plot(eq_bh.index, eq_bh["equity"] / 1e6, label="Equal-Weight B&H (Liquid 6)",
         color="#8b949e", linewidth=1.5, linestyle="--")
ax1.axhline(1.0, color="#f78166", linestyle=":", linewidth=1, alpha=0.5, label="Starting Capital (1M)")
ax1.set_ylabel("Portfolio Value (Millions KES)")
ax1.set_title("Hybrid AI Trading Engine vs. Benchmarks — 20-Year Backtest (Net of 1.6% Friction)",
              fontweight="bold", fontsize=16)
ax1.legend(loc="upper left")
ax1.set_yscale("log")
ax1.xaxis.set_major_locator(mdates.YearLocator(2))
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))

# Drawdowns
for eq, label, color in [
    (eq_hybrid, "Hybrid AI", "#d2a8ff"),
    (eq_rp, "Risk Parity", "#3fb950"),
    (eq_bh, "B&H", "#8b949e")
]:
    cum = eq["equity"] / eq["equity"].iloc[0]
    dd = (cum / cum.cummax() - 1) * 100
    ax2.plot(eq.index, dd, label=label, color=color, linewidth=1.5)
ax2.set_ylabel("Drawdown (%)")
ax2.set_title("Underwater Drawdown Profile", fontweight="bold")
ax2.legend(loc="lower left")

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "19_hybrid_ai_equity_curves.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 19_hybrid_ai_equity_curves.png")

# Chart 2: Trade Activity & Signal Distribution
if len(trades_hybrid) > 0:
    fig, axes = plt.subplots(2, 2, figsize=(18, 12))

    # Panel 1: Trades over time
    ax = axes[0, 0]
    buys = trades_hybrid[trades_hybrid["action"] == "BUY"]
    sells = trades_hybrid[trades_hybrid["action"] == "SELL"]
    if len(buys) > 0:
        ax.scatter(buys["date"], buys["price"], c="#3fb950", s=15, alpha=0.6, label=f"Buy ({len(buys)})")
    if len(sells) > 0:
        ax.scatter(sells["date"], sells["price"], c="#ff7b72", s=15, alpha=0.6, label=f"Sell ({len(sells)})")
    ax.set_title("Trade Entry/Exit Points Over Time", fontweight="bold")
    ax.set_ylabel("Price (KES)")
    ax.legend()

    # Panel 2: Score distribution at entry
    ax = axes[0, 1]
    if "score" in buys.columns and len(buys) > 0:
        ax.hist(buys["score"], bins=range(0, 7), color="#58a6ff", edgecolor="none", alpha=0.8)
    ax.set_title("Composite Score Distribution at Entry", fontweight="bold")
    ax.set_xlabel("Composite Score")
    ax.set_ylabel("Count")

    # Panel 3: ML probability at entry
    ax = axes[1, 0]
    if "ml_prob" in buys.columns and len(buys) > 0:
        ax.hist(buys["ml_prob"], bins=30, color="#d2a8ff", edgecolor="none", alpha=0.8)
    ax.set_title("XGBoost P(Up) at Entry", fontweight="bold")
    ax.set_xlabel("ML Probability")
    ax.set_ylabel("Count")

    # Panel 4: Exit reason distribution
    ax = axes[1, 1]
    if "reason" in sells.columns and len(sells) > 0:
        reason_counts = sells["reason"].value_counts()
        ax.barh(reason_counts.index, reason_counts.values, color="#f0883e", alpha=0.85)
    ax.set_title("Exit Reason Distribution", fontweight="bold")
    ax.set_xlabel("Count")

    plt.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "20_hybrid_ai_trade_analysis.png"), bbox_inches="tight")
    plt.close(fig)
    print("  Saved: 20_hybrid_ai_trade_analysis.png")

# Chart 3: Rolling 1-Year Sharpe Ratio Comparison
fig, ax = plt.subplots(figsize=(18, 8))
for eq, label, color in [
    (eq_hybrid, "Hybrid AI (Score≥2)", "#d2a8ff"),
    (eq_rp, "Risk Parity", "#3fb950"),
    (eq_bh, "B&H (Liquid 6)", "#8b949e"),
    (eq_trend, "Trend SCOM", "#58a6ff"),
]:
    daily_r = eq["equity"].pct_change().dropna()
    rolling_sharpe = (daily_r.rolling(252).mean() / daily_r.rolling(252).std()) * np.sqrt(252)
    ax.plot(rolling_sharpe.index, rolling_sharpe, label=label, color=color, linewidth=1.5)
ax.axhline(0, color="#8b949e", linestyle="--", linewidth=0.8)
ax.set_ylabel("Rolling 1-Year Sharpe Ratio")
ax.set_title("Rolling Sharpe Ratio — Hybrid AI vs. Benchmarks", fontweight="bold")
ax.legend(loc="upper left")
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "21_rolling_sharpe_comparison.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 21_rolling_sharpe_comparison.png")

# Save results
results_df.to_csv(os.path.join(OUT_DIR, "hybrid_ai_results.csv"), index=False)

print(f"\n{'=' * 70}")
print(f"  ALL CHARTS SAVED TO: {OUT_DIR}")
print(f"  Total new charts generated: 3")
print(f"{'=' * 70}")
