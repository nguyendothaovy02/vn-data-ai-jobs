import re
import sys
import time
from pathlib import Path

import requests

from crawlers.itviec import HEADERS
from crawlers.keywords import PATTERN

INDEX = "https://www.topcv.vn/sitemap/jobs.xml"
ALL_OUT = Path("data/raw/topcv_all_urls.tsv")
DATA_OUT = Path("data/raw/topcv_urls.txt")
PAUSE = 3  # seconds to wait between requests
ENTRY = re.compile(r"<loc>(.*?)</loc>\s*(?:<lastmod>(.*?)</lastmod>)?")


def fetch(url):
    r = requests.get(url, headers=HEADERS, timeout=60)
    if r.status_code in (403, 429):
        print(f"Blocked (HTTP {r.status_code}) at {url}. STOPPING.")
        return None
    r.raise_for_status()
    return r.text


def slug_of(url):
    """/viec-lam/<slug>/<id>.html -> <slug>"""
    parts = url.rstrip("/").split("/")
    return parts[-2] if len(parts) >= 2 else ""


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    index = fetch(INDEX)
    if index is None:
        return
    pages = [loc for loc, _ in ENTRY.findall(index) if loc.endswith(".xml")]
    print("child sitemaps:", len(pages))

    jobs = {}  # url -> lastmod
    for i, page in enumerate(pages, 1):
        time.sleep(PAUSE)
        try:
            xml = fetch(page)
        except requests.RequestException as e:
            print("error", page, e)
            continue
        if xml is None:
            break
        for url, lastmod in ENTRY.findall(xml):
            jobs.setdefault(url, lastmod)
        if i % 10 == 0:
            print(f"{i}/{len(pages)} sitemaps, {len(jobs)} jobs so far")

    ALL_OUT.parent.mkdir(parents=True, exist_ok=True)
    ALL_OUT.write_text("\n".join(f"{u}\t{d}" for u, d in jobs.items()), encoding="utf-8")

    hits = []
    for url, lastmod in jobs.items():
        m = PATTERN.search(slug_of(url))
        if m:
            hits.append(f"{url}\t{lastmod}\t{m.group(1)}")
    DATA_OUT.write_text("\n".join(hits), encoding="utf-8")
    print(f"done. all jobs: {len(jobs)} -> {ALL_OUT}")
    print(f"data/AI-looking jobs: {len(hits)} -> {DATA_OUT}")


if __name__ == "__main__":
    main()