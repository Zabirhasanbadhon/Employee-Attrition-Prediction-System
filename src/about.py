"""About module."""
import customtkinter as ctk
from src.theme import COLORS, card, label


class Page(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20, 8))
        label(hdr, "About System", style="title").pack(side="left")

        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=24, pady=8)

        c = card(body)
        c.pack(fill="x", pady=6)
        label(c, "Employee Attrition Prediction System", style="h1").pack(anchor="w", padx=20, pady=(16, 4))
        label(c, "Version 1.0.0", style="small",
              text_color=COLORS["text_secondary"]).pack(anchor="w", padx=20)

        label(c, "A professional HR analytics suite that predicts employee attrition "
                 "using real machine learning on the IBM HR Analytics dataset.",
              style="body", wraplength=800).pack(anchor="w", padx=20, pady=(10, 16))

        self._section(body, "Technologies",
                      "Python 3.10+, CustomTkinter, Tkinter, Pillow, Scikit-learn, Pandas, "
                      "NumPy, Matplotlib, SQLite3, Joblib, SHAP, ReportLab.")

        self._section(body, "Machine Learning Algorithms",
                      "Random Forest, Logistic Regression, Decision Tree, Gradient Boosting, "
                      "K-Nearest Neighbors. Best model is auto-selected using F1-weighted score.")


        self._section(body, "Disclaimer",
                      "Predictions are statistical estimates derived from historical data. "
                      "They are not guarantees and should never be used as the sole basis "
                      "for employment decisions. Sensitive demographic features (gender, age) "
                      "are excluded from model training by default.")

    def _section(self, parent, title, text):
        c = card(parent)
        c.pack(fill="x", pady=6)
        label(c, title, style="h3").pack(anchor="w", padx=20, pady=(12, 4))
        label(c, text, style="body", wraplength=800,
              text_color=COLORS["text_secondary"]).pack(anchor="w", padx=20, pady=(0, 14))