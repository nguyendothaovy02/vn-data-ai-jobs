import json
import re
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
url = sys.argv[1]

r = requests.get(url, headers=HEADERS, timeout=30)
print("status:", r.status_code, "| length:", len(r.text))
print("has __NEXT_DATA__:", "__NEXT_DATA__" in r.text)

blocks = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', r.text, re.S)
print("ld+json blocks:", len(blocks))
for b in blocks:
    try:
        d = json.loads(b)
    except Exception as e:
        print("  parse error:", e)
        continue
    t = d.get("@type") if isinstance(d, dict) else type(d).__name__
    print("  type:", t)
    if t == "JobPosting":
        print("  fields:", list(d.keys()))
        for k in ("title", "datePosted", "validThrough", "employmentType",
                  "baseSalary", "jobLocation", "experienceRequirements", "skills"):
            print("   ", k, "->", str(d.get(k))[:200])
        print("    description length:", len(d.get("description") or ""))