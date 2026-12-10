import json, re, unicodedata
from collections import Counter
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

CSV = "data/processed/jobs_all.csv"  # run from the project root after build_dataset.py
OUT = "figures"

# ---- design tokens (reference palette, light mode) ----
SURFACE, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#e8e8e8"
BLUE = "#257de0"
RAMP = {"Intern": "#84b9f3", "Fresher/Junior": "#519ced", "Mid (1-3y)": "#257de0",
        "Senior": "#1757ac", "Lead/Manager": "#0e3d7e", "Unknown": "#d0d0d0"}
SEQ = ["#ffffff", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#1b64be", "#0e3d7e"]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.facecolor": SURFACE,
                     "figure.facecolor": SURFACE, "text.color": INK, "axes.edgecolor": GRID,
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK})


def norm(s):
    s = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]+", " ", s)


def clean_axes(ax, grid_axis="x"):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0)
    if grid_axis != "none":
        ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def title(fig, head, sub, y=0.97):
    fig.text(0.02, y, head, fontsize=14, fontweight="bold", ha="left", va="top")
    fig.text(0.02, y - 0.065, sub, fontsize=9.5, color=INK2, ha="left", va="top")


def save(fig, name):
    fig.savefig(f"{OUT}/{name}", dpi=200, facecolor=SURFACE)
    plt.close(fig)


df = pd.read_csv(CSV)
d = df[df.is_data_ai].copy()
N = len(d)
d["skills"] = d["skills"].fillna("")
stats = {"n_all": int(len(df)), "n_data_ai": int(N)}

# ---------------- 1. roles ----------------
order = ["AI / LLM Engineer", "Data Engineer", "Data Analyst", "MLOps / Data Governance",
         "BI / Reporting", "Other data/AI (site label)", "Data Scientist", "ML Engineer"]
rc = d.role.value_counts().reindex(order).dropna()
labels = [r.replace("Other data/AI (site label)", "Other data/AI*") for r in rc.index]
fig, ax = plt.subplots(figsize=(8, 4.6))
y = np.arange(len(rc))[::-1]
ax.barh(y, rc.values, height=0.55, color=BLUE)
for yi, v in zip(y, rc.values):
    ax.text(v + 1, yi, f"{v}  ({v / N:.0%})", va="center", fontsize=9.5, color=INK)
ax.set_yticks(y, labels)
ax.set_xlim(0, rc.max() * 1.18)
clean_axes(ax)
ax.set_xlabel("postings")
title(fig, "AI / LLM roles lead; Data Scientist titles are rare",
      f"Data/AI postings by role, {N} postings from 4 Vietnamese job boards (snapshot Dec 2026)")
fig.text(0.02, 0.01, "*Other data/AI = labelled Data/AI by VietnamWorks but title fits no specific role.",
         fontsize=8, color=INK2)
fig.subplots_adjust(top=0.80, left=0.27, right=0.97, bottom=0.14)
save(fig, "01_roles.png")
stats["roles"] = rc.astype(int).to_dict()

# ---------------- 2. level mix ----------------
main_roles = ["AI / LLM Engineer", "Data Engineer", "Data Analyst", "BI / Reporting",
              "MLOps / Data Governance", "Data Scientist"]
lv_order = ["Intern", "Fresher/Junior", "Mid (1-3y)", "Senior", "Lead/Manager", "Unknown"]
ct = pd.crosstab(d.role, d.level).reindex(columns=lv_order, fill_value=0)
rows = main_roles + ["All data/AI"]
share = {}
for r in rows:
    c = ct.loc[r] if r != "All data/AI" else ct.sum()
    share[r] = c / c.sum()
ns = {r: int(ct.loc[r].sum()) if r != "All data/AI" else int(ct.values.sum()) for r in rows}
fig, ax = plt.subplots(figsize=(9, 5.2))
y = np.arange(len(rows))[::-1]
for yi, r in zip(y, rows):
    left = 0
    for lv in lv_order:
        w = share[r][lv]
        if w <= 0:
            continue
        ax.barh(yi, w, left=left, height=0.62, color=RAMP[lv], edgecolor=SURFACE, linewidth=1.5)
        if w >= 0.07:
            ax.text(left + w / 2, yi, f"{w:.0%}", ha="center", va="center", fontsize=8.5,
                    color=INK if lv in ("Intern", "Fresher/Junior", "Unknown") else "#ffffff")
        left += w
ax.set_yticks(y, [f"{r}  (n={ns[r]})" for r in rows])
ax.set_xlim(0, 1)
ax.set_xticks([0, .25, .5, .75, 1], ["0%", "25%", "50%", "75%", "100%"])
clean_axes(ax, "none")
# legend
handles = [plt.Rectangle((0, 0), 1, 1, color=RAMP[l]) for l in lv_order]
ax.legend(handles, lv_order, ncol=6, loc="upper center", bbox_to_anchor=(0.45, -0.07), frameon=False,
          fontsize=8.5, handlelength=1, columnspacing=1.2)
title(fig, "Only about 1 in 7 Data/AI postings is open to interns or juniors",
      "Seniority mix by role (share of postings). Level comes from title keywords, then years of experience.")
