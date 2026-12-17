"""CSV & PDF report generation."""
import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas

from utils.helpers import fmt_pct


def generate_individual_pdf(path, record, result, meta, settings):
    c = canvas.Canvas(path, pagesize=letter)
    W, H = letter

    # Header
    c.setFillColor(HexColor("#0B0F19"))
    c.rect(0, H - 1.2 * inch, W, 1.2 * inch, fill=1, stroke=0)
    c.setFillColor(HexColor("#8B5CF6"))
    c.setFont("Helvetica-Bold", 20)
    c.drawString(0.75 * inch, H - 0.65 * inch, "Employee Attrition Prediction")
    c.setFillColor(HexColor("#94A3B8"))
    c.setFont("Helvetica", 10)
    c.drawString(0.75 * inch, H - 0.9 * inch,
                 f"Generated {datetime.now().strftime('%Y-%m-%d %H:%M')}")

    y = H - 1.6 * inch
    c.setFillColor(HexColor("#0B0F19"))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(0.75 * inch, y, "Employee Information")
    y -= 0.28 * inch
    c.setFont("Helvetica", 11)
    info = [
        ("Name", record.get("name")),
        ("Employee ID", record.get("employee_id")),
        ("Department", record.get("department")),
        ("Job Role", record.get("job_role")),
        ("Age", record.get("age")),
        ("Monthly Income", record.get("monthly_income")),
        ("Years at Company", record.get("years_at_company")),
        ("Overtime", record.get("overtime")),
    ]
    for k, v in info:
        c.drawString(0.75 * inch, y, f"{k}:")
        c.drawString(2.3 * inch, y, str(v if v is not None else "-"))
        y -= 0.22 * inch

    # Result box
    y -= 0.2 * inch
    c.setFont("Helvetica-Bold", 14)
    c.drawString(0.75 * inch, y, "Prediction Result")
    y -= 0.25 * inch
    color = "#EF4444" if "Leave" in result["predicted_outcome"] else "#22C55E"
    c.setFillColor(HexColor(color))
    c.rect(0.75 * inch, y - 0.5 * inch, W - 1.5 * inch, 0.5 * inch, fill=1, stroke=0)
    c.setFillColor(HexColor("#FFFFFF"))
    c.setFont("Helvetica-Bold", 14)
    c.drawString(0.9 * inch, y - 0.32 * inch, result["predicted_outcome"])

    y -= 0.85 * inch
    c.setFillColor(HexColor("#0B0F19"))
    c.setFont("Helvetica", 11)
    details = [
        ("Attrition Probability", fmt_pct(result["attrition_probability"])),
        ("Stay Probability", fmt_pct(result["stay_probability"])),
        ("Risk Category", result.get("risk_category", "-")),
        ("Model", meta.get("model_name") if meta else "-"),
    ]
    for k, v in details:
        c.drawString(0.75 * inch, y, f"{k}:")
        c.drawString(2.3 * inch, y, str(v))
        y -= 0.22 * inch

    # Disclaimer
    y -= 0.3 * inch
    c.setFillColor(HexColor("#F59E0B"))
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(0.75 * inch, y,
                 "Disclaimer: Predictions are statistical estimates, not guarantees.")
    c.drawString(0.75 * inch, y - 0.18 * inch,
                 "Do not use as the sole basis for employment decisions.")

    c.showPage()
    c.save()
    
def export_csv(path, rows, fieldnames=None):
    import csv
    if not rows:
        return False
    fieldnames = fieldnames or list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    return True

"""Reports module page."""
import customtkinter as ctk
from tkinter import filedialog, messagebox

from src.theme import COLORS, card, label, primary_button, secondary_button
from src.report_generator import export_csv


class Page(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.db = app.db

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20, 8))
        label(hdr, "Reports", style="title").pack(side="left")

        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24, pady=8)

        items = [
            ("Employee Records CSV", self._export_employees),
            ("Prediction History CSV", self._export_predictions),
            ("Model Metadata JSON", self._export_meta),
        ]
        for title, cmd in items:
            c = card(body)
            c.pack(fill="x", pady=6)
            label(c, title, style="h3").pack(anchor="w", padx=16, pady=(12, 4))
            secondary_button(c, "Export", command=cmd, width=130).pack(
                anchor="w", padx=16, pady=(0, 12)
            )

    def _export_employees(self):
        rows = self.db.list_employees()
        if not rows:
            messagebox.showinfo("Export", "No employees.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv")],
                                            initialfile="employees.csv")
        if path:
            export_csv(path, rows)
            messagebox.showinfo("Export", f"Saved to {path}")

    def _export_predictions(self):
        rows = self.db.list_predictions(limit=100000)
        if not rows:
            messagebox.showinfo("Export", "No predictions.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv")],
                                            initialfile="predictions.csv")
        if path:
            export_csv(path, rows)
            messagebox.showinfo("Export", f"Saved to {path}")

    def _export_meta(self):
        import json, os
        from utils.helpers import DIRS
        p = self.app.settings["metadata_path"]
        if not os.path.exists(p):
            messagebox.showinfo("Export", "No model metadata.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".json",
                                            filetypes=[("JSON", "*.json")],
                                            initialfile="model_metadata.json")
        if path:
            with open(p) as f:
                data = json.load(f)
            with open(path, "w") as f:
                json.dump(data, f, indent=2)
            messagebox.showinfo("Export", f"Saved to {path}")