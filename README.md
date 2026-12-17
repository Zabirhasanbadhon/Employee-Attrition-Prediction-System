<div align="center">

# 👥 Employee Attrition Prediction System

  <br>
  Machine Learning · Predictive Analytics · Employee Management · Explainable AI
  <br><br>
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/GUI-CustomTkinter-2C2C2C?style=for-the-badge" />
  <img src="https://img.shields.io/badge/ML-scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white" />
  <img src="https://img.shields.io/badge/Explainable%20AI-SHAP-8A2BE2?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Database-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0078D6?style=for-the-badge&logo=windows&logoColor=white" />

</div>

<p align="center">
  A premium desktop HR analytics application that uses real machine learning to predict employee attrition, analyze workforce patterns, explain prediction factors, and generate professional HR reports.
</p>

---

## 📌 Overview

The **Employee Attrition Prediction System** is a Python-based desktop application designed to help HR teams explore employee data and identify workforce attrition risk patterns using machine learning.

Built with CustomTkinter, Scikit-learn, Pillow, and SQLite, the system combines employee management, predictive analytics, model training, and explainable AI in one integrated application.

The system trains multiple machine learning algorithms using the **IBM HR Analytics Employee Attrition & Performance dataset**, evaluates their performance, and automatically selects the best-performing model using a weighted evaluation score.

Unlike systems that display random or hardcoded predictions, this application uses a genuinely trained and saved machine learning pipeline.

### 🎯 Main Objectives

- Predict potential employee attrition using historical workforce data.
- Identify factors associated with employee attrition predictions.
- Analyze workforce trends across departments and job roles.
- Manage employee profiles and records.
- Perform individual and bulk employee predictions.
- Evaluate machine learning models using held-out test data.
- Generate structured HR analytics and prediction reports.

---

## ✨ Key Features

### 📊 1. Interactive HR Dashboard

A centralized dashboard providing an overview of workforce information and attrition analytics.

**Features:**
- Employee statistics and key performance indicators.
- Attrition-related metrics.
- Department-level workforce insights.
- Matplotlib-based charts.
- Database-driven dashboard information.
- Dataset-driven analytics.

### 👤 2. Employee Management

Manage employee information through a dedicated employee management module.

**Features:**
- Add new employee records.
- View employee profiles.
- Update employee information.
- Delete employee records.
- Input validation.
- Optional employee profile pictures.
- Image handling and storage using Pillow.

The employee management module provides full CRUD functionality:

| Operation | Description |
|---|---|
| Create | Add employee records |
| Read | View employee information |
| Update | Edit existing records |
| Delete | Remove employee records |

### 🤖 3. AI-Based Attrition Prediction

Predict employee attrition using a trained machine learning model.

**Features:**
- Individual employee prediction.
- Attrition probability.
- Employee retention probability.
- Predicted classification.
- Risk category.
- SHAP-based feature explanations.
- Top contributing prediction factors.
- Automatic prediction history storage.

The prediction engine uses the same preprocessing pipeline applied during model training to maintain consistency between training and inference.

### 📁 4. Bulk Employee Prediction

Predict attrition risk for multiple employees using a CSV file.

**Workflow:**
1. Open Bulk Prediction.
2. Download the CSV template.
3. Enter employee information.
4. Upload the completed CSV file.
5. Run batch prediction.
6. Review the prediction results.
7. Export the results as CSV.

This feature makes it easier to analyze larger employee datasets without entering each employee manually.

### 📈 5. HR Analytics

Explore workforce patterns through interactive charts and descriptive analytics.

**Analytics categories include:**
- Department distribution.
- Job role distribution.
- Overtime analysis.
- Job satisfaction.
- Employee demographics.
- Workforce statistics.
- Attrition-related patterns.

Charts are generated from the actual dataset rather than static demonstration values.

### 🧠 6. Machine Learning Model Training

Train and compare five machine learning algorithms.

