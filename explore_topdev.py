import json
import re
import sys
import time

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
SEARCH = "https://topdev.vn/jobs/search?keyword=data"

html = requests.get(SEARCH, headers=HEADERS, timeout=30).text

# 1) what are the 2 ld+json blocks on the search page?
for b in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
    try:
        d = json.loads(b)
        print("search page ld+json type:", d.get("@type") if isinstance(d, dict) else type(d))
    except Exception as e:
        print("ld+json parse error:", e)

# 2) job links, cleaned, and how many look data-related
links = list(dict.fromkeys(l.rstrip("\\") for l in re.findall(r'/detail-jobs/[^"\'?#\s<>]+', html)))
data_links = [l for l in links if re.search(r"data|ai-|machine|ml-|bi-", l)]
print("job links:", len(links), "| look data/AI-related:", len(data_links))
for l in data_links[:5]:
    print("  ", l)

# 3) context around the first link
i = html.find(links[0])
print("context:", html[max(0, i - 150): i + 100].replace("\n", " "))

# 4) one detail page
time.sleep(3)
target = data_links[0] if data_links else links[0]
detail = requests.get("https://topdev.vn" + target, headers=HEADERS, timeout=30).text
print("detail page:", target, "| length:", len(detail))
for b in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', detail, re.S):
    d = json.loads(b)
    t = d.get("@type") if isinstance(d, dict) else None
    print("detail ld+json type:", t)
    if t == "JobPosting":
        print("fields:", list(d.keys()))
        for k in ("title", "datePosted", "validThrough", "employmentType", "baseSalary", "jobLocation"):
            print(" ", k, "->", d.get(k))