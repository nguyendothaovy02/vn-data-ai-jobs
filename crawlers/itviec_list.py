import re
import time

import requests

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
BASE = "https://itviec.com"


def list_job_slugs(keyword, page):
    """Tra ve danh sach ma tin (khong trung) tren mot trang ket qua."""
    url = f"{BASE}/it-jobs/{keyword}?page={page}"
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    slugs = re.findall(r'/it-jobs/([a-z0-9-]+-\d{4})', r.text)
    return list(dict.fromkeys(slugs))


if __name__ == "__main__":
    seen = set()
    for page in range(1, 4):
        slugs = list_job_slugs("data", page)
        new = [s for s in slugs if s not in seen]
        seen.update(slugs)
        print(f"trang {page}: {len(slugs)} tin, {len(new)} tin moi")
        time.sleep(3)