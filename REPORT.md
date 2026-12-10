# Vietnam Data / AI / ML Job Market — Snapshot, December 2026

An exploratory analysis of **289 Data/AI postings** (out of 895 unique postings collected) from four Vietnamese job boards: ITviec, TopDev, VietnamWorks and TopCV.

> **Read this first.** This is a *snapshot of postings that were live in late November and early December 2026*, not a time series, and the sample is not random (see [Limitations](#limitations)). Percentages describe this sample, not the whole market.

## Headline findings

1. **AI / LLM roles are the largest group.** 94 of 289 postings (33%) are AI/LLM engineering roles, ahead of Data Engineer (66, 23%) and Data Analyst (59, 20%). Titles that say "Data Scientist" are rare (14, 5%) and "ML Engineer" almost absent (5).
2. **Python and SQL are the common core.** Python appears in 67% of postings and SQL in 60%. Beyond that the stack splits by role (see below).
3. **Entry-level is a minority.** Only 14% of postings are open to interns, fresher or junior candidates (41 of 289). Senior (131) and Lead/Manager (43) together make up 60%.
4. **Banks and finance are major employers.** 64 postings (22%) come from banking, finance or insurance employers. MB Bank alone has 19 postings; Techcombank has 5.
5. **Salaries are mostly hidden.** Only 80 postings (28%) show a salary. Where shown, the median posted range is about **20–30 million VND/month**.
6. **Hanoi leads in this sample.** 174 postings (60%) are in Hanoi, 99 (34%) in Ho Chi Minh City.

## Answers to the research questions

### Which roles hire the most?
| Role | Postings | Share |
|---|---|---|
| AI / LLM Engineer | 94 | 33% |
| Data Engineer | 66 | 23% |
| Data Analyst | 59 | 20% |
| MLOps / Data Governance | 18 | 6% |
| BI / Reporting | 18 | 6% |
| Other data/AI (labelled by VietnamWorks, title fits no specific role) | 15 | 5% |
| Data Scientist | 14 | 5% |
| ML Engineer | 5 | 2% |

### Which skills does each role ask for?
Share of postings in each role that mention the skill (see `03_skills.png`):

- **AI / LLM Engineer** — Python 83%, LLM 69%, RAG 49%, Docker/K8s 37%, PyTorch 35%. SQL only 24%.
- **Data Engineer** — SQL 82%, Python 64%, ETL 61%, Spark 42%, AWS 35%.
- **Data Analyst** — SQL 76%, Power BI 64%, Python 58%, Excel 39%, Statistics 37%.
- **BI / Reporting** — SQL 100%, Power BI 83%, Statistics 61%, Python 56%.
- **Data Scientist** (n=14) — Python 100%, SQL 93%, Statistics 86%.

Practical reading: SQL + Python is the entry ticket everywhere; Power BI is the differentiator for analyst/BI roles, Spark/ETL for data engineering, and LLM/RAG tooling for the AI roles.

Across all 289 postings, Docker/Kubernetes appears in 19%, cloud platforms in 16% (AWS), 16% (Azure) and 11% (GCP), and LangChain/LlamaIndex in 10%. Power BI (26%) is mentioned more often than PyTorch (14%) or TensorFlow (11%), so much of the "AI" hiring here is on the data and analytics side rather than model training.

### How many roles are open to entry-level candidates?
Entry-level = intern + fresher/junior. Overall 14.2%.

| Role | Entry-level share |
|---|---|
| Data Scientist | 29% (n=14, very small) |
| AI / LLM Engineer | 24% |
| Data Engineer | 9% |
| Data Analyst | 7% |
| MLOps / Data Governance | 6% |
| BI / Reporting | 0% |

AI/LLM roles are the most open to junior candidates; Data Engineer and Data Analyst postings lean mid/senior. Role-level shares with n below ~20 should be treated as indicative only.

### Salary, location, work mode
- Salary (posted min → max, median): AI/LLM 20–30M (n=28), Data Engineer 25–34M (n=24), Data Analyst 18–25M (n=14). Salary is shown mostly by TopCV (58) and VietnamWorks (18), TopDev (4); ITviec shows none in this data.
- Location: Hanoi 174, Ho Chi Minh City 99, Da Nang 5, other 11. Location was analysed, not used as a collection filter.
- Work mode (onsite/hybrid/remote) was not extracted and is not reported.

### Banking and fintech angle
Finance-sector employers account for 22% of postings overall and are especially prominent in MLOps/Data Governance (50%), Data Scientist (36%, n=14), BI/Reporting (33%) and Data Analyst (25%) roles — consistent with regulated institutions investing in data governance and reporting.

### Change over time
Not answered. Only currently-live postings can be collected, so this dataset is a single snapshot (posting dates: 198 in November, 90 in December, 1 in October). Re-running the pipeline monthly would build a trend (see Future work).

## Method

1. **Collection.** Public job URLs were taken from each site's public sitemap (TopDev, VietnamWorks, TopCV) or listing pages (ITviec), then filtered by title keywords (data, AI, ML, analytics, BI, etc.). Detail pages were fetched politely with pauses; structured data was parsed from JSON-LD `JobPosting` blocks (ITviec, TopDev, TopCV) or the page's embedded Next.js data (VietnamWorks).
2. **Merge and de-duplicate** by normalised title + company, keeping one record per posting (priority TopDev > VietnamWorks > ITviec > TopCV). Cross-site duplicates were rare (about one).
3. **Classification.** Role, seniority level and skills were assigned by transparent rule-based matching on title, years of experience, the site's own level label and the posting text (`build_dataset.py`).
4. **Analysis and charts** with pandas/matplotlib on the merged CSV (`make_charts.py`).

Ethics and safeguards: public pages only, no login, pauses between requests (30 seconds on TopCV), crawling stopped on HTTP 403/429 or repeated connection errors with no attempt to evade, raw job descriptions are not published, and use is non-commercial/educational. TopCV first returned HTTP 403 during an earlier, faster run; collection was paused, then resumed later from the same connection at a much slower pace, and no further blocks occurred.

## Limitations

- **Snapshot, not trend.** No claim is made about growth or decline.
- **Non-random sample.** Each site contributes a different candidate pool, so counts per site are not market shares. TopCV is the largest source here (38% of Data/AI postings), and it has proportionally more Hanoi postings, which may inflate Hanoi's lead.
- **Keyword-filtered candidates.** Postings were pre-selected by title keywords from each site's sitemap (for TopCV, a keyword-filtered subset of about 36,000 postings; 507 of 509 selected postings were fetched), so Data/AI roles with unusual titles may be missed. This is likely why this dataset has fewer Data/AI postings than a full-market crawl would.
- **Rule-based labels.** An earlier 60-title spot check by one reviewer (on the first 240 Data/AI postings, before the TopCV top-up) found about 55/60 correct (~92%). The newly added TopCV postings were not spot-checked, and there is no independent ground truth. Levels inferred from years of experience are approximate.
- **Skills by regex.** Skills are counted when mentioned in the posting, which does not mean "required".
- **Salary coverage is only 28%** and skewed towards sites that display it; treat salary figures as indicative.
- **Small groups.** Data Scientist (14), ML Engineer (5) and some role × level cells have very small n.

## Future work

- Monthly re-crawl to measure change over time.
- Hand-label a random sample of ~50–100 postings to measure classification accuracy properly; try an LLM-based extractor for skills and level.
- Extract work mode (onsite/hybrid/remote) and check the skill patterns against a hand-labelled sample.
- Widen the title keyword list to catch Data/AI roles with unusual titles.

## Figures

- `01_roles.png` — postings by role
- `02_levels.png` — seniority by role
- `03_skills.png` — skills by role (heatmap)
- `04_salary.png` — posted salary ranges
- `05_city_source.png` — city and source
- `06_employers.png` — top employers
