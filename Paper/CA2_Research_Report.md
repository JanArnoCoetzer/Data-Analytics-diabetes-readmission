# Prioritising Follow-Up Care: Predicting 30-Day Readmission of Diabetic Patients from Hospital Encounter Data

Jan Arno Coetzer • T00206990 • Computing with Games Development

Data Analytics-49295 (DBMS71008) | Andrew Shields | 4 December 2026

GitHub repository: [https://github.com/JanArnoCoetzer/Data-Analytics-diabetes-readmission](https://github.com/JanArnoCoetzer/Data-Analytics-diabetes-readmission)

## Abstract

Early readmission harms patients and costs money. Diabetic patients have a higher risk. This project asks which diabetic patients should receive follow-up care after discharge, given limited discharge-planning resources. I used the Diabetes 130-US Hospitals dataset and followed CRISP-DM. I compared dummy baselines, logistic regression, a decision tree, a random forest, a linear SVM, HistGradientBoosting and stacking on an 80/20 split. Early readmission is rare (about 9.0%), so I judged the models by average precision and by recall in the highest-risk groups. HistGradientBoosting and stacking had the best average precision (0.184, against 0.09 for the baseline). Their ROC-AUC was about 0.66. I chose a threshold on training out-of-fold scores for a 25% precision target. On the test data, the threshold flagged 603 patients. Of these, 29.9% had an early readmission. The list found 14.3% of all early readmissions, at 3.4 contacts per early readmission found. The model gives moderate discrimination. It is suited to prioritising limited follow-up, not to screening. It cannot show that contact prevents readmission. The data lacks severity and social variables and dates from 1999–2008.

Keywords: hospital readmission, diabetes, risk prediction, gradient boosting, precision-targeted thresholding, CRISP-DM

## 1. Introduction and Business Context

An early readmission is a return to hospital within 30 days of discharge. It costs money and can harm the patient. In the United States, the Hospital Readmissions Reduction Program decreases Medicare payments to hospitals that have too many readmissions. The maximum decrease is 3% [1]. Patients with diabetes have a higher risk. Studies show a 30-day readmission rate of 14.4–22.7% for patients with diabetes and 8.5–13.5% for all patients [2].

This project supports one decision: which diabetic patients must get follow-up care after discharge. Examples of follow-up care are a telephone call, a medication review or an early clinic visit. The users are discharge-planning teams and diabetes care teams. These teams have limited resources. A model that sorts patients by risk helps the teams to give care to the patients with the highest risk. The model supports the decision. It does not replace clinical judgment.

The analytical objective is to predict, at discharge, if a diabetic inpatient will have an early readmission. The data is the Diabetes 130-US Hospitals dataset [3]. The task is binary classification, and the positive class is rare. For technical success, the model must have better recall and average precision than a majority-class baseline. For practical success, the model must flag a manageable number of patients. It must also find a useful part of the early readmissions.

The project uses the CRISP-DM process [4]. The contribution is a precision-targeted contact list. The contact list is the group of patients that the model flags for follow-up. It comes from a risk model and a threshold rule. A hospital can set the threshold from its follow-up capacity. The paper gives an honest test-set estimate of what the contact list achieves.

## 2. Background and Related Work

Strack et al. [5] first used this dataset. They examined if HbA1c measurement has an effect on early readmission. They kept only the first encounter of each patient, so that each row is independent. They also removed encounters that ended in death or discharge to a hospice. The result was 69,984 encounters.

In these encounters, the hospital measured HbA1c in only 18.4%. The relation between HbA1c measurement and early readmission changed with the primary diagnosis [5]. Thus, a model of this data must include the diagnosis. Strack et al. also removed weight (97% missing) and payer code. They kept medical specialty and added a "missing" value [5]. This project uses the same cohort rules, so that its results are comparable with the source study. The final cohort has 69,987 patients. [Explain the 3-row difference.]

Kansagara et al. [6] reviewed 26 readmission risk models. Most models had poor performance. The c-statistics were between 0.55 and 0.83, and only six studies had a value above 0.70. Few models used illness severity, functional status or social determinants of health [6]. This dataset also does not have these variables. Thus, the expected discrimination is moderate.

Early readmission is rare, so accuracy is not a good measure. A model that always predicts "no early readmission" has 91.0% accuracy on the test data. But it has zero recall, and it does not help the decision. Thus, the evaluation uses average precision, ROC-AUC, and precision and recall in the highest-risk groups.

## 3. Data and Methodology

### 3.1 Data Source and Scope

The data is the Diabetes 130-US Hospitals for Years 1999–2008 dataset from the UCI Machine Learning Repository [3]. Clore, Cios, DeShazo and Strack made the dataset. The CC BY 4.0 licence permits use with attribution. The data shows ten years of clinical care at 130 US hospitals.

Each row is one inpatient encounter. Each encounter agrees with five criteria [3]:

- an inpatient admission
- a diabetes diagnosis
- a stay of 1–14 days
- laboratory tests
- medications

The raw file has 101,766 encounters and 50 columns. The columns contain identifiers, demographics, admission data and counts of hospital use. They also contain three ICD-9 diagnosis codes, two laboratory results, 23 diabetes medications and the readmission outcome.

A second file, IDS_mapping.csv, gives the descriptions of the admission type, discharge disposition and admission source codes. The data has no names or other direct identifiers. Date of data access: 6 November 2026.

Source files: `Data-Analytics-diabetes-readmission/Data/DataMainTable/diabetic_data.csv`, `Data-Analytics-diabetes-readmission/Data/DataMainTable/IDS_mapping.csv` and `Data-Analytics-diabetes-readmission/Data/DataMainTable/Data_Dictionary_and_Mapping_Guide.md`

### 3.2 Data Understanding and Quality

The unit of analysis is important. The 101,766 encounters are from 71,518 patients. Of these patients, 16,773 have more than one encounter, with a maximum of 40. The encounters of one patient are not independent. If they are in the training data and in the test data, the evaluation results are too high. Figure 1 and Figure 2 show how the early-readmission rate changes with earlier encounters and with prior inpatient visits.

![Early-readmission rate by number of earlier encounters.](figures/rate_earlier_encounters.png)

Figure 1. Early-readmission rate by number of earlier encounters.

![Early-readmission rate by number of prior inpatient visits.](figures/rate_inpatient.png)

Figure 2. Early-readmission rate by number of prior inpatient visits.

Source: `Data-Analytics-diabetes-readmission/NoteBooks/VisitsVsReadmission.ipynb`; figures: `Data-Analytics-diabetes-readmission/Paper/figures/rate_earlier_encounters.png` and `Data-Analytics-diabetes-readmission/Paper/figures/rate_inpatient.png`

The dataset uses "?" for missing values. Weight is missing in 96.9% of encounters, medical specialty in 49.1%, payer code in 39.6% and race in 2.2%. The primary, secondary and tertiary diagnoses are missing in 21, 358 and 1,423 encounters. Three encounters have an unknown gender. Some ID codes are also missing values, for example "NULL", "Not Mapped" and "Not Available".

Laboratory tests are not frequent. In the raw data, the hospitals measured HbA1c in 16.7% of encounters and maximum glucose serum in 5.3%. This differs from the 18.4% in Section 2. The two figures describe different populations: all raw encounters and the Strack cohort. "None" means "not tested". It does not mean a normal result. Two medications, examide and citoglipton, have the same value in all rows.

The target is not balanced. In the raw data, 53.9% of encounters had no readmission. 34.9% had a readmission after more than 30 days. 11.2% had an early readmission. After the cohort rules, the early-readmission rate is 8.98% (6,285 of 69,987 patients). Most patients are old: 67.3% of raw encounters are for patients of 60 years or more. Of the encounters with a recorded race, 76.5% are Caucasian.

Data checks: `Data-Analytics-diabetes-readmission/NoteBooks/DataCheck.ipynb`

#### 3.2.1 Findings

- **Earlier encounters in the dataset (Figure 1):** the early-readmission rate increases from 9.0% (no earlier encounter) to 30.7% (5 or more earlier encounters). The average is 11.4%.
- **Inpatient visits in the year before (Figure 2):** patients with no inpatient visit have a rate of 8.1% (0.91 × the average of 9.0%). Patients with 4 or more inpatient visits have a rate of 28.7% (3.19 × the average). This is the strongest visit feature (chi-square = 500.1, Spearman rho = 0.083).
- **Emergency visits:** the rate increases from 8.7% to 22.0% for 4 or more visits. The effect is smaller than for inpatient visits (chi-square = 74.0).
- **Outpatient visits:** almost no effect. The rate stays between 8.8% and 10.5% in all groups.
- **Meaning for the model:** `number_inpatient` and `number_emergency` are strong candidate features. They are known at discharge, so they are permitted inputs. The total number of encounters in the dataset (Figure 1, earlier encounters) is not a permitted input. It contains information from the future.
- **Limitation:** this analysis shows an association, not a cause. Patients with many visits are possibly more ill. The illness can be the cause of both the visits and the early readmission.

### 3.3 Data Preparation

The preparation followed the cohort rules of Strack et al. [5]. Only the first encounter of each patient was kept. This removes the dependence between rows. Encounters that ended in death or discharge to a hospice were removed, because these patients cannot be readmitted. The result is 69,987 patients, one row each. [Give the count after each exclusion.]

Weight and payer code were dropped. Medical specialty was kept, and "?" was recoded as an explicit "Missing" category. The unmapped codes "NULL", "Not Mapped" and "Not Available" in the ID fields were treated as missing. Examide and citoglipton were removed because they have one value in every row. [State how race, the three unknown-gender rows and the missing diagnoses were handled.]

Laboratory results keep "not tested" separate from "Normal". Identifiers were excluded. The model uses 31 predictors in these groups:

- demographics: race, gender, age
- admission type, discharge disposition and admission source
- time in hospital, lab procedures, procedures, medications, outpatient visits, emergency visits, inpatient visits and number of diagnoses
- medical specialty
- three diagnosis codes
- maximum glucose serum and A1C
- eight individual diabetes drugs: metformin, repaglinide, glimepiride, glipizide, glyburide, pioglitazone, rosiglitazone and insulin
- an `other_drugs` summary, `change` and `diabetesMed`

[Explain how `other_drugs` and the diagnosis codes were built.]

The target is 1 for early readmission and 0 for ">30" or "NO". Categorical predictors are ordinal-encoded with at most 30 categories. The encoding is inside the modelling pipeline, so it is learned from training data only. Each patient has one row. Thus, the split and the cross-validation folds cannot place the same patient in training and test data.

Code and output: `Data-Analytics-diabetes-readmission/py/DataPrep/`, `Data-Analytics-diabetes-readmission/Data/cleaned_diabetic_data.csv` and `Data-Analytics-diabetes-readmission/Data/processed_diabetic_data.csv`

### 3.4 Modelling and Evaluation Design

The task is binary classification, with early readmission as the positive class. The data was split 80/20 (about 55,989 training and 13,998 test patients) with stratification and seed 42. [Confirm.] The baselines are dummy classifiers (stratified, most frequent, uniform). The candidate models are logistic regression, a decision tree, a random forest, a linear SVM, HistGradientBoosting and a stacking ensemble. [Add the tuning method used in notebooks 2–7.]

Shared code (split, cross-validation, encoding): `Data-Analytics-diabetes-readmission/py/Modelling/`. Model notebooks: `Data-Analytics-diabetes-readmission/NoteBooks/Models/1_Baseline.ipynb` to `7_Stacking.ipynb`.

HistGradientBoosting was selected for the final contact list. It had the highest average precision (tied with stacking). It handles categorical predictors natively. It is also simpler and cheaper than stacking. [Confirm reason.] Its settings are in Table 1. All random processes use seed 42. Cross-validation is stratified 5-fold with shuffling.

Table 1. Final HistGradientBoosting settings

| Setting                            | Value                                                                 |
| ---------------------------------- | --------------------------------------------------------------------- |
| Learning rate                      | 0.05                                                                  |
| L2 regularisation                  | 1.0                                                                   |
| Maximum leaf nodes                 | 15                                                                    |
| Minimum samples per leaf           | 50                                                                    |
| Maximum iterations                 | 500                                                                   |
| Early stopping                     | On, scored on average precision; validation fraction 10%; patience 30 |
| Class weights                      | None                                                                  |
| Ordinal encoder maximum categories | 30                                                                    |

`Data-Analytics-diabetes-readmission/Paper/final_model/model_parameters.json`

The held-out test set is used to compare the models. The measures are ROC-AUC (for comparison with the c-statistics in [6]) and average precision. They also include recall in the top 10% and top 20% of risk scores. Accuracy is not used, because the most-frequent dummy reaches 91.0%.

The contact list uses a precision target of 25%. Training patients are scored by 5-fold out-of-fold predictions. Thus, a model that did not see the patient scores each patient. The method has four steps:

1. Take contact shares from 1% to 50% in steps of 0.5%.
2. For each share, measure the precision of the highest-risk patients.
3. Calculate a one-sided 95% Wilson lower bound for each precision. This guards against small lucky groups.
4. Choose the largest share whose lower bound is at least the target. All smaller shares must also meet the target.

The threshold belongs to the chosen share. It is then applied once to the test set. A sensitivity analysis repeats the method for targets of 20%, 25%, 30% and 35%. [Justify 25% in terms of team capacity.]

Threshold code: `Data-Analytics-diabetes-readmission/NoteBooks/Models/9_ContactThreshold.ipynb`; saved threshold: `Data-Analytics-diabetes-readmission/Results/precision_threshold.json`

### 3.5 Race and Gender as Predictors

Race and gender are kept among the 31 predictors. This is a design choice with trade-offs, and the literature on it is split. The model is a ranking tool for prioritising follow-up. It is not a rule for denying care.

Race is a social construct and not a biological feature [7]. Race in a prognostic model that allocates resources can compromise equality of opportunity across races. The case for excluding race rests on a history of misuse [7], [8]. Guidance on race in prediction models asks authors to justify its inclusion [8].

The evidence on exclusion is mixed. Dropping race cost little in a cardiovascular risk cohort and in a low-birthweight model [9], [10]. Other work found that race-unaware models can be less accurate for minority groups, because average rates reflect the majority [11]. In a colorectal cancer recurrence model, the race-neutral version had a false-negative rate of 12.0% for Hispanic patients. The rate was 3.1% for non-Hispanic White patients [12]. Low-birthweight models without race underpredicted risk for Black individuals [10].

This paper keeps race and gender, so that the model does not underpredict risk for groups that differ from the majority. The paper reports the consequences as a limitation (Section 7). Race is missing in 2.2% of encounters. Of the encounters with a recorded race, 76.5% are Caucasian (Section 3.2). Thus, the model learns mostly from one group.

Fairness should be evaluated whether or not race is included. The evaluation checks discrimination and calibration in each racial group [8], [12]. This paper does not do that check.

## 4. Results

Table 2 compares all models on the test data. Figure 3 and Figure 4 show recall in the highest-risk groups and the precision-recall curves. Table 3 shows calibration. Table 4 and Figure 5 report the contact list for different precision targets.

Table 2. Test-set performance of the candidate models and baselines (about 13,998 patients, 9.0% early readmission). The most-frequent dummy has 91.0% accuracy and zero recall.

| Model                 | ROC-AUC | Average precision | Recall top 10% | Recall top 20% |
| --------------------- | ------- | ----------------- | -------------- | -------------- |
| HistGradientBoosting  | 0.656   | 0.184             | 25.9%          | 38.5%          |
| Stacking              | 0.660   | 0.184             | 25.8%          | 38.3%          |
| Random forest         | 0.659   | 0.177             | 24.0%          | 39.0%          |
| Logistic regression   | 0.652   | 0.169             | 23.7%          | 36.9%          |
| Linear SVM            | 0.653   | 0.168             | 23.6%          | 37.3%          |
| Decision tree         | 0.629   | 0.165             | 22.0%          | 36.5%          |
| Dummy (stratified)    | 0.506   | 0.091             | 11.2%          | 20.6%          |
| Dummy (most frequent) | 0.500   | 0.090             | 10.2%          | 20.8%          |

`Data-Analytics-diabetes-readmission/Results/model_results.csv` (comparison: `Data-Analytics-diabetes-readmission/NoteBooks/Models/8_Comparison.ipynb`; per-model scores: `Data-Analytics-diabetes-readmission/Results/scores_*.csv`)

The baselines have an average precision of about 0.09, which equals the early-readmission rate. HistGradientBoosting and stacking reach the highest value, 0.184, about twice the baseline. HistGradientBoosting finds 25.9% of early readmissions in its highest-risk 10% of patients. The dummies find about 10%. In its highest-risk 20%, HistGradientBoosting finds 38.5%, against about 21% for the dummies.

The differences between the real models are small. Average precision ranges from 0.165 to 0.184, and ROC-AUC from 0.629 to 0.660. Even logistic regression reaches 0.169. This suggests that the limit comes from the information in the data and not from the algorithm.

![Recall of early readmissions in the highest-risk patients for each model.](figures/recall_top_k.png)

Figure 3. Recall of early readmissions in the highest-risk patients for each model on the test data.

Source: `Data-Analytics-diabetes-readmission/Paper/figures/recall_top_k.png`

![Precision-recall curves of the candidate models on the test data.](figures/pr_curves.png)

Figure 4. Precision-recall curves of the candidate models on the test data.

Source: `Data-Analytics-diabetes-readmission/Paper/figures/pr_curves.png`

The scores of the final model can be read as probabilities. Table 3 groups the training out-of-fold scores into ten equal groups. The mean predicted risk is close to the observed rate in every group. The lowest group has 4.4% predicted and 4.1% observed. The highest group has 19.4% predicted and 20.1% observed. Observed risk rises from 4.1% to 20.1%. Thus, the model ranks patients correctly but does not separate them sharply.

Table 3. Calibration of out-of-fold scores on the training data

| Decile       | Mean score | Observed rate | Patients |
| ------------ | ---------- | ------------- | -------- |
| 1 (lowest)   | 0.044      | 0.041         | 5,599    |
| 2            | 0.053      | 0.044         | 5,599    |
| 3            | 0.060      | 0.059         | 5,599    |
| 4            | 0.066      | 0.063         | 5,600    |
| 5            | 0.073      | 0.070         | 5,598    |
| 6            | 0.082      | 0.087         | 5,598    |
| 7            | 0.092      | 0.093         | 5,599    |
| 8            | 0.107      | 0.107         | 5,599    |
| 9            | 0.127      | 0.131         | 5,599    |
| 10 (highest) | 0.194      | 0.201         | 5,599    |

`Data-Analytics-diabetes-readmission/Results/calibration_deciles.csv`

Precision falls and recall rises as the contact list grows. On the training out-of-fold scores, the top 1% of patients have 38.2% precision, 4.3 times the average rate. If the contact list holds 30% of patients, it finds 48.9% of early readmissions. But precision drops to 14.6%, and 6.8 contacts are needed per early readmission found. The same thresholds on the test data give similar or slightly higher precision. For example, at threshold 0.175 the test list has 678 patients, with 28.2% precision and 15.2% recall.

Table 4. Test-set results for different precision targets (threshold chosen on training data only)

| Target precision | Threshold   | Share of training data | Test contacted | Test precision | Test recall | Contacts per early readmission found |
| ---------------- | ----------- | ---------------------- | -------------- | -------------- | ----------- | ------------------------------------ |
| 20%              | 0.146       | 9.0%                   | 1,166          | 25.0%          | 23.2%       | 4.0                                  |
| 25% (chosen)     | 0.181       | 4.5%                   | 603            | 29.9%          | 14.3%       | 3.4                                  |
| 30%              | 0.245       | 1.5%                   | 143            | 36.4%          | 4.1%        | 2.8                                  |
| 35%              | not reached | –                      | –              | –              | –           | –                                    |

`Data-Analytics-diabetes-readmission/Results/sensitivity_targets.csv`

At the 25% target, the threshold of 0.181 flags 603 test patients (4.3%). Of these, 29.9% have an early readmission. This is 3.3 times the base rate of about 9.0%. The contact list finds 14.3% of early readmissions. It needs 3.4 contacts per early readmission found.

A looser 20% target nearly doubles the contact list (1,166 patients). It finds 23.2% of early readmissions, at 25.0% precision. A 30% target shrinks the contact list to 143 patients and finds 4.1%. A 35% target cannot be reached. The 29.9% precision rests on about 180 early readmissions found. Its 95% interval is roughly 26–34%.

![Precision and list size by contact threshold.](figures/contact_threshold.png)

Figure 5. Precision and list size by contact threshold, with the chosen threshold of 0.181.

Source: `Data-Analytics-diabetes-readmission/Paper/figures/contact_threshold.png` (from `Data-Analytics-diabetes-readmission/NoteBooks/Models/9_ContactThreshold.ipynb`)

As an operational output, the final model scored all 69,987 patients with out-of-fold predictions. The same threshold flags 3,738 patients (5.3%), and 964 of them (25.8%) have an early readmission. The contact list finds 15.3% of the 6,285 early readmissions. This is 2.9 times the base rate of 8.98%, at 3.9 contacts per early readmission found. This figure includes the training rows used to choose the threshold. Thus, Table 4 is the honest estimate.

Code and output: `Data-Analytics-diabetes-readmission/NoteBooks/Models/10_HistGradientBoostingThreshold.ipynb`, `Data-Analytics-diabetes-readmission/Results/HistGradientBoostingThresholdDecision.csv` and `Data-Analytics-diabetes-readmission/Paper/final_model/results.json`

## 5. Discussion and Evaluation

The technical criterion is met. Every real model beats the baselines. HistGradientBoosting roughly doubles average precision (0.184 against 0.09). An AUC of 0.656 is inside the 0.55–0.83 range of the models reviewed by Kansagara et al. It is below the 0.70 that only six of their 26 studies exceeded [6]. This agrees with the expectation of moderate discrimination, given the missing severity and social variables.

The practical criterion is partly met. A contact list of about 4% of patients is manageable. The list needs about 3.4 contacts per early readmission found. But recall of 14.3% means the list is a prioritisation tool and not a screening tool. Even the highest-risk decile has a one-in-five early-readmission rate. Thus, most patients on any contact list will not have an early readmission. The calibration supports reading scores as risk estimates, but it was checked on training data only.

The differences between the top models are probably within sampling noise on a test set of about 14,000 patients. Thus, the paper does not claim that one model is better. The scores show who is at higher risk. They do not show that contact prevents an early readmission, so no causal claim is made. The 29.9% precision should not be expected to hold at another hospital or today.

## 6. Recommendations and Deployment Considerations

- Use the risk score to rank discharged diabetic patients for the discharge-planning and diabetes care teams. Clinicians make the final follow-up decision.
- Set the size of the contact list from the team's capacity. At threshold 0.181, about 4–5% of discharges are flagged, and about 3–4 contacts find one early readmission. A different capacity moves the threshold along the curve in Table 4. The final model package is in `Data-Analytics-diabetes-readmission/Paper/final_model/`.
- Monitor monthly precision, recall and the flag rate against the 25% target. The flag rate can move even when the threshold is fixed, so track it.
- Review the model and reset the threshold when the target or the patient group changes. Do the same when precision falls below the target or when coding practice changes.
- Run a pilot with a comparison group before claiming benefit. The model cannot show that contact prevents early readmission.

## 7. Limitations and Future Work

- Race and gender are used as predictors, and performance was not checked by racial or gender subgroup. Discrimination, calibration and false-negative rates may differ between groups. The data is 76.5% Caucasian among encounters with a recorded race. Studies also apply fairness metrics in clinical prediction inconsistently.
- The data covers 1999–2008. Practice, coding and readmission rules have changed since.
- The dataset lacks severity, functional status and social variables, which limits discrimination [6].
- Only the first encounter per patient is kept. Thus, the model cannot use prior-admission history for repeat patients. The 130 hospitals are not a random sample.
- Results come from one 80/20 split. The test precision rests on about 180 early readmissions found. The calibration check was done on training data only. Future work can add bootstrap intervals, test-set calibration and subgroup checks.
- Future work can validate on newer data with a time-based split. It can also run a prospective pilot of the contact list.

## 8. Conclusion

A HistGradientBoosting model can rank diabetic patients by risk of early readmission. I chose a threshold on training data for a 25% precision target. On the test data, the contact list flags 603 patients. Of these, 29.9% have an early readmission (3.3 times the base rate). The list finds 14.3% of early readmissions, at 3.4 contacts per early readmission found. The objectives are met for prioritising limited follow-up, but not for screening. The main limitations are the missing severity and social variables and the age of the data. The scores do not show that contact prevents early readmission. Thus, a pilot should come before wider use.

## Responsible AI Collaboration Statement

I made the analysis and design decisions myself. I Perplexity Computer to assist for code, editing and formatting; a literature-search tool called Consensus for the race and gender literature.

**Tasks.** I used AI for these tasks:
- Assisting with writing and revising the model notebooks 1 to 10 in `NoteBooks/Models/`
- converting the markdown paper to a PDF with a script for consensus to check for litriture errors and validating references
- drafting Section 3.5 on race and gender, from literature search results
- rewriting the text for consistent terms, shorter sentences and a list for the 31 predictors, following the ASD-STE100 writing rules

**Model code.** AI heavily assisted notebooks 1 to 10. The final notebook, `HistGradientBoostingThresholdModel.ipynb` in `Paper/final_model/`, is 100% my own work. I wrote it myself, using the earlier notebooks as influence and structure. I ran all code myself. The final model's results, such as the contact list, come from that notebook.

**Verification.** I checked each AI output against my project. The literature text said the paper excluded race and gender. That was wrong, because the model uses both as predictors (Section 3.3). I kept them in the model. I also checked that the file paths match my repository folders. I compared the numbers in the paper with my tables and notebook outputs. 

**Rejected and corrected.** I made these corrections during drafting:
- The early-readmission rate is 8.98% in the cohort, not 11.2% .
- The threshold of 0.181 covers 4.5% of training patients, not 5.3%.
- I left the precision, recall and accuracy columns out of the model table, because their cutoff was unclear.

**My own judgement.** I chose the research question, the CRISP-DM approach and the cohort rules. I chose HistGradientBoosting, the 25% precision target and the threshold method. I decided to keep race and gender as predictors and to report that I did not check subgroup performance.

**Limits.** AI wrote part of the code that produced the model comparison results. I did not use AI to invent data. The references [7]–[12] came from search results.

## References
[1] Centers for Medicare & Medicaid Services, "Hospital Readmissions Reduction Program (HRRP)." [Online]. Available: [https://www.cms.gov/medicare/payment/prospective-payment-systems/acute-inpatient-pps/hospital-readmissions-reduction-program-hrrp](https://www.cms.gov/medicare/payment/prospective-payment-systems/acute-inpatient-pps/hospital-readmissions-reduction-program-hrrp). [Accessed: Nov. 17, 2026].

[2] S. Ostling, J. Wyckoff, S. L. Ciarkowski, C.-W. Pai, H. M. Choe, V. Bahl, and R. Gianchandani, "The relationship between diabetes mellitus and 30-day readmission rates," Clinical Diabetes and Endocrinology, vol. 3, Art. no. 3, 2017, doi: 10.1186/s40842-016-0040-x.

[3] J. Clore, K. Cios, J. DeShazo, and B. Strack, "Diabetes 130-US Hospitals for Years 1999–2008," UCI Machine Learning Repository, 2014. [Online]. Available: [https://doi.org/10.24432/C5230J](https://doi.org/10.24432/C5230J). [Accessed: Nov. 17, 2026].

[4] R. Wirth and J. Hipp, "CRISP-DM: Towards a standard process model for data mining," in Proc. 4th Int. Conf. Practical Applications of Knowledge Discovery and Data Mining, 2000, pp. 29–39.

[5] B. Strack, J. P. DeShazo, C. Gennings, J. L. Olmo, S. Ventura, K. J. Cios, and J. N. Clore, "Impact of HbA1c measurement on hospital readmission rates: Analysis of 70,000 clinical database patient records," BioMed Research International, vol. 2014, Art. no. 781670, 2014, doi: 10.1155/2014/781670.

[6] D. Kansagara, H. Englander, A. Salanitro, D. Kagen, C. Theobald, M. Freeman, and S. Kripalani, "Risk prediction models for hospital readmission: A systematic review," JAMA, vol. 306, no. 15, pp. 1688–1698, 2011, doi: 10.1001/jama.2011.1515.

[7] S. Basu, "Use of race in clinical algorithms," 2023. [Complete journal, volume and DOI.]

[8] H. Sucharew et al., "Methodological progress note: How to handle race in ...," 2024. [Complete title, journal and DOI.]

[9] S. Ghosh et al., "Risk prediction for atherosclerotic cardiovascular disease ..." (REGARDS cohort), 2023. [Complete title, journal and DOI.]

[10] Brown et al., "Fairness in low birthweight predictive models," 2025. [Complete authors, journal and DOI.]

[11] Ladin et al., "Guidance for unbiased predictive information for healthcare decision-making and equity (GUIDE)," 2024. [Complete title, journal and DOI.]

[12] Khor et al., "Racial and ethnic bias in risk prediction models for colorectal cancer recurrence," 2023. [Complete title, journal and DOI.]