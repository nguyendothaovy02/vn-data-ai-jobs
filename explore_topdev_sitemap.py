import re
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}

robots = requests.get("https://topdev.vn/robots.txt", headers=HEADERS, timeout=30).text
sitemaps = [ln.split(":", 1)[1].strip() for ln in robots.splitlines() if ln.lower().startswith("sitemap")]
print("sitemaps in robots.txt:", len(sitemaps))
for s in sitemaps:
    print(" ", s)

if sitemaps:
    r = requests.get(sitemaps[0], headers=HEADERS, timeout=30)
    print("first sitemap:", sitemaps[0], "| status:", r.status_code, "| length:", len(r.text))
    locs = re.findall(r"<loc>(.*?)</loc>", r.text)
    print("<loc> entries:", len(locs))
    for loc in locs[:5]:
        print(" ", loc)