fig.subplots_adjust(top=0.80, left=0.30, right=0.97, bottom=0.17)
save(fig, "02_levels.png")
entry = d.level.isin(["Intern", "Fresher/Junior"])
stats["entry_level_share_all"] = round(entry.mean(), 3)
stats["entry_by_role"] = {r: round(float(entry[d.role == r].mean()), 3) for r in main_roles}
stats["level_counts"] = d.level.value_counts().to_dict()

# ---------------- 3. skills heatmap ----------------
sk_cols = d.skills.str.split(";")
allc = Counter(s for x in sk_cols for s in x if s)
UNRELIABLE = set()
top = [s for s, _ in allc.most_common(20) if s not in UNRELIABLE][:14]
hm = pd.DataFrame({r: [d[d.role == r].skills.map(lambda t: s in t.split(";")).mean() for s in top]
                   for r in main_roles}, index=top)
SHORT = {"AI / LLM Engineer": "AI / LLM\nEngineer", "Data Engineer": "Data\nEngineer", "Data Analyst": "Data\nAnalyst", "BI / Reporting": "BI /\nReporting", "MLOps / Data Governance": "MLOps /\nGovernance", "Data Scientist": "Data\nScientist"}
fig, ax = plt.subplots(figsize=(8.6, 6.2))
vals = hm.values
cmap = matplotlib.colors.ListedColormap(SEQ[1:])
im = ax.imshow(vals, cmap=matplotlib.colors.LinearSegmentedColormap.from_list("b", SEQ), vmin=0, vmax=1, aspect="auto")
for i in range(vals.shape[0]):
    for j in range(vals.shape[1]):
        v = vals[i, j]
        ax.text(j, i, f"{v:.0%}", ha="center", va="center", fontsize=8.5,
                color="#ffffff" if v > 0.65 else INK)
ax.set_xticks(range(len(main_roles)), [f"{SHORT[r]}\n(n={int((d.role == r).sum())})" for r in main_roles], fontsize=8.5)
ax.set_yticks(range(len(top)), top)
ax.xaxis.tick_top()
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_xticks(np.arange(-.5, len(main_roles)), minor=True)
ax.set_yticks(np.arange(-.5, len(top)), minor=True)
ax.grid(which="minor", color=SURFACE, linewidth=2)
ax.tick_params(which="minor", length=0)
title(fig, "Python and SQL are the common core; each role adds its own stack",
      "Share of postings mentioning each skill (title, skills field and description keywords)", y=0.985)
fig.subplots_adjust(top=0.80, left=0.20, right=0.97, bottom=0.03)
save(fig, "03_skills.png")
stats["top_skills_share"] = {s: round(allc[s] / N, 3) for s in top}
stats["skills_by_role"] = {r: {s: round(float(hm.loc[s, r]), 2) for s in top} for r in main_roles}

# ---------------- 4. salary ----------------
sal = d[d.salary_min_m.notna() | d.salary_max_m.notna()].copy()
sal["lo"] = sal.salary_min_m.fillna(sal.salary_max_m)
sal["hi"] = sal.salary_max_m.fillna(sal.salary_min_m)
sal["mid"] = (sal.lo + sal.hi) / 2
stats["salary_n"] = int(len(sal)); stats["salary_share"] = round(len(sal) / N, 3)
stats["salary_by_site"] = sal.site.value_counts().to_dict()
sr = []
for r in main_roles:
    g = sal[sal.role == r]
    if len(g) >= 5:
        sr.append((r, len(g), g.lo.median(), g.hi.median(), g.mid.median()))
fig, ax = plt.subplots(figsize=(8.6, 4.2))
y = np.arange(len(sr))[::-1]
for yi, (r, n, lo, hi, mid) in zip(y, sr):
    ax.plot([lo, hi], [yi, yi], color=BLUE, linewidth=3, solid_capstyle="round")
    ax.plot([lo, hi], [yi, yi], "o", color=BLUE, markersize=8, markeredgecolor=SURFACE, markeredgewidth=2)
    ax.text(hi + 1.5, yi, f"{lo:.0f}–{hi:.0f}M", va="center", fontsize=9.5)
ax.set_yticks(y, [f"{r}  (n={n})" for r, n, *_ in sr])
ax.set_xlim(0, max(s[3] for s in sr) * 1.3)
clean_axes(ax)
ax.set_xlabel("million VND / month (median of posted minimum → median of posted maximum)")
title(fig, "Where pay is shown, typical ranges are ~18–34M VND/month",
      f"Only {len(sal)} of {N} postings ({len(sal) / N:.0%}) show a salary — read as indicative, not representative")
fig.subplots_adjust(top=0.78, left=0.30, right=0.97, bottom=0.17)
save(fig, "04_salary.png")
stats["salary_by_role"] = {r: {"n": int(n), "median_min": float(lo), "median_max": float(hi)} for r, n, lo, hi, _ in sr}
stats["salary_overall"] = {"median_min": float(sal.lo.median()), "median_max": float(sal.hi.median())}

