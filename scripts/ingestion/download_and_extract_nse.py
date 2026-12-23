import urllib.request
import zipfile
import os

RAW_DIR = r"D:\gs-quant\data\raw_mendeley"
os.makedirs(RAW_DIR, exist_ok=True)

downloads = [
    ("https://data.mendeley.com/public-api/zip/5hk4zw32f5/download/1", os.path.join(RAW_DIR, "nse_2007_2012.zip")),
    ("https://data.mendeley.com/public-api/zip/73rb78pmzw/download/2", os.path.join(RAW_DIR, "nse_2013_2020.zip")),
]

for url, zip_path in downloads:
    print(f"Downloading {url} to {zip_path}...")
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as resp, open(zip_path, "wb") as f_out:
        f_out.write(resp.read())
    print(f"Downloaded {os.path.getsize(zip_path)} bytes.")
    
    extract_folder = zip_path.replace(".zip", "")
    os.makedirs(extract_folder, exist_ok=True)
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_folder)
    print(f"Extracted to {extract_folder}:")
    for f in os.listdir(extract_folder):
        print(f"  - {f}")

print("\nAll downloads and extractions complete!")
