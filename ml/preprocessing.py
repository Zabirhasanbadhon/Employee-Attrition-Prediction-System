"""Preprocessing pipeline builder (identical for training & inference)."""
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer


CATEGORICAL_FEATURES = [
    "BusinessTravel", "Department", "JobRole", "OverTime",
]
NUMERIC_FEATURES = [
    "DistanceFromHome", "EnvironmentSatisfaction", "JobInvolvement",
    "JobSatisfaction", "MonthlyIncome", "NumCompaniesWorked",
    "PerformanceRating", "StockOptionLevel", "TotalWorkingYears",
    "TrainingTimesLastYear", "WorkLifeBalance", "YearsAtCompany",
    "YearsInCurrentRole", "YearsSinceLastPromotion",
]


def split_features_target(df):
    X = df.drop(columns=["Attrition", "EmployeeCount", "EmployeeNumber",
                         "Over18", "StandardHours"], errors="ignore")
    y = df["Attrition"].astype(int)
    return X, y


def build_preprocessor():
    numeric_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    preprocessor = ColumnTransformer(transformers=[
        ("num", numeric_transformer, NUMERIC_FEATURES),
        ("cat", categorical_transformer, CATEGORICAL_FEATURES),
    ], remainder="drop")
    return preprocessor


def get_feature_names(preprocessor):
    try:
        return list(preprocessor.get_feature_names_out())
    except Exception:
        return []