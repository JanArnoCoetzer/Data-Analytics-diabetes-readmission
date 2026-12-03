## Do repeat hospital visits increase readmission?

**Question:** Do patients with more hospital visits have a higher 30-day readmission rate? This came from my experience in emergency medicine, where frequent attenders often return.

**What I did** (`NoteBooks/VisitsVsReadmission.ipynb`)
- **Part A:** used all 99,343 raw encounters (69,990 patients) after removing death and hospice discharges. I counted the earlier encounters of each patient. The average rate here is 11.4%.
- **Part B:** used the cleaned training data (55,989 rows, average rate 9.0%). I used the visit counts from the year before the encounter: `number_inpatient`, `number_emergency` and `number_outpatient`. The notebook uses the same 80/20 split as `DataCheck.ipynb`, and only the training part.
- I tested each pattern with a chi-square test and a Spearman correlation. With this many rows, small effects get small p-values, so I rely on the ratio to the average rate.

**Result**

| Measure | Lowest group | Highest group |
|---|---|---|
| Earlier encounters (Part A) | 9.0% (none) | 30.7% (5 or more), 2.7 × average |
| Inpatient visits, year before (Part B) | 8.1% (0) | 28.7% (4 or more), 3.2 × average |
| Emergency visits, year before (Part B) | 8.7% (0) | 22.0% (4 or more), 2.5 × average |
| Outpatient visits, year before (Part B) | 8.8% (0) | about 10% in all other groups |

- Only 23.3% of patients have more than one encounter, but they have 79.8% of all 30-day readmissions.
- Inpatient visits are the strongest visit feature (chi-square 500.1, Spearman rho 0.083). Emergency visits are weaker (chi-square 74.0). Outpatient visits have almost no effect.

**What I learned**
- My observation from emergency medicine holds in this data: prior inpatient and emergency visits go with a higher readmission rate.
- The total number of encounters must not be a model feature. A later encounter can be the readmission, so the count contains information from the future. It also makes the effect look larger than it is: patients with one encounter can only be readmitted outside the dataset.
- I assumed that a higher `encounter_id` means a later encounter. The dataset documentation does not say this directly, so this is a limitation.
- This is an association, not a cause. Sicker patients may cause both the visits and the readmission.

# Why use Dummy Baseline in Data Analytics

As i was prepairing the data i wanted to learn more about data analytics and did some researched and asked Ai for standard techniques and best practices, One of the best practices used is called a dummy baseline perplexity recommended, I did some reasearch and this is what i found:

A dummy baseline is a deliberately naive predictor, such as always guessing the most common class or the average value. It sets the minimum score a real model has to beat.

- **Benchmark:** It gives your model's score something to be measured against. "DummyClassifier makes predictions that ignore the input features. This classifier serves as a simple baseline to compare against other more complex classifiers." (scikit-learn, 2026)
- **Imbalanced data:** If 90% of cases are one class, always guessing that class already scores 90% accuracy. Your model must beat that figure (Stack Overflow, 2015).
- **Reality check:** "The dummy classifier helps us understand if our sophisticated models are actually learning useful patterns or just guessing." (Towards Data Science, 2024)

the ipynb can be found at `NoteBooks/DummyClassifier.ipynb`


## Models Exploration

My lecturer Andrew Shields advised looking at four models: logistic regression, decision tree, random forest and SVM. An AI tool also recommended HistGradientBoosting. I will compare each against the dummy baseline (`DummyClassifier`) using the same train/test split or cross-validation.

### Model summary

| Model | What it does | Strength | Weakness |
|---|---|---|---|
| Logistic regression | Passes a weighted sum of features through a sigmoid to give a probability | Simple, fast and easy to interpret | Limited to linear relationships |
| Decision tree | Asks a sequence of questions to partition the data (Towards Data Science, 2020) | Highly interpretable (GeeksforGeeks, 2024) | More prone to overfitting, especially when deep (GeeksforGeeks, 2024) |
| Random forest | An ensemble of many trees built by bagging, using a majority vote for classification (Towards Data Science, 2020) | Reduces overfitting, and is usually more accurate than a single tree (Towards Data Science, 2020) | Less interpretable and slower (GeeksforGeeks, 2024) |
| SVM | Builds a hyperplane that separates classes with the largest margin (DataCamp, 2019) | Supports non-linear boundaries through kernels such as RBF (GeeksforGeeks, 2024b) | Compute and storage needs "increase rapidly with the number of training vectors" (scikit-learn, 2026a) |
| HistGradientBoosting | Boosted decision trees that bin features into histograms (scikit-learn, 2026b) | Much faster than standard gradient boosting for large datasets, with native support for missing values (scikit-learn, 2026b) | Less interpretable, with more hyperparameters to tune |

### Notes

- Trees and forests need no scaling or normalisation (Towards Data Science, 2020).
- SVM and logistic regression usually need scaling, so use a `Pipeline` with `StandardScaler`.
- scikit-learn says its histogram-based estimators can be "orders of magnitude faster" than `GradientBoostingClassifier` once there are tens of thousands of samples (scikit-learn, 2026b).
- Baseline first: every model must beat the `DummyClassifier` (scikit-learn, 2026c).


