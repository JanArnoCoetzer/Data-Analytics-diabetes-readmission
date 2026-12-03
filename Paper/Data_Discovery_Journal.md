# Why use Dummy Baseline in Data Analytics

As i was prepairing the data i wanted to learn more about data analytics and did some researched and asked Ai for standard techniques and best practices, One of the best practices used is called a dummy baseline perplexity recommended, I did some reasearch and this is what i found:

A dummy baseline is a deliberately naive predictor, such as always guessing the most common class or the average value. It sets the minimum score a real model has to beat.

- **Benchmark:** It gives your model's score something to be measured against. "DummyClassifier makes predictions that ignore the input features. This classifier serves as a simple baseline to compare against other more complex classifiers." (scikit-learn, 2026)
- **Imbalanced data:** If 90% of cases are one class, always guessing that class already scores 90% accuracy. Your model must beat that figure (Stack Overflow, 2015).
- **Reality check:** "The dummy classifier helps us understand if our sophisticated models are actually learning useful patterns or just guessing." (Towards Data Science, 2024)

the ipynb can be found at `NoteBooks/DummyClassifier.ipynb`

## References

- scikit-learn (2026) *DummyClassifier – scikit-learn 1.9.1 documentation*. Available at: https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html (Accessed: 3 December 2026).
- Stack Overflow (2015) *What is the theoretical foundation for scikit-learn dummy classifier?*. Available at: https://stackoverflow.com/questions/29441943/what-is-the-theorical-foundation-for-scikit-learn-dummy-classifier (Accessed: 3 December 2026).
- Towards Data Science (2024) *Dummy Classifier, Explained: A Visual Guide with Code Examples for Beginners*. Available at: https://towardsdatascience.com/dummy-classifier-explained-a-visual-guide-with-code-examples-for-beginners-009ff95fc86e/ (Accessed: 3 December 2026).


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

### References

- DataCamp (2019) *Scikit-learn SVM tutorial with Python (support vector machines)*. Available at: https://www.datacamp.com/tutorial/svm-classification-scikit-learn-python (Accessed: 3 December 2026).
- GeeksforGeeks (2024) *Difference between random forest and decision tree*. Available at: https://www.geeksforgeeks.org/machine-learning/difference-between-random-forest-and-decision-tree/ (Accessed: 3 December 2026).
- GeeksforGeeks (2024b) *Understanding scikit-learn's SVC: decision function and predict*. Available at: https://www.geeksforgeeks.org/machine-learning/understanding-scikit-learns-svc-decision-function-and-predict/ (Accessed: 3 December 2026).
- scikit-learn (2026a) *1.4. Support vector machines – scikit-learn 1.9.1 documentation*. Available at: https://scikit-learn.org/stable/modules/svm.html (Accessed: 3 December 2026).
- scikit-learn (2026b) *1.11. Ensembles: gradient boosting, random forests, bagging, voting, stacking – scikit-learn 1.9.1 documentation*. Available at: https://scikit-learn.org/stable/modules/ensemble.html (Accessed: 3 December 2026).
- scikit-learn (2026c) *DummyClassifier – scikit-learn 1.9.1 documentation*. Available at: https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html (Accessed: 3 December 2026).
- Towards Data Science (2020) *Decision tree and random forest – explained*. Available at: https://towardsdatascience.com/decision-tree-and-random-forest-explained-8d20ddabc9dd/ (Accessed: 3 December 2026).

# Stacking 

i went through the Scores of each model and found that to me it looked a bit better than guessing, so i thought if i can create a model that can predict from the resaults and after researching i found a technique called stacking using the scores from Liniear regression HistGradiient, and SVM to see if probabilities could be improves taking difrent models scores together