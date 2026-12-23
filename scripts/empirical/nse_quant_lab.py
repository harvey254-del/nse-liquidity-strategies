"""
=============================================================================
 NSE QUANTITATIVE RESEARCH LABORATORY — 20-YEAR EMPIRICAL EDGE SEARCH
 4th Street Quantitative Capital | Alpha Xi Holdings
 Dataset: 2007-01-02 to 2026-09-25 | 11 Liquid Blue Chips | 4,917 Trading Days
=============================================================================
 Tests EVERY reasonable quantitative method to find exploitable edges:
   1.  Cross-Sectional Momentum (1M, 3M, 6M, 12M)
   2.  Time-Series Momentum / Trend Following (SMA, EMA crossovers)
   3.  Mean Reversion (Bollinger Bands, RSI, Z-Score)
   4.  Pairs / Statistical Arbitrage (Cointegration)
   5.  Volatility Targeting & Inverse-Vol Weighting
   6.  Calendar Anomalies (Day-of-Week, Month-of-Year, Turn-of-Month)
   7.  Machine Learning Signals (Random Forest, Gradient Boosting)
   8.  Risk Parity Portfolio
   9.  Regime Detection (Rolling Volatility Regimes)
  10.  Monte Carlo Forward Simulation
=============================================================================
"""

import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
from scipy import stats
from scipy.signal import argrelextrema
import statsmodels.api as sm
from statsmodels.tsa.stattools import coint, adfuller
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import TimeSeriesSplit

warnings.filterwarnings("ignore")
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
os.makedirs(OUT_DIR, exist_ok=True)

TICKERS = ["EQTY", "KCB", "COOP", "SCOM", "EABL", "BAT", "SCBK", "ABSA", "NCBA", "DTK", "KEGN"]
COLORS = ["#58a6ff", "#f78166", "#3fb950", "#d2a8ff", "#f0883e",
          "#79c0ff", "#56d364", "#e3b341", "#ff7b72", "#a5d6ff", "#8b949e"]
TICKER_COLORS = dict(zip(TICKERS, COLORS))

ROUNDTRIP_COST = 0.032  # 3.2% NSE friction

# ============================================================
# 1. LOAD DATA
# ============================================================
print("Loading 20-year unified dataset...")
dfs = {}
vols = {}
for t in TICKERS:
    fp = os.path.join(DATA_DIR, f"{t}.csv")
    df = pd.read_csv(fp)
    df["Date"] = pd.to_datetime(df["Date"])
    df = df.sort_values("Date").drop_duplicates("Date").set_index("Date")
    dfs[t] = df["AdjClose"].replace(0, np.nan).ffill()
    vols[t] = df["Volume"].fillna(0)

prices = pd.DataFrame(dfs).ffill().dropna(how="all")
volumes = pd.DataFrame(vols).reindex(prices.index).fillna(0)
turnovers = prices * volumes
returns = prices.pct_change().dropna(how="all")

# Also load BAMB for the microstructure study
bamb_fp = os.path.join(DATA_DIR, "BAMB.csv")
if os.path.exists(bamb_fp):
    bdf = pd.read_csv(bamb_fp)
    bdf["Date"] = pd.to_datetime(bdf["Date"])
    bdf = bdf.sort_values("Date").drop_duplicates("Date").set_index("Date")
    bamb_price = bdf["AdjClose"].replace(0, np.nan).ffill()
    bamb_vol = bdf["Volume"].fillna(0)
    bamb_turnover = bamb_price * bamb_vol
else:
    bamb_price, bamb_vol, bamb_turnover = None, None, None

# Common date range where all 11 tickers exist (from Dec 2008)
common_start = prices.dropna().index[0]
prices_common = prices.loc[common_start:].dropna()
volumes_common = volumes.loc[common_start:].reindex(prices_common.index).fillna(0)
turnovers_common = prices_common * volumes_common
returns_common = prices_common.pct_change().dropna()

print(f"Full dataset: {prices.index[0].date()} to {prices.index[-1].date()} ({len(prices)} days)")
print(f"Common universe (all 11): {prices_common.index[0].date()} to {prices_common.index[-1].date()} ({len(prices_common)} days)")

monthly_prices = prices_common.resample("ME").last()
monthly_returns = monthly_prices.pct_change().dropna()

# ============================================================
# CHART 1: 20-YEAR INDEXED PRICE PERFORMANCE (LOG SCALE)
# ============================================================
print("\n[Chart 1] 20-Year Indexed Performance...")
fig, ax = plt.subplots(figsize=(18, 10))
for t in TICKERS:
    s = prices[t].dropna()
    indexed = s / s.iloc[0] * 100
    ax.plot(indexed.index, indexed, label=f"{t} ({indexed.iloc[-1]:.0f})",
            color=TICKER_COLORS[t], linewidth=1.5, alpha=0.9)

ax.set_yscale("log")
ax.set_ylabel("Indexed Value (Start = 100, Log Scale)")
ax.set_title("NSE 20-Year Indexed Price Performance (2007–2026) — Split-Adjusted", fontweight="bold", fontsize=18)
ax.legend(loc="upper left", ncol=3)
ax.xaxis.set_major_locator(mdates.YearLocator(2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "01_20yr_indexed_performance.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 01_20yr_indexed_performance.png")

# ============================================================
# CHART 2: CORRELATION HEATMAP
# ============================================================
print("[Chart 2] Return Correlation Heatmap...")
corr = returns_common.corr()
fig, ax = plt.subplots(figsize=(12, 10))
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
cmap = sns.diverging_palette(220, 20, as_cmap=True)
sns.heatmap(corr, mask=mask, cmap=cmap, center=0, annot=True, fmt=".2f",
            square=True, linewidths=0.5, ax=ax,
            annot_kws={"size": 11, "color": "#c9d1d9"},
            cbar_kws={"shrink": 0.8})
ax.set_title("Daily Return Correlation Matrix — 11 NSE Blue Chips (2009–2026)", fontweight="bold")
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "02_correlation_heatmap.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 02_correlation_heatmap.png")

# ============================================================
# CHART 3: ROLLING 1-YEAR VOLATILITY
# ============================================================
print("[Chart 3] Rolling Annualized Volatility...")
rolling_vol = returns_common.rolling(252).std() * np.sqrt(252) * 100
fig, ax = plt.subplots(figsize=(18, 9))
for t in TICKERS:
    ax.plot(rolling_vol.index, rolling_vol[t], label=t, color=TICKER_COLORS[t], alpha=0.7, linewidth=1.2)
ax.set_ylabel("Annualized Volatility (%)")
ax.set_title("Rolling 1-Year Annualized Volatility — NSE Blue Chips (2009–2026)", fontweight="bold")
ax.legend(loc="upper right", ncol=3)
ax.xaxis.set_major_locator(mdates.YearLocator(2))
ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "03_rolling_volatility.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 03_rolling_volatility.png")