# Stacking

After looking at the scores of each model, they looked only a little better than guessing. I wondered if combining the scores of different models would give better probabilities. After some research I found a technique called stacking. In stacking, several base models make predictions, and a second model (the meta-model) learns how to combine them (scikit-learn, 2026a).

## Method

- **Base models:** logistic regression and HistGradientBoosting, with the best settings from notebooks 2 and 6.
- **Models not used:** the linear SVM, because its test scores have a Spearman correlation of 0.997 with logistic regression, so it adds almost no new information. Random forest is not used either.
- **Meta-model:** a logistic regression that takes the two predicted probabilities as input.
- **Avoiding leakage:** the meta-model learns only from out-of-fold predictions on the training data. `StackingClassifier` makes these with cross-validation. scikit-learn warns that training the stack on predictions the models made for their own training data has a very high risk of overfitting (scikit-learn, 2026b). I did not train on the saved `scores_*.csv` files, because they are test-set predictions.
- **Test data:** used once, for the final result.

## Result

| Model | Average precision | ROC-AUC | Recall top 10% | Recall top 20% |
|---|---|---|---|---|
| HistGradientBoosting | 0.184 | 0.656 | 0.259 | 0.385 |
| Stacking | 0.184 | 0.660 | 0.258 | 0.383 |

A bootstrap of the test set gives a difference in average precision of -0.0004 (stacking minus HistGradientBoosting). The 95% interval is -0.0050 to +0.0042, and stacking is better in 42% of the resamples. The interval contains 0, so the two models cannot be separated.

## Finding

Stacking did not improve on HistGradientBoosting. Stacking has a higher accuracy (0.668 against 0.645), but this comes from the threshold. The metrics that do not use a threshold are equal. A likely reason is that the base models are too similar: the test scores of logistic regression and HistGradientBoosting have a Spearman correlation of 0.81, and stacking helps most when the errors of the base models are only partly correlated (scikit-learn, 2026b). The extra complexity is not worth it, so HistGradientBoosting stays the best model.

## References

- scikit-learn (2026) *DummyClassifier – scikit-learn 1.9.1 documentation*. Available at: https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html (Accessed: 3 December 2026).
- Stack Overflow (2015) *What is the theoretical foundation for scikit-learn dummy classifier?*. Available at: https://stackoverflow.com/questions/29441943/what-is-the-theorical-foundation-for-scikit-learn-dummy-classifier (Accessed: 3 December 2026).
- Towards Data Science (2024) *Dummy Classifier, Explained: A Visual Guide with Code Examples for Beginners*. Available at: https://towardsdatascience.com/dummy-classifier-explained-a-visual-guide-with-code-examples-for-beginners-009ff95fc86e/ (Accessed: 3 December 2026).
- DataCamp (2019) *Scikit-learn SVM tutorial with Python (support vector machines)*. Available at: https://www.datacamp.com/tutorial/svm-classification-scikit-learn-python (Accessed: 3 December 2026).
- GeeksforGeeks (2024) *Difference between random forest and decision tree*. Available at: https://www.geeksforgeeks.org/machine-learning/difference-between-random-forest-and-decision-tree/ (Accessed: 3 December 2026).
- GeeksforGeeks (2024b) *Understanding scikit-learn's SVC: decision function and predict*. Available at: https://www.geeksforgeeks.org/machine-learning/understanding-scikit-learns-svc-decision-function-and-predict/ (Accessed: 3 December 2026).
- scikit-learn (2026a) *1.4. Support vector machines – scikit-learn 1.9.1 documentation*. Available at: https://scikit-learn.org/stable/modules/svm.html (Accessed: 3 December 2026).
- scikit-learn (2026b) *1.11. Ensembles: gradient boosting, random forests, bagging, voting, stacking – scikit-learn 1.9.1 documentation*. Available at: https://scikit-learn.org/stable/modules/ensemble.html (Accessed: 3 December 2026).
- scikit-learn (2026c) *DummyClassifier – scikit-learn 1.9.1 documentation*. Available at: https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html (Accessed: 3 December 2026).
- Towards Data Science (2020) *Decision tree and random forest – explained*. Available at: https://towardsdatascience.com/decision-tree-and-random-forest-explained-8d20ddabc9dd/ (Accessed: 3 December 2026).
- scikit-learn (2026a) *StackingClassifier – scikit-learn 1.9.1 documentation*. Available at: [https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.StackingClassifier.html](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.StackingClassifier.html) (Accessed: 3 December 2026).
- scikit-learn (2026b) *Combine predictors using stacking*. Available at: [https://scikit-learn.org/stable/auto_examples/ensemble/plot_stack_predictors.html](https://scikit-learn.org/stable/auto_examples/ensemble/plot_stack_predictors.html) (Accessed: 3 December 2026).