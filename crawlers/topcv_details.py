import json
import random
import sys
import time
from pathlib import Path

import requests

from crawlers.itviec import HEADERS
from crawlers.topcv import parse_job

URLS = Path("data/raw/topcv_urls.txt")
OUT = Path("data/raw/topcv.jsonl")
PAUSE = 15          # seconds between requests (slower than the other sites)
MAX_PER_RUN = 500   # one long, slow run; it stops by itself if the site says 429
MAX_ERRORS_IN_A_ROW = 3


def wanted(url, kw):
    """Skip 'analyst'-only matches (mostly Business Analyst), unless fraud/risk."""
    if kw != "analyst":
        return True
    slug = url.rstrip("/").split("/")[-2]
    return "fraud" in slug or "risk" in slug


def load_done():
    """Jobs already saved, so a re-run skips them."""
    if not OUT.exists():
        return set()
    lines = OUT.read_text(encoding="utf-8").splitlines()
    return {json.loads(line)["job_url"] for line in lines if line.strip()}


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rows = [ln.split("\t") for ln in URLS.read_text(encoding="utf-8").splitlines() if ln.strip()]
    rows = [r for r in rows if wanted(r[0], r[2])]
    done = load_done()
    todo = [r for r in rows if r[0] not in done]
    random.Random(42).shuffle(todo)  # fixed seed: random sample, not just the oldest jobs
    print(f"{len(rows)} jobs wanted, already saved {len(done)}, {len(todo)} left; "
          f"this run: up to {MAX_PER_RUN}")
    todo = todo[:MAX_PER_RUN]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    errors_in_a_row = 0
    with OUT.open("a", encoding="utf-8") as f:
        for i, (url, lastmod, kw) in enumerate(todo, 1):
            try:
                r = requests.get(url, headers=HEADERS, timeout=30)
                if r.status_code in (403, 429):
                    print(f"Blocked (HTTP {r.status_code}) at {url}. STOPPING.")
                    print("Retry-After header:", r.headers.get("Retry-After"))
                    print("Saved so far this run:", i - 1, "- wait before running again.")
                    break
                r.raise_for_status()
                job = parse_job(url, r.text)
            except Exception as e:
                print("error", url, e)
                errors_in_a_row += 1
                if errors_in_a_row >= MAX_ERRORS_IN_A_ROW:
                    print(f"{MAX_ERRORS_IN_A_ROW} errors in a row "
                          "(network problem or the site refusing us). STOPPING.")
                    break
                time.sleep(PAUSE)
                continue
            errors_in_a_row = 0
            if job is None:
                print("no JobPosting found:", url)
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