# ============================================================
# CHART 4: RETURN DISTRIBUTION (HISTOGRAMS + QQ PLOTS)
# ============================================================
print("[Chart 4] Return Distributions...")
fig, axes = plt.subplots(3, 4, figsize=(20, 14))
axes = axes.flatten()
for idx, t in enumerate(TICKERS):
    ax = axes[idx]
    r = returns_common[t].dropna()
    ax.hist(r * 100, bins=80, density=True, alpha=0.7, color=TICKER_COLORS[t], edgecolor="none")
    # Overlay normal
    xmin, xmax = ax.get_xlim()
    x = np.linspace(xmin, xmax, 200)
    mu, sigma = r.mean() * 100, r.std() * 100
    ax.plot(x, stats.norm.pdf(x, mu, sigma), color="#f0883e", linewidth=2, linestyle="--")
    skew_val = r.skew()
    kurt_val = r.kurtosis()
    ax.set_title(f"{t}\nSkew={skew_val:.2f} Kurt={kurt_val:.1f}", fontsize=11)
    ax.set_xlabel("Daily Return (%)")
# Hide last subplot
axes[-1].set_visible(False)
fig.suptitle("Daily Return Distributions vs Normal — Fat Tails & Skew Analysis", fontweight="bold", fontsize=16, y=1.01)
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "04_return_distributions.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 04_return_distributions.png")

# ============================================================
# STRATEGY 1: CROSS-SECTIONAL MOMENTUM
# ============================================================
print("\n[Strategy 1] Cross-Sectional Momentum...")

def run_momentum(monthly_prices, monthly_returns, lookback, top_n, cost=ROUNDTRIP_COST):
    past_ret = (monthly_prices / monthly_prices.shift(lookback) - 1).shift(1)
    strat_rets, turnovers, dates = [], [], []
    prev_pf = set()
    for i in range(lookback + 1, len(monthly_prices)):
        dt = monthly_prices.index[i]
        scores = past_ret.loc[dt].dropna()
        if len(scores) < top_n:
            continue
        top = scores.nlargest(top_n).index.tolist()
        r = monthly_returns.loc[dt, top].mean()
        to = len(set(top) - prev_pf) / top_n
        strat_rets.append(r - to * cost)
        turnovers.append(to)
        dates.append(dt)
        prev_pf = set(top)
    return pd.Series(strat_rets, index=dates)

# Equal-weight benchmark
ew_ret = monthly_returns.mean(axis=1)

configs = [(1, 3, "1M-Top3"), (3, 3, "3M-Top3"), (6, 3, "6M-Top3"), (12, 3, "12M-Top3"), (12, 2, "12M-Top2")]
mom_series = {}
for lb, tn, label in configs:
    mom_series[label] = run_momentum(monthly_prices, monthly_returns, lb, tn)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(18, 12), gridspec_kw={"height_ratios": [3, 1]})
colors_mom = ["#ff7b72", "#f0883e", "#d2a8ff", "#3fb950", "#58a6ff"]
# Equity curves
cumew = (1 + ew_ret).cumprod()
ax1.plot(cumew.index, cumew, label="Equal-Weight B&H", color="#8b949e", linewidth=2.5, linestyle="--")
for (label, s), c in zip(mom_series.items(), colors_mom):
    cum = (1 + s).cumprod()
    ax1.plot(cum.index, cum, label=f"{label} (Net)", color=c, linewidth=1.8)
ax1.set_ylabel("Growth of KES 1 (Net of 3.2% Friction)")
ax1.set_title("Cross-Sectional Momentum Strategies — Net of NSE Friction (2009–2026)", fontweight="bold")
ax1.legend(loc="upper left")
ax1.set_yscale("log")
# Drawdowns
for (label, s), c in zip(mom_series.items(), colors_mom):
    cum = (1 + s).cumprod()
    dd = cum / cum.cummax() - 1
    ax2.fill_between(dd.index, dd * 100, 0, alpha=0.3, color=c, label=label)
ax2.set_ylabel("Drawdown (%)")
ax2.set_title("Underwater Chart — Drawdowns from Peak")
ax2.legend(loc="lower left", ncol=5, fontsize=9)
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "05_momentum_equity_curves.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 05_momentum_equity_curves.png")

# ============================================================
# STRATEGY 2: TIME-SERIES TREND FOLLOWING (SMA CROSSOVERS)
# ============================================================
print("[Strategy 2] Time-Series Trend Following (SMA Crossovers)...")

def sma_crossover_strategy(price_series, fast=50, slow=200, cost_per_switch=0.016):
    """Buy when fast SMA > slow SMA, otherwise hold cash (0% return)."""
    sma_fast = price_series.rolling(fast).mean()
    sma_slow = price_series.rolling(slow).mean()
    signal = (sma_fast > sma_slow).astype(int)
    daily_ret = price_series.pct_change()
    strat_ret = signal.shift(1) * daily_ret
    # Deduct cost on signal changes
    switches = signal.diff().abs()
    strat_ret = strat_ret - switches * cost_per_switch
    return strat_ret.dropna(), signal

trend_results = {}
for t in ["EQTY", "KCB", "SCOM", "EABL", "COOP"]:
    s = prices_common[t].dropna()
    ret, sig = sma_crossover_strategy(s, 50, 200)
    trend_results[t] = ret

fig, axes = plt.subplots(2, 1, figsize=(18, 12), gridspec_kw={"height_ratios": [2, 1]})
# Top: Price with SMAs for EQTY
ax = axes[0]
eqty = prices_common["EQTY"].dropna()
ax.plot(eqty.index, eqty, label="EQTY Price", color="#58a6ff", linewidth=1.5, alpha=0.9)
sma50 = eqty.rolling(50).mean()
sma200 = eqty.rolling(200).mean()
ax.plot(sma50.index, sma50, label="50-Day SMA", color="#3fb950", linewidth=1.2, linestyle="--")
ax.plot(sma200.index, sma200, label="200-Day SMA", color="#f78166", linewidth=1.2, linestyle="--")
# Shade buy periods
signal = (sma50 > sma200).astype(int)
for i in range(1, len(signal)):
    if signal.iloc[i] == 1:
        ax.axvspan(signal.index[i-1], signal.index[i], alpha=0.04, color="#3fb950")
ax.set_title("EQTY — 50/200 SMA Crossover Trend Following (Buy=Green Shade)", fontweight="bold")
ax.legend(loc="upper left")
ax.set_ylabel("Price (KES)")

# Bottom: Cumulative returns comparison
ax2 = axes[1]
for t, c in zip(["EQTY", "KCB", "SCOM", "EABL", "COOP"], COLORS[:5]):
    cum = (1 + trend_results[t]).cumprod()
    ax2.plot(cum.index, cum, label=f"{t} Trend", color=c, linewidth=1.5)
# Buy-and-hold benchmark for EQTY
bh = (1 + prices_common["EQTY"].pct_change().dropna()).cumprod()
ax2.plot(bh.index, bh / bh.iloc[0], label="EQTY B&H", color="#8b949e", linewidth=2, linestyle="--")
ax2.set_yscale("log")
ax2.set_title("Trend Following Equity Curves (Net of 1.6% Per Switch)", fontweight="bold")
ax2.legend(loc="upper left", ncol=3)
ax2.set_ylabel("Growth of KES 1")
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "06_trend_following_sma.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 06_trend_following_sma.png")

# ============================================================
# STRATEGY 3: MEAN REVERSION (BOLLINGER BANDS)
# ============================================================
print("[Strategy 3] Mean Reversion — Bollinger Band Strategy...")