**Training features:**
- Dataset loading and validation.
- Data preprocessing.
- Stratified train/test splitting.
- Class imbalance handling.
- Model comparison.
- Automatic best-model selection.
- Background training.
- Model saving and metadata generation.

The best model is selected using a weighted evaluation score rather than accuracy alone.

### 📉 7. Model Evaluation

Evaluate the selected machine learning model using a held-out 20% test split.

**Evaluation outputs:**
- Confusion matrix.
- ROC curve.
- Precision-Recall curve.
- Classification report.
- Precision.
- Recall.
- F1-score.
- ROC-AUC.

### 🔍 8. Explainable AI with SHAP

Understand which features contribute to individual model predictions.

SHAP-based explanations help interpret the factors influencing a prediction.

**Features:**
- Individual prediction explanations.
- Feature contribution analysis.
- Top contributing factors.
- Feature importance visualization.

If SHAP encounters an error, the system automatically falls back to built-in feature importance where available.

### 🕘 9. Prediction History

Store and manage prediction records using SQLite.

**Features:**
- Persistent prediction history.
- Search previous predictions.
- Review prediction records.
- Export historical data.
- Database-backed record management.

### 📄 10. Reports & Export

Generate professional reports for HR analysis and prediction results.

**Available formats:**
- CSV exports.
- PDF reports using ReportLab.

Reports can include employee information, prediction results, and model metadata.

### ⚙️ 11. Settings & Configuration

Manage application configuration from a dedicated Settings page.

**Features:**
- Dataset path configuration.
- Model and output paths.
- Prediction threshold settings.
- Database backup.
- Application configuration.
- JSON-based settings persistence.

### ℹ️ 12. About

The About page provides:

- Application information.
- Version details.
- Dataset source.
- Model information.
- Responsible-use disclaimer.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core application development |
| CustomTkinter / Tkinter | Desktop graphical interface |
| Pillow | Employee profile pictures and image handling |
| Scikit-learn | Machine learning and model evaluation |
| Pandas | Dataset processing and CSV operations |
| NumPy | Numerical computations |
| Matplotlib | Data visualization |
| Seaborn | Statistical charts |
| SQLite3 | Employee and prediction data storage |
| Joblib | Trained model serialization |
| SHAP | Explainable AI and feature contributions |
| ReportLab | Professional PDF report generation |

---

## 🧠 Machine Learning Architecture

### 1. Data Preprocessing

The application uses a shared preprocessing pipeline for both model training and prediction.

This helps prevent training/inference inconsistencies.

### 2. Sensitive Feature Exclusion

The default training configuration excludes:

- Gender
- Age

These features remain available in the raw dataset for descriptive analytics but are excluded from model training by default.

### 3. Class Imbalance Handling

Employee attrition datasets can contain fewer attrition cases than non-attrition cases.

The application addresses class imbalance using:

```python
class_weight="balanced"
```

This is applied to the Random Forest, Logistic Regression, and Decision Tree models.

### 4. Model Training

The system trains and compares five machine learning algorithms.

The exact five algorithms are defined by the model-training implementation.

### 5. Automatic Model Selection

The best model is selected using the following weighted score:

\[
\text{Score} =
0.6 \times F1 +
0.3 \times ROC\text{-}AUC +
0.1 \times Recall
\]

Where:

- **F1:** F1-score for the attrition class.
- **ROC-AUC:** Area under the ROC curve.
- **Recall:** Recall for the attrition class.

This scoring strategy gives the highest weight to F1 while also considering discrimination performance and the ability to identify attrition cases.

### 6. Model Persistence

The selected model is saved as a complete preprocessing and prediction pipeline.

**Generated model files:**

```text
models/
├── best_model.pkl
└── model_metadata.json
```

The saved pipeline includes preprocessing and the trained estimator, allowing the application to reuse the same transformations during prediction.

**Important:** Predictions are generated using actual saved machine learning models. The system does not simulate or hardcode prediction probabilities.

