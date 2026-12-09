import json
import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

with open(sys.argv[1], encoding="utf-8") as f:
    jobs = [json.loads(line) for line in f if line.strip()]

print("jobs:", len(jobs))
print("salary shown:", sum(1 for j in jobs if j.get("salary_min") or j.get("salary_max")))


def show(title, counter, n=10):
    print(f"\n{title}")
    for k, v in counter.most_common(n):
        print(f"  {v:4}  {k}")


def categories(j):
    jf = j.get("job_function") or {}
    kids = jf.get("children") if isinstance(jf, dict) else None
    return [c.get("name") for c in kids or [] if isinstance(c, dict)]


show("job function (as labelled by the site)", Counter(c for j in jobs for c in categories(j)), 12)
show("level", Counter(j.get("level") for j in jobs))
show("region", Counter(j.get("region") for j in jobs), 6)
show("matched keyword", Counter(j.get("keyword") for j in jobs), 8)