def bollinger_strategy(price_series, window=60, num_std=2.0, cost=0.032):
    """Buy when price touches lower band, sell at mid-band."""
    mid = price_series.rolling(window).mean()
    std = price_series.rolling(window).std()
    upper = mid + num_std * std
    lower = mid - num_std * std
    
    daily_ret = price_series.pct_change()
    position = pd.Series(0, index=price_series.index)
    
    for i in range(window, len(price_series)):
        if price_series.iloc[i] <= lower.iloc[i]:
            position.iloc[i] = 1  # Buy
        elif price_series.iloc[i] >= mid.iloc[i] and position.iloc[i-1] == 1:
            position.iloc[i] = 0  # Sell at mid
        else:
            position.iloc[i] = position.iloc[i-1]
    
    strat_ret = position.shift(1) * daily_ret
    switches = position.diff().abs()
    strat_ret = strat_ret - switches * (cost / 2)  # half roundtrip per switch
    return strat_ret.dropna(), mid, upper, lower

# Run on EQTY
eqty_price = prices_common["EQTY"].dropna()
bb_ret, bb_mid, bb_upper, bb_lower = bollinger_strategy(eqty_price)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(18, 12), gridspec_kw={"height_ratios": [2, 1]})
# Recent 3 years for clarity
recent_start = "2023-01-01"
p = eqty_price.loc[recent_start:]
ax1.plot(p.index, p, label="EQTY Price", color="#58a6ff", linewidth=1.5)
ax1.plot(p.index, bb_mid.loc[recent_start:], label="60-Day SMA", color="#e3b341", linewidth=1.2, linestyle="--")
ax1.fill_between(p.index, bb_upper.loc[recent_start:], bb_lower.loc[recent_start:],
                  alpha=0.15, color="#d2a8ff", label="Bollinger Bands (2σ)")
ax1.set_title("EQTY — Bollinger Band Mean Reversion (2023–2026 Closeup)", fontweight="bold")
ax1.legend(loc="upper left")
ax1.set_ylabel("Price (KES)")

# Cumulative returns
bb_results = {}
for t in TICKERS[:6]:
    r, _, _, _ = bollinger_strategy(prices_common[t].dropna())
    bb_results[t] = r

for t, c in zip(list(bb_results.keys()), COLORS[:6]):
    cum = (1 + bb_results[t]).cumprod()
    ax2.plot(cum.index, cum, label=f"{t} Bollinger", color=c, linewidth=1.4)
ax2.set_title("Bollinger Band Mean Reversion — Equity Curves (Net of 3.2% Friction)", fontweight="bold")
ax2.legend(loc="upper left", ncol=3)
ax2.set_ylabel("Growth of KES 1")
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "07_mean_reversion_bollinger.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 07_mean_reversion_bollinger.png")

# ============================================================
# STRATEGY 4: PAIRS TRADING (EQTY vs KCB COINTEGRATION)
# ============================================================
print("[Strategy 4] Pairs Trading — EQTY/KCB Cointegration...")

pair_df = pd.DataFrame({
    "EQTY": prices_common["EQTY"],
    "KCB": prices_common["KCB"]
}).dropna()

# Log spread
log_ratio = np.log(pair_df["EQTY"] / pair_df["KCB"])

# Rolling z-score
lookback_z = 60
z_mean = log_ratio.rolling(lookback_z).mean()
z_std = log_ratio.rolling(lookback_z).std()
z_score = (log_ratio - z_mean) / z_std

# Trading signal: long spread when z < -2, short when z > 2, close at |z| < 0.5
position = pd.Series(0.0, index=z_score.index)
for i in range(1, len(z_score)):
    if z_score.iloc[i] < -2.0:
        position.iloc[i] = 1.0   # Long EQTY, Short KCB
    elif z_score.iloc[i] > 2.0:
        position.iloc[i] = -1.0  # Short EQTY, Long KCB
    elif abs(z_score.iloc[i]) < 0.5:
        position.iloc[i] = 0.0   # Flat
    else:
        position.iloc[i] = position.iloc[i-1]

spread_ret = pair_df["EQTY"].pct_change() - pair_df["KCB"].pct_change()
strat_ret_pairs = position.shift(1) * spread_ret
switches_pairs = position.diff().abs()
strat_ret_pairs = strat_ret_pairs - switches_pairs * (ROUNDTRIP_COST / 2)

# Cointegration test
score, pvalue, _ = coint(pair_df["EQTY"], pair_df["KCB"])
print(f"  Cointegration p-value: {pvalue:.4f} ({'COINTEGRATED' if pvalue < 0.05 else 'NOT cointegrated'})")

fig, axes = plt.subplots(4, 1, figsize=(18, 18), gridspec_kw={"height_ratios": [2, 1.5, 1.5, 2]})

# Panel 1: Prices
ax = axes[0]
ax.plot(pair_df.index, pair_df["EQTY"], label="EQTY", color="#58a6ff", linewidth=1.5)
ax.plot(pair_df.index, pair_df["KCB"], label="KCB", color="#f78166", linewidth=1.5)
ax.set_title(f"EQTY vs KCB Price Series — Cointegration p={pvalue:.3f}", fontweight="bold")
ax.legend(loc="upper left")
ax.set_ylabel("Price (KES)")

# Panel 2: Log Ratio
ax = axes[1]
ax.plot(log_ratio.index, log_ratio, color="#d2a8ff", linewidth=1.2)
ax.axhline(log_ratio.mean(), color="#e3b341", linestyle="--", label=f"Mean = {log_ratio.mean():.2f}")
ax.fill_between(log_ratio.index, z_mean - 2 * z_std, z_mean + 2 * z_std, alpha=0.15, color="#3fb950")
ax.set_title("Log(EQTY/KCB) Ratio with ±2σ Bands", fontweight="bold")
ax.set_ylabel("Log Ratio")
ax.legend(loc="upper left")

# Panel 3: Z-Score
ax = axes[2]
ax.plot(z_score.index, z_score, color="#79c0ff", linewidth=1)
ax.axhline(2, color="#f78166", linestyle="--", linewidth=1)
ax.axhline(-2, color="#3fb950", linestyle="--", linewidth=1)
ax.axhline(0, color="#8b949e", linestyle="-", linewidth=0.5)
ax.fill_between(z_score.index, z_score.clip(-5, -2), -2, alpha=0.3, color="#3fb950", label="Long Signal (z < -2)")
ax.fill_between(z_score.index, z_score.clip(2, 5), 2, alpha=0.3, color="#f78166", label="Short Signal (z > 2)")
ax.set_title("60-Day Rolling Z-Score of EQTY/KCB Ratio", fontweight="bold")
ax.set_ylabel("Z-Score")
ax.legend(loc="upper left")

# Panel 4: Pairs PnL
ax = axes[3]
cum_pairs = (1 + strat_ret_pairs.dropna()).cumprod()
ax.plot(cum_pairs.index, cum_pairs, color="#3fb950", linewidth=2, label="Pairs Strategy (Net)")
# Buy-and-hold EQTY for reference
bh_eqty = (1 + pair_df["EQTY"].pct_change().dropna()).cumprod()
ax.plot(bh_eqty.index, bh_eqty / bh_eqty.iloc[0], color="#58a6ff", linewidth=1.2, alpha=0.5, linestyle="--", label="EQTY Buy & Hold")
ax.set_title("Pairs Trading Cumulative Return (Market-Neutral)", fontweight="bold")
ax.set_ylabel("Growth of KES 1")
ax.legend(loc="upper left")
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "08_pairs_cointegration.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 08_pairs_cointegration.png")

