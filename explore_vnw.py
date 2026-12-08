import json
import re
import sys

import requests

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HEADERS = {"User-Agent": "vn-data-ai-jobs-student-project"}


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


if __name__ == "__main__":
    html = requests.get(sys.argv[1], headers=HEADERS, timeout=30).text
    text = flight_text(html)
    print("chunks text length:", len(text))
    i = text.find('"jobDescription"')
    print("jobDescription found at:", i)
    window = text[max(0, i - 4000): i + 400]
    keys = re.findall(r'"([A-Za-z_]+)":', window)
    print("keys near jobDescription:", list(dict.fromkeys(keys)))
    print()
    for key in ("jobTitle", "salaryMin", "salaryMax", "prettySalary", "salaryCurrency",
                "companyName", "jobLevel", "yearsOfExperience", "workingLocations",
                "postedDate", "createdOn", "expiredOn", "jobRequirement", "skills",
                "jobFunction", "industries", "benefits"):
        j = text.find(f'"{key}"')
        print(f"{key:18}", text[j: j + 160].replace("\n", " ") if j >= 0 else "-- not found")