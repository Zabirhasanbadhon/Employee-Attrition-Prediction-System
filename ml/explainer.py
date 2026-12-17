"""SHAP explanations with graceful fallback to permutation importance."""
import numpy as np
from utils.logger import setup_logger

logger = setup_logger(__name__)


def explain_prediction(pipeline, record_frame, top_k=8):
    """
    Try SHAP first; fall back to feature_importances_ or coefficient magnitudes.
    Returns list of {feature, impact, direction?} and a method label.
    """
    try:
        import shap
        prep = pipeline.named_steps["prep"]
        clf = pipeline.named_steps["clf"]
        X_trans = prep.transform(record_frame)

        if hasattr(clf, "feature_importances_"):
            explainer = shap.TreeExplainer(clf)
            shap_values = explainer.shap_values(X_trans)
            if isinstance(shap_values, list):
                shap_values = shap_values[1]  # class 1 = attrition
            vals = np.array(shap_values).reshape(-1)
            names = prep.get_feature_names_out()
            order = np.argsort(np.abs(vals))[::-1][:top_k]
            items = [
                {
                    "feature": _clean_name(str(names[i])),
                    "impact": float(vals[i]),
                    "direction": "increases risk" if vals[i] > 0 else "decreases risk",
                }
                for i in order
            ]
            return {"method": "SHAP (TreeExplainer)", "items": items}
    except Exception as e:
        logger.info("SHAP unavailable, falling back: %s", e)

    return _fallback_importance(pipeline, top_k)


def _clean_name(name):
    return (
        name.replace("num__", "").replace("cat__", "")
        .replace("_", " ").strip()
    )


def _fallback_importance(pipeline, top_k=8):
    prep = pipeline.named_steps["prep"]
    clf = pipeline.named_steps["clf"]
    names = prep.get_feature_names_out()

    if hasattr(clf, "feature_importances_"):
        imps = clf.feature_importances_
        method = "Random Forest feature importance"
    elif hasattr(clf, "coef_"):
        imps = np.abs(clf.coef_).reshape(-1)
        method = "Logistic regression |coefficient|"
    else:
        return {"method": "Unavailable", "items": []}

    order = np.argsort(imps)[::-1][:top_k]
    items = [
        {"feature": _clean_name(str(names[i])), "impact": float(imps[i]), "direction": ""}
        for i in order
    ]
    return {"method": method, "items": items}