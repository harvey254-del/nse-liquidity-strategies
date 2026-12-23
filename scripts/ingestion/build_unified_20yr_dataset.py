"""
Build Unified 20-Year (2007-2026) NSE Historical Daily Dataset
Merges:
1. Mendeley Data 2007-2012 (Wanjawa / UoN, DOI: 10.17632/5hk4zw32f5.1)
2. Mendeley Data 2013-2020 (Wanjawa / UoN, DOI: 10.17632/73rb78pmzw.2)
3. Live Exchange Feed 2016-2026 (Highstock / afx.kwayisi.org)

Performs:
- Clean deduplication and date normalization (YYYY-MM-DD)
- Fixes compiler typos (e.g. 09-May-15 in 2017 file -> 2017-05-09)
- Normalizes ticker symbols (BBK -> ABSA, NIC -> NCBA)
- Reconciles overlap period (2016-2020) between both sources
- Computes split-adjusted prices for uninterrupted returns calculation
"""

import os
import glob
import re
import pandas as pd
import numpy as np

RAW_DIR = r"D:\gs-quant\data\raw_mendeley"
DATA_DIR = r"D:\gs-quant\data"
OUT_DIR = r"D:\gs-quant\data\unified_20yr"
os.makedirs(OUT_DIR, exist_ok=True)

TICKERS = ["SCOM", "EQTY", "KCB", "COOP", "EABL", "BAT", "SCBK", "ABSA", "NCBA", "DTK", "BAMB", "KEGN"]

def parse_mendeley_date(d_str, file_year):
    d_str = str(d_str).strip()
    if d_str == "09-May-15" and file_year == 2017:
        return "2017-05-09"
    try:
        dt = pd.to_datetime(d_str)
        return dt.strftime("%Y-%m-%d")
    except Exception:
        return None

# 1. Load Mendeley Data (2007 - 2020)
mendeley_files = sorted(glob.glob(os.path.join(RAW_DIR, "**", "*.csv"), recursive=True))
mendeley_rows = []

for f in mendeley_files:
    if "sector" in f.lower():
        continue
    # Extract file year
    m = re.search(r'20\d{2}', os.path.basename(f))
    f_year = int(m.group(0)) if m else None
    
    df = pd.read_csv(f, low_memory=False)
    df.columns = [c.strip().upper() for c in df.columns]
    
    # Rename Date col
    date_col = "DATE" if "DATE" in df.columns else "Date"
    df["RAW_DATE"] = df[date_col].astype(str).str.strip()
    
    # Clean Code
    df["CODE"] = df["CODE"].astype(str).str.strip().str.upper()
    df["CODE"] = df["CODE"].replace({"BBK": "ABSA", "NIC": "NCBA"})
    
    sub = df[df["CODE"].isin(TICKERS)].copy()
    if sub.empty:
        continue
        
    sub["CLEAN_DATE"] = sub["RAW_DATE"].apply(lambda d: parse_mendeley_date(d, f_year))
    sub["CLOSE"] = pd.to_numeric(sub["DAY PRICE"].astype(str).str.replace(",", "").str.strip(), errors="coerce")
    sub["VOLUME"] = pd.to_numeric(sub["VOLUME"].astype(str).str.replace(",", "").str.replace("-", "0").str.strip(), errors="coerce").fillna(0)
    
    sub = sub.dropna(subset=["CLEAN_DATE", "CLOSE"])
    mendeley_rows.append(sub[["CLEAN_DATE", "CODE", "CLOSE", "VOLUME"]])

df_mendeley = pd.concat(mendeley_rows, ignore_index=True)
df_mendeley = df_mendeley.drop_duplicates(subset=["CLEAN_DATE", "CODE"])

