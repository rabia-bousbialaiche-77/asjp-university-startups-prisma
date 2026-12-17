"""Step 3 - Bibliographic metadata of the included studies.

Reads the included ASJP identifiers from data/screening_records.csv and collects,
from each article page, the journal, volume, issue, pages, publication date and
authors. Abstracts are not redistributed: each record links to its ASJP page.
Output: data/raw/included_metadata.csv
"""
from pathlib import Path
import re
import time

import pandas as pd
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]


def parse(asjp_id, html):
    text = re.sub(r"\s+", " ", BeautifulSoup(html, "html.parser").get_text(" "))
    tail = text[text.find("Recherche Avancée") + 17:]
    m = re.match(r"\s*(.*?)\s+Volume\s+(\S+),\s*Num[ée]ro\s+(\S+),\s*Pages?\s+([\d\s-]+?)\s+(\d{4}-\d{2}-\d{2})\s+(.*?)\s+Page de garde", tail)
    a = re.search(r"Article en ligne\s+(?:Authors?|Auteurs?|الكاتب|الكتاب|المؤلفين|المؤلف|Autor(?:en)?)\s*:\s*(.*?)\s+(?:Abstract|Résumé|الملخص|ملخص|Kurzfassung|Zusammenfassung|Keywords|الكلمات|Mots)", text)
    k = re.search(r"(?:Keywords|Mots-clés|الكلمات المفتاحية|كلمات مفتاحية|Schlüsselwörter)\s+(.*?)\s+(?:Les articles similaires|Formats de citation|مقالات مماثلة|Similar articles)", text)
    authors = re.sub(r"\s*\.\s*$", "", a.group(1)).replace(" . ", "; ").strip() if a else ""
    return {
        "asjp_id": asjp_id,
        "journal": m.group(1) if m else "", "volume": m.group(2) if m else "", "issue": m.group(3) if m else "",
        "pages": re.sub(r"\s", "", m.group(4)) if m else "", "publication_date": m.group(5) if m else "",
        "title": m.group(6).strip() if m else "", "authors": authors, "keywords": k.group(1).strip() if k else "",
        "url": f"https://asjp.cerist.dz/en/article/{asjp_id}",
    }


def main():
    rec = pd.read_csv(ROOT / "data" / "screening_records.csv", dtype=str)
    ids = rec.loc[rec.final_status == "included", "asjp_id"].tolist()
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0 (research; PRISMA review of ASJP)"
    rows = []
    for i in ids:
        rows.append(parse(i, s.get(f"https://asjp.cerist.dz/en/article/{i}", timeout=60).text))
        time.sleep(0.3)
    pd.DataFrame(rows).to_csv(ROOT / "data" / "raw" / "included_metadata.csv", index=False, encoding="utf-8-sig")
    print(len(rows), "records;", sum(r["journal"] == "" for r in rows), "without journal")


if __name__ == "__main__":
    main()
