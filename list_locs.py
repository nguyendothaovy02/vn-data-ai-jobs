import re
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
r = requests.get(sys.argv[1], headers=HEADERS, timeout=60)
print("status:", r.status_code, "| length:", len(r.text))
for loc in re.findall(r"<loc>(.*?)</loc>", r.text):
    print(loc)