# ---------------- 5. location + source ----------------
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), gridspec_kw={"width_ratios": [1, 1]})
rg = d.region.value_counts().reindex(["Hà Nội", "Hồ Chí Minh", "Đà Nẵng", "Other"]).dropna()
rg_lab = {"Other": "Other / unknown"}
sc = d.site.value_counts()
site_lab = {"vietnamworks": "VietnamWorks", "topcv": "TopCV", "itviec": "ITviec", "topdev": "TopDev"}
for ax, ser, labs, head in ((axes[0], rg, rg_lab, "City"), (axes[1], sc, site_lab, "Source")):
    y = np.arange(len(ser))[::-1]
    ax.barh(y, ser.values, height=0.55, color=BLUE)
    for yi, v in zip(y, ser.values):
        ax.text(v + ser.max() * 0.02, yi, f"{v} ({v / N:.0%})", va="center", fontsize=9)
    ax.set_yticks(y, [labs.get(k, k) for k in ser.index])
    ax.set_xlim(0, ser.max() * 1.35)
    ax.set_title(head, loc="left", fontsize=10, color=INK2)
    clean_axes(ax)
    ax.set_xticks([])
    ax.grid(False)
title(fig, "Hanoi has more Data/AI postings than Ho Chi Minh City in this sample",
      f"Data/AI postings by city and by source ({N} postings; sources are not comparable in size, see notes)")
fig.subplots_adjust(top=0.74, left=0.17, right=0.97, bottom=0.08, wspace=0.55)
save(fig, "05_city_source.png")
stats["region"] = d.region.value_counts().to_dict(); stats["site"] = sc.to_dict()

# ---------------- 6. employers + finance sector ----------------
BRAND = [(r"mbbank|mb bank|quan doi", "MB Bank"), (r"vpbank|thinh vuong", "VPBank"),
         (r"vietinbank|cong thuong viet nam", "VietinBank"), (r"\buob\b|united overseas", "UOB Vietnam"),
         (r"tpbank|tien phong", "TPBank"), (r"sfinance", "SFinance"), (r"\bssi\b|chung khoan ssi", "SSI Securities"),
         (r"techcombank|ky thuong", "Techcombank"), (r"mcredit", "MCredit"), (r"vnpt", "VNPT"),
         (r"fpt software", "FPT Software"), (r"kiotviet", "KiotViet"), (r"vietnampost|buu dien", "Vietnam Post"),
         (r"antsomi", "Antsomi"), (r"crossian", "Crossian"), (r"\bhpt\b", "HPT")]
def brand(c):
    n = norm(c)
    for pat, b in BRAND:
        if re.search(pat, n):
            return b
    return re.sub(r"\s+", " ", str(c)).strip()[:34]
d["employer"] = d.company.map(brand)
FIN = re.compile(r"bank|ngan hang|tai chinh|chung khoan|bao hiem|credit|insurance|fintech|securit|"
                 r"mbbank|vpbank|tpbank|vietinbank|techcombank|\buob\b|sfinance|\bssi\b|mcredit|"
                 r"momo|vnpay|zalopay|home credit|fe credit|hd saison|\bocb\b|\bvib\b|hdbank|\bmsb\b|\bshb\b|\bacb\b|bidv|vietcombank|sacombank|agribank|lpbank|seabank|msig|prudential|manulife|bao viet|pti")
d["finance"] = d.company.map(lambda c: bool(FIN.search(norm(c))))
stats["finance_share"] = round(float(d.finance.mean()), 3)
stats["finance_n"] = int(d.finance.sum())
stats["finance_by_role"] = {r: round(float(d.finance[d.role == r].mean()), 3) for r in main_roles}
ec = d.employer.value_counts().head(10)
isfin = {e: bool(d[d.employer == e].finance.any()) for e in ec.index}
fig, ax = plt.subplots(figsize=(8.6, 4.8))
y = np.arange(len(ec))[::-1]
ax.barh(y, ec.values, height=0.55, color=[BLUE if isfin[e] else "#9aa7b8" for e in ec.index])
for yi, v in zip(y, ec.values):
    ax.text(v + 0.2, yi, str(v), va="center", fontsize=9.5)
ax.set_yticks(y, ec.index)
ax.set_xlim(0, ec.max() * 1.15)
clean_axes(ax)
ax.set_xlabel("postings")
handles = [plt.Rectangle((0, 0), 1, 1, color=BLUE), plt.Rectangle((0, 0), 1, 1, color="#9aa7b8")]
ax.legend(handles, ["Banking / finance / insurance", "Other sectors"], loc="lower right", frameon=False, fontsize=9)
title(fig, f"Banks hire the most Data/AI talent in this sample — MB Bank alone has {int(ec.iloc[0])}",
      f"Top 10 employers by number of Data/AI postings. Finance-sector employers: {d.finance.sum()} of {N} postings ({d.finance.mean():.0%})")
fig.subplots_adjust(top=0.80, left=0.27, right=0.97, bottom=0.12)
save(fig, "06_employers.png")
stats["top_employers"] = ec.to_dict()
json.dump(stats, open(f"{OUT}/stats.json", "w"), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o))
print(json.dumps(stats, ensure_ascii=False, indent=1, default=str)[:4500])