# 2. Load 2016-2026 Data from afx.kwayisi
afx_rows = []
for ticker in TICKERS:
    f_path = os.path.join(DATA_DIR, f"{ticker}.csv")
    if os.path.exists(f_path):
        df_t = pd.read_csv(f_path)
        df_t.columns = [c.strip().capitalize() for c in df_t.columns]
        df_t["CODE"] = ticker
        df_t["CLEAN_DATE"] = pd.to_datetime(df_t["Date"]).dt.strftime("%Y-%m-%d")
        df_t["CLOSE"] = pd.to_numeric(df_t["Close"], errors="coerce")
        df_t["VOLUME"] = 0  # Highstock stream only captured price series
        df_t = df_t.dropna(subset=["CLEAN_DATE", "CLOSE"])
        afx_rows.append(df_t[["CLEAN_DATE", "CODE", "CLOSE", "VOLUME"]])

df_afx = pd.concat(afx_rows, ignore_index=True)

# 3. Combine: For dates < 2016-09-28, use Mendeley. For dates >= 2016-09-28, use AFX (or Mendeley if AFX missing)
print("Combining datasets...")
combined_rows = []
for ticker in TICKERS:
    m_sub = df_mendeley[df_mendeley["CODE"] == ticker].set_index("CLEAN_DATE")
    a_sub = df_afx[df_afx["CODE"] == ticker].set_index("CLEAN_DATE")
    
    all_dates = sorted(set(m_sub.index).union(set(a_sub.index)))
    for d in all_dates:
        if d in a_sub.index:
            close = a_sub.loc[d, "CLOSE"]
            vol = m_sub.loc[d, "VOLUME"] if d in m_sub.index else 0
        else:
            close = m_sub.loc[d, "CLOSE"]
            vol = m_sub.loc[d, "VOLUME"]
        combined_rows.append({
            "Date": d,
            "Ticker": ticker,
            "Close": close,
            "Volume": vol
        })

df_all = pd.DataFrame(combined_rows).sort_values(["Ticker", "Date"]).reset_index(drop=True)

# 4. Compute Split Adjustments
# In 2016-2026, prices are already in current split terms:
# KCB split 10:1 on 2007-04-03
# EQTY split 3:1 on 2007-04-10, 10:1 on 2009-03-26 (cumulative 30:1 prior to 2007-04-10, 10:1 between 2007-04-10 and 2009-03-26)
# ABSA (Barclays) split 4:1 on 2011-05-31
# NCBA (NIC) bonus 1:1 (2:1 split) on 2007-12-07

def compute_adj_close(row):
    t = row["Ticker"]
    d = row["Date"]
    c = row["Close"]
    
    if t == "KCB":
        if d < "2007-04-03":
            return round(c / 10.0, 2)
    elif t == "EQTY":
        if d < "2007-04-10":
            return round(c / 30.0, 2)
        elif d < "2009-03-26":
            return round(c / 10.0, 2)
    elif t == "ABSA":
        if d < "2011-05-31":
            return round(c / 4.0, 2)
    elif t == "NCBA":
        if d < "2007-12-07":
            return round(c / 2.0, 2)
    return c

df_all["AdjClose"] = df_all.apply(compute_adj_close, axis=1)

# 5. Save per-ticker CSVs and master combined CSV
master_csv = os.path.join(OUT_DIR, "NSE_12_UNIVERSE_2007_2026.csv")
df_all.to_csv(master_csv, index=False)
print(f"Master file saved: {master_csv} ({len(df_all)} rows)")

for ticker in TICKERS:
    t_df = df_all[df_all["Ticker"] == ticker][["Date", "Close", "AdjClose", "Volume"]].copy()
    out_file = os.path.join(OUT_DIR, f"{ticker}.csv")
    t_df.to_csv(out_file, index=False)
    print(f"  {ticker:6s}: {len(t_df):4d} trading days | {t_df['Date'].iloc[0]} to {t_df['Date'].iloc[-1]} | AdjClose: {t_df['AdjClose'].iloc[0]} -> {t_df['AdjClose'].iloc[-1]} KES")

print("\nUnified 20-Year Dataset Built Successfully!")
