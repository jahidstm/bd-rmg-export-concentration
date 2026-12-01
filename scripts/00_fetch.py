# Save the BGMEA Export Performance page unchanged to data/raw/, named by fetch date.
from datetime import date
from pathlib import Path

import requests

URL = "https://www.bgmea.com.bd/page/Export_Performance"
ROOT = Path(__file__).resolve().parents[1]

response = requests.get(URL, timeout=60, headers={"User-Agent": "Mozilla/5.0 (data analysis portfolio project)"})
response.raise_for_status()
assert "<table" in response.text.lower(), "page has no table; save it from the browser instead"

out = ROOT / "data" / "raw" / f"export_performance_{date.today().isoformat()}.html"
out.write_bytes(response.content)
print("saved", out.name, "|", len(response.content), "bytes | status", response.status_code)
