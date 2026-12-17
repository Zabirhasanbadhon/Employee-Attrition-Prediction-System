"""Dataset loading & validation."""
import os
import pandas as pd
from utils.logger import setup_logger

logger = setup_logger(__name__)

REQUIRED_COLUMNS = [
    "Age", "Attrition", "BusinessTravel", "Department", "DistanceFromHome",
    "EnvironmentSatisfaction", "Gender", "JobInvolvement", "JobRole",
    "JobSatisfaction", "MonthlyIncome", "NumCompaniesWorked", "OverTime",
    "PerformanceRating", "StockOptionLevel", "TotalWorkingYears",
    "TrainingTimesLastYear", "WorkLifeBalance", "YearsAtCompany",
    "YearsInCurrentRole", "YearsSinceLastPromotion",
]

SENSITIVE_COLUMNS = ["Gender", "Age", "MaritalStatus"]


def load_dataset(path, drop_sensitive=True):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Dataset not found: {path}")
    df = pd.read_csv(path)
    logger.info("Loaded dataset: %s rows x %s cols", df.shape[0], df.shape[1])

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset missing required columns: {missing}")

    # basic cleaning
    df = df.drop_duplicates()
    df = df.dropna(subset=["Attrition"])
    df["Attrition"] = df["Attrition"].astype(str).str.strip().str.lower().map(
        {"yes": 1, "no": 0}
    )
    df = df.dropna(subset=["Attrition"])
    df["Attrition"] = df["Attrition"].astype(int)

    if drop_sensitive:
        df = df.drop(columns=[c for c in SENSITIVE_COLUMNS if c in df.columns], errors="ignore")

    return df


def dataset_summary(df):
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "target_distribution": df["Attrition"].value_counts().to_dict() if "Attrition" in df else {},
        "missing": int(df.isna().sum().sum()),
        "duplicates": int(df.duplicated().sum()),
        "columns_list": list(df.columns),
    }