# ============================================================
# STRATEGY 5: VOLATILITY TARGETING & INVERSE-VOL
# ============================================================
print("[Strategy 5] Volatility Targeting & Inverse-Vol Weighting...")

# Target 15% annual vol on equal-weight portfolio
target_vol = 0.15
ew_daily = returns_common.mean(axis=1)
rolling_vol_ew = ew_daily.rolling(63).std() * np.sqrt(252)
vol_scale = target_vol / rolling_vol_ew.clip(lower=0.05)
vol_scale = vol_scale.clip(upper=2.0)  # Max 2x leverage
vol_target_ret = vol_scale.shift(1) * ew_daily

# Inverse-vol weighting
inv_vol_window = 63
inv_vol_weights = 1.0 / (returns_common.rolling(inv_vol_window).std() * np.sqrt(252))
inv_vol_weights = inv_vol_weights.div(inv_vol_weights.sum(axis=1), axis=0)
inv_vol_ret = (inv_vol_weights.shift(1) * returns_common).sum(axis=1)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(18, 12))

# Panel 1: Equity curves
cum_ew = (1 + ew_daily).cumprod()
cum_vt = (1 + vol_target_ret.dropna()).cumprod()
cum_iv = (1 + inv_vol_ret.dropna()).cumprod()

ax1.plot(cum_ew.index, cum_ew, label="Equal-Weight", color="#8b949e", linewidth=2, linestyle="--")
ax1.plot(cum_vt.index, cum_vt, label="Vol-Targeted (15%)", color="#58a6ff", linewidth=2)
ax1.plot(cum_iv.index, cum_iv, label="Inverse-Vol Weighted", color="#3fb950", linewidth=2)
ax1.set_yscale("log")
ax1.set_title("Portfolio Construction Methods — 20-Year Comparison", fontweight="bold")
ax1.legend(loc="upper left")
ax1.set_ylabel("Growth of KES 1 (Log Scale)")

# Panel 2: Rolling Sharpe comparison
rs_ew = ew_daily.rolling(252).mean() / ew_daily.rolling(252).std() * np.sqrt(252)
rs_vt = vol_target_ret.rolling(252).mean() / vol_target_ret.rolling(252).std() * np.sqrt(252)
rs_iv = inv_vol_ret.rolling(252).mean() / inv_vol_ret.rolling(252).std() * np.sqrt(252)

ax2.plot(rs_ew.index, rs_ew, label="EW Sharpe", color="#8b949e", linewidth=1.5, alpha=0.7)
ax2.plot(rs_vt.index, rs_vt, label="Vol-Target Sharpe", color="#58a6ff", linewidth=1.5)
ax2.plot(rs_iv.index, rs_iv, label="Inv-Vol Sharpe", color="#3fb950", linewidth=1.5)
ax2.axhline(0, color="#f78166", linestyle="--", linewidth=0.8)
ax2.set_title("Rolling 1-Year Sharpe Ratio Comparison", fontweight="bold")
ax2.set_ylabel("Sharpe Ratio")
ax2.legend(loc="upper left")
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "09_vol_targeting.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 09_vol_targeting.png")

# ============================================================
# STRATEGY 6: CALENDAR ANOMALIES
# ============================================================
print("[Strategy 6] Calendar Anomalies (Day-of-Week, Month-of-Year, Turn-of-Month)...")

ew_daily_full = returns_common.mean(axis=1)
ew_daily_full.index = pd.to_datetime(ew_daily_full.index)

# Day of week
dow_returns = ew_daily_full.groupby(ew_daily_full.index.dayofweek).mean() * 252 * 100
dow_std = ew_daily_full.groupby(ew_daily_full.index.dayofweek).std() * np.sqrt(252) * 100
dow_labels = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]

# Month of year
moy_returns = ew_daily_full.groupby(ew_daily_full.index.month).mean() * 21 * 12 * 100  # annualized
moy_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Turn of month (last 3 + first 3 trading days)
dom = ew_daily_full.index.day
is_turn = (dom <= 3) | (dom >= 27)
tom_ret = ew_daily_full[is_turn].mean() * 252 * 100
non_tom_ret = ew_daily_full[~is_turn].mean() * 252 * 100

fig, axes = plt.subplots(1, 3, figsize=(20, 7))

# Day of week
ax = axes[0]
bars = ax.bar(dow_labels, dow_returns.values, color=["#ff7b72" if v < 0 else "#3fb950" for v in dow_returns.values],
              edgecolor="none", alpha=0.85)
ax.set_title("Day-of-Week Effect\n(Annualized EW Return)", fontweight="bold")
ax.set_ylabel("Annualized Return (%)")
ax.axhline(0, color="#8b949e", linewidth=0.8)
for bar, val in zip(bars, dow_returns.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3 * np.sign(val),
            f"{val:.1f}%", ha="center", va="bottom" if val > 0 else "top", fontsize=10, color="#c9d1d9")

# Month of year
ax = axes[1]
bars = ax.bar(moy_labels, moy_returns.values, color=["#ff7b72" if v < 0 else "#3fb950" for v in moy_returns.values],
              edgecolor="none", alpha=0.85)
ax.set_title("Month-of-Year Seasonality\n(Annualized EW Return)", fontweight="bold")
ax.set_ylabel("Annualized Return (%)")
ax.axhline(0, color="#8b949e", linewidth=0.8)

# Turn of month
ax = axes[2]
bars = ax.bar(["Turn-of-Month\n(Day 27–3)", "Mid-Month\n(Day 4–26)"],
              [tom_ret, non_tom_ret],
              color=["#58a6ff", "#d2a8ff"], edgecolor="none", alpha=0.85, width=0.5)
ax.set_title("Turn-of-Month Effect\n(Annualized EW Return)", fontweight="bold")
ax.set_ylabel("Annualized Return (%)")
for bar, val in zip(bars, [tom_ret, non_tom_ret]):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
            f"{val:.1f}%", ha="center", va="bottom", fontsize=12, color="#c9d1d9", fontweight="bold")

fig.suptitle("NSE Calendar Anomaly Analysis (2009–2026) — 17 Years of Data", fontweight="bold", fontsize=16, y=1.02)
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "10_calendar_anomalies.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 10_calendar_anomalies.png")

# ============================================================
# STRATEGY 7: MACHINE LEARNING SIGNALS
# ============================================================
print("[Strategy 7] Machine Learning (Random Forest + Gradient Boosting)...")

def build_ml_features(price_series, ret_series):
    """Build technical features for ML."""
    feats = pd.DataFrame(index=ret_series.index)
    feats["ret_1d"] = ret_series
    feats["ret_5d"] = price_series.pct_change(5)
    feats["ret_21d"] = price_series.pct_change(21)
    feats["ret_63d"] = price_series.pct_change(63)
    feats["vol_21d"] = ret_series.rolling(21).std()
    feats["vol_63d"] = ret_series.rolling(63).std()
    feats["rsi_14"] = compute_rsi(price_series, 14)
    feats["sma_ratio_50"] = price_series / price_series.rolling(50).mean()
    feats["sma_ratio_200"] = price_series / price_series.rolling(200).mean()
    feats["bb_position"] = (price_series - price_series.rolling(20).mean()) / (price_series.rolling(20).std() * 2)
    feats["dow"] = feats.index.dayofweek
    feats["month"] = feats.index.month
    return feats.dropna()

