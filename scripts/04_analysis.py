"""Step 4 - Coding, descriptive synthesis and figures.

Merges the bibliographic metadata with the manual coding (data/manual/coding.csv,
data/manual/flags.csv) and writes the tables and figures reported in the article.
Outputs:
    data/included_studies_coded.csv
    tables/*.csv
    figures/fig1_prisma.png, fig2_years.png, fig3_focus_design.png
Figures need the Amiri font (fetched from the Google Fonts repository if missing)
and matplotlib >= 3.10, which shapes Arabic text natively.
"""
from pathlib import Path
import json
import re

import numpy as np
import pandas as pd
import requests
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
FOCUS = {"INC": "University incubators and support structures", "EDU": "Training and curricula by discipline",
         "INT": "Students' intentions and attitudes", "UNI": "University role and innovation ecosystem",
         "POL": "Decision 1275 and regulatory framework", "FIN": "Financing", "TEC": "Digitalisation and AI",
         "BAR": "Barriers"}
FOCUS_AR = {"INC": "حاضنات وهياكل المرافقة الجامعية", "EDU": "التكوين والمناهج حسب التخصص", "INT": "نوايا الطلبة وتوجهاتهم",
            "UNI": "دور الجامعة ومنظومة الابتكار", "POL": "القرار 1275 والإطار التنظيمي", "FIN": "التمويل",
            "TEC": "الرقمنة والذكاء الاصطناعي", "BAR": "العوائق"}
DESIGN = {"D": "Theoretical/documentary", "C": "Case study", "S": "Descriptive survey", "M": "Inferential modelling",
          "Q": "Qualitative", "X": "Mixed methods"}
DESIGN_AR = {"D": "نظري/وثائقي", "C": "دراسة حالة", "S": "مسح وصفي", "M": "نمذجة استدلالية", "Q": "نوعي", "X": "مختلط"}
RESP = {"ST": "Students", "PH": "Project holders / incubatees", "AC": "Academics, experts or managers",
        "IU": "Incubators as units", "NONE": "No primary data"}


def title_language(t):
    if re.search(r"[\u0600-\u06FF]", t[:40]):
        return "AR"
    if re.search(r"[äöüß]|DaF", t):
        return "DE"
    if re.search(r"[éèàçêù]|\b(Le|La|Les|Des|Du|De|Et|Dans|Pour)\b", t):
        return "FR"
    return "EN"


def fonts():
    d = ROOT / "figures" / ".fonts"
    d.mkdir(parents=True, exist_ok=True)
    for f in ("Amiri-Regular.ttf", "Amiri-Bold.ttf"):
        p = d / f
        if not p.exists():
            p.write_bytes(requests.get("https://raw.githubusercontent.com/google/fonts/main/ofl/amiri/" + f, timeout=60).content)
        fm.fontManager.addfont(str(p))
    plt.rcParams.update({"font.family": ["Amiri", "DejaVu Sans"], "font.size": 11, "axes.spines.top": False,
                         "axes.spines.right": False, "savefig.dpi": 400, "savefig.bbox": "tight"})


