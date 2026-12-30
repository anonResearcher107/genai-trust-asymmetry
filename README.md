# Trusting the tool, questioning the output
## The asymmetry of trust in generative AI

**Reproduction package | Computers in Human Behavior manuscript**

This study examines trust in AI assistance for one's own tasks and trust in AI-assisted content produced by others, using two survey waves (2023: 202 respondents; 2026: 290 respondents; total: 492). Its Reflexive Trust Calibration Model (RTCM) distinguishes target-specific trust, the signed trust gap, expected openness, societal concern, and preferences for broad public access.

The package covers the revised manuscript's numerical analyses, including paired ordinal distributions, multiple imputation, comparisons between survey waves, regression, robustness analyses, repeated cross-validation, and the six manuscript figures. The deposited reference tables retain substantially more numerical precision than the rounded manuscript tables.

## Reproduction modes

| Mode | Inputs | What runs |
| --- | --- | --- |
| Public (default) | Included aggregate counts and reference outputs | Recalculates recorded-pair analyses and observed access estimates; checks deposited output consistency; regenerates manuscript figure files and selected LaTeX table snippets from deposited results. |
| Full (restricted) | Public package plus two coded original-response CSVs | Repeats all 50 imputations per wave, computes full-sample summaries and supplementary analyses, re-estimates all models, repeats prediction validation, regenerates figures and tables, and compares outputs against the reference release. |

The public mode is a transparent aggregate-level reproduction, not an independent refit of analyses requiring individual data. The coded data needed to refit the study are packaged separately to permit a controlled release decision. Never commit respondent-level datasets or imputed draws without an explicit, appropriate data-sharing approval.

## Quick start

Python 3.12 is recommended. From the repository directory, create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python reproduce.py --mode public
```

Open the results in `build/tables/`, `build/latex_tables/`, and `build/figures/`. The command checks all 34 reference tables and key numerical identities. Every output is generated locally without accessing a remote data service. To run numerical analyses without plotting, add `--skip-figures`.

### Full reproduction (authorized users)

Extract the separately supplied restricted-data archive into the repository directory so the following files exist:

```text
data/restricted/coded_2023.csv
data/restricted/coded_2026.csv
```

Then run:

```bash
python reproduce.py --mode full --data-dir data/restricted
```

The same command can point to an authorized directory outside the repository. The individual imputation draws and missingness indicators are placed in `build/private/`. Keep this directory private. The `build/` and `data/restricted/` directories are excluded by `.gitignore`. To keep the two runs separate, use e.g. `--output build-full`.

### Starting from the original response workbooks (authorized users)

The original exports are not included. The two input workbooks can be transformed into the equivalent coded data using the exact questionnaire mapping:

```bash
python scripts/prepare_data.py \
  --wave1 "/path/to/2023_responses.xlsx" \
  --wave2 "/path/to/2026_responses.xlsx" \
  --output data/restricted
python reproduce.py --mode full
```

The conversion retains all 202 and 290 respondent profiles and all recorded analytical values. Missing responses are blank in the coded inputs. Multiple imputation is performed by the analysis, not by preprocessing. No directly identifying metadata or free-text responses are required. The Wave I workbook contains non-response summary rows; the converter retains the 202 actual response rows.

## Repository layout

```text
data/
  aggregate/                  Recorded-response joint and access counts
  README.md                   Data access and formats
docs/
  analysis_protocol.md        Model and statistical specifications
  data_dictionary.md          Questionnaire items and value coding
  reporting_map.md            Manuscript tables and figures mapped to outputs
  RELEASE_CHECKLIST.md        Publication and data-sharing checklist
  reproduction_check.md       Verification record
reference/
  tables/                     34 reference CSVs
  latex_tables/               Selected formatted manuscript table fragments
  figures/                    All six manuscript figures (600-dpi PNG)
scripts/
  prepare_data.py             Map original survey exports to coded input
  patterns.py                 Recorded-response aggregate analyses
  models.py                   Imputation, regressions, prediction and sensitivity
  supplement.py               Full-sample supplementary statistics
  checks.py                   Holm multiple-testing corrections
  figures.py                  Five data-driven results figures
  framework.py                RTCM schematic
  render_tables.py            LaTeX table fragments
  verify.py                   Numerical agreement and invariants
reproduce.py                  Single-command workflow entry point
requirements.txt              Scientific Python version specifications
.github/workflows/            Public reproduction continuous-integration workflow
CITATION.cff.template         Citation metadata to complete before release
```

## Interpretation and traceability

The full-sample analyses use 50 separate completed datasets for each wave; results pool over imputation uncertainty. They are not results from an artificially fabricated single completed survey. The recorded-response checks use actual observed pairs. The predictive validation uses 262 observed profiles in Wave II, repeated stratified five-fold validation, and no imputed validation outcomes. The manuscript's full-sample comparisons use 202 and 290 respondents.

See [the analysis protocol](docs/analysis_protocol.md) for formulas, estimator definitions, and seeds; [the data dictionary](docs/data_dictionary.md) for survey measurement; [the reporting map](docs/reporting_map.md) for the numerical source of every statistical table and figure. The comparative literature table and interpretation/synthesis table are scholarly narrative rather than outputs of the statistical code.

## Citation, access, and reuse

Complete `CITATION.cff.template` using the authors' final metadata, and rename it to `CITATION.cff` before publication. Update this README with the article DOI and the authorized contact for requests to access the restricted data after those details are available. Review consent, applicable data-protection requirements, and disclosure risks before publicly releasing either data tier. Repository access does not imply a permission to reuse participant records. The authors should select and add an appropriate license for code and aggregate materials before release; none is granted by this draft package.

See [release checklist](docs/RELEASE_CHECKLIST.md).

### Upload to GitHub

After completing the release checklist, extract the public archive and upload the contents of the `genai-trust-replication` directory, including hidden files `.gitignore` and `.github/`, to a new GitHub repository. If using Git locally, inspect the staged files before the first commit:

```bash
git init
git add .
git status --short
git diff --cached --stat
# Only after checking that no restricted records are staged:
git commit -m "Add statistical reproduction package"
```

Keep the separate restricted archive outside the public repository. Where permission is subsequently confirmed, authors may establish an appropriate data distribution mechanism.
