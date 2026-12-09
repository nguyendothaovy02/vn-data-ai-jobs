import csv
import html
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

RAW = Path("data/raw")
OUT = Path("data/processed/jobs_all.csv")
SITES = ["topdev", "vietnamworks", "itviec", "topcv"]  # priority when the same job is on 2 sites
USD_TO_VND = 25000


def norm(s):
    """lowercase, no accents, single spaces."""
    s = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9+#/.& ]+", " ", s).replace("  ", " ").strip()


def strip_html(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(str(s or ""))))


def months_to_years(exp):
    if isinstance(exp, dict):
        try:
            return round(float(exp.get("monthsOfExperience")) / 12, 1)
        except (TypeError, ValueError):
            return None
    return None


def skills_text(x):
    if isinstance(x, list):
        return " ".join(i.get("skillName", "") if isinstance(i, dict) else str(i) for i in x)
    return str(x or "")


def million(v, currency, unit):
    if not isinstance(v, (int, float)) or v <= 0:
        return None
    if (currency or "").upper() == "USD":
        v *= USD_TO_VND
    if (unit or "").upper() == "YEAR":
        v /= 12
    return round(v / 1e6, 1)


def region_of(s):
    n = norm(s)
    if "ho chi minh" in n or "hcm" in n or "sai gon" in n:
        return "Hồ Chí Minh"
    if "ha noi" in n:
        return "Hà Nội"
    if "da nang" in n:
        return "Đà Nẵng"
    return "Other" if n else "Unknown"


# ---------- role rules (checked in this order, on the normalized title) ----------
NOT_DATA = re.compile(
    r"business analyst|\bba\b|phan tich nghiep vu|system analyst|data co san|data san|data lead|"
    r"nhap lieu|data entry|gan nhan|telesales|kinh doanh|\bsales?\b|tu van|cham soc khach|giang vien|"
    r"ke toan|thiet bi|marketing|designer|video|film|content|bao ve du lieu|data center|trung tam du lieu|"
    r"soc analyst|application analyst|xu ly du lieu|kiem soat du lieu|android|ios|frontend|front end|tai xe|"
    r"verification|maintenance|coordinator|\bbom\b|catering|master data|privacy|legal|\btax\b|sustainability|"
    r"market research|\bcro\b|ai operations|hr data|logistics|supervisor|quan ly san pham|ho tro")
ROLE_RULES = [
    ("MLOps / Data Governance", r"mlops|llmops|ml ops|data governance|quan tri du lieu|data quality|chat luong du lieu|data steward|data management|data compliance"),
    ("AI / LLM Engineer", r"llm|genai|generative|gen ai|ai engineer|ai agent|agentic|prompt|nlp|computer vision|\bai\b.*(engineer|developer|researcher|specialist|scientist)|ky su ai|ai software|ai/ml|ai research|chatbot"),
    ("ML Engineer", r"machine learning|ml engineer|deep learning|hoc may"),
    ("Data Scientist", r"data scientist|data science|nha khoa hoc du lieu|khoa hoc du lieu|\bquant\b"),
    ("Data Engineer", r"data engineer|ky su du lieu|\bdwh\b|\betl\b|big ?data|data platform|data architect|databricks|kho du lieu|database|co so du lieu|\bdba\b"),
    ("BI / Reporting", r"business intelligence|\bbi\b|power ?bi|tableau|bao cao|reporting|looker|qlik"),
    ("Data Analyst", r"data analy|phan tich du lieu|analytics|\bda\b|fraud analyst|risk analyst|chuyen (vien|gia) du lieu|data specialist|data consultant|data services"),
    ("Other data/AI (ambiguous title)", r"\bdata\b|du lieu"),
]
ROLE_RULES = [(r, re.compile(p)) for r, p in ROLE_RULES]


def classify(title, vw_label):
    t = norm(title)
    # titles that clearly are about data/AI even if they contain a "not data" word
    for role, pat in ROLE_RULES[:5]:
        if pat.search(t) and not NOT_DATA.search(t):
            return role
    if NOT_DATA.search(t):
        return "Other data/AI (site label)" if vw_label else "Not data/AI"
    for role, pat in ROLE_RULES[5:]:
        if pat.search(t):
            return role
    return "Other data/AI (site label)" if vw_label else "Not data/AI"


def level_of(title, years, site_level):
    t = norm(title)
    if re.search(r"intern|thuc tap|trainee", t):
        return "Intern"
    if re.search(r"fresher|entry|junior|\bjr\b|moi tot nghiep|moi ra truong", t):
        return "Fresher/Junior"
    if re.search(r"\blead\b|leader|truong nhom|manager|head|truong phong|giam doc|director|principal|\bvp\b", t):
        return "Lead/Manager"
    if re.search(r"senior|\bsr\b|cao cap|chuyen gia|expert", t):
        return "Senior"
    sl = norm(site_level).replace("non manager", "")
    if "intern" in sl:
        return "Intern"
    if "fresher" in sl or "entry" in sl:
        return "Fresher/Junior"
    if "manager" in sl or "director" in sl:
        return "Lead/Manager"
    if years is not None:
        if years < 1:
            return "Fresher/Junior"
        if years < 3:
            return "Mid (1-3y)"
        return "Senior"
    return "Unknown"


