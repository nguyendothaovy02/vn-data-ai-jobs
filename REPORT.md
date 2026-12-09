# Vietnam Data / AI / ML Job Market — Snapshot, December 2026

An exploratory analysis of **240 Data/AI postings** (out of 682 unique postings collected) from four Vietnamese job boards: ITviec, TopDev, VietnamWorks and TopCV.

> **Read this first.** This is a *snapshot of postings that were live in early December 2026*, not a time series, and the sample is not random (see [Limitations](#limitations)). Percentages describe this sample, not the whole market.

## Headline findings

1. **AI / LLM roles are the largest group.** 78 of 240 postings (32%) are AI/LLM engineering roles, ahead of Data Engineer (50, 21%) and Data Analyst (49, 20%). Titles that say "Data Scientist" are rare (12, 5%) and "ML Engineer" almost absent (4).
2. **Python and SQL are the common core.** Python appears in 65% of postings and SQL in 59%. Beyond that the stack splits by role (see below).
3. **Entry-level is a minority.** Only 15% of postings are open to interns, fresher or junior candidates (37 of 240). Senior (111) and Lead/Manager (35) together make up 61%.
4. **Banks and finance are major employers.** 59 postings (25%) come from banking, finance or insurance employers. MB Bank alone has 19 postings; VPBank, TPBank, SSI and VNPT have 4 each.
5. **Salaries are mostly hidden.** Only 55 postings (23%) show a salary. Where shown, the median posted range is about **20–30 million VND/month**.
6. **Hanoi leads in this sample.** 136 postings (57%) are in Hanoi, 90 (38%) in Ho Chi Minh City.

## Answers to the research questions

### Which roles hire the most?
| Role | Postings | Share |
|---|---|---|
| AI / LLM Engineer | 78 | 32% |
| Data Engineer | 50 | 21% |
| Data Analyst | 49 | 20% |
| MLOps / Data Governance | 16 | 7% |
| BI / Reporting | 16 | 7% |
| Other data/AI (labelled by VietnamWorks, title fits no specific role) | 15 | 6% |
| Data Scientist | 12 | 5% |
| ML Engineer | 4 | 2% |

### Which skills does each role ask for?
Share of postings in each role that mention the skill (see `03_skills.png`):

- **AI / LLM Engineer** — Python 83%, LLM 71%, RAG 50%, Docker/K8s 41%, PyTorch 35%. SQL only 26%.
- **Data Engineer** — SQL 78%, Python 60%, ETL 52%, Spark 44%, AWS 30%.
- **Data Analyst** — SQL 73%, Power BI 61%, Python 55%, Excel 39%, Statistics 33%.
- **BI / Reporting** — SQL 100%, Power BI 81%, Statistics 62%, Python 50%.
- **Data Scientist** (n=12) — Python 100%, SQL 92%, Statistics 92%.

Practical reading: SQL + Python is the entry ticket everywhere; Power BI is the differentiator for analyst/BI roles, Spark/ETL for data engineering, and LLM/RAG tooling for the AI roles.

### How many roles are open to entry-level candidates?
Entry-level = intern + fresher/junior. Overall 15.4%.

| Role | Entry-level share |
|---|---|
| Data Scientist | 33% (n=12, very small) |
| AI / LLM Engineer | 27% |
| Data Analyst | 8% |
| Data Engineer | 8% |
| MLOps / Data Governance | 6% |
| BI / Reporting | 0% |

AI/LLM roles are the most open to junior candidates; Data Engineer and Data Analyst postings lean mid/senior. Role-level shares with n below ~20 should be treated as indicative only.

### Salary, location, work mode
- Salary (posted min → max, median): AI/LLM 20–30M (n=20), Data Engineer 25–30M (n=14), Data Analyst 18–25M (n=9). Salary is shown mostly by TopCV (33) and VietnamWorks (18); ITviec shows none in this data.
- Location: Hanoi 136, Ho Chi Minh City 90, Da Nang 4, other 10.
- Work mode was not extracted reliably and is not reported.

### Banking and fintech angle
Finance-sector employers account for 25% of postings overall and are especially prominent in MLOps/Data Governance (56%), BI/Reporting (31%) and Data Analyst (31%) roles — consistent with regulated institutions investing in data governance and reporting.

### Change over time
Not answered. Only currently-live postings can be collected, so this dataset is a single snapshot. Re-running the pipeline monthly would build a trend (see Future work).

## Method

1. **Collection.** Public job URLs were taken from each site's public sitemap (TopDev, VietnamWorks, TopCV) or listing pages (ITviec), then filtered by title keywords (data, AI, ML, analytics, BI, etc.). Detail pages were fetched politely with pauses; structured data was parsed from JSON-LD `JobPosting` blocks (ITviec, TopDev, TopCV) or the page's embedded Next.js data (VietnamWorks).
2. **Merge and de-duplicate** by normalised title + company, keeping one record per posting (priority TopDev > VietnamWorks > ITviec > TopCV). Cross-site duplicates were rare (~1).
3. **Classification.** Role, seniority level and skills were assigned by transparent rule-based matching on title, years of experience, the site's own level label and the posting text (`build_dataset.py`).
4. **Analysis and charts** with pandas/matplotlib on the merged CSV.

Ethics and safeguards: public pages only, no login, pauses between requests, crawling stopped on HTTP 403/429 or repeated connection errors with no attempt to evade, raw job descriptions are not published, and use is non-commercial/educational.

## Limitations

- **Snapshot, not trend.** No claim is made about growth or decline.
- **Non-random sample.** Each site contributes a different candidate pool, so counts per site are not market shares. TopCV is a **partial sample**: 288 of ~509 candidate postings were fetched before the site returned HTTP 403, at which point collection stopped and was not retried. Mostly random order, but the first ~50 fetches followed sitemap order, a small bias.
- **Keyword-filtered candidates.** Postings were pre-selected by title keywords, so Data/AI roles with unusual titles may be missed.
- **Rule-based labels.** A 60-title spot check by one reviewer (titles only) found about 55/60 correct (~92%). There is no independent ground truth, and levels inferred from years of experience are approximate.
- **Skills by regex.** Skills are counted when mentioned in the posting, which does not mean "required". Two skill patterns (Java/Scala, Computer Vision) originally matched unrelated words ("scalable", "CV" as in resume) and were fixed; after the fix they appear in 8% and 9% of postings but are not among the top 14 skills shown.
- **Salary coverage is only 23%** and skewed towards sites that display it; treat salary figures as indicative.
- **Small groups.** Data Scientist (12), ML Engineer (4) and some role × level cells have very small n.

## Future work

- Monthly re-crawl to measure change over time.
- Hand-label a random sample of ~50–100 postings to measure classification accuracy properly; try an LLM-based extractor for skills and level.
- Extract work mode (onsite/hybrid/remote) and check the skill patterns against a hand-labelled sample.
- Resume TopCV slowly in small batches on another day, within the site's limits.

## Figures

- `01_roles.png` — postings by role
- `02_levels.png` — seniority by role
- `03_skills.png` — skills by role (heatmap)
- `04_salary.png` — posted salary ranges
- `05_city_source.png` — city and source
- `06_employers.png` — top employers
