import re
import sys
from pathlib import Path

ALL_IN = Path("data/raw/topdev_all_urls.tsv")
DATA_OUT = Path("data/raw/topdev_urls.txt")

# whole-word match on the URL slug, English + Vietnamese (slugs have no accents)
KEYWORDS = [
    "data", "bigdata", "big-data", "ai", "ml", "mlops", "genai", "llm", "nlp",
    "machine-learning", "deep-learning", "computer-vision", "chatbot",
    "power-bi", "bi-(?:developer|engineer|analyst|specialist|consultant)",
    "business-intelligence", "analytics", "analyst", "scientist",
    "etl", "dwh", "du-lieu", "hoc-may", "may-hoc",
]
PATTERN = re.compile(r"(?:^|-)(" + "|".join(KEYWORDS) + r")(?:-|$)")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rows = [ln.split("\t") for ln in ALL_IN.read_text(encoding="utf-8").splitlines() if ln.strip()]
    hits = []
    for url, lastmod in rows:
        slug = url.rsplit("/", 1)[-1]
        m = PATTERN.search(slug)
        if m:
            hits.append((url, lastmod, m.group(1)))
    DATA_OUT.write_text("\n".join(f"{u}\t{d}\t{k}" for u, d, k in hits), encoding="utf-8")
    print(f"{len(rows)} jobs total -> {len(hits)} look data/AI-related -> {DATA_OUT}")
    for url, _, kw in hits:
        print(f"{kw:18} {url.rsplit('/', 1)[-1][:85]}")


if __name__ == "__main__":
    main()