# Data inventory and access

## Aggregate inputs included in the repository

- `aggregate/pairs.csv`: recorded 5 × 5 cross-tabulations of personal AI trust (rows 1–5) and AI-content trust (columns other1–other5) by survey year. Includes 201 complete observed pairs in 2023 and 290 in 2026, as counted from the cells; missing pairs are handled separately in the full-sample analysis.
- `aggregate/access.csv`: observed counts for direct public access preferences (yes, no, conditional, unsure, other, missing), by year. The 2023 questionnaire did not use an explicit unsure category, denoted by an empty cell. The full-sample direct-support outcome distinguishes a direct yes from any other substantive recorded response.

The reference tables also include aggregate imputation-based results and observed sensitivity summaries. They contain no individual response rows. Authors should nevertheless review small-cell disclosure risks before public release.

## Restricted, coded original-response inputs

`coded_2023.csv` (202 rows) and `coded_2026.csv` (290 rows) are the inputs for the full rerun. These are provided separately, not tracked by Git. Blank cells represent original missing answers. Variable order, legal codes, question wording and derivations are documented in [the data dictionary](../docs/data_dictionary.md). The files contain no response timestamps, names, email addresses, consent records, open-text answers, prior-participation field or original respondent IDs. Row order is retained for exact seeded reproducibility. Combinations of coded characteristics can still be identifying in context, so treat these as confidential respondent-level data rather than assuming that deletion of direct identifiers makes them safe to publish.

Authorized access and publication must be determined by the study authors under the applicable research ethics and data protection arrangements. Once confirmed, document contact/access procedure here. The data are sufficient for reproducing all manuscript models; the original exports can be used to verify preprocessing with `scripts/prepare_data.py`.

## Derived individual data (never included in the public package)

Full mode creates `build/private/completed_2023.csv`, `completed_2026.csv`, `flags_2023.csv` and `flags_2026.csv`. These retain the per-draw respondent-level structure and therefore remain restricted. They are unnecessary for public reproduction of figures and reference statistics and must not be committed.
