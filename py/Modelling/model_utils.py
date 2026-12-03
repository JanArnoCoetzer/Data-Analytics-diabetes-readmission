"""Shared code for the model notebooks.

All model notebooks use this module. Thus, all models use the same data,
the same split, the same preprocessing and the same metrics.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import (accuracy_score, average_precision_score, f1_score,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parents[2]
CLEAN_PATH = ROOT / "Data/cleaned_diabetic_data.csv"
RESULTS_DIR = ROOT / "Results"
RESULTS_PATH = RESULTS_DIR / "model_results.csv"
SEED = 42
CV = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

ID_COLS = ["encounter_id", "patient_nbr"]
TARGET_COLS = ["readmitted", "readmitted_30d"]


def load_split():
    """Load the cleaned data and make the 80/20 stratified split."""
    df = pd.read_csv(CLEAN_PATH, dtype={"diag_1": str, "diag_2": str, "diag_3": str})
    df["readmitted_30d"] = (df["readmitted"] == "<30").astype(int)
    X = df.drop(columns=ID_COLS + TARGET_COLS)
    y = df["readmitted_30d"]
    return train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)


def make_preprocessor(X, scale=True):
    """Impute and scale numeric columns. Impute and one-hot encode categorical columns."""
    num_cols = X.select_dtypes(include="number").columns.tolist()
    cat_cols = X.select_dtypes(exclude="number").columns.tolist()
    num_steps = [("impute", SimpleImputer(strategy="median"))]
    if scale:
        num_steps.append(("scale", StandardScaler()))
    cat_steps = [("impute", SimpleImputer(strategy="constant", fill_value="Missing")),
                 ("onehot", OneHotEncoder(handle_unknown="infrequent_if_exist",
                                          min_frequency=50, sparse_output=True))]
    return ColumnTransformer([("num", Pipeline(num_steps), num_cols),
                              ("cat", Pipeline(cat_steps), cat_cols)])


def recall_at_top(y_true, scores, share):
    """Share of all readmissions found in the top `share` of risk scores."""
    y_true = np.asarray(y_true)
    k = int(np.ceil(len(scores) * share))
    top = np.argsort(-np.asarray(scores), kind="stable")[:k]
    return y_true[top].sum() / y_true.sum()


def evaluate(name, model, X_eval, y_eval, threshold=0.5):
    """Return one row of metrics for a fitted model."""
    scores = model.predict_proba(X_eval)[:, 1]
    pred = (scores >= threshold).astype(int)
    return {
        "model": name,
        "accuracy": accuracy_score(y_eval, pred),
        "precision": precision_score(y_eval, pred, zero_division=0),
        "recall": recall_score(y_eval, pred),
        "f1": f1_score(y_eval, pred, zero_division=0),
        "roc_auc": roc_auc_score(y_eval, scores),
        "avg_precision": average_precision_score(y_eval, scores),
        "recall_top10%": recall_at_top(y_eval, scores, 0.10),
        "recall_top20%": recall_at_top(y_eval, scores, 0.20),
    }


def save_results(rows, model, X_test, y_test):
    """Add or replace the result rows in Results/model_results.csv.
    Also save the test scores of `model` for the comparison notebook."""
    RESULTS_DIR.mkdir(exist_ok=True)
    new = pd.DataFrame(rows).set_index("model")
    if RESULTS_PATH.exists():
        old = pd.read_csv(RESULTS_PATH, index_col="model")
        new = pd.concat([old.drop(index=new.index, errors="ignore"), new])
    new.round(4).to_csv(RESULTS_PATH)

    name = rows[-1]["model"]
    file_name = "scores_" + "".join(c if c.isalnum() else "_" for c in name).strip("_") + ".csv"
    pd.DataFrame({"y_true": y_test.values,
                  "score": model.predict_proba(X_test)[:, 1]}).to_csv(RESULTS_DIR / file_name, index=False)
    print(f"Saved {len(rows)} row(s) to {RESULTS_PATH.relative_to(ROOT)} "
          f"and scores to Results/{file_name}")
    return new.round(3)

def make_ordinal_preprocessor(X, max_categories=30):
    """For HistGradientBoosting: numeric columns stay as they are (the model handles
    missing values). Categorical columns become integer codes. Rare categories are
    grouped, so each column has at most `max_categories` codes."""
    from sklearn.preprocessing import OrdinalEncoder
    num_cols = X.select_dtypes(include="number").columns.tolist()
    cat_cols = X.select_dtypes(exclude="number").columns.tolist()
    cat_steps = [("impute", SimpleImputer(strategy="constant", fill_value="Missing")),
                 ("ordinal", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1,
                                            max_categories=max_categories))]
    prep = ColumnTransformer([("num", "passthrough", num_cols),
                              ("cat", Pipeline(cat_steps), cat_cols)])
    is_categorical = [False] * len(num_cols) + [True] * len(cat_cols)
    return prep, is_categorical


def top_features(names, values, n=15):
    """Return the n largest values as a table (for feature importance)."""
    return (pd.Series(values, index=names).sort_values(ascending=False)
            .head(n).round(4).to_frame("importance"))