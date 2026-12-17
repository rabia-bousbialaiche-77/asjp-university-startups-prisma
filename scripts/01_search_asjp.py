"""Step 1 - Identification.

Runs every title search string of the review against the advanced search of the
Algerian Scientific Journal Platform (ASJP) and stores one row per hit.

Search window (publication date): 2022-09-27 (Ministerial Decision 1275) to 2026-12-17.
Outputs:
    data/raw/search_hits.csv   one row per (search string, record)
    data/search_log.csv        one row per search string with the number of hits
"""
from pathlib import Path
import re
import time
import urllib.parse

import pandas as pd
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DATE_FROM, DATE_TO = "2022-09-27", "2026-12-17"
BASE = "https://asjp.cerist.dz/en/articleAdvancedResearch/Null_Lg_NO_NO_{q}_NULL_NULL_du_{d1}_{d2}_DESC_{p}"

SEARCH_STRINGS = [
    # group, string
    ("startups_ar", "مؤسسة ناشئة"), ("startups_ar", "مؤسسات ناشئة"), ("startups_ar", "المؤسسة الناشئة"),
    ("startups_ar", "المؤسسات الناشئة"), ("startups_ar", "شركة ناشئة"), ("startups_ar", "شركات ناشئة"),
    ("startups_ar", "الشركات الناشئة"), ("startups_ar", "الشركة الناشئة"),
    ("startups_fr_en", "start-up"), ("startups_fr_en", "start-ups"), ("startups_fr_en", "startup"),
    ("startups_fr_en", "startups"), ("startups_fr_en", "jeunes pousses"), ("startups_fr_en", "startup label"),
    ("startups_fr_en", "label startup"),
    ("decision_1275", "القرار 1275"), ("decision_1275", "قرار 1275"), ("decision_1275", "1275"),
    ("decision_1275", "براءة اختراع"),
    ("university_incubators", "حاضنات الأعمال الجامعية"), ("university_incubators", "حاضنة الأعمال الجامعية"),
    ("university_incubators", "الحاضنات الجامعية"), ("university_incubators", "الحاضنات الجامعية للأعمال"),
    ("university_incubators", "incubateur universitaire"), ("university_incubators", "incubateurs universitaires"),
    ("university_incubators", "university incubator"), ("university_incubators", "university incubators"),
    ("university_incubators", "incubateurs"),
    ("entrepreneurial_university", "دار المقاولاتية"), ("entrepreneurial_university", "دور المقاولاتية"),
    ("entrepreneurial_university", "المقاولاتية الجامعية"), ("entrepreneurial_university", "الجامعة المقاولاتية"),
    ("entrepreneurial_university", "entrepreneurial university"), ("entrepreneurial_university", "université entrepreneuriale"),
    ("student_entrepreneurship", "student entrepreneurship"), ("student_entrepreneurship", "entrepreneuriat étudiant"),
    ("student_entrepreneurship", "الطلبة المقاولين"), ("student_entrepreneurship", "التعليم المقاولاتي"),
]

DATE_RE = {
    "submitted": r"(?:تاريخ الارسال|Date de soumission|Submission date|Soumis le)\s*:?\s*([\d-]{10})",
    "published": r"(?:تاريخ النشر|Date de publication|Publication date|Publié le)\s*:?\s*([\d-]{10})",
}


def parse_page(html):
    soup = BeautifulSoup(html, "html.parser")
    text = re.sub(r"\s+", " ", soup.get_text(" "))
    m = re.search(r"(\d[\d\s]*)\s*R[ée]sultats", text)
    total = int(m.group(1).replace(" ", "")) if m else 0
    rows = []
    for block in soup.select("div.index_rev > div"):
        a = block.select_one("h4 a[href*='/article/']")
        if not a:
            continue
        ps = block.find_all("p")
        t = re.sub(r"\s+", " ", block.get_text(" "))
        clean = lambda el: re.sub(r"\s+", " ", el.get_text(" ")).strip() if el else ""
        rows.append({
            "asjp_id": a["href"].rstrip("/").split("/")[-1],
            "title": clean(a),
            "abstract_snippet": clean(ps[0]) if len(ps) > 0 else "",
            "keywords": re.sub(r"^[^:]*:\s*", "", clean(ps[1])) if len(ps) > 1 else "",
            "authors": re.sub(r"^[^:]*:\s*", "", clean(ps[2])) if len(ps) > 2 else "",
            **{k: (re.search(rx, t).group(1) if re.search(rx, t) else "") for k, rx in DATE_RE.items()},
        })
    return total, rows


def run(session, group, q):
    hits, page, total = [], 1, None
    while True:
        url = BASE.format(q=urllib.parse.quote(q), d1=DATE_FROM, d2=DATE_TO, p=page)
        html = session.get(url, timeout=60).text
        t, rows = parse_page(html)
        total = t if total is None else total
        if not rows:
            break
        hits += rows
        if len(hits) >= total or page > 60:
            break
        page += 1
        time.sleep(0.5)
    for h in hits:
        h.update(group=group, search_string=q)
    return total, hits


def main():
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0 (research; PRISMA review of ASJP)"
    log, all_hits = [], []
    for group, q in SEARCH_STRINGS:
        total, hits = run(s, group, q)
        log.append({"group": group, "search_string": q, "platform_total": total, "records_retrieved": len(hits)})
        all_hits += hits
        print(f"{q!r}: {len(hits)}")
    (ROOT / "data" / "raw").mkdir(parents=True, exist_ok=True)
    pd.DataFrame(all_hits).to_csv(ROOT / "data" / "raw" / "search_hits.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(log).to_csv(ROOT / "data" / "search_log.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
