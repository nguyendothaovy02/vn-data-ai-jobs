import sys
from collections import Counter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

rows = [ln.split("\t") for ln in open(sys.argv[1], encoding="utf-8").read().splitlines() if ln.strip()]
counts = Counter(r[2] for r in rows)
print("total:", len(rows))
for kw, n in counts.most_common():
    print(f"{n:5}  {kw}")

kw = sys.argv[2] if len(sys.argv) > 2 else "analyst"
print(f"\nsample slugs for '{kw}':")
shown = 0
for r in rows:
    if r[2] == kw:
        print("  ", r[0].rstrip("/").split("/")[-2][:80])
        shown += 1
        if shown >= 15:
            break