# Vietnam Data / AI / ML Job Market

Collect and analyze Data / AI / ML job postings from Vietnamese job boards to
answer: **which roles are hiring the most, which skills they require, whether
there is room for newcomers, and how the market is changing.**

> The code and data are for learning purposes only. Data is collected only
> from sites whose `robots.txt` allows it, and raw postings are never published.

## Scope

- Market: Vietnam
- Sources: ITviec, TopDev, VietnamWorks, TopCV
- Role groups: Data Analyst / BI, Data Engineer, Data Scientist, ML Engineer, AI / LLM Engineer

## Research questions

1. Which Data/AI roles are hiring the most?
2. What skills does each role require?
3. What share of postings is open to interns / freshers / juniors, per role?
4. What do salary, location and work mode look like?
5. How does the market change over time?

## Progress

- [x] Step 1: set up the project
- [x] Step 2: check robots.txt / terms of service, choose sources
- [ ] Step 3: crawl (ITviec done: 159 postings; TopDev, VietnamWorks, TopCV to do)
- [ ] Step 4: deduplicate, fetch full descriptions
- [ ] Step 5: filter Data/AI postings, extract skills
- [ ] Step 6: classify roles and seniority levels
- [ ] Step 7: analysis and charts

## Structure

```
crawlers/    one crawler per source
data/        collected data (not committed to git)
notebooks/   analysis
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

## Run the ITviec crawler

```bash
python -m crawlers.itviec_collect   # collect job URLs by keyword
python -m crawlers.itviec_details   # fetch and parse each job page
```

Output goes to `data/raw/` (ignored by git). The crawler is polite: public
pages only, no login, a 3-second pause between requests, and it stops
immediately on HTTP 403 / 429.