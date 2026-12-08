import json
import re

import requests

URL = "https://itviec.com/it-jobs/data-engineer-fpt-software-3148"
HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}

html = requests.get(URL, headers=HEADERS, timeout=30).text
blocks = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S)
print("number of ld+json blocks:", len(blocks))

for b in blocks:
    data = json.loads(b)
    if isinstance(data, dict) and data.get("@type") == "JobPosting":
        print("fields:", list(data.keys()))
        for k in ("title", "datePosted", "validThrough", "employmentType", "baseSalary", "jobLocation"):
            print(k, "->", data.get(k))