"""General helpers: paths, settings, formatting."""
import os
import json
import datetime as dt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DIRS = {
    "assets": os.path.join(BASE_DIR, "assets"),
    "icons": os.path.join(BASE_DIR, "assets", "icons"),
    "images": os.path.join(BASE_DIR, "assets", "images"),
    "dataset": os.path.join(BASE_DIR, "dataset"),
    "models": os.path.join(BASE_DIR, "models"),
    "database": os.path.join(BASE_DIR, "database"),
    "reports": os.path.join(BASE_DIR, "reports"),
    "logs": os.path.join(BASE_DIR, "logs"),
}

SETTINGS_PATH = os.path.join(BASE_DIR, "database", "settings.json")

DEFAULT_SETTINGS = {
    "dataset_path": os.path.join(DIRS["dataset"], "WA_Fn-UseC_-HR-Employee-Attrition.csv"),
    "model_path": os.path.join(DIRS["models"], "best_model.pkl"),
    "pipeline_path": os.path.join(DIRS["models"], "preprocessing_pipeline.pkl"),
    "metadata_path": os.path.join(DIRS["models"], "model_metadata.json"),
    "export_dir": DIRS["reports"],
    "prediction_threshold": 0.5,
    "risk_low": 0.33,
    "risk_high": 0.66,
    "theme": "dark",
    "primary_model": "RandomForest",
}


def ensure_directories():
    for p in DIRS.values():
        os.makedirs(p, exist_ok=True)


def load_settings():
    ensure_directories()
    if os.path.exists(SETTINGS_PATH):
        try:
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            merged = {**DEFAULT_SETTINGS, **data}
            return merged
        except Exception:
            pass
    return dict(DEFAULT_SETTINGS)


def save_settings(settings: dict):
    ensure_directories()
    with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)


def now_iso():
    return dt.datetime.now().isoformat(timespec="seconds")


def fmt_pct(v, digits=1):
    if v is None:
        return "-"
    return f"{v * 100:.{digits}f}%"


def fmt_currency(v):
    try:
        return f"${float(v):,.0f}"
    except Exception:
        return "-"