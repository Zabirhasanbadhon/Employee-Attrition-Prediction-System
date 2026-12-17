"""Bulk prediction from CSV."""
import os
import pandas as pd
import customtkinter as ctk
from tkinter import filedialog, messagebox

from src.theme import COLORS, card, label, primary_button, secondary_button, entry
from ml.predictor import predict_batch
from ml.trainer import load_model
from utils.helpers import DIRS


REQUIRED_FOR_BULK = [
    "BusinessTravel", "Department", "JobRole", "OverTime",
    "DistanceFromHome", "EnvironmentSatisfaction", "JobInvolvement",
    "JobSatisfaction", "MonthlyIncome", "NumCompaniesWorked",
    "PerformanceRating", "StockOptionLevel", "TotalWorkingYears",
    "TrainingTimesLastYear", "WorkLifeBalance", "YearsAtCompany",
    "YearsInCurrentRole", "YearsSinceLastPromotion",
]


class Page(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.settings = app.settings
        self._pipeline, self._meta = load_model(self.settings)
        self._df = None
        self._result = None

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20, 8))
        label(hdr, "Bulk Prediction", style="title").pack(side="left")

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=24, pady=6)
        primary_button(bar, "Load CSV", command=self._load, width=130).pack(side="left", padx=4)
        secondary_button(bar, "Download Template", command=self._download_template,
                        width=170).pack(side="left", padx=4)
        primary_button(bar, "Run Batch Prediction", command=self._run,
                       width=180).pack(side="left", padx=4)
        secondary_button(bar, "Export Results CSV", command=self._export,
                        width=170).pack(side="left", padx=4)

        self.status = label(self, "No file loaded.", style="small",
                            text_color=COLORS["text_secondary"])
        self.status.pack(anchor="w", padx=28, pady=4)

        self.preview = ctk.CTkTextbox(self, fg_color=COLORS["bg_card"],
                                      text_color=COLORS["text_main"],
                                      font=("Consolas", 11), height=260)
        self.preview.pack(fill="both", expand=True, padx=24, pady=(4, 20))

    def _load(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            df = pd.read_csv(path)
            missing = [c for c in REQUIRED_FOR_BULK if c not in df.columns]
            if missing:
                messagebox.showerror("Missing Columns",
                                     f"CSV missing required columns:\n{missing}")
                return
            self._df = df
            self._preview_df(df)
            self.status.configure(
                text=f"Loaded {len(df)} rows from {os.path.basename(path)}"
            )
        except Exception as e:
            messagebox.showerror("Load Failed", str(e))

    def _preview_df(self, df, rows=100):
        self.preview.delete("1.0", "end")
        self.preview.insert("1.0", df.head(rows).to_string(index=False))

    def _run(self):
        if self._df is None:
            messagebox.showwarning("No Data", "Please load a CSV first.")
            return
        if self._pipeline is None:
            messagebox.showerror("No Model", "Train a model first.")
            return
        try:
            threshold = float(self.settings.get("prediction_threshold", 0.5))
            out = predict_batch(self._pipeline, self._df, threshold)
            self._result = out
            self._preview_df(out[["predicted_outcome",
                                  "attrition_probability",
                                  "stay_probability"]].assign(
                **{c: out[c] for c in ["Department", "JobRole"] if c in out}
            ) if "Department" in out else out[[
                "predicted_outcome", "attrition_probability", "stay_probability"]])
            self.status.configure(
                text=f"Batch prediction complete for {len(out)} rows "
                     f"({int((out['predicted_outcome']=='Likely to Leave').sum())} flagged)."
            )
        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Batch Failed", str(e))

    def _export(self):
        if self._result is None:
            messagebox.showwarning("No Results", "Run batch prediction first.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv")])
        if not path:
            return
        self._result.to_csv(path, index=False)
        messagebox.showinfo("Export", f"Saved to {path}")

    def _download_template(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv")],
                                            initialfile="batch_template.csv")
        if not path:
            return
        row = {
            "EmployeeID": "E0001",
            "BusinessTravel": "Travel_Rarely",
            "Department": "Sales",
            "JobRole": "Sales Executive",
            "OverTime": "No",
            "DistanceFromHome": 5,
            "EnvironmentSatisfaction": 3,
            "JobInvolvement": 3,
            "JobSatisfaction": 3,
            "MonthlyIncome": 5000,
            "NumCompaniesWorked": 2,
            "PerformanceRating": 3,
            "StockOptionLevel": 1,
            "TotalWorkingYears": 5,
            "TrainingTimesLastYear": 2,
            "WorkLifeBalance": 3,
            "YearsAtCompany": 3,
            "YearsInCurrentRole": 2,
            "YearsSinceLastPromotion": 1,
        }
        pd.DataFrame([row]).to_csv(path, index=False)
        messagebox.showinfo("Template", f"Template saved to {path}")