def compute_rsi(prices, period=14):
    delta = prices.diff()
    gain = delta.clip(lower=0).rolling(period).mean()
    loss = (-delta.clip(upper=0)).rolling(period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

# Target: will forward 21-day return be positive?
eqty_p = prices_common["EQTY"].dropna()
eqty_r = eqty_p.pct_change()
feats = build_ml_features(eqty_p, eqty_r)
feats["fwd_21d"] = eqty_p.pct_change(21).shift(-21)
feats = feats.dropna()
feats["target"] = (feats["fwd_21d"] > 0).astype(int)

feature_cols = ["ret_1d", "ret_5d", "ret_21d", "ret_63d", "vol_21d", "vol_63d",
                "rsi_14", "sma_ratio_50", "sma_ratio_200", "bb_position", "dow", "month"]

X = feats[feature_cols].values
y = feats["target"].values

# Walk-forward with expanding window
tscv = TimeSeriesSplit(n_splits=5)
rf_preds, gb_preds, actual_rets, pred_dates = [], [], [], []
rf_accuracy, gb_accuracy = [], []

for train_idx, test_idx in tscv.split(X):
    X_train, X_test = X[train_idx], X[test_idx]
    y_train, y_test = y[train_idx], y[test_idx]
    
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)
    
    rf = RandomForestClassifier(n_estimators=200, max_depth=6, random_state=42, n_jobs=-1)
    rf.fit(X_train_s, y_train)
    rf_pred = rf.predict_proba(X_test_s)[:, 1]
    rf_preds.extend(rf_pred)
    rf_accuracy.append(rf.score(X_test_s, y_test))
    
    gb = GradientBoostingClassifier(n_estimators=200, max_depth=4, learning_rate=0.05, random_state=42)
    gb.fit(X_train_s, y_train)
    gb_pred = gb.predict_proba(X_test_s)[:, 1]
    gb_preds.extend(gb_pred)
    gb_accuracy.append(gb.score(X_test_s, y_test))
    
    actual_rets.extend(feats["fwd_21d"].iloc[test_idx].values)
    pred_dates.extend(feats.index[test_idx])

print(f"  RF Walk-Forward Accuracy: {np.mean(rf_accuracy)*100:.1f}%")
print(f"  GB Walk-Forward Accuracy: {np.mean(gb_accuracy)*100:.1f}%")

# Feature importance from last fold
fig, axes = plt.subplots(1, 2, figsize=(18, 8))
importances_rf = rf.feature_importances_
importances_gb = gb.feature_importances_
sorted_idx_rf = np.argsort(importances_rf)
sorted_idx_gb = np.argsort(importances_gb)

ax = axes[0]
ax.barh([feature_cols[i] for i in sorted_idx_rf], importances_rf[sorted_idx_rf], color="#58a6ff", edgecolor="none")
ax.set_title(f"Random Forest Feature Importance\n(Accuracy: {np.mean(rf_accuracy)*100:.1f}%)", fontweight="bold")

ax = axes[1]
ax.barh([feature_cols[i] for i in sorted_idx_gb], importances_gb[sorted_idx_gb], color="#3fb950", edgecolor="none")
ax.set_title(f"Gradient Boosting Feature Importance\n(Accuracy: {np.mean(gb_accuracy)*100:.1f}%)", fontweight="bold")

fig.suptitle("Machine Learning Signal Analysis — EQTY 21-Day Forward Return Prediction", fontweight="bold", fontsize=16, y=1.02)
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "11_ml_feature_importance.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 11_ml_feature_importance.png")

# ML equity curve
rf_signal = pd.Series(rf_preds, index=pred_dates)
gb_signal = pd.Series(gb_preds, index=pred_dates)
act_ret = pd.Series(actual_rets, index=pred_dates)

# Trade monthly: hold when prob > 0.55, cash otherwise
rf_pos = (rf_signal > 0.55).astype(float)
gb_pos = (gb_signal > 0.55).astype(float)

# Use daily returns for the ML signal periods (net of 1.6% switching friction)
eqty_daily = eqty_p.pct_change().reindex(pred_dates)
rf_switches = rf_pos.diff().abs().fillna(0)
gb_switches = gb_pos.diff().abs().fillna(0)
rf_strat = rf_pos.shift(1) * eqty_daily - rf_switches * 0.016
gb_strat = gb_pos.shift(1) * eqty_daily - gb_switches * 0.016

fig, ax = plt.subplots(figsize=(18, 9))
cum_rf = (1 + rf_strat.dropna()).cumprod()
cum_gb = (1 + gb_strat.dropna()).cumprod()
cum_bh = (1 + eqty_daily.dropna().loc[cum_rf.index[0]:]).cumprod()
ax.plot(cum_bh.index, cum_bh, label="EQTY Buy & Hold", color="#8b949e", linewidth=2, linestyle="--")
ax.plot(cum_rf.index, cum_rf, label="Random Forest Signal", color="#58a6ff", linewidth=2)
ax.plot(cum_gb.index, cum_gb, label="Gradient Boosting Signal", color="#3fb950", linewidth=2)
ax.set_title("Machine Learning Strategy vs Buy & Hold — EQTY Walk-Forward Backtest", fontweight="bold")
ax.legend(loc="upper left")
ax.set_ylabel("Growth of KES 1")
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "12_ml_equity_curve.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 12_ml_equity_curve.png")

# ============================================================
# STRATEGY 8: RISK PARITY
# ============================================================
print("[Strategy 8] Risk Parity Portfolio...")

# Risk contribution targeting: weight inversely by marginal risk contribution
cov_window = 126
rp_weights_series = []
for i in range(cov_window, len(returns_common)):
    window = returns_common.iloc[i-cov_window:i]
    vols = window.std()
    inv_vol = 1.0 / vols
    w = inv_vol / inv_vol.sum()
    rp_weights_series.append(w)

rp_weights = pd.DataFrame(rp_weights_series, index=returns_common.index[cov_window:])
rp_ret = (rp_weights.shift(1) * returns_common.loc[rp_weights.index]).sum(axis=1).dropna()

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(18, 12))

# Weight evolution
ax1.stackplot(rp_weights.index, *[rp_weights[t] for t in TICKERS],
              labels=TICKERS, colors=COLORS, alpha=0.8)
ax1.set_title("Risk Parity Portfolio — Dynamic Weight Allocation Over 17 Years", fontweight="bold")
ax1.legend(loc="upper right", ncol=4, fontsize=9)
ax1.set_ylabel("Weight")
ax1.set_ylim(0, 1)

# Comparison
cum_rp = (1 + rp_ret).cumprod()
cum_ew2 = (1 + ew_daily_full.loc[rp_ret.index]).cumprod()
ax2.plot(cum_ew2.index, cum_ew2, label="Equal-Weight", color="#8b949e", linewidth=2, linestyle="--")
ax2.plot(cum_rp.index, cum_rp, label="Risk Parity (Inv-Vol)", color="#d2a8ff", linewidth=2)
ax2.set_title("Risk Parity vs Equal-Weight — Cumulative Return", fontweight="bold")
ax2.legend(loc="upper left")
ax2.set_ylabel("Growth of KES 1")
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "13_risk_parity.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 13_risk_parity.png")

# ============================================================
# STRATEGY 9: REGIME DETECTION
# ============================================================
print("[Strategy 9] Volatility Regime Detection...")

