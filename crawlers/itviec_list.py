import re

import requests

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}
BASE = "https://itviec.com"


def list_job_slugs(keyword, page):
    """Return the de-duplicated job slugs found on one results page."""
    url = f"{BASE}/it-jobs/{keyword}?page={page}"
    r = requests.get(url, headers=HEADERS, timeout=30)
    r.raise_for_status()
    slugs = re.findall(r'/it-jobs/([a-z0-9-]+-\d{4})', r.text)
    return list(dict.fromkeys(slugs))