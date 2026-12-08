# A Validation Framework for Trustworthy Explanations of Hospital Readmission Prediction on MIMIC-IV

Predicting 30/60/90-day hospital readmission on MIMIC-IV, and a validation framework for deciding which explanation of those predictions can be trusted.

- **Authors:** Robert Borkar, Niket Ahire (MSc Computing, Data Analytics, Dublin City University, 2025-26)
- **Supervision:** Prof Martin Crane (to June 2026), Prof Mark Roantree (from June 2026)
- **Status:** Submitted and defended, August 2026. The paper is in [`docs/`](docs/).

> **Data:** no patient data, trained models or derived row-level files are stored here (MIMIC-IV data use agreement). Access MIMIC-IV v3.1 through [PhysioNet](https://physionet.org/content/mimiciv/) after credentialing. The code regenerates everything from the source extract.

---

## The question

Readmission models built on structured EHR data stall at an AUROC of roughly 0.68-0.74. Explanation methods (SHAP, LIME) then give clinicians conflicting reasons for the same prediction, with no principled way to choose between them. This project asks three things:

1. **RQ1:** Is the 0.68-0.74 band a modelling failure or a ceiling in the data?
2. **RQ2:** When explanation methods disagree, which can be trusted?
3. **RQ3:** Does the model make its errors equally across patient groups?

## What we found

**1. A data ceiling, not a modelling gap (RQ1).** Four approaches (visit-level gradient boosting, patient-level classification, an incremental-history LSTM, and survival analysis) land in the same band. Cross-validation AUROC matches test AUROC within 0.007.

| Framing | Window | AUROC | Recall | Precision |
|---|---|---|---|---|
| Visit-level XGBoost | 30 d | 0.72 | 0.61 | 0.31 |
| Visit-level XGBoost | 60 d | 0.73 | 0.68 | 0.39 |
| Visit-level XGBoost | 90 d | 0.74 | 0.73 | 0.44 |
| Patient-level | 30 d | 0.68 | 0.47 | 0.22 |
| Patient-level | 60 d | 0.69 | 0.57 | 0.27 |
| Patient-level | 90 d | 0.70 | 0.58 | 0.30 |

The incremental LSTM reaches 0.65-0.67 and never beats XGBoost. The Cox survival model reaches a test C-index of 0.607. The primary model is overconfident, and isotonic calibration fixes that at almost no ranking cost (AUROC 0.7183 to 0.7179).

**2. SHAP is trustworthy here; LIME is not (RQ2).** Each method is scored on fidelity (does it track the model?), clinical plausibility (does it match a literature-derived reference set?) and cross-method disagreement. TreeSHAP and KernelSHAP agree with each other, as expected, because they estimate the same quantity.

| Method | Faithfulness | Trust (30 d) | Trust (60 d) | Trust (90 d) |
|---|---|---|---|---|
| TreeSHAP | 0.79 | 0.77 | 0.91 | 0.91 |
| KernelSHAP | 0.74 | 0.87 | 0.88 | 0.88 |
| LIME | 0.48 | 0.24 | 0.36 | 0.36 |

LIME often picks similar features but assigns them the wrong direction: its sign agreement with the clinical reference set is 0.00 at K=5 and K=10, against 1.00 for KernelSHAP and 0.75 for TreeSHAP at K=10.

**3. Equal discrimination hides unequal errors (RQ3).** Removing race barely changes AUROC (0.6817 to 0.6787, a change of +0.003). The false-negative rate still differs across groups with near-identical base rates (within-30-day model, Table VII of the paper):

| Group | n | Base rate | Recall | FNR |
|---|---|---|---|---|
| White | 23,775 | 0.13 | 0.55 | 0.45 |
| Black | 4,643 | 0.13 | 0.45 | 0.55 |
| Hispanic | 1,853 | 0.11 | 0.43 | 0.57 |
| Asian | 1,500 | 0.12 | 0.52 | 0.48 |
| Other/Unknown | 4,300 | 0.08 | 0.37 | 0.63 |

The Other/Unknown row reflects under-recorded demographics in MIMIC-IV and is not a clean disparity. An exploratory FairGBM constraint on age cut the age-based FNR gap (+0.106 to +0.079) at a cost of 0.0005 AUROC, but did not transfer cleanly to race subgroups.

## What I got wrong along the way

- **Leakage.** A random split put admissions from the same patient in both train and test, inflating AUROC to about 0.79. The final pipeline uses a chronological 70/15/15 split with a timestamp assertion.
- **An earlier race comparison could not be reproduced.** I retired it and replaced it with a clean with/without-race audit, which is the +0.003 above.
- **Integrated Gradients sign agreement reads 0.00.** This is an aggregation artefact (per-patient signs cancel against a mean baseline), not evidence that the neural network and the tree disagree. The paper reports it as such.
- **Library versions were not pinned at the original run.** The versions below were confirmed afterwards and may not match exactly.

## Limitations

- Single hospital (MIMIC-IV), US data. Nothing here is validated on Irish or other health-system data. An Irish HIPE-based study reported a similar ~0.70 band (cited in the paper).
- Structured data only. The literature clears this band only with clinical notes or imaging, which this project does not use.
- The clinical reference set is literature-derived, with no clinician input. Race categories are broad administrative groups.
- Fairness direction is dataset- and threshold-dependent (another cohort found the opposite pattern), so audits must be repeated per deployment.
- This is a research artefact, not a clinical tool.

## Method summary

- **Cohort:** 406,031 admissions, 180,352 patients, 45 engineered features (demographics, Charlson comorbidities, laboratory extremes, medications, prior utilisation). Elective admissions are excluded because they are planned, not unplanned.
- **Split:** chronological, 284,221 train / 60,905 validation / 60,905 test. Seed 42. Thresholds tuned on out-of-fold predictions, never on test.
- **Models:** XGBoost (final), logistic regression, LightGBM, BiLSTM with attention, FairGBM, Cox survival.
- **Explainability:** TreeSHAP, KernelSHAP, LIME, Integrated Gradients.
- **Framework:** fidelity (Quantus), plausibility against the reference set, and disagreement metrics (Krishna et al.), combined as Trust = 0.5 x (Fidelity + SignAgreement at K=10).

## Reproducing

1. Get credentialed MIMIC-IV v3.1 access and run the SQL in [`src/sql/`](src/sql/) in BigQuery.
2. Run the notebooks in the order given in [`src/notebooks/INDEX.md`](src/notebooks/INDEX.md).
3. Library versions confirmed for the reported results: Python packages `xgboost 3.3.0`, `scikit-learn 1.6.1`, `shap 0.52.0`, `lime 0.2.0.1`, `tensorflow 2.20.0`, `fairgbm 0.9.14`.

## Repository layout

```
src/
  notebooks/   data prep, models, SHAP/LIME, fairness, trust framework, IG (read INDEX.md first)
  sql/         BigQuery queries: cohort and feature engineering
  results/     figures and metric tables
  readmission/ small reusable Python package (data / model / explain)
dashboard/     Streamlit prototype
docs/          paper, ethics note, proposal
```

## Contact

- Robert Borkar - robert.borkar2@mail.dcu.ie
- Niket Ahire - niketsuresh.ahire2@mail.dcu.ie
