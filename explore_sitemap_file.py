import re
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
url = sys.argv[1]

r = requests.get(url, headers=HEADERS, timeout=60)
print("status:", r.status_code, "| length:", len(r.text))
entries = re.findall(r"<loc>(.*?)</loc>\s*(?:<lastmod>(.*?)</lastmod>)?", r.text)
print("<loc> entries:", len(entries))
print("nested sitemaps (.xml):", sum(1 for loc, _ in entries if loc.endswith(".xml")))
print("has lastmod:", any(d for _, d in entries))
for loc, d in entries[:6]:
    print(" ", d, "|", loc[:110])
if len(entries) > 6:
    print("  ...")
    for loc, d in entries[-2:]:
        print(" ", d, "|", loc[:110])

KEYWORDS = ["data", "bigdata", "big-data", "ai", "ml", "mlops", "genai", "llm", "nlp",
            "machine-learning", "deep-learning", "computer-vision", "chatbot",
            "power-bi", "bi-(?:developer|engineer|analyst|specialist|consultant)",
            "business-intelligence", "analytics", "analyst", "scientist",
            "etl", "dwh", "du-lieu", "hoc-may", "may-hoc"]
pattern = re.compile(r"(?:^|-)(" + "|".join(KEYWORDS) + r")(?:-|$)")
jobs = [loc for loc, _ in entries if not loc.endswith(".xml")]
hits = [u for u in jobs if pattern.search(u.rstrip("/").rsplit("/", 1)[-1])]
print("non-xml links:", len(jobs), "| slugs matching data/AI keywords:", len(hits))
for u in hits[:5]:
    print(" ", u[:110])