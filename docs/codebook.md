# Codebook

All coding was done by one reviewer from the title, the full abstract and the keywords shown on each study's ASJP page.

## `data/included_studies_coded.csv`

| Variable | Values | Definition |
|---|---|---|
| `asjp_id` | integer | Article identifier on ASJP; page at `https://asjp.cerist.dz/en/article/<asjp_id>` |
| `journal`, `volume`, `issue`, `pages`, `publication_date`, `title`, `authors`, `keywords`, `url` | text | As shown on the ASJP article page |
| `year` | 2022–2026 | Year of `publication_date` (2022 from 27 Sep; 2026 to 17 Dec) |
| `title_language` | AR, EN, FR, DE | Language of the article's main title |
| `focus` | INC, EDU, INT, UNI, POL, FIN, TEC, BAR | One primary focus per study (see below) |
| `design` | D, C, S, M, Q, X | One design per study (see below) |
| `design_type` | descriptive, analytical | D, C, S = descriptive; M, Q, X = analytical |
| `respondents` | text | Source of primary data: Students; Project holders / incubatees; Academics, experts or managers; Incubators as units; No primary data |
| `n` | number | Sample size when stated in the abstract; empty otherwise |
| `mentions_decision_1275` | 0/1 | "1275", "12-75", "008" or "1257" appears in the title or keywords |
| `objective_outputs` | 0/1 | Reports objective outputs: innovative-project or startup labels, patents, firms actually created, conversion rates |
| `barrier_financing` | 0/1 | Names financing as a main barrier |
| `barrier_skills` | 0/1 | Names lacking knowledge or skills (language skills included) |
| `barrier_institutional` | 0/1 | Names the institutional, legal or bureaucratic environment |
| `barrier_awareness` | 0/1 | Names students' unawareness of support structures |
| `barrier_faculty` | 0/1 | Names weak engagement or training of academic staff |
| `non_economics_discipline` | 0/1 | Studied setting is outside economics and management (languages, translation, media, library science, psychology, sport sciences, agriculture, social sciences) |
| `reporting_flag` | 0/1 | Study involved in a reporting or integrity signal listed in Table 9 of the article (duplicate or overlapping text, unfinished field work, future-tense abstract) |

### Primary focus

| Code | Label | Rule |
|---|---|---|
| INC | University incubators and support structures | Role, services or performance of a university incubator or entrepreneurship house |
| EDU | Training and curricula by discipline | Training programmes, pedagogical accompaniment, needs of a given discipline |
| INT | Students' intentions and attitudes | Intention, attitude or entrepreneurial culture toward startups |
| UNI | University role and innovation ecosystem | Entrepreneurial university, research valorisation, links with the environment |
| POL | Decision 1275 and regulatory framework | Reading or implementation of the regulation |
| FIN | Financing | Financing as the main subject |
| TEC | Digitalisation and AI | Digital tools or AI as the main subject |
| BAR | Barriers | Barriers as the main subject |

### Design

| Code | Label | Rule |
|---|---|---|
| D | Theoretical/documentary | No primary data |
| C | Case study | Description of one structure or experience with documents or a few interviews |
| S | Descriptive survey | Questionnaire with descriptive statistics or simple difference tests |
| M | Inferential modelling | Regression, structural equations / PLS, correlation, cluster analysis |
| Q | Qualitative | Interviews or focus groups |
| X | Mixed methods | Quantitative and qualitative data combined |

## `data/screening_records.csv`

One row per unique record. `ta_exclusion_reason` is empty for records kept after title/abstract screening; `full_record_decision` and `full_record_exclusion_reason` are filled for the 181 records assessed at eligibility; `final_status` is `included`, `excluded at eligibility` or `excluded at screening`.
