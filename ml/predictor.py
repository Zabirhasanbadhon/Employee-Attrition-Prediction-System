"""Inference: transform one or many employee dicts → predictions."""
import pandas as pd
from utils.logger import setup_logger

logger = setup_logger(__name__)


FIELD_MAP = {
    "age": "Age",
    "gender": "Gender",
    "department": "Department",
    "job_role": "JobRole",
    "monthly_income": "MonthlyIncome",
    "job_satisfaction": "JobSatisfaction",
    "environment_satisfaction": "EnvironmentSatisfaction",
    "work_life_balance": "WorkLifeBalance",
    "years_at_company": "YearsAtCompany",
    "years_in_current_role": "YearsInCurrentRole",
    "years_since_last_promotion": "YearsSinceLastPromotion",
    "total_working_years": "TotalWorkingYears",
    "overtime": "OverTime",
    "business_travel": "BusinessTravel",
    "job_involvement": "JobInvolvement",
    "performance_rating": "PerformanceRating",
    "distance_from_home": "DistanceFromHome",
    "stock_option_level": "StockOptionLevel",
    "training_times_last_year": "TrainingTimesLastYear",
    "num_companies_worked": "NumCompaniesWorked",
}


def employee_to_frame(record: dict) -> pd.DataFrame:
    row = {}
    for k, v in FIELD_MAP.items():
        row[v] = record.get(k)
    return pd.DataFrame([row])


def classify_risk(prob, low_thr=0.33, high_thr=0.66):
    if prob >= high_thr:
        return "High Risk"
    if prob >= low_thr:
        return "Moderate Risk"
    return "Low Risk"


def predict_one(pipeline, record, threshold=0.5):
    df = employee_to_frame(record)
    proba = float(pipeline.predict_proba(df)[0, 1])
    outcome = "Likely to Leave" if proba >= threshold else "Likely to Stay"
    return {
        "attrition_probability": proba,
        "stay_probability": 1.0 - proba,
        "predicted_outcome": outcome,
    }


def predict_batch(pipeline, df, threshold=0.5):
    """df must contain the model's expected original columns."""
    probas = pipeline.predict_proba(df)[:, 1]
    out = df.copy()
    out["attrition_probability"] = probas
    out["stay_probability"] = 1 - probas
    out["predicted_outcome"] = [
        "Likely to Leave" if p >= threshold else "Likely to Stay" for p in probas
    ]
    return out