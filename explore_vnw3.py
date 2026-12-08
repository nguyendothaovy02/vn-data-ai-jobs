import re
import sys

import requests

from crawlers.itviec import HEADERS
from crawlers.vietnamworks import flight_text

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

html = requests.get(sys.argv[1], headers=HEADERS, timeout=30).text
text = flight_text(html)
print("text length:", len(text))

for row_id in ("29", "2b"):
    print(f"\n=== occurrences of '{row_id}:' ===")
    for m in list(re.finditer(re.escape(row_id) + ":", text))[:6]:
        a, b = m.start(), m.end()
        print(repr(text[max(0, a - 40): b + 80]))