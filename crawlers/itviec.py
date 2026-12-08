import json
import re
import sys

import requests

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}


def get_job_posting(html):
    """Find the JobPosting block among the page's ld+json blocks."""
    blocks = re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S)
    for b in blocks:
        data = json.loads(b)
        if isinstance(data, dict) and data.get("@type") == "JobPosting":
            return data
    return None


def parse_job(url, html):
    jp = get_job_posting(html)
    if jp is None:
        return None
    org = jp.get("hiringOrganization")
    places = jp.get("jobLocation")
    place = places[0] if isinstance(places, list) and places else {}
    address = place.get("address", {}) if isinstance(place, dict) else {}
    salary = jp.get("baseSalary")
    salary_value = salary.get("value", {}) if isinstance(salary, dict) else {}
    return {
        "site": "itviec",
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
        "salary_raw": salary_value.get("value") if isinstance(salary_value, dict) else None,
        "description": jp.get("description"),
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    url = "https://itviec.com/it-jobs/data-engineer-fpt-software-3148"
    html = requests.get(url, headers=HEADERS, timeout=30).text
    job = parse_job(url, html)
    if job is None:
        sys.exit("JobPosting not found")
    desc = job.pop("description") or ""
    print(json.dumps(job, ensure_ascii=False, indent=2))
    print("description length:", len(desc))
    print("first 200 chars:", desc[:200])