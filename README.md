# University-born startups in Algeria after Ministerial Decision 1275: PRISMA 2020 review data (ASJP, 2022–2026)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25320649.svg)](https://doi.org/10.5281/zenodo.25320649)

Data, code and coding sheets of the systematic review:

> Bousbia Laiche, R. (2026). *الجامعة الجزائرية وإنشاء المؤسسات الناشئة بعد القرار الوزاري 1275: مراجعة منهجية وفق بروتوكول PRISMA 2020 لمقالات المنصة الجزائرية للمجلات العلمية ASJP (2022–2026)* [University-born startups in Algeria after Ministerial Decision 1275: A PRISMA 2020 systematic review of articles indexed in the Algerian Scientific Journal Platform (2022–2026)]. Manuscript submitted for publication.

**Author:** Prof. Rabia Bousbia Laiche, University of El Oued, Algeria · ORCID [0000-0002-0150-4310](https://orcid.org/0000-0002-0150-4310) · rabia-bousbia.laiche@univ-eloued.dz

## What the review did

| Stage | Records |
|---|---|
| Title search strings run on the ASJP advanced search (publication dates 27 Sep 2022 – 17 Dec 2026) | 38 (33 returned at least one record) |
| Records identified | 1,338 |
| Duplicates removed | 325 |
| Records screened (title/abstract) | 1,013 |
| Excluded at screening | 832 (outside the university context 664; university context without a link to startups / Decision 1275 140; non-Algerian context 28) |
| Full records assessed for eligibility | 181 |
| Excluded at eligibility | 11 (duplicate reports 2; secondary study 1; non-university incubator 3; context not explicit 5) |
| **Studies included** | **170** |

The exact numbers are rebuilt by `scripts/02_screening.py` and written to `data/prisma_counts.json`.

## Repository layout

```
scripts/
  01_search_asjp.py        runs the 38 title search strings on ASJP and stores every hit
  02_screening.py          de-duplication, screening rules and PRISMA counts
  03_fetch_metadata.py     bibliographic metadata of the included studies
  04_analysis.py           merges the coding, writes tables and figures
data/
  search_log.csv           search strings, their group and number of hits
  raw/search_hits.csv      one row per (search string, record), as returned by ASJP
  screening_records.csv    the 1,013 unique records with screening stage and exclusion reason
  prisma_counts.json       PRISMA 2020 flow numbers
  raw/included_metadata.csv  journal, volume, issue, pages, date and authors of the 170 studies
  included_studies_coded.csv the 170 studies with all coding variables (main analysis file)
  manual/full_record_assessment.csv  the 181 eligibility decisions and reasons
  manual/coding.csv        primary focus, design, respondents and sample size of each study
  manual/flags.csv         binary flags (objective outputs, barrier types, discipline, reporting issues)
tables/                    cross-tabulations and summary.json used in the article
figures/                   Figure 1 (PRISMA flow), Figure 2 (years by title language), Figure 3 (focus by design)
docs/codebook.md           definitions of every coded variable
```

## Reproducing the review

```bash
pip install -r requirements.txt
python scripts/01_search_asjp.py      # queries ASJP (needs internet)
python scripts/02_screening.py
python scripts/03_fetch_metadata.py   # queries ASJP (needs internet)
python scripts/04_analysis.py
```

ASJP keeps indexing new issues, so a new run of `01_search_asjp.py` may return a few records more than the archived snapshot of 17 December 2026. The files in `data/` are that snapshot; `02_screening.py` and `04_analysis.py` reproduce the article's numbers from them without internet access.

## Coding

Screening and coding were done by one reviewer from titles, full abstracts and keywords (not full texts). Every decision is stored in `data/manual/` so it can be checked or re-coded. Abstracts are not redistributed; each record links to its ASJP page. See `docs/codebook.md`.

## Licence

Data and documentation: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Code (`scripts/`): MIT (see `LICENSE-CODE`). Bibliographic records describe articles whose copyright remains with their authors and journals.

## How to cite

Bousbia Laiche, R. (2026). *University-born startups in Algeria after Ministerial Decision 1275: PRISMA 2020 review data (ASJP, 2022–2026)* (Version v1.0.1) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25320649

The concept DOI https://doi.org/10.5281/zenodo.25320648 always resolves to the latest version.

---

## ملخص بالعربية

يضم هذا المستودع بيانات وشيفرات المراجعة المنهجية وفق PRISMA 2020 لمقالات المنصة الجزائرية للمجلات العلمية (ASJP) حول دور الجامعة الجزائرية في إنشاء المؤسسات الناشئة بعد القرار الوزاري 1275 (27/09/2022 – 17/12/2026). حُددت 1338 سجلاً عبر 38 صيغة بحث في العناوين، وخضع 1013 سجلاً فريداً للفرز، وأُدرجت 170 دراسة رُمّزت حسب المحور الرئيس والتصميم المنهجي ومصدر البيانات. تتيح الملفات إعادة بناء مخطط تدفق PRISMA والجداول والأشكال الواردة في المقال، والتحقق من كل قرار فرز أو ترميز.
