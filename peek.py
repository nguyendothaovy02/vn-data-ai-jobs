import json
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
path = sys.argv[1]

with open(path, encoding="utf-8") as f:
    jobs = [json.loads(line) for line in f if line.strip()]

print(len(jobs), "jobs | fields:", list(jobs[0].keys()))
print()

with_salary = 0
for i, j in enumerate(jobs, 1):
    lo, hi = j.get("salary_min"), j.get("salary_max")
    if lo or hi:
        with_salary += 1
        salary = f"{(lo or 0) / 1e6:.0f}-{(hi or 0) / 1e6:.0f}M"
    else:
        salary = "-"
    title = (j.get("title") or "")[:50]
    company = (j.get("company") or "")[:28]
    region = (j.get("region") or "")[:14]
    print(f"{i:3} {title:50} | {company:28} | {region:14} | {salary}")

if "salary_min" in jobs[0]:
    print("\njobs with salary shown:", with_salary, "of", len(jobs))