import re
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
site = sys.argv[1].rstrip("/")  # e.g. https://www.vietnamworks.com

r = requests.get(site + "/robots.txt", headers=HEADERS, timeout=30)
print("robots.txt status:", r.status_code)
sitemaps = [ln.split(":", 1)[1].strip() for ln in r.text.splitlines() if ln.lower().startswith("sitemap")]
print("sitemaps listed:", len(sitemaps))
for s in sitemaps[:10]:
    print(" ", s)

if sitemaps:
    r = requests.get(sitemaps[0], headers=HEADERS, timeout=60)
    print("first sitemap status:", r.status_code, "| length:", len(r.text))
    locs = re.findall(r"<loc>(.*?)</loc>", r.text)
    print("<loc> entries:", len(locs))
    for loc in locs[:8]:
        print(" ", loc)