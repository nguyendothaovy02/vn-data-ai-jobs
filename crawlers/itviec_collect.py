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
PAUSE = 3  # giay nghi giua 2 request


def collect():
    all_slugs = {}  # ma tin -> tu khoa dau tien tim thay no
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
        print(f"{kw:22} {len(seen):3} tin | tong khong trung: {len(all_slugs)}")
    return all_slugs


if __name__ == "__main__":
    result = collect()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(f"{s}\t{kw}" for s, kw in result.items()), encoding="utf-8")
    print("da luu", len(result), "tin vao", OUT)