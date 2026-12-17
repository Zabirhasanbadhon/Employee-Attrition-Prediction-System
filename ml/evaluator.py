"""Evaluation artifacts: confusion matrix, ROC, PR curves, classification report."""
import numpy as np
from sklearn.metrics import (
    confusion_matrix, classification_report, roc_curve, auc,
    precision_recall_curve, average_precision_score,
)


def confusion(y_true, y_pred):
    return confusion_matrix(y_true, y_pred)


def roc(y_true, y_proba):
    fpr, tpr, _ = roc_curve(y_true, y_proba)
    return fpr, tpr, auc(fpr, tpr)


def pr_curve(y_true, y_proba):
    prec, rec, _ = precision_recall_curve(y_true, y_proba)
    ap = average_precision_score(y_true, y_proba)
    return prec, rec, ap


def report(y_true, y_pred):
    return classification_report(y_true, y_pred, digits=3, zero_division=0)