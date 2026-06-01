from __future__ import annotations

from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier, LGBMRegressor
from sklearn.metrics import average_precision_score, mean_absolute_error
from sklearn.model_selection import TimeSeriesSplit

from shared.config import MODELS_DIR
from shared.storage import save_metrics


FEATURE_COLS = [
    "price_lag_1", "price_lag_3", "price_roll_mean_7", "price_volatility_7",
    "rating_log", "category_id", "in_stock",
]


def smape(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    denom = (np.abs(y_true) + np.abs(y_pred)) / 2.0
    denom = np.where(denom == 0, 1e-8, denom)
    return float(np.mean(np.abs(y_true - y_pred) / denom))


def train_models(features: pd.DataFrame) -> dict:
    X = features[FEATURE_COLS].astype(float)
    y_reg = features["target_price_next"].astype(float)
    y_clf = features["target_undercut"].astype(int)

    tscv = TimeSeriesSplit(n_splits=4)
    reg_preds, clf_probs, y_reg_hold, y_clf_hold = [], [], [], []

    for train_idx, test_idx in tscv.split(X):
        reg = LGBMRegressor(n_estimators=200, learning_rate=0.05, random_state=42)
        clf = LGBMClassifier(n_estimators=200, learning_rate=0.05, random_state=42)
        reg.fit(X.iloc[train_idx], y_reg.iloc[train_idx])
        clf.fit(X.iloc[train_idx], y_clf.iloc[train_idx])
        reg_preds.append(reg.predict(X.iloc[test_idx]))
        clf_probs.append(clf.predict_proba(X.iloc[test_idx])[:, 1])
        y_reg_hold.append(y_reg.iloc[test_idx].values)
        y_clf_hold.append(y_clf.iloc[test_idx].values)

    y_reg_all = np.concatenate(y_reg_hold)
    y_reg_pred = np.concatenate(reg_preds)
    y_clf_all = np.concatenate(y_clf_hold)
    y_clf_prob = np.concatenate(clf_probs)

    metrics = {
        "smape": smape(y_reg_all, y_reg_pred),
        "mae": float(mean_absolute_error(y_reg_all, y_reg_pred)),
        "undercut_pr_auc": float(average_precision_score(y_clf_all, y_clf_prob)),
    }

    final_reg = LGBMRegressor(n_estimators=250, learning_rate=0.05, random_state=42)
    final_clf = LGBMClassifier(n_estimators=250, learning_rate=0.05, random_state=42)
    final_reg.fit(X, y_reg)
    final_clf.fit(X, y_clf)

    out_dir = MODELS_DIR / "pricepulse"
    out_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(final_reg, out_dir / "price_forecaster.joblib")
    joblib.dump(final_clf, out_dir / "undercut_classifier.joblib")
    joblib.dump(FEATURE_COLS, out_dir / "feature_cols.joblib")
    save_metrics("pricepulse", "training", metrics)
    return metrics
