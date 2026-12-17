"""Individual Attrition Prediction."""
import json
import os
import customtkinter as ctk
from tkinter import messagebox, filedialog

from src.theme import COLORS, FONTS, card, label, primary_button, secondary_button, entry, dropdown
from utils.helpers import now_iso, fmt_pct
from utils.validators import validate_employee
from ml.predictor import predict_one, classify_risk, employee_to_frame
from ml.explainer import explain_prediction
from ml.trainer import load_model


DEPARTMENTS = ["Human Resources", "Research & Development", "Sales"]
JOB_ROLES = [
    "Healthcare Representative", "Human Resources", "Laboratory Technician",
    "Manager", "Manufacturing Director", "Research Director",
    "Research Scientist", "Sales Executive", "Sales Representative",
]
GENDERS = ["Male", "Female"]
OVERTIME = ["Yes", "No"]
BUSINESS_TRAVEL = ["Non-Travel", "Travel_Rarely", "Travel_Frequently"]


class Page(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.db = app.db
        self.settings = app.settings
        self._pipeline, self._meta = load_model(self.settings)
        self._last_result = None
        self._last_record = None

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20, 8))
        label(hdr, "Attrition Prediction", style="title").pack(side="left")

        self._build_form()
        self._build_result_panel()

    def _build_form(self):
        scroll = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=COLORS["bg_secondary"],
        )
        scroll.pack(fill="both", expand=True, padx=24, pady=8)

        self.fields = {}

        def row(parent, key, text, kind="entry", **kw):
            r = ctk.CTkFrame(parent, fg_color="transparent")
            r.pack(fill="x", pady=4)
            label(r, text, style="small").pack(anchor="w")
            if kind == "entry":
                w = entry(r)
            else:
                w = dropdown(r, kw["values"], default=kw.get("default", kw["values"][0]))
            w.pack(fill="x", pady=(2, 0))
            self.fields[key] = w

        sec = card(scroll)
        sec.pack(fill="x", pady=6)
        label(sec, "A · Personal Information", style="h3").pack(anchor="w", padx=16, pady=(12, 4))
        body = ctk.CTkFrame(sec, fg_color="transparent")
        body.pack(fill="x", padx=16, pady=(0, 12))
        row(body, "employee_id", "Employee ID")
        row(body, "name", "Employee Name")
        row(body, "age", "Age")
        row(body, "gender", "Gender", kind="dropdown", values=GENDERS)
        row(body, "department", "Department", kind="dropdown", values=DEPARTMENTS)
        row(body, "job_role", "Job Role", kind="dropdown", values=JOB_ROLES)

        sec = card(scroll)
        sec.pack(fill="x", pady=6)
        label(sec, "B · Employment", style="h3").pack(anchor="w", padx=16, pady=(12, 4))
        body = ctk.CTkFrame(sec, fg_color="transparent")
        body.pack(fill="x", padx=16, pady=(0, 12))
        row(body, "business_travel", "Business Travel", kind="dropdown", values=BUSINESS_TRAVEL)
        row(body, "years_at_company", "Years at Company")
        row(body, "years_in_current_role", "Years in Current Role")
        row(body, "total_working_years", "Total Working Years")
        row(body, "years_since_last_promotion", "Years Since Last Promotion")
        row(body, "distance_from_home", "Distance From Home")

        sec = card(scroll)
        sec.pack(fill="x", pady=6)
        label(sec, "C · Compensation & Satisfaction", style="h3").pack(anchor="w", padx=16, pady=(12, 4))
        body = ctk.CTkFrame(sec, fg_color="transparent")
        body.pack(fill="x", padx=16, pady=(0, 12))
        row(body, "monthly_income", "Monthly Income")
        row(body, "job_satisfaction", "Job Satisfaction (1-4)")
        row(body, "environment_satisfaction", "Environment Satisfaction (1-4)")
        row(body, "work_life_balance", "Work-Life Balance (1-4)")
        row(body, "job_involvement", "Job Involvement (1-4)")
        row(body, "performance_rating", "Performance Rating (1-4)")

        sec = card(scroll)
        sec.pack(fill="x", pady=6)
        label(sec, "D · Work Conditions", style="h3").pack(anchor="w", padx=16, pady=(12, 4))
        body = ctk.CTkFrame(sec, fg_color="transparent")
        body.pack(fill="x", padx=16, pady=(0, 12))
        row(body, "overtime", "Overtime", kind="dropdown", values=OVERTIME)
        row(body, "stock_option_level", "Stock Option Level (0-3)")
        row(body, "training_times_last_year", "Training Times Last Year")
        row(body, "num_companies_worked", "Num Companies Worked")

        btns = ctk.CTkFrame(scroll, fg_color="transparent")
        btns.pack(fill="x", pady=16)
        primary_button(btns, "Predict Attrition Risk", command=self._predict, height=44).pack(
            side="left", padx=4
        )
        secondary_button(btns, "Clear Form", command=self._clear, height=44).pack(
            side="left", padx=4
        )

    def _build_result_panel(self):
        self.result_panel = card(self, height=280)
        self.result_panel.pack(fill="x", padx=24, pady=(0, 20))
        self.result_panel.pack_propagate(False)
        self._render_placeholder()

    def _render_placeholder(self):
        for w in self.result_panel.winfo_children():
            w.destroy()
        label(self.result_panel, "Prediction Result", style="h2").pack(
            anchor="w", padx=20, pady=(16, 8)
        )
        label(self.result_panel,
              "Fill the form above and click 'Predict Attrition Risk'.",
              text_color=COLORS["text_secondary"]).pack(anchor="w", padx=20)

    def _clear(self):
        for k, w in self.fields.items():
            if isinstance(w, ctk.CTkComboBox):
                w.set(w.cget("values")[0])
            else:
                w.delete(0, "end")
        self._render_placeholder()

    def _collect(self):
        data = {}
        for k, w in self.fields.items():
            data[k] = w.get().strip() if not isinstance(w, ctk.CTkComboBox) else w.get()
        for k in ["age", "job_satisfaction", "environment_satisfaction",
                  "work_life_balance", "job_involvement", "performance_rating",
                  "years_at_company", "years_in_current_role",
                  "years_since_last_promotion", "total_working_years",
                  "distance_from_home", "stock_option_level",
                  "training_times_last_year", "num_companies_worked"]:
            try:
                data[k] = int(float(data[k])) if str(data[k]) != "" else None
            except Exception:
                data[k] = None
        try:
            data["monthly_income"] = float(data["monthly_income"])
        except Exception:
            data["monthly_income"] = None
        return data

    def _predict(self):
        if self._pipeline is None:
            messagebox.showerror("Model Missing",
                                 "No trained model found. Please train a model first.")
            return
        data = self._collect()
        errors = validate_employee(data)
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return
        try:
            threshold = float(self.settings.get("prediction_threshold", 0.5))
            result = predict_one(self._pipeline, data, threshold)
            risk = classify_risk(
                result["attrition_probability"],
                self.settings.get("risk_low", 0.33),
                self.settings.get("risk_high", 0.66),
            )
            result["risk_category"] = risk

            # Explanation
            try:
                frame = employee_to_frame(data)
                explanation = explain_prediction(self._pipeline, frame)
            except Exception as e:
                explanation = {"method": "Unavailable", "items": [], "error": str(e)}

            self._last_result = result
            self._last_record = data

            # Persist
            self.db.add_prediction({
                "employee_id": data["employee_id"],
                "employee_name": data["name"],
                "predicted_outcome": result["predicted_outcome"],
                "attrition_probability": result["attrition_probability"],
                "stay_probability": result["stay_probability"],
                "risk_category": risk,
                "model_name": self._meta["model_name"] if self._meta else "unknown",
                "threshold": threshold,
                "features_json": json.dumps(data),
                "explanation_json": json.dumps(explanation),
            })

            self._render_result(result, data, explanation)
        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Prediction Failed", str(e))

    def _render_result(self, result, data, explanation):
        for w in self.result_panel.winfo_children():
            w.destroy()

        label(self.result_panel, "Prediction Result", style="h2").pack(
            anchor="w", padx=20, pady=(16, 8)
        )

        # Left: outcome badge
        left = ctk.CTkFrame(self.result_panel, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=20)

        is_leave = result["predicted_outcome"] == "Likely to Leave"
        color = COLORS["danger"] if is_leave else COLORS["success"]
        badge = ctk.CTkFrame(left, fg_color=color, corner_radius=12, height=60)
        badge.pack(fill="x", pady=(0, 10))
        badge.pack_propagate(False)
        label(badge, result["predicted_outcome"], style="h2",
              text_color="white").pack(pady=14)

        info = ctk.CTkFrame(left, fg_color="transparent")
        info.pack(fill="x")
        for k, v in [
            ("Employee", f"{data['name']}  ({data['employee_id']})"),
            ("Attrition Probability", fmt_pct(result["attrition_probability"])),
            ("Stay Probability", fmt_pct(result["stay_probability"])),
            ("Risk Category", result["risk_category"]),
            ("Model", self._meta["model_name"] if self._meta else "unknown"),
        ]:
            r = ctk.CTkFrame(info, fg_color="transparent")
            r.pack(fill="x", pady=1)
            label(r, f"{k}:", style="small",
                  text_color=COLORS["text_secondary"]).pack(side="left")
            label(r, v, style="small").pack(side="right")

        # Right: bar visual
        right = ctk.CTkFrame(self.result_panel, fg_color="transparent")
        right.pack(side="right", fill="both", expand=True, padx=20)
        label(right, "Probability Indicator", style="h3").pack(anchor="w", pady=(0, 8))
        pb = ctk.CTkProgressBar(right, height=24, corner_radius=8,
                                progress_color=color)
        pb.pack(fill="x")
        pb.set(result["attrition_probability"])

        # Explanation snippet
        if explanation.get("items"):
            label(right, f"Top Factors ({explanation['method']})", style="small",
                  text_color=COLORS["text_secondary"]).pack(anchor="w", pady=(10, 2))
            for item in explanation["items"][:4]:
                label(right, f"• {item['feature']}  ({item['direction']})",
                      style="tiny").pack(anchor="w")

        # Footer actions
        foot = ctk.CTkFrame(self.result_panel, fg_color="transparent")
        foot.pack(fill="x", side="bottom", padx=20, pady=10)
        secondary_button(foot, "Export JSON", command=self._export_json, width=130).pack(side="left", padx=4)
        secondary_button(foot, "Export PDF", command=self._export_pdf, width=130).pack(side="left", padx=4)
        label(foot, "⚠ Predictions are estimates, not guarantees. Use responsibly.",
              style="tiny", text_color=COLORS["warning"]).pack(side="right")

    def _export_json(self):
        if not self._last_result:
            return
        path = filedialog.asksaveasfilename(defaultextension=".json",
                                            filetypes=[("JSON", "*.json")])
        if not path:
            return
        with open(path, "w") as f:
            json.dump({"employee": self._last_record, "result": self._last_result,
                       "generated_at": now_iso()}, f, indent=2)
        messagebox.showinfo("Export", f"Saved to {path}")

    def _export_pdf(self):
        from src.report_generator import generate_individual_pdf
        if not self._last_result:
            return
        path = filedialog.asksaveasfilename(defaultextension=".pdf",
                                            filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        try:
            generate_individual_pdf(path, self._last_record, self._last_result,
                                    self._meta, self.settings)
            messagebox.showinfo("Export", f"Saved to {path}")
        except Exception as e:
            messagebox.showerror("PDF Error", str(e))