# Expanding trailing median: only look backwards with a 252-day burn-in (No look-ahead bias)
market_ret = ew_daily_full
market_vol = market_ret.rolling(63).std() * np.sqrt(252)
vol_threshold = market_vol.expanding(min_periods=252).median()
# 1-day lag to reflect trading execution reality
signal_high_vol = (market_vol > vol_threshold).astype(int).shift(1).fillna(0)
regime = signal_high_vol

# Performance by regime
low_vol_ret = market_ret[regime == 0]
high_vol_ret = market_ret[regime == 1]

fig, axes = plt.subplots(2, 2, figsize=(18, 12))

# Panel 1: Volatility with regime shading
ax = axes[0, 0]
ax.plot(market_vol.index, market_vol * 100, color="#58a6ff", linewidth=1, label="Rolling 63d Vol")
ax.plot(vol_threshold.index, vol_threshold * 100, color="#f78166", linestyle="--", label="Expanding Past-Only Median")
for i in range(1, len(regime)):
    if regime.iloc[i] == 1:
        ax.axvspan(regime.index[i-1], regime.index[i], alpha=0.08, color="#ff7b72")
ax.set_title("Market Volatility Regimes (Expanding Threshold, Past-Only)", fontweight="bold")
ax.set_ylabel("Annualized Vol (%)")
ax.legend(loc="upper right")

# Panel 2: Return distribution by regime
ax = axes[0, 1]
ax.hist(low_vol_ret * 100, bins=60, alpha=0.6, color="#3fb950", label=f"Low Vol (CAGR={low_vol_ret.mean()*252*100:.1f}%)", density=True)
ax.hist(high_vol_ret * 100, bins=60, alpha=0.6, color="#ff7b72", label=f"High Vol (CAGR={high_vol_ret.mean()*252*100:.1f}%)", density=True)
ax.set_title("Return Distributions by Regime", fontweight="bold")
ax.set_xlabel("Daily Return (%)")
ax.legend(loc="upper right")

# Panel 3: Regime-switching strategy: invest in equities during low vol, T-bills during high vol (Net of 1.6% switching friction)
daily_rf = (1 + 0.105) ** (1/252) - 1  # 10.5% annualized T-bill rate daily
regime_strat = market_ret.copy()
regime_strat[regime == 1] = daily_rf  # Switch to T-bills during high vol
# Deduct 1.6% switching friction on position changes
switches = regime.diff().abs().fillna(0)
regime_strat = regime_strat - switches * 0.016
cum_regime = (1 + regime_strat.dropna()).cumprod()
cum_full = (1 + market_ret.dropna()).cumprod()

ax = axes[1, 0]
ax.plot(cum_full.index, cum_full, label="Always Invested (B&H)", color="#8b949e", linewidth=2, linestyle="--")
ax.plot(cum_regime.index, cum_regime, label="Honest Regime + T-Bills (Net Costs)", color="#3fb950", linewidth=2)
ax.set_title("Regime-Aware Strategy (No Look-Ahead, Net of 1.6% Switching Cost)", fontweight="bold")
ax.legend(loc="upper left")
ax.set_ylabel("Growth of KES 1")

# Panel 4: Annual returns heatmap by asset
annual_ret = returns_common.resample("YE").apply(lambda x: (1 + x).prod() - 1) * 100
ax = axes[1, 1]
sns.heatmap(annual_ret.T, cmap="RdYlGn", center=0, annot=True, fmt=".0f",
            linewidths=0.3, ax=ax, cbar_kws={"label": "Annual Return (%)"},
            annot_kws={"size": 8, "color": "#0d1117"})
ax.set_title("Annual Returns Heatmap — All 11 Blue Chips", fontweight="bold")
ax.set_xticklabels([d.strftime("%Y") for d in annual_ret.index], rotation=45)

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "14_regime_detection.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 14_regime_detection.png")

# ============================================================
# STRATEGY 10: MONTE CARLO FORWARD SIMULATION
# ============================================================
print("[Strategy 10] Monte Carlo Forward Simulation (5-Year Projection)...")

# Use historical daily returns to simulate 1260 trading days forward (5 years)
n_sims = 1000
n_days = 1260
initial_capital = 1_000_000

# Simulate equal-weight portfolio
historical_daily = ew_daily_full.dropna().values
mu = historical_daily.mean()
sigma = historical_daily.std()

np.random.seed(42)
simulations = np.zeros((n_sims, n_days))
for i in range(n_sims):
    # Bootstrap from actual returns (preserves fat tails)
    sampled_rets = np.random.choice(historical_daily, size=n_days, replace=True)
    simulations[i] = initial_capital * np.cumprod(1 + sampled_rets)

# Percentiles
p5 = np.percentile(simulations, 5, axis=0)
p25 = np.percentile(simulations, 25, axis=0)
p50 = np.percentile(simulations, 50, axis=0)
p75 = np.percentile(simulations, 75, axis=0)
p95 = np.percentile(simulations, 95, axis=0)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 9))

# Fan chart
days = np.arange(n_days)
ax1.fill_between(days, p5, p95, alpha=0.15, color="#58a6ff", label="5th–95th Percentile")
ax1.fill_between(days, p25, p75, alpha=0.25, color="#58a6ff", label="25th–75th Percentile")
ax1.plot(days, p50, color="#58a6ff", linewidth=2.5, label=f"Median: KES {p50[-1]:,.0f}")
# Plot 20 random paths
for i in range(20):
    ax1.plot(days, simulations[i], color="#8b949e", linewidth=0.3, alpha=0.4)
ax1.axhline(initial_capital, color="#f78166", linestyle="--", linewidth=1, label="Starting Capital")
ax1.set_title(f"Monte Carlo Simulation — KES {initial_capital:,.0f} Over 5 Years\n({n_sims} Simulations, Bootstrap from 17yr History)", fontweight="bold")
ax1.set_xlabel("Trading Days")
ax1.set_ylabel("Portfolio Value (KES)")
ax1.legend(loc="upper left")

# Terminal wealth distribution
terminal = simulations[:, -1]
ax2.hist(terminal / 1_000_000, bins=50, color="#3fb950", edgecolor="none", alpha=0.8)
ax2.axvline(1.0, color="#f78166", linestyle="--", linewidth=2, label="Starting Capital (1M)")
ax2.axvline(np.median(terminal) / 1_000_000, color="#58a6ff", linewidth=2,
            label=f"Median: KES {np.median(terminal):,.0f}")
ax2.set_title("Terminal Wealth Distribution After 5 Years", fontweight="bold")
ax2.set_xlabel("Portfolio Value (Millions KES)")
ax2.set_ylabel("Frequency")
prob_profit = np.mean(terminal > initial_capital) * 100
prob_double = np.mean(terminal > initial_capital * 2) * 100
ax2.text(0.97, 0.95, f"P(Profit) = {prob_profit:.1f}%\nP(Double) = {prob_double:.1f}%\nP(Lose >50%) = {np.mean(terminal < 500_000)*100:.1f}%",
         transform=ax2.transAxes, ha="right", va="top", fontsize=13, color="#c9d1d9",
         bbox=dict(boxstyle="round", facecolor="#21262d", edgecolor="#30363d"))
ax2.legend(loc="upper right")

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "15_monte_carlo_simulation.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 15_monte_carlo_simulation.png")

# ============================================================
# STRATEGY 11: VOLUME MICROSTRUCTURE & AMIHUD ILLIQUIDITY
# ============================================================
print("\n[Strategy 11] Volume Microstructure & Amihud Illiquidity...")