SKILLS = {
    "Python": r"\bpython\b", "SQL": r"\bsql\b|t-sql|pl/sql|mysql|postgres|oracle", "Power BI": r"power ?bi",
    "Tableau": r"tableau", "Excel": r"\bexcel\b", "Looker/Qlik": r"looker|qlik", "Spark": r"\bspark\b|pyspark",
    "Hadoop/Hive": r"hadoop|\bhive\b|hbase", "Kafka": r"kafka", "Airflow": r"airflow", "dbt": r"\bdbt\b",
    "Snowflake": r"snowflake", "BigQuery": r"bigquery", "Databricks": r"databricks",
    "AWS": r"\baws\b|amazon web", "Azure": r"azure", "GCP": r"\bgcp\b|google cloud",
    "Docker/K8s": r"docker|kubernetes|\bk8s\b", "Git": r"\bgit\b", "ETL": r"\betl\b|\belt\b",
    "TensorFlow": r"tensorflow", "PyTorch": r"pytorch", "scikit-learn": r"scikit|sklearn",
    "Pandas/NumPy": r"pandas|numpy", "NLP": r"\bnlp\b|natural language", "LLM": r"\bllms?\b|large language",
    "RAG": r"\brag\b|retrieval", "LangChain": r"langchain|llamaindex", "Computer Vision": r"computer vision|opencv|\bcv\b",
    "MLOps": r"mlops|mlflow|kubeflow", "Statistics": r"statistic|thong ke", "SAS": r"\bsas\b",
    "Java/Scala": r"\bjava\b|scala", "NoSQL": r"mongodb|cassandra|elasticsearch|redis",
}
SKILLS = {k: re.compile(v) for k, v in SKILLS.items()}


def load(site):
    path = RAW / f"{site}.jsonl"
    if not path.exists():
        print("  (missing)", path)
        return []
    rows = [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    print(f"  {site:13} {len(rows):4} rows")
    return rows


def convert(site, j):
    years = j.get("years_experience") if site == "vietnamworks" else months_to_years(j.get("experience"))
    unit = j.get("salary_unit") or "MONTH"
    cur = j.get("salary_currency")
    vw_label = ""
    if site == "vietnamworks":
        jf = j.get("job_function") or {}
        kids = jf.get("children") if isinstance(jf, dict) else []
        names = [c.get("name", "") for c in kids or [] if isinstance(c, dict)]
        vw_label = "Data Engineer/Data Analyst/AI" if any("Data Engineer/Data Analyst/AI" in n for n in names) else ""
    title = j.get("title") or ""
    sk = skills_text(j.get("skills"))
    blob = norm(f"{title} {sk} {strip_html(j.get('description'))} {strip_html(j.get('requirement'))}")
    skills = [name for name, pat in SKILLS.items() if pat.search(blob)]
    role = classify(title, vw_label)
    return {
        "site": site, "job_url": j.get("job_url"), "title": title, "company": j.get("company") or "",
        "date_posted": (j.get("date_posted") or "")[:10], "region": region_of(j.get("region")),
        "salary_min_m": million(j.get("salary_min"), cur, unit), "salary_max_m": million(j.get("salary_max"), cur, unit),
        "years_exp": years, "level": level_of(title, years, j.get("level")), "role": role,
        "is_data_ai": role not in ("Not data/AI", "Other data/AI (ambiguous title)"), "site_label_data_ai": bool(vw_label),
        "skills": ";".join(skills), "also_on": "",
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("loading:")
    rows = []
    for site in SITES:
        rows += [convert(site, j) for j in load(site)]

    seen, out = {}, []
    for r in rows:  # SITES order = priority
        key = (norm(r["title"]), norm(r["company"]))
        if key in seen and r["company"]:
            first = seen[key]
            if r["site"] not in first["also_on"] and r["site"] != first["site"]:
                first["also_on"] = (first["also_on"] + ";" + r["site"]).strip(";")
            continue
        seen[key] = r
        out.append(r)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)

    data = [r for r in out if r["is_data_ai"]]
    print(f"\nrows: {len(rows)} -> after removing duplicates: {len(out)} -> data/AI: {len(data)}")
    print("saved:", OUT)
    print("\ndata/AI by site:", dict(Counter(r["site"] for r in data)))
    print("\nrole:")
    for k, v in Counter(r["role"] for r in out).most_common():
        print(f"  {v:4}  {k}")
    print("\nlevel (data/AI only):", dict(Counter(r["level"] for r in data)))


if __name__ == "__main__":
    main()