# Analysis protocol

This document records the implemented statistical workflow and decisions. See scripts for executable definitions and the reporting map for output filenames.

## Design, measurements and analysis population

The study compares the two cross-sectional survey samples (2023, N = 202; 2026, N = 290). The same respondent's ratings of AI assistance for personal tasks and AI-assisted content produced by others are retained as a pair. They are scored from 1 to 5; the two samples are analyzed separately rather than treated as a linked longitudinal panel.

Define personal trust P, AI-content trust O, the signed trust gap D = P − O, and the mean trust level M = (P + O)/2. D is positive when the recorded personal trust exceeds content trust, zero when equal, and negative in the opposite direction. For Wave II, define unaided-content trust U and its relative advantage L = U − O. The expected openness item refers to respondents' belief that other people are transparent about AI use; it is not an observed disclosure behavior.

Age and usage retain ordered codes specific to each wave. Positive interest is the mean of excitement, enthusiasm and curiosity. Fear and doubt enter separately. Wave II societal concern is the equally weighted mean of nine concern ratings. In explanatory models, age, usage, interest, fear, doubt, concern and openness are standardized within each wave and completed dataset, using the sample standard deviation. The trust dimensions, their gap and their mean remain on their original scale. Public access is coded as direct support (yes = 1; other substantive categories = 0).

## Original-response coding and imputation

The preprocessing script maps exact worksheet headers/positions to codes and checks ranges and cohort sizes. There are 49 absent analytical cells out of 2,020 in Wave I and 119 out of 6,670 in Wave II. All observed values are preserved. Instrument-specific items absent in an entire wave are not artificially imputed into that wave.

For each wave, generate 50 independently initialized chained-equation predictive mean matching draws. The random generator is initialized at seed 20261210 + wave year. Initialize missing cells by sampling the observed values of the same item. For each of 10 sweeps, visit incomplete items in randomized order; fit a linear conditional model on all other analytical variables, draw the regression coefficient vector with residual variance uncertainty, and choose one of the five nearest observed donors with randomized tie-breaking (type-1 predictive mean matching). This preserves the observed support of integer and ordinal items. For the one exceptional Wave I profile with all 10 analysis fields missing, draw a joint complete analytical profile from the 11 eligible donors sharing its observed auxiliary benefit/harm response combination. Only the derived match-set indicator needs to be retained. No respondent is excluded from the completed analytical samples.

For an estimate Q and its within-imputation variance V, combine the 50 point estimates using their arithmetic mean Q-bar, mean within variance W, and sample between variance B. Total variance T = W + (1 + 1/50)B. Confidence intervals are two-sided 95% t intervals using the finite-sample degrees of freedom in the code (Barnard–Rubin adjustment). Mean differences between two survey samples are computed within each pair of corresponding completed datasets. For simple cross-wave means the complete-data degrees of freedom use a Welch-type approximation; the supplementary calculations for some additional estimates use 201 as the conservative reference degrees of freedom. Model fit statistics and selected descriptive quantities lacking a within-imputation variance are averaged across the 50 completed datasets. Standardized paired effects are summarized across draws. The observed complete-case regressions are separately estimated for the corresponding model variables.

## Paired trust and decomposition

Let u = Pr(D ≠ 0), r = Pr(D > 0 | D ≠ 0), a = E(D | D > 0), b = E(−D | D < 0), and m = r a − (1 − r)b. Then E(D) = u m. For the two waves use Δx = x_2026 − x_2023 and x-bar = (x_2026 + x_2023)/2. The symmetric decomposition is

```text
ΔE(D) = m-bar Δu + u-bar (a-bar + b-bar) Δr
        + u-bar r-bar Δa − u-bar (1 − r-bar) Δb.
```

The four contributions represent unequal-rating frequency, direction, positive magnitude and negative magnitude. The last three sum to the net conditional-gap contribution. Decompose each completed paired matrix, then pool with within-draw uncertainty estimated from 2,000 independent multinomial bootstrap draws of each wave's paired frequencies (seed 20261229). This also estimates marginal-expected agreement, sum over rating k of marginal Pr(P=k) × Pr(O=k), and excess agreement beyond that reference. Recorded-pair checks independently bootstrap 30,000 draws (seed 116703); these are sensitivity analyses distinct from the full-sample pooled estimates.

Report the joint 5 × 5 distributions, all nine gap values, equal low/middle/high ratings (1–2, 3, 4–5), mean absolute differences, large positive gaps (D ≥ 2), and paired threshold differences for each cut point 2 through 5. The recorded analyses include exact conditional sign tests among unequal responses, ordinal threshold comparisons, Welch and Mann–Whitney comparisons, and bounds for unobserved values. The code defines the denominators and tie handling for each check.

## Composite measures

Cronbach's alpha: k/(k−1) times [1 − sum of item sample variances / variance of the item sum]. First principal-component variance share: largest eigenvalue of the item correlation matrix divided by k. Calculate the full-sample values in each complete dataset and report means and ranges; recorded-item complete-profile estimates are also retained.

## Explanatory models

- Common specification, separately by wave: intercept + standardized age + usage + positive interest + fear + doubt.
- Wave II extended specification: common variables + standardized societal concern + expected openness.
- Regress personal trust, AI-content trust and signed gap on each specification using ordinary least squares and HC3 heteroskedasticity-consistent covariance. The identical design matrix implies β(D) = β(P) − β(O), verified numerically. Wave II also models unaided trust and the unaided-content advantage.
- Logistic models for direct support for broad public access add mean trust M and signed gap D to the relevant covariate specification. Coefficients and robust sandwich standard errors are pooled on the log-odds scale, then exponentiated for odds ratios. Fit is reported using mean McFadden pseudo-R² for logistic models and mean R² for OLS.
- Observed-profile estimates use complete cases for each specific model. No causal inference is implied by regression coefficients.
- Holm adjustment is performed separately for the family of three cross-wave mean comparisons (personal, content, gap) and the four Wave II associations of concern/openness with the gap and direct public access.

## Predictive assessment

Use 262 Wave II profiles with recorded outcomes and all relevant model inputs. A repeated stratified five-fold split is performed 30 times, using the same splits for all six candidate models (scikit-learn seed 202623). Within each training split, estimate unpenalized logistic regression; generate held-out probabilities for each fold. Summarize the 30 complete sets of out-of-fold predictions using AUC and Brier score; also report paired model differences. Candidate specifications are intercept only; common covariates plus concern; add mean trust; add mean trust and gap; add mean trust and openness; add mean trust, gap, and openness. Predictors use fixed raw scales; no information from imputed profiles is used. Report repeated-partition variability rather than treating repeat-wise scores as independent participants.

## Software and reproducibility

The requirements file records the versions from the verified run. Scripts use explicit seeds and single-threaded BLAS where applicable. The included reference release records numerical values at high precision. Small platform-dependent floating-point differences are permitted in automated comparisons. The full analysis maintains the original record order, which is material to seeded donor selection.