def main():
    meta = pd.read_csv(ROOT / "data" / "raw" / "included_metadata.csv", dtype=str).fillna("")
    cod = pd.read_csv(ROOT / "data" / "manual" / "coding.csv", dtype={"id": str}).rename(columns={"id": "asjp_id"})
    flg = pd.read_csv(ROOT / "data" / "manual" / "flags.csv", dtype={"id": str}).rename(columns={"id": "asjp_id"})
    df = meta.merge(cod, on="asjp_id").merge(flg, on="asjp_id")
    assert len(df) == len(meta) == len(cod), "coding and metadata do not cover the same studies"
    df["year"] = df.publication_date.str[:4].astype(int)
    df["title_language"] = df.title.map(title_language)
    df["focus_label"] = df.focus.map(FOCUS)
    df["design_label"] = df.design.map(DESIGN)
    df["design_type"] = np.where(df.design.isin(list("DCS")), "descriptive", "analytical")
    df["respondents"] = df.resp.map(RESP)
    df["mentions_decision_1275"] = (df.title + " " + df.keywords).str.contains(r"1275|12-75|008|1257").astype(int)
    df.drop(columns=["resp"]).to_csv(ROOT / "data" / "included_studies_coded.csv", index=False, encoding="utf-8-sig")

    T = ROOT / "tables"
    T.mkdir(exist_ok=True)
    pd.crosstab(df.year, df.title_language, margins=True).to_csv(T / "year_by_title_language.csv")
    pd.crosstab(df.focus_label, df.design_label, margins=True).to_csv(T / "focus_by_design.csv")
    pd.crosstab(df.year, df.design_type, margins=True).to_csv(T / "year_by_design_type.csv")
    df.journal.value_counts().rename_axis("journal").rename("studies").to_csv(T / "journals.csv")
    summary = {
        "studies": len(df), "journals": int(df.journal.nunique()),
        "journals_with_one_study": int((df.journal.value_counts() == 1).sum()),
        "by_year": df.year.value_counts().sort_index().to_dict(),
        "by_focus_pct": (df.focus.value_counts(normalize=True) * 100).round(1).to_dict(),
        "by_design_pct": (df.design.value_counts(normalize=True) * 100).round(1).to_dict(),
        "descriptive_pct": round(100 * (df.design_type == "descriptive").mean(), 1),
        "analytical_share_by_year_pct": (df.groupby("year").design_type.apply(lambda s: round(100 * (s == "analytical").mean(), 1))).to_dict(),
        "primary_data_studies": int((df.design.isin(list("SMQX"))).sum()),
        "objective_outputs": int(df.objective_outputs.sum()),
        "barriers": {c: int(df[c].sum()) for c in df.columns if c.startswith("barrier_")},
        "non_economics_discipline": int(df.non_economics_discipline.sum()),
        "sample_size": pd.to_numeric(df.n, errors="coerce").describe().round(1).to_dict(),
    }
    (T / "summary.json").write_text(json.dumps(summary, indent=2, default=int), encoding="utf-8")
    print(json.dumps(summary, indent=2, default=int))

    fonts()
    F = ROOT / "figures"
    prisma = json.loads((ROOT / "data" / "prisma_counts.json").read_text(encoding="utf-8"))
    r = prisma["excluded_title_abstract_by_reason"]
    e = prisma["excluded_full_record_by_reason"]
    dup = sum(v for k, v in e.items() if k.startswith("duplicate"))
    # Figure 1 - PRISMA 2020 flow
    fig, ax = plt.subplots(figsize=(6.3, 7.0)); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

    def box(x, y, w, h, txt, fc="#EEF3FA", bold=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", fc=fc, ec="#17365D", lw=1))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=9.5, fontweight="bold" if bold else "normal", linespacing=1.0)

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color="#17365D", lw=1))
    for y, h, l in [(81, 18, "التحديد"), (51, 28, "الفرز"), (22, 27, "الأهلية"), (1, 13, "الإدراج")]:
        ax.add_patch(FancyBboxPatch((93, y), 6, h, boxstyle="round,pad=0.2,rounding_size=1", fc="#17365D", ec="none"))
        ax.text(96, y + h / 2, l, rotation=90, ha="center", va="center", color="white", fontsize=10, fontweight="bold")
    box(50, 81, 40, 18, f"سجلات محددة عبر البحث المتقدم\nفي منصة ASJP\n({prisma['search_strings_run']} صيغة بحث في العناوين)\nن = {prisma['records_identified']}", bold=True)
    box(2, 85, 40, 10, f"سجلات مكررة حُذفت\nن = {prisma['duplicates_removed']}")
    box(50, 60, 40, 15, f"سجلات خضعت لفرز\nالعنوان والملخص\nن = {prisma['records_screened']}", bold=True)
    box(2, 51, 40, 28, f"سجلات مستبعدة: ن = {prisma['excluded_title_abstract']}\nخارج السياق الجامعي: {r['outside the university context']}\nسياق جامعي دون صلة بالمؤسسات\nالناشئة أو القرار 1275: {r['university context without a link to startups / Decision 1275']}\nسياق غير جزائري: {r['non-Algerian context']}")
    box(50, 31, 40, 11, f"سجلات كاملة قُيّمت أهليتها\nن = {prisma['full_records_assessed']}", bold=True)
    box(2, 22, 40, 27, f"سجلات مستبعدة: ن = {prisma['excluded_full_record']}\nتقارير مكررة لدراسة واحدة: {dup}\nدراسة ثانوية (ببليومترية): {e.get('secondary study (bibliometric analysis) - discussed, not synthesised', 0)}\nحاضنة غير جامعية: {e.get('incubator not a university incubator', 0)}\nسياق جزائري أو جامعي غير صريح: {e.get('Algerian or university context not explicit', 0)}")
    box(50, 2, 40, 11, f"دراسات مدرجة في التركيب\nن = {prisma['studies_included']}", fc="#D9E2F3", bold=True)
    arrow(70, 81, 70, 75.6); arrow(70, 60, 70, 42.6); arrow(70, 31, 70, 13.6)
    arrow(50, 90, 42.6, 90); arrow(50, 67.5, 42.6, 67.5); arrow(50, 36.5, 42.6, 36.5)
    fig.savefig(F / "fig1_prisma.png"); plt.close(fig)

    # Figure 2 - annual distribution by title language
    yr = pd.crosstab(df.year, df.title_language.replace({"DE": "FR"})).reindex(columns=["AR", "EN", "FR"], fill_value=0)
    fig, ax = plt.subplots(figsize=(6.0, 3.0))
    x = np.arange(len(yr)); bottom = np.zeros(len(yr))
    style = {"AR": ("#17365D", "", "عنوان بالعربية"), "EN": ("#7FA6D6", "//", "عنوان بالإنجليزية"), "FR": ("#C9A227", "..", "عنوان بالفرنسية أو الألمانية")}
    for c, (col, hat, lab) in style.items():
        ax.bar(x, yr[c].values, bottom=bottom, color=col, hatch=hat, edgecolor="white", lw=0.6, label=lab, width=0.62)
        bottom += yr[c].values
    for xi, t in zip(x, bottom):
        ax.text(xi, t + 1, f"{int(t)}", ha="center", va="bottom", fontsize=10)
    labels = [str(y) for y in yr.index]; labels[0] += "*"; labels[-1] += "**"
    ax.set_xticks(x); ax.set_xticklabels(labels); ax.set_ylabel("عدد الدراسات"); ax.set_ylim(0, 60)
    ax.legend(loc="upper left", fontsize=9, frameon=False)
    fig.savefig(F / "fig2_years.png"); plt.close(fig)

    # Figure 3 - focus by design heatmap
    ct = pd.crosstab(df.focus, df.design).reindex(index=list(FOCUS_AR), columns=list(DESIGN_AR), fill_value=0)
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    v = ct.values; ax.imshow(v, cmap="Blues", aspect="auto", vmin=0)
    for i in range(v.shape[0]):
        for j in range(v.shape[1]):
            ax.text(j, i, str(v[i, j]), ha="center", va="center", fontsize=10, color="white" if v[i, j] > 15 else "black")
    ax.set_xticks(range(len(DESIGN_AR))); ax.set_xticklabels(list(DESIGN_AR.values()), fontsize=9)
    ax.set_yticks(range(len(FOCUS_AR))); ax.set_yticklabels([f"{s} ({ct.loc[k].sum()})" for k, s in FOCUS_AR.items()])
    ax.yaxis.tick_right(); ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xlabel("تصميم الدراسة")
    fig.savefig(F / "fig3_focus_design.png"); plt.close(fig)


if __name__ == "__main__":
    main()
