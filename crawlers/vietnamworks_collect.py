import re
import sys
from pathlib import Path

import requests

from crawlers.itviec import HEADERS
from crawlers.keywords import PATTERN

SITEMAP = "https://www.vietnamworks.com/sitemap/jobs.xml"
ALL_OUT = Path("data/raw/vietnamworks_all_urls.tsv")
DATA_OUT = Path("data/raw/vietnamworks_urls.txt")
ENTRY = re.compile(r"<loc>(.*?)</loc>\s*(?:<lastmod>(.*?)</lastmod>)?")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    r = requests.get(SITEMAP, headers=HEADERS, timeout=60)
    if r.status_code in (403, 429):
        print(f"Blocked (HTTP {r.status_code}). STOPPING.")
        return
    r.raise_for_status()
    jobs = {}
    for url, lastmod in ENTRY.findall(r.text):
        if not url.endswith(".xml"):
            jobs.setdefault(url, lastmod)

    ALL_OUT.parent.mkdir(parents=True, exist_ok=True)
    ALL_OUT.write_text("\n".join(f"{u}\t{d}" for u, d in jobs.items()), encoding="utf-8")

    hits = []
    for url, lastmod in jobs.items():
        m = PATTERN.search(url.rstrip("/").rsplit("/", 1)[-1])
        if m:
            hits.append(f"{url}\t{lastmod}\t{m.group(1)}")
    DATA_OUT.write_text("\n".join(hits), encoding="utf-8")
    print(f"all jobs in sitemap: {len(jobs)} -> {ALL_OUT}")
    print(f"data/AI-looking jobs: {len(hits)} -> {DATA_OUT}")


if __name__ == "__main__":
    main()