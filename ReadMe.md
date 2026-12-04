# Predicting 30-Day Hospital Readmission for Diabetic Patients

Data Analytics CA2 project (MTU, Data Analytics-49295), following the CRISP-DM methodology. The model ranks discharged diabetic patients by their risk of readmission within 30 days, so discharge-planning staff can choose who gets targeted follow-up care.

- **Author:** Jan Arno Coetzer (T00206990)
- **Dataset:** Diabetes 130-US Hospitals for Years 1999–2008 (Clore et al., 2014), UCI Machine Learning Repository, CC BY 4.0. <https://doi.org/10.24432/C5230J>
- **Source paper:** Strack et al. (2014), BioMed Research International. <https://doi.org/10.1155/2014/781670>
- **Submitted:** 4 December 2026

## Result

HistGradientBoosting gave the best average precision (0.184, against 0.09 for the baseline; ROC-AUC 0.656). The contact threshold was chosen on training out-of-fold scores for a 25% precision target (threshold 0.181). On the test data, it flags 603 patients (4.3%). Of these, 29.9% had an early readmission, which is 3.3 times the base rate. The list finds 14.3% of early readmissions, at 3.4 contacts per readmission found.

The model is a prioritisation tool, not a screening tool. The scores do not show that a contact prevents a readmission.

## Project status

| CRISP-DM phase | Status | Location |
| --- | --- | --- |
| Business Understanding | Done | `Paper/Topic_Proposal.md`, `Paper/CA2_Research_Report.md` (Section 1) |
| Data Understanding | Done | `Data/DataMainTable/Data_Dictionary_and_Mapping_Guide.md`, `Paper/Data_Discovery_Journal.md`, `NoteBooks/DataCheck.ipynb`, `NoteBooks/VisitsVsReadmission.ipynb` |
| Data Preparation | Done | `py/DataPrep/` |
| Modelling | Done | `NoteBooks/Models/1_Baseline.ipynb` to `7_Stacking.ipynb` |
| Evaluation | Done | `NoteBooks/Models/8_Comparison.ipynb`, `9_ContactThreshold.ipynb` |
| Deployment (paper) | Done | `Paper/CA2_Research_Report.md` (Section 6), `Paper/final_model/` |

## Setup

