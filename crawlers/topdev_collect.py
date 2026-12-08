import re
import sys
import time
from pathlib import Path

import requests

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
INDEX = "https://topdev.vn/sitemap-jobs.xml"
ALL_OUT = Path("data/raw/topdev_all_urls.tsv")
DATA_OUT = Path("data/raw/topdev_urls.txt")
PAUSE = 3  # seconds to wait between requests

# match whole words in the slug (the slug also contains the company name,
# so this filter is coarse; the exact filter comes later using the real title)
KEYWORDS = ["data", "ai", "ml", "machine-learning", "bi", "llm", "nlp",
            "analytics", "analyst", "scientist", "business-intelligence"]
PATTERN = re.compile(r"(?:^|-)(" + "|".join(KEYWORDS) + r")(?:-|$)")

ENTRY = re.compile(r"<loc>(.*?)</loc>\s*(?:<lastmod>(.*?)</lastmod>)?")


def fetch(url):
    r = requests.get(url, headers=HEADERS, timeout=60)
    if r.status_code in (403, 429):
        print(f"Blocked (HTTP {r.status_code}) at {url}. STOPPING.")
        return None
    r.raise_for_status()
    return r.text


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    index = fetch(INDEX)
    if index is None:
        return
    pages = [loc for loc, _ in ENTRY.findall(index) if "jobs_desc_en_page_" in loc]
    print("English child sitemaps:", len(pages))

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
        if i == 1:
            print("sample:", list(jobs)[:2])
        if i % 10 == 0:
            print(f"{i}/{len(pages)} pages, {len(jobs)} jobs so far")

    ALL_OUT.parent.mkdir(parents=True, exist_ok=True)
    ALL_OUT.write_text("\n".join(f"{u}\t{d}" for u, d in jobs.items()), encoding="utf-8")

    hits = []
    for url, lastmod in jobs.items():
        m = PATTERN.search(url.rsplit("/", 1)[-1])
        if m:
            hits.append(f"{url}\t{lastmod}\t{m.group(1)}")
    DATA_OUT.write_text("\n".join(hits), encoding="utf-8")
    print(f"done. all jobs: {len(jobs)} -> {ALL_OUT}")
    print(f"data/AI-looking jobs: {len(hits)} -> {DATA_OUT}")


if __name__ == "__main__":
    main()