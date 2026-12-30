# Manuscript-to-output map

Numbers follow the supplied long-version manuscript; the compressed version may renumber items. Paths below are relative to `reference/`. Run the repository to recreate the same tree under `build/`. Figure files are directly usable in Overleaf with `\includegraphics`. CSVs are the full-precision values; LaTeX snippets are selected principal tables rather than a duplicate of the paper's entire typeset layout.

| Manuscript item | Source |
| --- | --- |
| Table 1, comparative related work | Literature synthesis in the paper; no statistical input |
| Table 2, measures and operational definitions | `docs/data_dictionary.md` and `docs/analysis_protocol.md` |
| Table 3, cross-wave trust | `tables/descriptives.csv`, `tables/full_additional_descriptives.csv`, `tables/full_pair_components.csv` |
| Table 4, recalled changes in use and trust | `tables/full_recall_joint.csv`, `tables/full_recall_conditional.csv`, `tables/change_observed.csv` |
| Table 5, extended regressions | `tables/models.csv`, 2026 extended MI |
| Table 6, direct public-access odds ratios | `tables/models.csv`, outcome yes, MI; exponentiate estimate and interval limits |
| Table 7, prediction | `tables/cv_summary.csv`, `tables/prediction.csv` |
| Table 8, empirical synthesis | Interpretation of Tables 3–7 and Figures 2–6 |
| Figure 1, RTCM schematic | `figures/Figure_1_RTCM.png`; scripts/framework.py |
| Figure 2, paired trust distributions | `figures/Results_Trust_Pairs.png`; full_pairs (gap-strip proportions derived from the matrix) |
| Figure 3, agreement and decomposition | `figures/Results_Trust_Decomposition.png`; full_decomposition and full_pairs |
| Figure 4, target-specific trust associations | `figures/Results_Trust_Associations.png`; models |
| Figure 5, concern and openness | `figures/Results_Concern_Openness.png`; descriptives, full_subgroups |
| Figure 6, access preferences | `figures/Results_Public_Access.png`; descriptives and full_subgroups |
| Table A.1, sample characteristics | `tables/full_profile.csv` |
| Table A.2, completeness | `tables/missing.csv`, `tables/imputation_summary.csv` |
| Table A.3, composite properties | `tables/full_reliability.csv`, `tables/consistency.csv` |
| Table B.1, paired frequencies | `tables/full_pairs.csv` |
| Table B.2, gap distribution | `tables/full_gap_distribution.csv` |
| Table B.3, gap components | `tables/full_pair_components.csv` |
| Table B.4, decomposition | `tables/full_decomposition.csv` |
| Table B.5, agreement | `tables/full_agreement.csv`, `tables/full_pair_components.csv` |
| Table B.6, ordinal comparisons | `tables/full_ordinal.csv` |
| Table B.7, exact direction | `tables/observed_sign.csv` |
| Table B.8, complementary comparisons | `tables/observed_tests.csv` |
| Table C.1, complete trust regressions | `tables/models.csv`, outcomes personal, content, gap |
| Table C.2, unaided trust and advantage | `tables/models.csv`, outcomes unaided, premium |
| Table C.3, concern intensity and prevalence | `tables/full_item_means.csv`, `tables/descriptives.csv` |
| Table C.4, subgroup descriptions | `tables/full_subgroups.csv` |
| Table C.5, logistic coefficients | `tables/models.csv`, outcome yes |
| Table C.6, multiplicity | `tables/holm.csv` |
| Table C.7, imputation sensitivity | `tables/models.csv`, compare analysis MI and CC |
| Table C.8, preference distribution | `tables/observed_access.csv` and aggregate/access.csv |
| Table C.9, repeated CV | `tables/cv_summary.csv` |
| Table C.10, incremental CV | `tables/cv_incremental.csv` |

Additional verification material: `observed_pairs.csv`, `observed_thresholds.csv`, `decomposition.csv`, `bounds.csv`, `full_effect_sizes.csv`, `full_unaided_direction.csv`, `unaided_observed.csv` and `daily_access_observed.csv`. These support textual robustness and descriptive claims. Recorded-response analyses are labeled separately from multiple-imputation estimates.

## CSV conventions

`models.csv` includes term, specification, year, outcome, analysis (MI or CC), sample size, model fit, estimate, standard error, confidence limits, p-value, degrees of freedom and between-imputation variance share. Logistic estimates are on the log-odds scale. `descriptives.csv` gives the same inferential quantities for sample descriptions and cross-wave differences. Group proportions are fractions in [0,1] rather than percentages. In imputed pair tables, counts can be fractional because they are mean cell counts across the 50 draws. `prediction.csv` holds one metric pair per model and repeat; it includes no participant-level predictions.

The selected table fragments under `latex_tables/` use `booktabs` and `tabularx` and Elsevier CAS's `table[pos=...]` convention. They can be inserted using `\input{...}` in the manuscript. Ensure these packages are loaded when using the fragments; for other document classes replace the `pos=` float option with the class's normal placement syntax.
