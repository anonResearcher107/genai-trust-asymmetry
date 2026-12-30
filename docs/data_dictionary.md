# Data dictionary and survey instruments

Two question inventories are included as `questionnaire_2023.csv` and `questionnaire_2026.csv`, preserving question wording from the supplied original response exports. They contain field names, not responses. Code below applies to the coded restricted inputs. Original wording for the analytical columns is retained in the question inventories, and the precise position-based mapping is implemented in `scripts/prepare_data.py`. All missing coded values are empty CSV cells.

## Common analytical fields (both waves)

| Field | Construct | Wave I source column | Wave II source column | Coding |
| --- | --- | ---: | ---: | --- |
| age | Ordered age group | 1 | 2 | See age codes below |
| usage | AI use intensity | 3 | 5 | See usage codes below |
| trust_ai | Trust in AI assistance for own tasks (P) | 5 | 9 | 1–5 |
| trust_content | Trust in others' AI-assisted output (O) | 7 | 10 | 1–5 |
| access | Direct support for broad public access | 9 | 14 | Yes = 1; other substantive response = 0 |
| fear | AI-related fear | 11 | 16 | Ordinal agreement |
| doubt | AI-related doubt | 13 | 18 | Ordinal agreement |
| excitement | AI-related excitement | 12 | 17 | Ordinal agreement |
| enthusiasm | AI-related enthusiasm | 16 | 20 | Ordinal agreement |
| curiosity | AI-related curiosity | 18 | 22 | Ordinal agreement |

Column numbers are zero-based (first workbook column = 0). The common trust items have the same five-point response scale and direction; wording reflects trust in AI assistance for one's own tasks and trust in others' AI-assisted results or content.

**Age groups:**

| Code | 2023 | 2026 |
| ---: | --- | --- |
| 1 | 15–25 | 15–24 |
| 2 | 26–40 | 25–34 |
| 3 | 41–60 | 35–44 |
| 4 | Above 60 | 45–54 |
| 5 | — | 55–64 |
| 6 | — | 65 or older |

**AI-use intensity:**

| Code | 2023 | 2026 |
| ---: | --- | --- |
| 0 | No or not familiar with OpenAI | Never or not familiar with generative AI tools |
| 1 | Just for playing around | Rarely |
| 2 | Yes | Occasionally |
| 3 | — | Weekly |
| 4 | — | Daily or almost daily |

**Emotional agreement:** Wave I: 1 strongly disagree, 2 somewhat disagree, 3 somewhat agree, 4 strongly agree. Wave II: 1 strongly disagree, 2 somewhat disagree, 3 neutral, 4 somewhat agree, 5 strongly agree. The common regression specification uses internally standardized age, usage and emotion variables rather than treating raw codes as identical cardinal quantities across waves.

**Access category** is the original response's analytical category, mapped to yes, no, conditional, unsure, other, or empty for missing. “Under conditions” and “Depends on the type of AI/tool” are coded conditional; remaining substantive responses outside the listed categories are other. The literal text of custom answers is not included. The binary access variable is derived from these categories.

## Wave II additional analytical fields

| Field | Source column | Measurement |
| --- | ---: | --- |
| transparency | 12 | Expected openness about others' AI use (1–5) |
| trust_nonai | 11 | Trustworthiness of content created without AI (1–5) |
| use_growth | 8 | Self-reported change in AI use relative to past two years (−2 to 2) |
| trust_change | 13 | Self-reported change in AI trust relative to 2–3 years earlier (−2 to 2) |
| privacy | 27 | Privacy risks (1–5) |
| misinformation | 28 | Misinformation (1–5) |
| jobs | 29 | Job displacement (1–5) |
| bias | 30 | Bias/discrimination (1–5) |
| security | 31 | Security risks (1–5) |
| ethical | 32 | Ethical misuse (1–5) |
| creativity_loss | 33 | Loss of creativity (1–5) |
| overdependence | 34 | Overdependence on AI (1–5) |
| environment | 35 | Environmental impact (1–5) |

Change scale: −2 significantly decreased, −1 somewhat decreased, 0 stayed about the same, 1 somewhat increased, 2 significantly increased. Risk concern scale: 1 not concerned at all, 2 slightly concerned, 3 moderately concerned, 4 very concerned, 5 extremely concerned. “Substantial concern” refers to 4 or 5. Recall items are treated as respondents' retrospective reports.

## Wave I auxiliary matching field

`auxiliary_match` is a binary indicator identifying the profiles with the same two recorded benefit/harm answers as the exceptional case with 10 missing analysis fields. It is 1 for that profile plus 11 potential donor profiles; 0 otherwise. Its value determines eligibility for the joint-profile donor procedure, not a substantive attitudinal predictor. The underlying auxiliary answers are unnecessary for fitting study models and have not been released in the coded dataset.

## Derived outcomes and predictors

| Name used in code | Meaning |
| --- | --- |
| personal | P = trust_ai |
| content | O = trust_content |
| average | M = (P + O)/2 |
| gap | D = P − O |
| positive / interest | Mean of excitement, enthusiasm and curiosity, standardized for regression |
| concern | Mean of nine Wave II concern ratings, standardized for regression |
| openness | Expected transparency, standardized for regression (raw 1–5 for descriptions) |
| unaided / U | trust_nonai |
| premium / L | U − O |
| yes | Binary direct-access preference |
| tie, above, below | D = 0, D > 0, D < 0 |
| growth, gain, more_no_gain | use_growth > 0, trust_change > 0, and increased use with no increase in trust |

Question inventories include other survey wording for instrument transparency, but only the variables listed here enter the statistical dataset. The 2023 consent arrangement included a separate consent page according to the study author. The 2026 export contains a consent statement. Consent answers, timestamps, responses to open-ended items and the prior-participation variable are excluded from the coded analytical data; this does not establish a public redistribution permission.
