import json
import sys
import time
from pathlib import Path

import requests

from crawlers.itviec import HEADERS
from crawlers.vietnamworks import parse_job

URLS = Path("data/raw/vietnamworks_urls.txt")
OUT = Path("data/raw/vietnamworks.jsonl")
PAUSE = 3  # seconds to wait between requests


def load_done():
    """Jobs already saved, so a re-run skips them."""
    if not OUT.exists():
        return set()
    lines = OUT.read_text(encoding="utf-8").splitlines()
    return {json.loads(line)["job_url"] for line in lines if line.strip()}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rows = [ln.split("\t") for ln in URLS.read_text(encoding="utf-8").splitlines() if ln.strip()]
    done = load_done()
    todo = [r for r in rows if r[0] not in done]
    print(f"total {len(rows)} jobs, already saved {len(done)}, {len(todo)} left to download")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("a", encoding="utf-8") as f:
        for i, (url, lastmod, kw) in enumerate(todo, 1):
            try:
                r = requests.get(url, headers=HEADERS, timeout=30)
                if r.status_code in (403, 429):
                    print(f"Blocked (HTTP {r.status_code}) at {url}. STOPPING.")
                    break
                r.raise_for_status()
                job = parse_job(url, r.text)
            except Exception as e:
                print("error", url, e)
                time.sleep(PAUSE)
                continue
            if job is None:
                print("no job data found:", url)
            else:
                job["keyword"] = kw
                job["sitemap_lastmod"] = lastmod
                f.write(json.dumps(job, ensure_ascii=False) + "\n")
                f.flush()
            if i % 10 == 0:
                print(f"{i}/{len(todo)}")
            time.sleep(PAUSE)
    print("done. file:", OUT)


if __name__ == "__main__":
    main()