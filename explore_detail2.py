import re
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
url = sys.argv[1]
html = requests.get(url, headers=HEADERS, timeout=30).text

m = re.search(r"<title>(.*?)</title>", html, re.S)
print("title tag:", m.group(1).strip()[:150] if m else None)

for name in ("description", "og:title", "og:description"):
    m = re.search(r'<meta[^>]*(?:name|property)="%s"[^>]*content="(.*?)"' % re.escape(name), html, re.S)
    print(f"meta {name}:", (m.group(1)[:300] if m else None))

scripts = re.findall(r"<script([^>]*)>", html)
print("script tags:", len(scripts))
for attrs in scripts[:15]:
    print("  ", attrs.strip()[:100])

for needle in ["self.__next_f", "__NUXT__", "window.__INITIAL", "salary", "jobDescription",
               "Kỹ sư dữ liệu", "api.vietnamworks.com"]:
    print(f"contains {needle!r}:", needle in html, "| count:", html.count(needle))

i = html.find("jobDescription")
if i >= 0:
    print("context around jobDescription:", html[max(0, i - 100): i + 300].replace("\n", " "))