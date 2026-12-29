# SPDX-License-Identifier: GPL-3.0-only
# Section 7 attribution terms in ATTRIBUTION.md.
import urllib.request

url = "https://beta.craftofexile.com/json/poe2/1.0.1.1/data.json?v=1798083935"
out = r"C:\Users\PC\Documents\deepseek-harness\default-workspace\poe2brain-verify\coe_poe2_1.0.1.1_data.json"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"})
try:
    data = urllib.request.urlopen(req, timeout=180).read()
    with open(out, "wb") as f:
        f.write(data)
    print("downloaded bytes:", len(data))
except Exception as e:
    print("FAILED:", type(e).__name__, str(e)[:200])
