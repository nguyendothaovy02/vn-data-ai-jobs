import json
import re
import sys

import requests

from crawlers.itviec import HEADERS

REF = re.compile(r"^\$([0-9a-f]+)$")
ROW = re.compile(r"([0-9a-f]+):")
DECODER = json.JSONDecoder()


def flight_text(html):
    """Join the Next.js data chunks embedded in the page into one string."""
    parts = re.findall(r'self\.__next_f\.push\(\[1,(".*?")\]\)\s*</script>', html, re.S)
    out = []
    for p in parts:
        try:
            out.append(json.loads(p))
        except Exception:
            pass
    return "".join(out)


def parse_rows(text):
    """Read the data stream row by row: {row id: parsed value or long text}.

    A row is 'id:json' or 'id:T<hex byte length>,<text>'. A text row can be
    followed directly by the next row, with no newline, so we use its length.
    """
    rows = {}
    pos, n = 0, len(text)
    while pos < n:
        m = ROW.match(text, pos)
        if not m:
            nl = text.find("\n", pos)
            if nl < 0:
                break
            pos = nl + 1
            continue
        row_id = m.group(1)
        pos = m.end()
        if pos < n and text[pos] == "T":
            comma = text.index(",", pos)
            length = int(text[pos + 1: comma], 16)
            chunk = text[comma + 1: comma + 1 + length]
            s = chunk.encode("utf-8")[:length].decode("utf-8", "ignore")
            rows[row_id] = s
            pos = comma + 1 + len(s)
        else:
            try:
                rows[row_id], pos = DECODER.raw_decode(text, pos)
            except ValueError:
                nl = text.find("\n", pos)
                pos = n if nl < 0 else nl
        if pos < n and text[pos] == "\n":
            pos += 1
    return rows


def resolve(rows, value, depth=0):
    """Values like "$2a" point to another row; follow them (also inside lists and dicts)."""
    if depth > 6:
        return value
    if isinstance(value, list):
        return [resolve(rows, v, depth + 1) for v in value]
    if isinstance(value, dict):
        return {k: resolve(rows, v, depth + 1) for k, v in value.items()}
    if isinstance(value, str):
        m = REF.match(value)
        if m:
            return resolve(rows, rows.get(m.group(1)), depth + 1)
    return value


def find_job(rows):
    """Find the dict that holds the job (the one with jobDescription)."""
    stack = [v for v in rows.values() if not isinstance(v, str)]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            if "jobDescription" in x:
                return x
            stack.extend(x.values())
        elif isinstance(x, list):
            stack.extend(x)
    return None


def _num(x):
    return x if isinstance(x, (int, float)) and x > 0 else None


def parse_job(url, html):
    rows = parse_rows(flight_text(html))
    job = find_job(rows)
    if job is None:
        return None
    locations = resolve(rows, job.get("workingLocations"))
    region = None
    if isinstance(locations, list) and locations and isinstance(locations[0], dict):
        region = locations[0].get("cityNameVI") or locations[0].get("cityName")
    return {
        "site": "vietnamworks",
        "job_url": url,
        "title": job.get("jobTitle"),
        "company": job.get("companyName"),
        "date_posted": job.get("approvedOn") or job.get("createdOn"),
        "valid_through": job.get("expiredOn"),
        "level": job.get("jobLevel"),
        "region": region,
        "years_experience": job.get("yearsOfExperience"),
        "salary_min": _num(job.get("salaryMin")),
        "salary_max": _num(job.get("salaryMax")),
        "salary_currency": job.get("salaryCurrency") or None,
        "salary_raw": job.get("prettySalaryEN") or job.get("prettySalary"),
        "skills": resolve(rows, job.get("skills")),
        "job_function": resolve(rows, job.get("jobFunction")),
        "description": resolve(rows, job.get("jobDescription")),
        "requirement": resolve(rows, job.get("jobRequirement")),
        "benefits": resolve(rows, job.get("benefits")),
    }


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    url = sys.argv[1]
    html = requests.get(url, headers=HEADERS, timeout=30).text
    job = parse_job(url, html)
    if job is None:
        sys.exit("job data not found")
    for key in ("description", "requirement", "benefits"):
        v = job.pop(key) or ""
        job[key + "_length"] = len(v) if isinstance(v, str) else f"(not text: {type(v).__name__})"
    print(json.dumps(job, ensure_ascii=False, indent=2)[:3500])