"""Step 2 - De-duplication, title/abstract screening and eligibility.

Reproduces the PRISMA 2020 counts of the review from data/raw/search_hits.csv.

Title/abstract screening was done in two passes:
  1. Automated pre-filter: a record with no university marker in its title, abstract
     snippet or keywords (UNIVERSITY_RE) is excluded as "outside the university context".
  2. Manual screening of the remaining records by title and abstract. Its outcome is
     stored in data/manual/full_record_assessment.csv (the 181 records kept for the
     full-record stage). Records not kept are given the reason below:
       - a foreign case (FOREIGN_RE in the title)          -> "non-Algerian context"
       - a record that mentions startups (STARTUP_RE)      -> "outside the university context"
       - a record that does not                            -> "university context without a link to startups / Decision 1275"
Outputs:
    data/screening_records.csv   one row per unique record with its stage and reason
    data/prisma_counts.json      the PRISMA 2020 flow numbers
"""
from pathlib import Path
import json
import re

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
UNIVERSITY_RE = re.compile(r"جامع|طلب|طالب|1275|حاضن|تخرج|براءة|أكاديم|اكاديم|universit|étudiant|etudiant|student|incubat|academ|graduat|diplôme|diplome|patent", re.I)
STARTUP_RE = re.compile(r"ناشئ|start-?ups?|startup", re.I)
FOREIGN_RE = re.compile(r"السعودية|سعود|الإمارات|المغرب|بالمغرب|qatar|قطر|jouf|sorbonne|viadrina|arab countries|الدول العربية|china|jord|français|french|أوروبية|européen|international|عالمية|دولية|worldwide|إندونيس|indones|دبي|dubai|fastercapital|faster ?capital|فاستركابيتال|in 5|india|الهند|الخليج|germany|ألمان", re.I)


def main():
    hits = pd.read_csv(ROOT / "data" / "raw" / "search_hits.csv", dtype=str).fillna("")
    full = pd.read_csv(ROOT / "data" / "manual" / "full_record_assessment.csv", dtype=str).fillna("")
    kept = set(full.asjp_id)

    rec = (hits.groupby("asjp_id", as_index=False)
               .agg(title=("title", "first"), abstract_snippet=("abstract_snippet", "first"),
                    keywords=("keywords", "first"), authors=("authors", "first"), published=("published", "first"),
                    search_strings=("search_string", lambda s: " | ".join(sorted(set(s))))))
    text = rec.title + " " + rec.abstract_snippet + " " + rec.keywords
    rec["university_marker"] = text.str.contains(UNIVERSITY_RE)

    def ta_reason(r, t):
        if not r.university_marker:
            return "outside the university context (automated pre-filter)"
        if r.asjp_id in kept:
            return ""
        if FOREIGN_RE.search(r.title):
            return "non-Algerian context"
        if STARTUP_RE.search(t):
            return "outside the university context"
        return "university context without a link to startups / Decision 1275"

    rec["ta_exclusion_reason"] = [ta_reason(r, t) for r, t in zip(rec.itertuples(), text)]
    rec = rec.merge(full.rename(columns={"decision": "full_record_decision", "exclusion_reason": "full_record_exclusion_reason"}),
                    on="asjp_id", how="left").fillna("")
    rec["final_status"] = rec.full_record_decision.map({"include": "included", "exclude": "excluded at eligibility"}).replace("", "excluded at screening")
    rec["url"] = "https://asjp.cerist.dz/en/article/" + rec.asjp_id

    ta = rec[rec.ta_exclusion_reason != ""]
    merged = {"outside the university context": int(ta.ta_exclusion_reason.str.startswith("outside").sum()),
              "university context without a link to startups / Decision 1275": int((ta.ta_exclusion_reason == "university context without a link to startups / Decision 1275").sum()),
              "non-Algerian context": int((ta.ta_exclusion_reason == "non-Algerian context").sum())}
    el = rec[rec.full_record_decision == "exclude"]
    counts = {
        "search_strings_run": int(len(pd.read_csv(ROOT / "data" / "search_log.csv"))),
        "search_strings_with_hits": int(hits.search_string.nunique()),
        "records_identified": int(len(hits)),
        "duplicates_removed": int(len(hits) - len(rec)),
        "records_screened": int(len(rec)),
        "excluded_title_abstract": int(len(ta)),
        "excluded_title_abstract_by_reason": merged,
        "full_records_assessed": int((rec.full_record_decision != "").sum()),
        "excluded_full_record": int(len(el)),
        "excluded_full_record_by_reason": el.full_record_exclusion_reason.str.split(":").str[0].value_counts().to_dict(),
        "studies_included": int((rec.final_status == "included").sum()),
    }
    rec.drop(columns=["abstract_snippet"]).to_csv(ROOT / "data" / "screening_records.csv", index=False, encoding="utf-8-sig")
    (ROOT / "data" / "prisma_counts.json").write_text(json.dumps(counts, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(counts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
