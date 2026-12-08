import re
import time

import requests

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
KEYWORDS = [
    "data", "data-analyst", "data-engineer", "data-scientist",
    "machine-learning", "ai", "artificial-intelligence",
    "business-intelligence", "big-data", "deep-learning", "nlp", "llm",
]

for kw in KEYWORDS:
    url = f"https://itviec.com/it-jobs/{kw}?page=1"
    r = requests.get(url, headers=HEADERS, timeout=30)
    slugs = set(re.findall(r'/it-jobs/([a-z0-9-]+-\d{4})', r.text)) if r.status_code == 200 else set()
    print(f"{kw:25} status={r.status_code} tin={len(slugs)}")
    time.sleep(3)