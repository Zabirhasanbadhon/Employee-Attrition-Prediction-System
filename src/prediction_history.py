"""Prediction history UI."""
import os
import csv
import customtkinter as ctk
from tkinter import filedialog, messagebox

from src.theme import COLORS, card, label, primary_button, secondary_button, danger_button, entry, dropdown
from utils.helpers import fmt_pct


class Page(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.db = app.db

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20, 8))
        label(hdr, "Prediction History", style="title").pack(side="left")

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=24, pady=4)
        self.search = entry(bar, "Search ID or name...")
        self.search.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.outcome_filter = dropdown(bar, ["All", "Likely to Leave", "Likely to Stay"],
                                       default="All")
        self.outcome_filter.pack(side="left", padx=6)
        secondary_button(bar, "Refresh", command=self._refresh, width=100).pack(side="left", padx=4)
        secondary_button(bar, "Export CSV", command=self._export, width=120).pack(side="left", padx=4)
        danger_button(bar, "Clear All", command=self._clear_all, width=110).pack(side="left", padx=4)

        self.container = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                                scrollbar_button_color=COLORS["bg_secondary"])
        self.container.pack(fill="both", expand=True, padx=24, pady=10)

        self._refresh()

    def _refresh(self):
        for w in self.container.winfo_children():
            w.destroy()
        rows = self.db.list_predictions(
            search=self.search.get().strip() or None,
            outcome=self.outcome_filter.get(),
            limit=500,
        )
        if not rows:
            label(self.container, "No predictions recorded.",
                  text_color=COLORS["text_secondary"]).pack(pady=20)
            return
        for r in rows:
            self._row(r)

    def _row(self, r):
        c = card(self.container, height=64)
        c.pack(fill="x", pady=4)
        c.pack_propagate(False)

        left = ctk.CTkFrame(c, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=12, pady=8)
        label(left, f"{r.get('employee_name') or 'Unknown'}  •  {r.get('employee_id') or '-'}",
              style="body_bold").pack(anchor="w")
        label(left, f"{r.get('created_at')}  |  {r.get('risk_category') or '-'}",
              style="tiny", text_color=COLORS["text_secondary"]).pack(anchor="w")

        outcome = r.get("predicted_outcome") or "-"
        color = COLORS["danger"] if "Leave" in outcome else COLORS["success"]
        label(c, outcome, style="small", text_color=color).pack(side="left", padx=10)
        label(c, f"{fmt_pct(r.get('attrition_probability') or 0)} attrition",
              style="small", text_color=COLORS["text_secondary"]).pack(side="left", padx=10)
        label(c, r.get("model_name") or "-", style="tiny",
              text_color=COLORS["text_secondary"]).pack(side="left", padx=10)
        danger_button(c, "Delete", width=80,
                     command=lambda: self._delete(r["id"])).pack(side="right", padx=8)

    def _delete(self, pid):
        self.db.delete_prediction(pid)
        self._refresh()

    def _clear_all(self):
        if messagebox.askyesno("Confirm", "Delete ALL prediction history?"):
            self.db.clear_predictions()
            self._refresh()

    def _export(self):
        rows = self.db.list_predictions(
            search=self.search.get().strip() or None,
            outcome=self.outcome_filter.get(),
            limit=10000,
        )
        if not rows:
            messagebox.showinfo("Export", "Nothing to export.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv")])
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        messagebox.showinfo("Export", f"Saved to {path}")