"""HR Analytics - descriptive charts."""
import os
import pandas as pd
import customtkinter as ctk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkinter import messagebox, filedialog

from src.theme import COLORS, card, label, primary_button, secondary_button, dropdown


CHART_DEFS = [
    ("Attrition by Department", "Department"),
    ("Attrition by Job Role", "JobRole"),
    ("Attrition by Overtime", "OverTime"),
    ("Attrition by Job Satisfaction", "JobSatisfaction"),
    ("Attrition by Environment Satisfaction", "EnvironmentSatisfaction"),
    ("Attrition by Work-Life Balance", "WorkLifeBalance"),
    ("Attrition by Business Travel", "BusinessTravel"),
    ("Attrition by Job Involvement", "JobInvolvement"),
    ("Attrition by Years at Company", "YearsAtCompany"),
    ("Attrition by Promotion History", "YearsSinceLastPromotion"),
]


class Page(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.settings = app.settings

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20, 8))
        label(hdr, "HR Analytics", style="title").pack(side="left")

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=24, pady=4)
        label(bar, "Department:", style="small").pack(side="left")
        self.dept_var = dropdown(bar, ["All"])
        self.dept_var.pack(side="left", padx=6)
        secondary_button(bar, "Refresh", command=self._draw, width=100).pack(side="left", padx=6)
        secondary_button(bar, "Export Data CSV",
                        command=self._export_csv, width=170).pack(side="left", padx=6)

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                             scrollbar_button_color=COLORS["bg_secondary"])
        self.scroll.pack(fill="both", expand=True, padx=24, pady=(4, 20))

        self._df = self._load()
        if self._df is not None and "Department" in self._df.columns:
            self.dept_var.configure(values=["All"] + sorted(self._df["Department"].unique().tolist()))
        self._draw()

    def _load(self):
        path = self.settings["dataset_path"]
        if not os.path.exists(path):
            return None
        try:
            df = pd.read_csv(path)
            df["AttritionFlag"] = df["Attrition"].astype(str).str.lower().eq("yes").astype(int)
            return df
        except Exception:
            return None

    def _draw(self):
        for w in self.scroll.winfo_children():
            w.destroy()
        if self._df is None:
            label(self.scroll, "Dataset not found. Configure it in Settings.",
                  text_color=COLORS["warning"]).pack(pady=20)
            return

        df = self._df
        if self.dept_var.get() != "All":
            df = df[df["Department"] == self.dept_var.get()]

        for title, col in CHART_DEFS:
            if col not in df.columns:
                continue
            self._chart_card(title, col, df)

    def _chart_card(self, title, col, df):
        c = card(self.scroll)
        c.pack(fill="x", pady=6)
        label(c, title, style="h3").pack(anchor="w", padx=16, pady=(10, 2))
        fig = plt.Figure(figsize=(8, 3), dpi=85, facecolor=COLORS["bg_card"])
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLORS["bg_card"])

        try:
            grouped = df.groupby(col)["AttritionFlag"].mean() * 100
            grouped = grouped.sort_index()
            colors = [COLORS["accent_primary"]] * len(grouped)
            bars = ax.bar(range(len(grouped)), grouped.values, color=colors)
            ax.set_xticks(range(len(grouped)))
            ax.set_xticklabels([str(i) for i in grouped.index], rotation=30,
                               color=COLORS["text_secondary"], fontsize=8)
            ax.set_ylabel("% Attrition", color=COLORS["text_secondary"])
            ax.tick_params(colors=COLORS["text_secondary"])
            for spine in ax.spines.values():
                spine.set_color(COLORS["border"])
            for b, v in zip(bars, grouped.values):
                ax.text(b.get_x() + b.get_width() / 2, v + 0.2,
                        f"{v:.1f}%", ha="center", color=COLORS["text_main"],
                        fontsize=7)
        except Exception as e:
            ax.text(0.5, 0.5, f"Error: {e}", ha="center", va="center",
                    color=COLORS["danger"], transform=ax.transAxes)
            ax.axis("off")

        fig.tight_layout()
        cv = FigureCanvasTkAgg(fig, master=c)
        cv.draw()
        cv.get_tk_widget().configure(bg=COLORS["bg_card"], highlightthickness=0)
        cv.get_tk_widget().pack(fill="x", padx=10, pady=6)

    def _export_csv(self):
        if self._df is None:
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv")])
        if not path:
            return
        self._df.to_csv(path, index=False)
        messagebox.showinfo("Export", f"Saved to {path}")