import re
import sys
import time
from collections import Counter

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
INDEX = "https://topdev.vn/sitemap-jobs.xml"

xml = requests.get(INDEX, headers=HEADERS, timeout=60).text
entries = re.findall(r"<loc>(.*?)</loc>\s*(?:<lastmod>(.*?)</lastmod>)?", xml)
print("child sitemaps:", len(entries))

# which kinds of child files exist? (strip the page number)
kinds = Counter(re.sub(r"\d+", "N", loc.rsplit("/", 1)[-1]) for loc, _ in entries)
print("kinds:", dict(kinds))

# lastmod range
dates = sorted(d for _, d in entries if d)
print("lastmod range:", dates[0] if dates else None, "->", dates[-1] if dates else None)
print("first 3:", entries[:3])
print("last 3:", entries[-3:])

# open ONE child file (the last one) to see what a page contains
time.sleep(3)
child = entries[-1][0]
r = requests.get(child, headers=HEADERS, timeout=60)
print("child:", child, "| status:", r.status_code, "| length:", len(r.text))
urls = re.findall(r"<loc>(.*?)</loc>\s*(?:<lastmod>(.*?)</lastmod>)?", r.text)
print("urls in child:", len(urls))
for u, d in urls[:5]:
    print(" ", d, "|", u[:110])