import re
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
URL = "https://topdev.vn/sitemap-jobs.xml"

r = requests.get(URL, headers=HEADERS, timeout=60)
print("status:", r.status_code, "| length:", len(r.text))
locs = re.findall(r"<loc>(.*?)</loc>", r.text)
print("<loc> entries:", len(locs))
for loc in locs[:3]:
    print(" ", loc)
print("has lastmod:", "<lastmod>" in r.text)

# keep only job detail pages
jobs = [u for u in locs if "/detail-jobs/" in u]
print("detail-jobs links:", len(jobs))

# match whole words in the slug, so "dai" in "dai-duong" is not counted as "ai"
KEYWORDS = ["data", "ai", "ml", "machine-learning", "bi", "llm", "nlp",
            "analytics", "analyst", "scientist", "business-intelligence"]
pattern = re.compile(r"(?:^|-)(" + "|".join(KEYWORDS) + r")(?:-|$)")

hits = {}
for u in jobs:
    slug = u.rsplit("/", 1)[-1]
    m = pattern.search(slug)
    if m:
        hits[u] = m.group(1)
print("slugs matching data/AI keywords:", len(hits))
for u, kw in list(hits.items())[:8]:
    print(" ", kw, "|", u.rsplit("/", 1)[-1][:90])