micro_tickers = list(TICKERS)
if bamb_price is not None:
    micro_tickers.append("BAMB")

liq_stats = []
for t in micro_tickers:
    if t == "BAMB":
        p = bamb_price
        v = bamb_vol
    else:
        p = prices[t].dropna()
        v = volumes[t].reindex(p.index).fillna(0)
    
    r = p.pct_change().abs()
    to = p * v
    valid = to > 0
    zero_pct = (v == 0).mean() * 100
    med_to = to.median()
    mean_to = to.mean()
    amihud = (r[valid] / (to[valid] / 1_000_000)).mean()
    liq_stats.append({
        "Ticker": t,
        "Zero_Vol_%": zero_pct,
        "Med_Turnover_KES": med_to,
        "Mean_Turnover_KES": mean_to,
        "Amihud": amihud
    })

liq_df = pd.DataFrame(liq_stats).sort_values("Med_Turnover_KES", ascending=False)

fig, axes = plt.subplots(2, 2, figsize=(18, 12))

# Panel 1: Median Daily Turnover (Log Scale)
ax = axes[0, 0]
y_pos = np.arange(len(liq_df))
ax.barh(y_pos, liq_df["Med_Turnover_KES"] / 1_000_000, color="#58a6ff", alpha=0.85)
ax.set_yticks(y_pos)
ax.set_yticklabels(liq_df["Ticker"], fontsize=11)
ax.set_xlabel("Median Daily Turnover (Millions KES)")
ax.set_title("Median Daily Turnover (Trading Activity)", fontweight="bold")
ax.set_xscale("log")
ax.invert_yaxis()

# Panel 2: Zero-Volume Trading Days (%)
ax = axes[0, 1]
bars = ax.barh(y_pos, liq_df["Zero_Vol_%"], color="#ff7b72", alpha=0.85)
ax.set_yticks(y_pos)
ax.set_yticklabels([""] * len(liq_df))
ax.set_xlabel("% of Days with Exactly Zero Volume")
ax.set_title("Percentage of Zero-Volume Trading Sessions (2007–2026)", fontweight="bold")
ax.axvline(30, color="#8b949e", linestyle="--", linewidth=1, label="30% Threshold")
ax.legend(loc="lower right")
ax.invert_yaxis()

# Panel 3: Amihud Illiquidity Ratio (Log Scale)
ax = axes[1, 0]
liq_df_amihud = liq_df.sort_values("Amihud", ascending=True)
y_pos2 = np.arange(len(liq_df_amihud))
colors_amihud = ["#3fb950" if v < 0.005 else "#e3b341" if v < 0.03 else "#ff7b72" for v in liq_df_amihud["Amihud"]]
ax.barh(y_pos2, liq_df_amihud["Amihud"], color=colors_amihud, alpha=0.85)
ax.set_yticks(y_pos2)
ax.set_yticklabels(liq_df_amihud["Ticker"], fontsize=11)
ax.set_xlabel("Amihud Illiquidity Ratio (|Ret| / 1M KES Turnover)")
ax.set_title("Amihud Illiquidity (Lower = More Liquid)", fontweight="bold")
ax.set_xscale("log")
ax.invert_yaxis()

# Panel 4: Market Concentration (Lorenz Curve of Turnover)
ax = axes[1, 1]
total_to = liq_df["Mean_Turnover_KES"].values
shares = np.sort(total_to)[::-1] / total_to.sum() * 100
cum_shares = np.cumsum(shares)
sorted_tickers = liq_df["Ticker"].values
ax.bar(np.arange(len(sorted_tickers)), shares, color="#3fb950", alpha=0.7, label="% of Total Volume")
ax.plot(np.arange(len(sorted_tickers)), cum_shares, color="#f0883e", linewidth=2.5, marker="o", label="Cumulative %")
ax.set_xticks(np.arange(len(sorted_tickers)))
ax.set_xticklabels(sorted_tickers, rotation=45, fontsize=10)
ax.set_ylabel("Turnover Share (%)")
ax.set_title("Turnover Concentration (Top 4 = 85%+ of NSE Blue-Chip Liquidity)", fontweight="bold")
ax.legend(loc="center right")

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "17_amihud_illiquidity.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 17_amihud_illiquidity.png")

# ============================================================
# STRATEGY 12: LIQUIDITY-FILTERED & TURNOVER-WEIGHTED PORTFOLIOS
# ============================================================
print("[Strategy 12] Liquidity-Filtered & Turnover-Weighted Portfolios...")

liquid_4 = ["SCOM", "EQTY", "KCB", "EABL"]
liquid_6 = ["SCOM", "EQTY", "KCB", "EABL", "COOP", "ABSA"]
illiquid_5 = ["DTK", "BAT", "SCBK", "NCBA", "KEGN"]

# 1. Liquid Tier (Top 4 Equal Weight)
ret_liquid_4 = returns_common[liquid_4].mean(axis=1)

# 2. Illiquid Tail (Bottom 5 Equal Weight)
ret_illiquid_5 = returns_common[illiquid_5].mean(axis=1)

# 3. Dynamic Turnover-Weighted Portfolio (63-day rolling turnover weights)
rolling_to = turnovers_common.rolling(63).mean()
weights_to = rolling_to.div(rolling_to.sum(axis=1), axis=0).shift(1).dropna()
common_to_idx = returns_common.index.intersection(weights_to.index)
ret_turnover_weighted = (weights_to.loc[common_to_idx] * returns_common.loc[common_to_idx]).sum(axis=1)

# 4. Liquid Risk Parity (Top 6 inverse-vol weighted)
ret_liq6 = returns_common[liquid_6]
vol_liq6 = ret_liq6.rolling(63).std() * np.sqrt(252)
inv_vol_liq6 = 1.0 / vol_liq6
weights_rp_liq6 = inv_vol_liq6.div(inv_vol_liq6.sum(axis=1), axis=0).shift(1).dropna()
common_liq_idx = ret_liq6.index.intersection(weights_rp_liq6.index)
ret_liquid_risk_parity = (weights_rp_liq6.loc[common_liq_idx] * ret_liq6.loc[common_liq_idx]).sum(axis=1)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(18, 12), gridspec_kw={"height_ratios": [2, 1]})

# Equity curves
cum_liq4 = (1 + ret_liquid_4).cumprod()
cum_illiq5 = (1 + ret_illiquid_5).cumprod()
cum_to = (1 + ret_turnover_weighted).cumprod()
cum_rp_liq = (1 + ret_liquid_risk_parity).cumprod()
cum_ew = (1 + returns_common.mean(axis=1)).cumprod()

ax1.plot(cum_to.index, cum_to, label="Dynamic Turnover-Weighted", color="#f0883e", linewidth=2.5)
ax1.plot(cum_liq4.index, cum_liq4, label="Liquid Tier (SCOM, EQTY, KCB, EABL)", color="#58a6ff", linewidth=2.5)
ax1.plot(cum_rp_liq.index, cum_rp_liq, label="Liquid Risk Parity (Top 6)", color="#3fb950", linewidth=2)
ax1.plot(cum_ew.index, cum_ew, label="Equal-Weight 11-Stock Benchmark", color="#8b949e", linewidth=1.8, linestyle="--")
ax1.plot(cum_illiq5.index, cum_illiq5, label="Illiquid Tail (DTK, BAT, SCBK, NCBA, KEGN)", color="#ff7b72", linewidth=2)
ax1.set_yscale("log")
ax1.set_ylabel("Growth of KES 1 (Log Scale)")
ax1.set_title("The Liquidity Divide: Liquid Tier vs Illiquid Tail (2008–2026)", fontweight="bold", fontsize=16)
ax1.legend(loc="upper left")