---

## 📁 Project Structure

```text
Employee_Attrition_Prediction_System/
│
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── assets/
│   ├── logo/
│   ├── icons/
│   └── images/
│
├── dataset/
│   └── WA_Fn-UseC_-HR-Employee-Attrition.csv
│
├── models/
│   ├── best_model.pkl
│   └── model_metadata.json
│
├── database/
│   ├── database.db
│   └── settings.json
│
├── reports/
│
├── logs/
│
├── src/
│   ├── app_shell.py
│   ├── theme.py
│   ├── dashboard.py
│   ├── employee_management.py
│   ├── prediction.py
│   ├── bulk_prediction.py
│   ├── analytics.py
│   ├── model_training.py
│   ├── model_evaluation.py
│   ├── prediction_history.py
│   ├── report_generator.py
│   ├── settings.py
│   └── about.py
│
├── ml/
│   ├── data_loader.py
│   ├── preprocessing.py
│   ├── trainer.py
│   ├── predictor.py
│   ├── evaluator.py
│   └── explainer.py
│
└── utils/
    ├── database.py
    ├── helpers.py
    ├── image_handler.py
    ├── logger.py
    └── validators.py
```

---

## 🧪 Final Integration & Testing Checklist

Use this checklist to verify the complete application workflow.

| No. | Test | Expected Result |
|---:|---|---|
| 1 | Run `python main.py` | Premium dark interface and sidebar load |
| 2 | Load the IBM HR dataset | Dataset is loaded successfully |
| 3 | Train all five models | Training completes in the background |
| 4 | Save Best Model | Model and metadata are saved |
| 5 | Add an employee | Employee record is stored |
| 6 | Upload a profile picture | Pillow processes and stores the image |
| 7 | Run individual prediction | Prediction card displays actual model output |
| 8 | Check SQLite history | Prediction record is saved |
| 9 | Export prediction history | CSV file is generated |
| 10 | Run bulk prediction | CSV employees receive model predictions |
| 11 | Open HR Analytics | Charts render from real dataset information |
| 12 | Open Model Evaluation | Confusion matrix, ROC, PR, and report display |
| 13 | Generate reports | CSV and PDF files are created |
| 14 | Change prediction threshold | Updated setting is saved |
| 15 | Open About | Dataset information and disclaimer display |

---

## 🔧 Troubleshooting

| Problem | Solution |
|---|---|
| Dataset not found | Place the CSV inside `dataset/` or configure the path through Settings. |
| No trained model | Open Model Training, load the dataset, train the models, and save the best model. |
| UI freezes during training | Training is designed to run in a background thread. Check the progress indicator and application logs. |
| SHAP errors | The application falls back to built-in feature importance where available. |
| Corrupted `best_model.pkl` | Delete the corrupted model file and train the models again. |
| Missing Python packages | Activate `.venv` and run `pip install -r requirements.txt`. |
| PDF export fails | Verify that ReportLab is installed and the destination directory is writable. |
| Employee image not displayed | Verify the image file and check the image storage path. |

---

## ⚠️ Responsible AI & Disclaimer

Predictions generated by this application are statistical estimates based on patterns learned from historical employee data.

**An attrition prediction is not a guarantee that an individual employee will leave an organization.**

This application is intended for educational, research, and HR analytics purposes.

- Predictions should not be used as the sole basis for employment decisions.
- Model outputs may reflect historical biases in the dataset.
- Excluding selected sensitive features does not eliminate all potential bias.
- SHAP explanations describe model behavior, not causal reasons for employee decisions.
- Model performance should be evaluated across relevant employee groups before any real-world use.
- Human review and applicable labor regulations must always be considered.

---

## 👨‍💻 Developer

<p align="center">
  <b>Zabir Hasan</b>
  <br />
  Python Developer | Machine Learning Enthusiast
  <br />
  🌐 <a href="https://www.zabirhasan.com">www.zabirhasan.com</a>
</p>
