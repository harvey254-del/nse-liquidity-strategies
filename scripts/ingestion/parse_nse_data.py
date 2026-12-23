"""
Parse real NSE historical price data from afx.kwayisi.org chart JS files.
Extracts date-price pairs from Highstock chart data format.
"""
import re
import csv
import os

STEPS_DIR = r"C:\Users\ZENAWI\.gemini\antigravity-ide\brain\069d15e3-af03-4253-8987-2731ec542d6c\.system_generated\steps"
OUTPUT_DIR = r"D:\gs-quant\data"

# Map step folders to ticker symbols
CHART_FILES = {
    "777": "EQTY",
    "778": "KCB", 
    "779": "COOP",
    "780": "SCOM",
}

os.makedirs(OUTPUT_DIR, exist_ok=True)

for step, symbol in CHART_FILES.items():
    filepath = os.path.join(STEPS_DIR, step, "content.md")
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Extract all [d("YYYY-MM-DD"),price] pairs
    pattern = r'd\("(\d{4}-\d{2}-\d{2})"\),(\d+(?:\.\d+)?)'
    matches = re.findall(pattern, content)
    
    if not matches:
        print(f"WARNING: No data found for {symbol} in step {step}")
        continue
    
    # Write CSV
    csv_path = os.path.join(OUTPUT_DIR, f"{symbol}.csv")
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Close"])
        for date, price in matches:
            writer.writerow([date, price])
    
    print(f"{symbol}: {len(matches)} trading days | {matches[0][0]} to {matches[-1][0]} | Latest: {matches[-1][1]} KES")

print(f"\nAll CSVs saved to: {OUTPUT_DIR}")
