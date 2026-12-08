import time
from pathlib import Path

import requests

from crawlers.itviec_list import list_job_slugs

KEYWORDS = [
    "data", "data-analyst", "data-engineer", "data-scientist",
    "machine-learning", "ai", "business-intelligence", "big-data", "nlp", "llm",
]
OUT = Path("data/raw/itviec_urls.txt")
MAX_PAGES = 10
PAUSE = 3  # seconds to wait between requests


def collect():
    all_slugs = {}  # job slug -> first keyword that found it
    for kw in KEYWORDS:
        seen = set()
        for page in range(1, MAX_PAGES + 1):
            try:
                slugs = list_job_slugs(kw, page)
            except requests.HTTPError:
                break
            time.sleep(PAUSE)
            new = [s for s in slugs if s not in seen]
            if not new:
                break
            seen.update(new)
        for s in seen:
            all_slugs.setdefault(s, kw)
        print(f"{kw:22} {len(seen):3} jobs | total unique: {len(all_slugs)}")
    return all_slugs


if __name__ == "__main__":
    result = collect()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(f"{s}\t{kw}" for s, kw in result.items()), encoding="utf-8")
    print("saved", len(result), "jobs to", OUT)