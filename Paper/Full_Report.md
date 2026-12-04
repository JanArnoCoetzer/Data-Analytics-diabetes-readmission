# Prioritising Follow-Up Care: Predicting 30-Day Readmission of Diabetic Patients from Hospital Encounter Data

Jan Arno Coetzer • T00206990 • Computing with Games Development

Data Analytics-49295 (DBMS71008) | Andrew Shields | 4 December 2026

GitHub repository: [https://github.com/JanArnoCoetzer/Data-Analytics-diabetes-readmission](https://github.com/JanArnoCoetzer/Data-Analytics-diabetes-readmission)

## Abstract

Early readmission harms patients and costs money, and diabetic patients are at higher risk. This project asks which diabetic patients should receive follow-up care after discharge when discharge-planning resources are limited. I used the Diabetes 130-US Hospitals dataset and followed CRISP-DM. I compared dummy baselines, logistic regression, a decision tree, a random forest, a linear SVM, HistGradientBoosting and stacking on a stratified 80/20 split. Early readmission is rare (9.0%), so I judged models by average precision and by recall in the highest-risk groups. HistGradientBoosting and stacking had the best average precision (0.184, against 0.09 for the baseline), with a ROC-AUC of about 0.66. I chose a contact threshold on training out-of-fold scores for a 25% precision target. On the test data it flagged 603 patients; 29.9% of them had an early readmission, and the list found 14.3% of all early readmissions at 3.4 contacts per readmission found. The model offers moderate discrimination. It suits prioritising limited follow-up, not screening, and it cannot show that contact prevents readmission.

Keywords: hospital readmission, diabetes, risk prediction, gradient boosting, precision-targeted thresholding, CRISP-DM

## 1. Introduction

An early readmission is a return to hospital within 30 days of discharge. In the United States, the Hospital Readmissions Reduction Program cuts Medicare payments to hospitals with too many readmissions, by up to 3% (Centers for Medicare & Medicaid Services, no date). Studies report a 30-day readmission rate of 14.4–22.7% for patients with diabetes, against 8.5–13.5% for all patients (Ostling et al., 2017).

This project supports one decision: which discharged diabetic patients should get follow-up care, such as a telephone call, a medication review or an early clinic visit. The users are discharge-planning and diabetes care teams with limited resources. The model supports the decision and does not replace clinical judgement.

The analytical objective is to predict at discharge whether a diabetic inpatient will have an early readmission, using the Diabetes 130-US Hospitals dataset (Clore et al., 2014). This is binary classification with a rare positive class. Technical success means beating a baseline that ignores the patient on average precision. Practical success means a contact list small enough to handle that still finds a useful share of early readmissions. The project follows CRISP-DM (Wirth and Hipp, 2000). Its contribution is a precision-targeted contact list and an honest test-set estimate of what that list achieves.

## 2. Background and Related Work

Strack et al. (2014) first used this dataset to study HbA1c measurement and early readmission. They kept only the first encounter of each patient, so rows are independent, and removed encounters that ended in death or hospice discharge. This left 69,984 encounters. The effect of HbA1c measurement depended on the primary diagnosis, so a model of this data should include diagnosis. They also dropped weight (97% missing) and payer code. This project applies the same cohort rules so that results are comparable. The final cohort has 69,987 patients, 3 more than Strack et al. (2014). I did not investigate the cause of the difference. Candidate causes are differences in the exact exclusion rules or in the dataset version, and the difference is 0.004% of the cohort.

Kansagara et al. (2011) reviewed 26 readmission risk models. Performance was mostly poor: c-statistics ranged from 0.55 to 0.83, and only six models exceeded 0.70. Few models used illness severity, functional status or social determinants, and this dataset lacks them too. Moderate discrimination is therefore expected.

Because early readmission is rare, accuracy is a poor measure: a model that always predicts "no early readmission" is right 91.0% of the time and finds no one. The evaluation uses average precision, ROC-AUC, and precision and recall in the highest-risk groups.

## 3. Data and Methodology

### 3.1 Data and quality

The data is the Diabetes 130-US Hospitals for Years 1999–2008 dataset from the UCI Machine Learning Repository, released under CC BY 4.0 and accessed on 6 November 2026 (Clore et al., 2014). It covers ten years of care at 130 US hospitals. One row is one inpatient encounter (a stay of 1–14 days with a diabetes diagnosis, laboratory tests and medications). The raw file has 101,766 encounters from 71,518 patients and 50 columns. It contains no names or direct identifiers.

Quality problems drove the preparation. The marker "?" stands for missing values: weight is missing in 96.9% of encounters, medical specialty in 49.1%, payer code in 39.6% and race in 2.2%. Examide and citoglipton have one value in every row. "None" in the lab columns means "not tested", not "normal". Some code fields hold unmapped values such as "NULL" and "Not Available". Encounters of the same patient are not independent: 16,773 patients have more than one encounter, up to 40. If one patient appears in both training and test data, the test results are too high.

The target is imbalanced. In the raw data 53.9% of encounters had no readmission, 34.9% a readmission after more than 30 days and 11.2% an early readmission. Most patients are old (67.3% are 60 or over), and 76.5% of encounters with a recorded race are Caucasian. Prior inpatient visits are the strongest visit feature known at discharge (Figure 1). The early-readmission rate rises from 8.1% with no prior inpatient visit to 28.7% with four or more (3.19 × the cohort average of 9.0%). Emergency visits show a smaller effect and outpatient visits almost none. This is an association, not a cause: sicker patients may both visit more and return sooner.

![Early-readmission rate by number of prior inpatient visits.](figures/rate_inpatient.png)

Figure 1. Early-readmission rate by number of prior inpatient visits (training data, average 9.0%).

### 3.2 Data preparation

Table 1 shows the cohort steps. The raw file was never changed; cleaned data was saved separately.

Table 1. Cohort construction

| Step | Rows removed | Rows left |
| --- | --- | --- |
| Raw encounters | – | 101,766 |
| Death or hospice discharge | 2,423 | 99,343 |
| Repeat stays of the same patient (keep first by `encounter_id`) | 29,353 | 69,990 |
| Unknown gender | 3 | 69,987 |

The early-readmission rate fell from 11.2% to 9.0% as repeat stays were removed. The file has no dates, so the lowest `encounter_id` stands in for the first stay. Weight and payer code were dropped. Medical specialty was kept, with missing values as `Unknown`, the ten most frequent specialties and `Other`. Thirteen drugs prescribed in under 1% of stays were merged into one `other_drugs` column, and eight drugs kept their own column. Identifiers and the target were excluded, and total encounters per patient was not allowed as an input because it holds future information.

The model uses 31 predictors: demographics, admission type, discharge disposition and admission source, utilisation counts (time in hospital, lab procedures, procedures, medications, outpatient, emergency and inpatient visits, number of diagnoses), medical specialty, three diagnosis codes, glucose and A1C results, the drug columns, `change` and `diabetesMed`. Missing values in categorical columns became a `Missing` category, and categorical columns were ordinal-encoded with at most 30 categories. Both steps sit inside the modelling pipeline, so they learn from training data only. Each patient has one row, so the split and cross-validation folds cannot share a patient. The full preparation log is in the notebook.

### 3.3 Modelling and evaluation design

The data was split 80/20 with stratification and seed 42 (55,989 training and 13,998 test patients, both with 8.98% positives). Baselines were dummy classifiers. The candidate models were logistic regression, a decision tree, a random forest, a linear SVM, HistGradientBoosting and a stacking ensemble. Cross-validation was stratified 5-fold with shuffling.

I chose HistGradientBoosting for the final list. It had the highest average precision (tied with stacking), handles categorical predictors natively and is cheaper than stacking. Its settings were learning rate 0.05, L2 regularisation 1.0, at most 15 leaf nodes, at least 50 samples per leaf, early stopping on average precision and no class weights, so scores can be read as probabilities. The category limit of 30 was the best value found in the model notebook. The test set compares models using ROC-AUC (to compare with Kansagara et al., 2011), average precision and recall in the top 10% and 20% of scores. Accuracy is not used.

The contact list uses a precision target. Training patients are scored by 5-fold out-of-fold predictions, so a model that did not see the patient scores each patient. For contact shares from 1% to 50% in steps of 0.5%, I measure the precision of the highest-risk patients and its one-sided 95% Wilson lower bound, which guards against small lucky groups. The threshold belongs to the largest share whose lower bound reaches the target, with all smaller shares also meeting it. It is then applied once to the test data. The 25% target is an illustrative choice a hospital would set from its follow-up capacity, and a sensitivity analysis covers 20%, 25%, 30% and 35%.

### 3.4 Race and gender as predictors

Race and gender stay among the predictors. Race is a social construct, and including it in a model that allocates resources can compromise equal opportunity (Basu, 2023; Sucharew, Shaughnessy and Shah, 2024). The evidence on dropping it is mixed. In a cardiovascular cohort, removing race did not change model performance (Ghosh et al., 2024). In low birthweight models, AUC was similar with and without race, but sensitivity and calibration were worse for Black individuals when race was excluded (Brown et al., 2025). In a colorectal cancer recurrence model, the race-neutral version had a higher false-negative rate for Hispanic patients than for non-Hispanic White patients (Khor et al., 2023). I keep both variables so the model does not underpredict risk for groups that differ from the majority. The model ranks patients for follow-up and must not be used to deny care. Because 76.5% of recorded race values are Caucasian, the model learns mostly from one group, so fairness should be checked in each group (Ladin et al., 2024; Khor et al., 2023). This paper does not report that check; it is listed as a limitation.

## 4. Results

Table 2 compares the models on the test data.

Table 2. Test-set performance (13,998 patients, 9.0% early readmission). The most-frequent dummy has 91.0% accuracy and zero recall.

| Model | ROC-AUC | Average precision | Recall top 10% | Recall top 20% |
| --- | --- | --- | --- | --- |
| HistGradientBoosting | 0.656 | 0.184 | 25.9% | 38.5% |
| Stacking | 0.660 | 0.184 | 25.8% | 38.3% |
| Random forest | 0.659 | 0.177 | 24.0% | 39.0% |
| Logistic regression | 0.652 | 0.169 | 23.7% | 36.9% |
| Linear SVM | 0.653 | 0.168 | 23.6% | 37.3% |
| Decision tree | 0.629 | 0.165 | 22.0% | 36.5% |
| Dummy (stratified) | 0.506 | 0.091 | 11.2% | 20.6% |
| Dummy (most frequent) | 0.500 | 0.090 | 10.2% | 20.8% |

Every real model beats the baselines. HistGradientBoosting roughly doubles the baseline average precision and finds 25.9% of early readmissions in its highest-risk 10% of patients, against about 10% for the dummies. The differences between the real models are small (average precision 0.165–0.184), and even logistic regression reaches 0.169. This suggests the limit comes from the information in the data, not the algorithm.

The final model's scores are close to probabilities. On the training out-of-fold scores, the mean predicted risk matches the observed rate in every decile, from 4.4% predicted and 4.1% observed in the lowest decile to 19.4% predicted and 20.1% observed in the highest. The model ranks patients correctly but does not separate them sharply.

Precision falls and recall rises as the list grows. At the chosen 25% target the threshold is 0.181 (Table 3, Figure 2).

Table 3. Test results for different precision targets (threshold chosen on training data only)

| Target precision | Threshold | Test contacted | Test precision | Test recall | Contacts per early readmission found |
| --- | --- | --- | --- | --- | --- |
| 20% | 0.146 | 1,166 | 25.0% | 23.2% | 4.0 |
| 25% (chosen) | 0.181 | 603 | 29.9% | 14.3% | 3.4 |
| 30% | 0.245 | 143 | 36.4% | 4.1% | 2.8 |
| 35% | not reached | – | – | – | – |

![Precision and list size by contact threshold.](figures/contact_threshold.png)

Figure 2. Precision and list size by contact threshold, with the chosen threshold of 0.181.

At 0.181 the model flags 603 test patients (4.3%). Of these, 29.9% have an early readmission, which is 3.3 times the base rate, and the list finds 14.3% of early readmissions (180 of 1,257). The 29.9% rests on 180 events, and its 95% interval is roughly 26–34%. Scoring all 69,987 patients with out-of-fold predictions flags 3,738 patients (5.3%) with 25.8% precision and 15.3% recall. That figure includes the rows used to choose the threshold, so Table 3 is the honest estimate.

## 5. Discussion and Evaluation

The technical criterion is met: every real model beats the baselines, and an AUC of 0.656 lies inside the 0.55–0.83 range of reviewed models, below the 0.70 that only six of 26 exceeded (Kansagara et al., 2011). This matches the expectation given the missing severity and social variables.

The practical criterion is partly met. A list of about 4% of patients is manageable, and 3.4 contacts find one early readmission. But recall of 14.3% means the list is a prioritisation tool, not a screening tool. Even the highest-risk decile has about a one-in-five rate, so most patients on any list will not be readmitted. The differences between the top models are probably within sampling noise on 14,000 test patients, so the paper does not claim one model is better. The scores show who is at higher risk and not that contact prevents readmission, so I make no causal claim. The 29.9% should not be expected to hold at another hospital or today.

## 6. Recommendations and Deployment

- Use the score to rank discharged diabetic patients for discharge-planning and diabetes care teams. Clinicians make the follow-up decision, and the model must not automate denial of care.
- Set the list size from team capacity. At threshold 0.181, about 4–5% of discharges are flagged. Other capacities move the threshold along the curve in Table 3.
- Monitor precision, recall and flag rate monthly against the 25% target, because the flag rate can drift even with a fixed threshold. Review the model when the target or patient group changes, when precision falls, or when coding practice changes.
- Run a pilot with a comparison group before claiming benefit.
- Protect the score file, which lists patient identifiers, with access control and a retention limit.

## 7. Limitations and Future Work

- Race and gender are predictors, and performance was not reported by subgroup. Discrimination, calibration and false-negative rates may differ between groups. Future work should add these checks.
- The data covers 1999–2008. Practice, coding and readmission rules have changed.
- The dataset lacks severity, functional status and social variables, and its 130 hospitals are not a random sample.
- Only first encounters are kept, so the model cannot use history for repeat patients.
- Results come from one 80/20 split. Calibration was checked on training data only. Future work can add bootstrap intervals, test-set calibration, a time-based split on newer data and a prospective pilot.

## 8. Conclusion

A HistGradientBoosting model can rank diabetic patients by risk of early readmission. A threshold chosen on training out-of-fold scores for a 25% precision target flagged 603 of 13,998 test patients, 29.9% of whom were readmitted early, 3.3 times the base rate. The list finds 14.3% of early readmissions, so it is a way to prioritise limited follow-up, not a screening tool. All tested algorithms performed within a narrow range, which points to the limits of the data. A hospital should validate the list on current data, check it by subgroup and pilot it with a comparison group before relying on it.


## References

Basu, A. (2023) 'Use of race in clinical algorithms', *Science Advances*, 9(21), eadd2704. doi: 10.1126/sciadv.add2704.

Brown, C.C. et al. (2025) 'Fairness in low birthweight predictive models: implications of excluding race/ethnicity'. Available at: https://pmc.ncbi.nlm.nih.gov/articles/PMC12304234/ (Accessed: 4 December 2026).

Centers for Medicare & Medicaid Services (no date) *Hospital Readmissions Reduction Program (HRRP)*. Available at: https://www.cms.gov/medicare/payment/prospective-payment-systems/acute-inpatient-pps/hospital-readmissions-reduction-program-hrrp (Accessed: 17 November 2026).

Clore, J. et al. (2014) *Diabetes 130-US Hospitals for Years 1999–2008*. UCI Machine Learning Repository. Available at: https://doi.org/10.24432/C5230J (Accessed: 17 November 2026).

Ghosh, A.K. et al. (2024) 'Risk prediction for atherosclerotic cardiovascular disease with and without race stratification', *JAMA Cardiology*, 9(1), pp. 55–62. doi: 10.1001/jamacardio.2023.4520.

Kansagara, D. et al. (2011) 'Risk prediction models for hospital readmission: a systematic review', *JAMA*, 306(15), pp. 1688–1698. doi: 10.1001/jama.2011.1515.

Khor, S. et al. (2023) 'Racial and ethnic bias in risk prediction models for colorectal cancer recurrence when race and ethnicity are omitted as predictors', *JAMA Network Open*, 6(6), e2318495. doi: 10.1001/jamanetworkopen.2023.18495.

Ladin, K. et al. (2024) 'Guidance for unbiased predictive information for healthcare decision-making and equity (GUIDE): considerations when race may be a prognostic factor', *npj Digital Medicine*, 7, article 290. doi: 10.1038/s41746-024-01245-y.

Ostling, S. et al. (2017) 'The relationship between diabetes mellitus and 30-day readmission rates', *Clinical Diabetes and Endocrinology*, 3, article 3. doi: 10.1186/s40842-016-0040-x.

Strack, B. et al. (2014) 'Impact of HbA1c measurement on hospital readmission rates: analysis of 70,000 clinical database patient records', *BioMed Research International*, 2014, article 781670. doi: 10.1155/2014/781670.

Sucharew, H., Shaughnessy, E. and Shah, S.S. (2024) 'Methodological progress note: how to handle race in research according to the research aim', *Journal of Hospital Medicine*, 19(3), pp. 206–208. doi: 10.1002/jhm.13294.

Wirth, R. and Hipp, J. (2000) 'CRISP-DM: towards a standard process model for data mining', in *Proceedings of the 4th International Conference on the Practical Applications of Knowledge Discovery and Data Mining*, Manchester, 11–13 April, pp. 29–39.
## Responsible AI Collaboration Statement

**Tools.** I used Perplexity (including Perplexity Computer) for code help, restructuring, editing and formatting, and the Consensus literature search tool for the race and gender references. I did not upload the data files. The dataset is public (CC BY 4.0) and has no direct identifiers.

**Tasks.** AI assisted me in four ways.
- Notebooks 1 to 10 in `NoteBooks/Models/`: AI helped write and revise the code. I ran all of it myself.
- Brief check and restructuring: on 4 December 2026 I asked an AI assistant to compare my repository with the assignment brief. It showed that I had misread the brief and had no single notebook covering the six CRISP-DM phases. I then asked Perplexity to split my final model notebook (`Paper/final_model/HistGradientBoostingThresholdModel.ipynb`) into the six phases and to add the markdown from my other notebooks.
- Final improvements: I asked Perplexity to review the notebook and report against the marking rubric. It drafted the preparation log with row counts, a model comparison table, a confusion matrix, bootstrap intervals and subgroup tables for the notebook, and a shorter version of the report. I tested, edited and kept these changes.
- Writing: AI helped me use consistent terms and shorter sentences, following the ASD-STE100 rules, and helped draft the section on race and gender from search results.

**Verification.** I restarted the kernel and ran the notebook from top to bottom. I compared the numbers in the report with `Results/model_results.csv`, `results.json` and the notebook output. I checked the cohort counts (101,766, 99,343, 69,990 and 69,987 rows) against `py/DataPrep/Data_Preparation.md`. I opened the sources I cite and checked each one.

**Rejected and corrected.**
- The literature text said the paper excluded race and gender. This was wrong, because the model uses both, so I corrected it.
- A draft gave the early-readmission rate as 11.2%. That is the raw-data rate. The cohort rate is 8.98%.
- A draft said the threshold covers 5.3% of training patients. The correct figure is 4.5%.
- Some references from the search tool were incomplete or had wrong details (for example a wrong author initial and year), so I corrected them.

**My own judgement.** I chose the research question, the CRISP-DM approach, the cohort rules, HistGradientBoosting, the 25% precision target and the threshold method. I decided to keep race and gender as predictors, to state that the list is a prioritisation tool and not a screening tool, and to recommend a pilot. I wrote the reflection myself.

**What I learned.** AI is fast at structure, checklists and boilerplate code. It can write code that runs but applies the wrong rule, and text that sounds certain without evidence. I found that it also reads a brief only as well as I describe it, and I misread this one myself. I learned to check every number, claim and reference against my own outputs.