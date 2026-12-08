import json
import sys

import requests

from crawlers.itviec import HEADERS, get_job_posting


def _to_int(x):
    try:
        return int(str(x).strip())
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
        "site": "topdev",
        "job_url": url,
        "title": jp.get("title"),
        "company": org.get("name") if isinstance(org, dict) else None,
        "date_posted": jp.get("datePosted"),
        "valid_through": jp.get("validThrough"),
        "employment_type": jp.get("employmentType"),
        "region": address.get("addressRegion"),
        "skills": jp.get("skills"),
        "experience": jp.get("experienceRequirements"),
        "industry": jp.get("industry"),
        "salary_min": _to_int(value.get("minValue")),
        "salary_max": _to_int(value.get("maxValue")),
        "salary_currency": salary.get("currency") if isinstance(salary, dict) else None,
        "salary_unit": value.get("unitText"),
        "salary_raw": value.get("value"),
        "description": jp.get("description"),
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    url = "https://topdev.vn/detail-jobs/ai-engineer-globaltech-2146166"
    html = requests.get(url, headers=HEADERS, timeout=30).text
    job = parse_job(url, html)
    if job is None:
        sys.exit("JobPosting not found")
    desc = job.pop("description") or ""
    print(json.dumps(job, ensure_ascii=False, indent=2))
    print("description length:", len(desc))