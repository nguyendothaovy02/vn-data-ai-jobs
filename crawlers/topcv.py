import json
import sys

import requests

from crawlers.itviec import HEADERS, get_job_posting


def _num(x):
    try:
        v = float(str(x).strip())
        return int(v) if v > 0 else None
    except (TypeError, ValueError):
        return None


def parse_job(url, html):
    jp = get_job_posting(html)
    if jp is None:
        return None
    org = jp.get("hiringOrganization")
    places = jp.get("jobLocation")
    place = places[0] if isinstance(places, list) and places else places
    address = place.get("address", {}) if isinstance(place, dict) else {}
    salary = jp.get("baseSalary")
    value = salary.get("value", {}) if isinstance(salary, dict) else {}
    if not isinstance(value, dict):
        value = {}
    return {
        "site": "topcv",
        "job_url": url,
        "title": jp.get("title"),
        "company": org.get("name") if isinstance(org, dict) else None,
        "date_posted": jp.get("datePosted"),
        "valid_through": jp.get("validThrough"),
        "employment_type": jp.get("employmentType"),
        "region": address.get("addressRegion"),
        "experience": jp.get("experienceRequirements"),
        "industry": jp.get("industry"),
        "category": jp.get("occupationalCategory"),
        "salary_min": _num(value.get("minValue")),
        "salary_max": _num(value.get("maxValue")),
        "salary_currency": salary.get("currency") if isinstance(salary, dict) else None,
        "salary_unit": value.get("unitText"),
        "description": jp.get("description"),
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    url = sys.argv[1]
    html = requests.get(url, headers=HEADERS, timeout=30).text
    job = parse_job(url, html)
    if job is None:
        sys.exit("JobPosting not found")
    desc = job.pop("description") or ""
    print(json.dumps(job, ensure_ascii=False, indent=2))
    print("description length:", len(desc))