| Software | Purpose |
| --- | --- |
| [Python](https://www.python.org/downloads/) 3.12 or later | Programming language for the analysis |
| Python virtual environment (`venv`) | Isolated, reproducible set of packages |
| Packages: `pandas`, `numpy`, `scikit-learn`, `scipy`, `matplotlib`, `seaborn`, `jupyter` | Analysis, models and charts |
| [Jupyter](https://jupyter.org/) | Notebook environment (developed in IntelliJ IDEA) |
| [Git](https://git-scm.com/) | Version control |

All random processes use seed 42. Each notebook finds the repository root from the location of `ReadMe.md`, except the final model notebook, which finds it from the location of the data file.

## Data access

The original data is in `Data/DataMainTable/diabetic_data.csv` (101,766 encounters, 50 columns). It has no names or direct identifiers. The data is public under CC BY 4.0 (see the DOI above). Date of data access: 6 November 2026.

## How to run

1. Run the data preparation scripts in `py/DataPrep/`, in order.
2. Open the notebooks and use **Restart Kernel → Run All**. Run `NoteBooks/Models/` in numbered order. Notebook 9 must run before notebook 10, because notebook 10 reads the threshold that notebook 9 saves in `Results/`.
3. Run `Paper/final_model/HistGradientBoostingThresholdModel.ipynb` to make the final contact list. It reads only `Data/cleaned_diabetic_data.csv` and saves its outputs in its own folder.

| Step | Script | Input | Output | Rows × columns |
| --- | --- | --- | --- | --- |
| 1. Clean values and labels | `1.clean_missing_and_categories.py` | `Data/DataMainTable/diabetic_data.csv` | `Data/processed_diabetic_data.csv` | 101,766 × 48 |
| 2. Remove rows and columns | `2.remove_rows_and_columns.py` | `Data/processed_diabetic_data.csv` | `Data/cleaned_diabetic_data.csv` | 69,987 × 34 |

**Step 1** changes `?` to an empty cell, `No` in the drug columns to `Not_Prescribed`, and `None` in the lab test columns to `Not_Tested`. It replaces the admission type, discharge disposition and admission source codes with short descriptions (unknown codes become empty) and removes `_id` from those column names. It drops columns with no data (`examide`, `citoglipton`).

**Step 2** removes stays that end in death or hospice, keeps only the first stay of each patient, and removes unknown gender. It drops `weight` and `payer_code`, groups `medical_specialty` (top 10, `Unknown`, `Other`), and merges rare drugs into `other_drugs`. `py/DataPrep/Data_Preparation.md` explains each action and the reason for it.

The cleaned file has no `?` or `None` text. Empty cells are the only missing values, so the default `read_csv` settings are correct. To load the original file, use `keep_default_na=False, na_values=["?"]`, or the value `None` ("test not done") becomes a missing value.

## Notebooks

| Notebook | Purpose |
| --- | --- |
| `NoteBooks/DataCheck.ipynb` | Checks the raw and cleaned data: shapes, missing values, target distribution, cohort steps and readmission rate by category |
| `NoteBooks/VisitsVsReadmission.ipynb` | Do patients with more hospital visits have a higher 30-day readmission rate? Saves charts to `Paper/figures/` |
| `NoteBooks/Models/1_Baseline.ipynb` | Dummy classifiers |
| `NoteBooks/Models/2_LogisticRegression.ipynb` | Logistic regression |
| `NoteBooks/Models/3_DecisionTree.ipynb` | Decision tree |
| `NoteBooks/Models/4_RandomForest.ipynb` | Random forest |
| `NoteBooks/Models/5_SVM.ipynb` | Linear SVM |
| `NoteBooks/Models/6_HistGradientBoosting.ipynb` | HistGradientBoosting |
| `NoteBooks/Models/7_Stacking.ipynb` | Stacking ensemble |
| `NoteBooks/Models/8_Comparison.ipynb` | Compares all models on the test data |
| `NoteBooks/Models/9_ContactThreshold.ipynb` | Chooses the contact threshold for a precision target, checks it on the test data and saves the sensitivity table |
| `NoteBooks/Models/10_HistGradientBoostingThreshold.ipynb` | Contact list for all patients with the threshold from notebook 9 |
| `Paper/final_model/HistGradientBoostingThresholdModel.ipynb` | Final model. Self-contained: all settings are in one parameters block, and it chooses its own threshold |

The model notebooks use the shared code in `py/Modelling/model_utils.py` (data split, cross-validation, preprocessing and metrics).

**Main result of the visit analysis (training data, average 9.0%):** patients with 3 or more inpatient visits in the year before have a 30-day readmission rate of 26.0% (2.9 × the average). Outpatient visits have almost no effect. The total number of encounters in the dataset is not a permitted model input, because it contains information from the future.

## Final model

| File in `Paper/final_model/` | Content |
| --- | --- |
| `HistGradientBoostingThresholdModel.ipynb` | The final notebook |
| `HistGradientBoostingThresholdDecision.csv` | One row per patient: `risk_percent`, `risk_percentile`, `risk_tier`, `risk_score`, `should_contact` |
| `precision_threshold.json` | Precision target and the chosen threshold |
| `results.json` | Results of the run: contacted, precision, recall, lift, tier summary |

To reproduce the paper's contact list, set `TARGET_PRECISION = 0.25` in the parameters block. The threshold is the largest contact share whose 95% Wilson lower-bound precision reaches the target. The decision list uses out-of-fold scores, so the model never scores a patient it was trained on.

## Results folder

| File in `Results/` | Content |
| --- | --- |
| `model_results.csv` | Test-set metrics of all models |
| `scores_*.csv` | Test scores of each model (dummy, logistic regression, decision tree, random forest, linear SVM, HistGradientBoosting, stacking) |
| `calibration_deciles.csv` | Calibration of the out-of-fold scores in ten groups |
| `sensitivity_targets.csv` | Test results for precision targets of 20%, 25%, 30% and 35% |

The final report is `Coetzer_T00206990_CA2_Paper`

Data-Analytics-diabetes-readmission/
├── ReadMe.md
├── Data/
│   ├── DataMainTable/
│   │   ├── diabetic_data.csv                  # raw data (never modified)
│   │   ├── IDS_mapping.csv
│   │   └── Data_Dictionary_and_Mapping_Guide.md
│   ├── cleaned_diabetic_data.csv
│   └── processed_diabetic_data.csv
├── NoteBooks/
│   ├── DataCheck.ipynb
│   ├── VisitsVsReadmission.ipynb
│   └── Models/
│       ├── 1_Baseline.ipynb
│       ├── 2_LogisticRegression.ipynb
│       ├── 3_DecisionTree.ipynb
│       ├── 4_RandomForest.ipynb
│       ├── 5_SVM.ipynb
│       ├── 6_HistGradientBoosting.ipynb
│       ├── 7_Stacking.ipynb
│       ├── 8_Comparison.ipynb
│       ├── 9_ContactThreshold.ipynb
│       └── 10_HistGradientBoostingThreshold.ipynb
├── py/
│   ├── DataPrep/
│   │   ├── 1.clean_missing_and_categories.py
│   │   ├── 2.remove_rows_and_columns.py
│   │   └── Data_Preparation.md
│   └── Modelling/
│       └── model_utils.py
├── Results/
│   ├── model_results.csv
│   ├── calibration_deciles.csv
│   ├── sensitivity_targets.csv
│   └── scores_*.csv                           # one per model (7 files)
└── Paper/
    ├── Coetzer_T00206990_CA2_Paper.docx
    ├── Full_Report.md
    ├── Data_Discovery_Journal.md
    ├── Topic_Proposal.md
    ├── figures/
    │   ├── contact_threshold.png
    │   ├── pr_curves.png
    │   ├── rate_earlier_encounters.png
    │   ├── rate_inpatient.png
    │   └── recall_top_k.png
    └── final_model/
        ├── HistGradientBoostingThresholdModel.ipynb
        ├── HistGradientBoostingThresholdDecision.csv
        ├── precision_threshold.json
        └── results.json