# Underwater Drawdowns
ax2.plot(cum_liq4.index, (cum_liq4 / cum_liq4.cummax() - 1) * 100, label="Liquid Tier", color="#58a6ff", linewidth=1.5)
ax2.plot(cum_ew.index, (cum_ew / cum_ew.cummax() - 1) * 100, label="Equal-Weight Benchmark", color="#8b949e", linewidth=1.2, linestyle="--")
ax2.plot(cum_illiq5.index, (cum_illiq5 / cum_illiq5.cummax() - 1) * 100, label="Illiquid Tail", color="#ff7b72", linewidth=1.5)
ax2.set_ylabel("Drawdown (%)")
ax2.set_title("Drawdown Profiles: Illiquid Stocks Suffer Multi-Year Severe Stagnation", fontweight="bold")
ax2.legend(loc="lower left")

plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "18_liquid_vs_illiquid_tiers.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 18_liquid_vs_illiquid_tiers.png")

# ============================================================
# GRAND SUMMARY CHART: STRATEGY COMPARISON SCOREBOARD
# ============================================================
print("\n[Grand Summary] Strategy Comparison Scoreboard...")

def compute_metrics(ret_series, name, periods_per_year=252):
    r = ret_series.dropna()
    if len(r) < 12:
        return None
    total = (1 + r).prod() - 1
    n_years = len(r) / periods_per_year
    cagr = (1 + total) ** (1 / max(n_years, 0.01)) - 1
    vol = r.std() * np.sqrt(periods_per_year)
    sharpe = cagr / vol if vol > 0 else 0
    cum = (1 + r).cumprod()
    max_dd = (cum / cum.cummax() - 1).min()
    return {
        "Strategy": name,
        "CAGR": cagr * 100,
        "Vol": vol * 100,
        "Sharpe": sharpe,
        "MaxDD": max_dd * 100,
        "Terminal (1M KES)": 1_000_000 * (1 + total)
    }

strategies_data = []

# Buy & Hold
strategies_data.append(compute_metrics(ew_daily_full, "Equal-Weight B&H", periods_per_year=252))
# Momentum (Monthly data: 12 periods per year)
for lb, tn, label in configs:
    strategies_data.append(compute_metrics(mom_series[label], f"Momentum {label}", periods_per_year=12))
# Trend
for t in ["EQTY", "SCOM"]:
    strategies_data.append(compute_metrics(trend_results[t], f"Trend {t} 50/200", periods_per_year=252))
# Bollinger
strategies_data.append(compute_metrics(bb_results["EQTY"], "Bollinger EQTY", periods_per_year=252))
# Pairs
strategies_data.append(compute_metrics(strat_ret_pairs, "Pairs EQTY/KCB", periods_per_year=252))
# Vol Target
strategies_data.append(compute_metrics(vol_target_ret, "Vol-Target 15%", periods_per_year=252))
# Inverse Vol
strategies_data.append(compute_metrics(inv_vol_ret, "Inverse-Vol Weighted", periods_per_year=252))
# Risk Parity
strategies_data.append(compute_metrics(rp_ret, "Risk Parity", periods_per_year=252))
# Regime
strategies_data.append(compute_metrics(regime_strat, "Regime Filter", periods_per_year=252))
# ML
strategies_data.append(compute_metrics(rf_strat, "ML Random Forest", periods_per_year=252))
strategies_data.append(compute_metrics(gb_strat, "ML Gradient Boost", periods_per_year=252))

# Liquidity Strategies
strategies_data.append(compute_metrics(ret_liquid_4, "Liquid Tier (Top 4)", periods_per_year=252))
strategies_data.append(compute_metrics(ret_liquid_risk_parity, "Liquid Risk Parity (Top 6)", periods_per_year=252))
strategies_data.append(compute_metrics(ret_turnover_weighted, "Turnover-Weighted Port", periods_per_year=252))
strategies_data.append(compute_metrics(ret_illiquid_5, "Illiquid Tail (Bottom 5)", periods_per_year=252))

strategies_data = [s for s in strategies_data if s is not None]
summary_df = pd.DataFrame(strategies_data).sort_values("Sharpe", ascending=False)

# Print table
print("\n" + "=" * 90)
print(summary_df.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
print("=" * 90)

# Visual scoreboard
fig, axes = plt.subplots(1, 3, figsize=(22, 10))
n = len(summary_df)
y_pos = np.arange(n)
bar_colors = ["#3fb950" if v > 0 else "#ff7b72" for v in summary_df["CAGR"].values]

# CAGR
ax = axes[0]
ax.barh(y_pos, summary_df["CAGR"].values, color=bar_colors, edgecolor="none", alpha=0.85)
ax.set_yticks(y_pos)
ax.set_yticklabels(summary_df["Strategy"].values, fontsize=10)
ax.set_xlabel("CAGR (%)")
ax.set_title("Compound Annual Growth Rate", fontweight="bold")
ax.axvline(0, color="#8b949e", linewidth=0.8)
ax.invert_yaxis()

# Sharpe
ax = axes[1]
sharpe_colors = ["#3fb950" if v > 0.3 else "#e3b341" if v > 0 else "#ff7b72" for v in summary_df["Sharpe"].values]
ax.barh(y_pos, summary_df["Sharpe"].values, color=sharpe_colors, edgecolor="none", alpha=0.85)
ax.set_yticks(y_pos)
ax.set_yticklabels([""] * n)
ax.set_xlabel("Sharpe Ratio")
ax.set_title("Risk-Adjusted Return (Sharpe)", fontweight="bold")
ax.axvline(0, color="#8b949e", linewidth=0.8)
ax.invert_yaxis()

# Max Drawdown
ax = axes[2]
dd_colors = ["#ff7b72" if v < -40 else "#e3b341" if v < -20 else "#3fb950" for v in summary_df["MaxDD"].values]
ax.barh(y_pos, summary_df["MaxDD"].values, color=dd_colors, edgecolor="none", alpha=0.85)
ax.set_yticks(y_pos)
ax.set_yticklabels([""] * n)
ax.set_xlabel("Max Drawdown (%)")
ax.set_title("Maximum Peak-to-Trough Loss", fontweight="bold")
ax.axvline(0, color="#8b949e", linewidth=0.8)
ax.invert_yaxis()

fig.suptitle("GRAND STRATEGY COMPARISON — Every Quant Method Tested on 20 Years of NSE Data",
             fontweight="bold", fontsize=17, y=1.02)
plt.tight_layout()
fig.savefig(os.path.join(OUT_DIR, "16_grand_strategy_scoreboard.png"), bbox_inches="tight")
plt.close(fig)
print("  Saved: 16_grand_strategy_scoreboard.png")

# Save summary table to CSV
summary_df.to_csv(os.path.join(OUT_DIR, "strategy_comparison.csv"), index=False)

print(f"\n{'='*80}")
print(f"ALL CHARTS SAVED TO: {OUT_DIR}")
print(f"Total charts generated: 16")
print(f"{'='*80}")
