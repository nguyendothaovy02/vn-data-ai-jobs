# Vietnam Data / AI / ML Job Market

An exploratory analysis of Data, AI and ML job postings on Vietnamese job boards (ITviec, TopDev, VietnamWorks, TopCV), December 2026 snapshot.

**Full write-up: [REPORT.md](REPORT.md)**

## Key findings (289 Data/AI postings)

- **AI / LLM engineering is the largest group** (33% of postings), ahead of Data Engineer (23%) and Data Analyst (20%). "Data Scientist" titles are rare (5%).
- **Python (67%) and SQL (60%)** are the common core; Power BI stands out for analyst/BI roles, Spark/ETL for data engineering, LLM/RAG for AI roles.
- **Only ~14% of postings are open to intern/fresher/junior** candidates.
- **Banks and finance employers post 22% of the roles** (MB Bank alone: 19).
- **Salary is shown in only 28% of postings**; where shown, the median posted range is about 20–30 million VND/month.

![Postings by role](figures/01_roles.png)
![Skills by role](figures/03_skills.png)

## Research questions

1. Which Data/AI roles hire the most?
2. Which skills does each role ask for?
3. How many postings are open to entry-level candidates, per role?
4. What do salary, location and employer type look like?
5. How does this change over time? *(not answered: this is a single snapshot)*

## Pipeline

1. **Collect URLs** from each site's public sitemap or listing pages, filtered by title keywords (`crawlers/keywords.py`).
2. **Fetch postings** politely (pauses between requests) and parse structured data (JSON-LD `JobPosting`, or the embedded Next.js data for VietnamWorks).
3. **Merge and de-duplicate** postings across sites (`build_dataset.py`).
4. **Classify** role, seniority and skills with transparent rule-based matching.
5. **Analyse and chart** (`make_charts.py`), then write the report.

## Repository layout

```
crawlers/          one collect + details module per site, plus shared keywords
  <site>_collect.py   gathers candidate job URLs
  <site>_details.py   fetches and parses the postings
build_dataset.py   merge, de-duplicate, classify -> data/processed/jobs_all.csv
make_charts.py     reads the CSV, writes figures/*.png and figures/stats.json
figures/           charts used in the report
REPORT.md          findings, method and limitations
data/              raw and processed data (not committed, see below)
```

## How to run

Run everything from the project root, in a virtual environment:

```
python -m pip install -r requirements.txt

python -m crawlers.itviec_collect
python -m crawlers.itviec_details
python -m crawlers.topdev_collect
python -m crawlers.topdev_details
python -m crawlers.vietnamworks_collect
python -m crawlers.vietnamworks_details
python -m crawlers.topcv_collect
python -m crawlers.topcv_details

python build_dataset.py
python make_charts.py
```

## Ethics and data

- Public pages only, no login, pauses between requests (30 seconds on TopCV).
- Crawling stops on HTTP 403/429 or repeated connection errors; no attempt is made to evade blocking (no VPN, proxy or identity rotation).
- Raw job descriptions are **not** published; `data/` is git-ignored.
- Non-commercial, educational use. Check each site's terms before reusing the code.

## Limitations

- Snapshot of live postings, not a time series.
- Not a random sample. Each site contributes a different candidate pool, and TopCV is the largest source (38%).
- Postings were pre-selected by title keywords, so unusual titles may be missed.
- Role, level and skill labels are rule-based (about 92% correct on an earlier 60-title spot check by one reviewer).
- Salary is shown in only 28% of postings; work mode was not extracted.

See [REPORT.md](REPORT.md) for details.

## Progress

- [x] Define research questions
- [x] Choose sources and collection method
- [x] Collect postings from ITviec, TopDev, VietnamWorks and TopCV
- [x] Merge, de-duplicate and classify
- [x] Charts and report
- [ ] Extract work mode (onsite / hybrid / remote)
- [ ] Monthly re-crawl to measure change over time
- [ ] Hand-labelled validation sample
