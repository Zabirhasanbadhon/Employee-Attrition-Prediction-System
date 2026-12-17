"""Dashboard — redesigned."""
import os
import customtkinter as ctk
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from src.theme import COLORS, FONTS, RADIUS, card, label, primary_button, secondary_button
from ml.trainer import load_model
from utils.helpers import fmt_pct


class Page(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.db = app.db
        self.settings = app.settings

        # ----- header
        head = ctk.CTkFrame(self, fg_color="transparent")
        head.pack(fill="x", padx=28, pady=(24, 12))
        label(head, "Overview", style="h1").pack(side="left")
        secondary_button(head, "Refresh", command=self._refresh, width=100).pack(side="right")

        # ----- KPI tiles (compact)
        self.kpi_row = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_row.pack(fill="x", padx=28, pady=(0, 12))

        # ----- charts
        charts = ctk.CTkFrame(self, fg_color="transparent")
        charts.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        charts.grid_columnconfigure(0, weight=1)
        charts.grid_columnconfigure(1, weight=1)
        charts.grid_rowconfigure(0, weight=1)

        self.donut_card = card(charts)
        self.donut_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        self.dept_card = card(charts)
        self.dept_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        self._build_kpis()
        self._build_charts()

    # ---------- KPI
    def _build_kpis(self):
        for w in self.kpi_row.winfo_children():
            w.destroy()

        stats = self.db.prediction_stats()
        leave = stats.get("Likely to Leave", 0)
        stay = stats.get("Likely to Stay", 0)
        total_pred = self.db.count_predictions()
        rate = leave / total_pred if total_pred else 0.0

        _, meta = load_model(self.settings)
        model_name = meta["model_name"] if meta else "—"
        f1 = meta["metrics"]["f1"] if meta else 0.0

        tiles = [
            ("TOTAL EMPLOYEES", str(self.db.count_employees()), "records", COLORS["text_main"]),
            ("PREDICTIONS",     str(total_pred),                 "scored",  COLORS["text_main"]),
            ("FLAGGED TO LEAVE",str(leave),                      "at-risk", COLORS["danger"]),
            ("ATTRITION RATE",  fmt_pct(rate),                   "predicted", COLORS["warning"]),
            ("MODEL",           model_name,                      f"F1 {f1:.3f}", COLORS["accent_secondary"]),
        ]

        for title, value, sub, color in tiles:
            c = ctk.CTkFrame(self.kpi_row, fg_color=COLORS["bg_card"],
                             corner_radius=RADIUS["md"], border_width=1,
                             border_color=COLORS["border"])
            c.pack(side="left", fill="x", expand=True, padx=4)

            inner = ctk.CTkFrame(c, fg_color="transparent")
            inner.pack(fill="x", padx=16, pady=16)

            label(inner, title, style="tiny",
                  text_color=COLORS["text_dim"]).pack(anchor="w")
            label(inner, value, style="h1",
                  text_color=color).pack(anchor="w", pady=(6, 2))
            label(inner, sub, style="tiny",
                  text_color=COLORS["text_secondary"]).pack(anchor="w")

    # ---------- Charts
    def _build_charts(self):
        for f in (self.donut_card, self.dept_card):
            for w in f.winfo_children():
                w.destroy()

        # ---- donut
        label(self.donut_card, "Prediction distribution", style="h3").pack(
            anchor="w", padx=20, pady=(18, 2)
        )
        label(self.donut_card, "All scored predictions in history",
              style="tiny", text_color=COLORS["text_secondary"]).pack(anchor="w", padx=20)

        stats = self.db.prediction_stats()
        leave = stats.get("Likely to Leave", 0)
        stay = stats.get("Likely to Stay", 0)

        fig = plt.Figure(figsize=(4, 3), dpi=95, facecolor=COLORS["bg_card"])
        ax = fig.add_subplot(111); ax.set_facecolor(COLORS["bg_card"])
        if leave + stay == 0:
            ax.text(0.5, 0.5, "No predictions yet", ha="center", va="center",
                    color=COLORS["text_secondary"], fontsize=10,
                    transform=ax.transAxes)
            ax.axis("off")
        else:
            wedges, _ = ax.pie(
                [stay, leave],
                colors=[COLORS["success"], COLORS["danger"]],
                startangle=90,
                wedgeprops=dict(width=0.34, edgecolor=COLORS["bg_card"], linewidth=2),
            )
            ax.legend(wedges, [f"Stay  {stay}", f"Leave  {leave}"],
                      loc="lower center", ncol=2, frameon=False,
                      labelcolor=COLORS["text_main"], fontsize=9)
            ax.set_aspect("equal")
        fig.tight_layout()
        cv = FigureCanvasTkAgg(fig, master=self.donut_card)
        cv.draw()
        cv.get_tk_widget().configure(bg=COLORS["bg_card"], highlightthickness=0)
        cv.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=12)

        # ---- bar
        label(self.dept_card, "Attrition by department", style="h3").pack(
            anchor="w", padx=20, pady=(18, 2)
        )
        label(self.dept_card, "Historical IBM HR dataset",
              style="tiny", text_color=COLORS["text_secondary"]).pack(anchor="w", padx=20)

        fig2 = plt.Figure(figsize=(4, 3), dpi=95, facecolor=COLORS["bg_card"])
        ax2 = fig2.add_subplot(111); ax2.set_facecolor(COLORS["bg_card"])
        try:
            path = self.settings["dataset_path"]
            if os.path.exists(path):
                df = pd.read_csv(path)
                df["Attrition"] = df["Attrition"].astype(str).str.lower()
                g = df.groupby("Department")["Attrition"].apply(
                    lambda s: (s == "yes").mean() * 100
                ).sort_values()
                bars = ax2.barh(g.index, g.values,
                                color=COLORS["accent_primary"], height=0.55)
                ax2.set_xlabel("% attrition", color=COLORS["text_secondary"], fontsize=8)
                ax2.tick_params(colors=COLORS["text_secondary"], labelsize=8)
                for s in ax2.spines.values():
                    s.set_color(COLORS["border"])
                ax2.grid(axis="x", color=COLORS["border"], linestyle="--", alpha=0.5)
                ax2.set_axisbelow(True)
                for b, v in zip(bars, g.values):
                    ax2.text(v + 0.2, b.get_y() + b.get_height() / 2,
                             f"{v:.1f}%", va="center",
                             color=COLORS["text_main"], fontsize=8)
            else:
                ax2.text(0.5, 0.5, "Dataset not loaded", ha="center", va="center",
                         color=COLORS["text_secondary"], transform=ax2.transAxes)
                ax2.axis("off")
        except Exception as e:
            ax2.text(0.5, 0.5, f"{e}", ha="center", va="center",
                     color=COLORS["danger"], transform=ax2.transAxes)
            ax2.axis("off")
        fig2.tight_layout()
        cv2 = FigureCanvasTkAgg(fig2, master=self.dept_card)
        cv2.draw()
        cv2.get_tk_widget().configure(bg=COLORS["bg_card"], highlightthickness=0)
        cv2.get_tk_widget().pack(fill="both", expand=True, padx=12, pady=12)

    def _refresh(self):
        self._build_kpis()
        self._build_charts()