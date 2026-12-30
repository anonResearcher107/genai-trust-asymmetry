# Reproduction verification

The package was tested locally using Python 3.12.16 and the scientific-library versions in requirements.txt.

## Executed workflows

- Public aggregate reproduction: completed; all 34 reference CSVs and primary numerical identities passed.
- Full restricted-data reproduction: completed; all 34 reference CSVs and primary numerical identities passed.
- Both workflows regenerated the 600-dpi results figures and RTCM diagram.
- The two original survey exports were converted to coded analytical input. The original observed values and missingness indicators were checked against the earlier verified imputation inputs.
- The full rerun reproduced all 50 prior completed datasets in each wave, and the original model and prediction outputs, using the same seeds and specifications.

## Key identity checks

| Quantity | Wave I | Wave II |
| --- | ---: | ---: |
| Full-sample N | 202 | 290 |
| Number of imputation draws | 50 | 50 |
| Missing analytical cells before imputation | 49 | 119 |
| Personal AI trust | 3.395644 | 3.337931 |
| AI-content trust | 2.732079 | 2.968966 |
| Signed trust gap | 0.663564 | 0.368966 |
| Direct public-access support | 0.728911 | 0.455862 |

The full pooled difference in mean trust gap (2026 minus 2023) is −0.294599. The sum of the four decomposition contributions equals that difference. For each matching OLS design, the personal-minus-content coefficients equal the gap coefficients. The joint matrix sums to its complete sample, and all 30 five-fold predictive repeat scores are present for all six candidate models (262 observed profiles).

`scripts/verify.py` checks the invariants and compares all regenerated CSVs with the reference numerical results. The reference release is a regression test for the implemented workflow, not an independent validation of its substantive conclusions or survey design. Public mode validates aggregate reproduction; an independent refit requires authorized coded data.

The five regenerated results PNGs were also byte-for-byte identical to the supplied revised-figure originals, and both reproduction modes yielded identical PNGs (including the schematic) in the verified environment. On other operating systems font rendering may change image bytes without changing the underlying numerical results.
