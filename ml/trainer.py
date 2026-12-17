"""Training orchestration with multiple algorithms."""
import json
import os
import joblib
import numpy as np
import pandas as pd
from datetime import datetime

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score, roc_auc_score,
)

from ml.preprocessing import split_features_target, build_preprocessor
from utils.helpers import DIRS
from utils.logger import setup_logger

logger = setup_logger(__name__)


ALGORITHMS = {
    "RandomForest": lambda: RandomForestClassifier(
        n_estimators=300, max_depth=12, min_samples_leaf=2,
        class_weight="balanced", random_state=42, n_jobs=-1,
    ),
    "LogisticRegression": lambda: LogisticRegression(
        max_iter=2000, class_weight="balanced", random_state=42,
    ),
    "DecisionTree": lambda: DecisionTreeClassifier(
        max_depth=8, class_weight="balanced", random_state=42,
    ),
    "GradientBoosting": lambda: GradientBoostingClassifier(
        n_estimators=250, learning_rate=0.05, max_depth=3, random_state=42,
    ),
    "KNN": lambda: KNeighborsClassifier(n_neighbors=7),
}


def evaluate(y_true, y_pred, y_proba):
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, y_proba)) if len(np.unique(y_true)) > 1 else float("nan"),
    }


def train_all(df, algorithms=None, progress_cb=None, test_size=0.2, random_state=42):
    """
    Trains each algorithm. Returns dict of results.
    """
    algorithms = algorithms or list(ALGORITHMS.keys())
    X, y = split_features_target(df)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    results = {}
    best_name, best_score, best_bundle = None, -1.0, None
    total = len(algorithms)

    for i, name in enumerate(algorithms):
        if progress_cb:
            progress_cb(i, total, f"Training {name}...")
        try:
            preprocessor = build_preprocessor()
            clf = ALGORITHMS[name]()

            from sklearn.pipeline import Pipeline
            pipe = Pipeline(steps=[("prep", preprocessor), ("clf", clf)])
            pipe.fit(X_train, y_train)

            y_pred = pipe.predict(X_test)
            y_proba = pipe.predict_proba(X_test)[:, 1]
            metrics = evaluate(y_test, y_pred, y_proba)

            results[name] = {
                "pipeline": pipe,
                "metrics": metrics,
                "y_test": y_test.tolist(),
                "y_pred": y_pred.tolist(),
                "y_proba": y_proba.tolist(),
                "n_train": int(len(X_train)),
                "n_test": int(len(X_test)),
                "features": list(X.columns),
            }

            # selection score: prioritize F1 of attrition class, break ties with roc_auc
            score = metrics["f1"] * 0.6 + metrics["roc_auc"] * 0.3 + metrics["recall"] * 0.1
            if score > best_score:
                best_score, best_name, best_bundle = score, name, results[name]
        except Exception as e:
            logger.exception("Training failed for %s: %s", name, e)
            results[name] = {"error": str(e)}

    if progress_cb:
        progress_cb(total, total, "Done")

    return {
        "results": results,
        "best": best_name,
        "best_bundle": best_bundle,
        "X_columns": list(X.columns),
        "y": y.tolist(),
    }


def save_best(training_out, settings):
    best = training_out["best"]
    bundle = training_out["best_bundle"]
    if bundle is None:
        raise RuntimeError("No model was successfully trained.")

    os.makedirs(DIRS["models"], exist_ok=True)
    joblib.dump(bundle["pipeline"], settings["model_path"])

    metrics = {k: bundle["metrics"][k] for k in bundle["metrics"]}
    metadata = {
        "model_name": best,
        "trained_at": datetime.now().isoformat(timespec="seconds"),
        "features": bundle["features"],
        "metrics": metrics,
        "n_train": bundle["n_train"],
        "n_test": bundle["n_test"],
    }
    with open(settings["metadata_path"], "w") as f:
        json.dump(metadata, f, indent=2)
    return metadata


def load_model(settings):
    path = settings["model_path"]
    if not os.path.exists(path):
        return None, None
    pipeline = joblib.load(path)
    meta = None
    if os.path.exists(settings["metadata_path"]):
        try:
            with open(settings["metadata_path"]) as f:
                meta = json.load(f)
        except Exception:
            meta = None
    return pipeline, meta