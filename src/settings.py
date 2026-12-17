"""Settings module."""
import os
import customtkinter as ctk
from tkinter import filedialog, messagebox

from src.theme import COLORS, card, label, primary_button, secondary_button, entry
from utils.helpers import save_settings


class Page(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.settings = app.settings

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20, 8))
        label(hdr, "Settings", style="title").pack(side="left")

        body = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                      scrollbar_button_color=COLORS["bg_secondary"])
        body.pack(fill="both", expand=True, padx=24, pady=8)

        # Paths
        c = card(body)
        c.pack(fill="x", pady=6)
        label(c, "Paths", style="h3").pack(anchor="w", padx=16, pady=(12, 4))
        self.dataset_entry = self._path_row(c, "Dataset path", self.settings["dataset_path"])
        self.model_entry = self._path_row(c, "Model path", self.settings["model_path"])
        self.export_entry = self._path_row(c, "Export directory", self.settings["export_dir"])

        # Prediction
        c2 = card(body)
        c2.pack(fill="x", pady=6)
        label(c2, "Prediction", style="h3").pack(anchor="w", padx=16, pady=(12, 4))
        self.threshold_entry = self._path_row(
            c2, "Prediction threshold (0-1)",
            str(self.settings.get("prediction_threshold", 0.5))
        )

        # Actions
        btns = ctk.CTkFrame(body, fg_color="transparent")
        btns.pack(fill="x", pady=14)
        primary_button(btns, "Save Settings", command=self._save).pack(side="left", padx=4)
        secondary_button(btns, "Backup Database", command=self._backup_db).pack(side="left", padx=4)

        danger = ctk.CTkFrame(body, fg_color="transparent")
        danger.pack(fill="x", pady=14)
        from src.theme import danger_button
        danger_button(danger, "Clear Prediction History",
                     command=self._clear_history).pack(side="left", padx=4)

    def _path_row(self, parent, text, value):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=4)
        label(row, text, style="small").pack(anchor="w")
        e = entry(row)
        e.pack(fill="x", pady=(2, 0))
        e.insert(0, value)
        return e

    def _save(self):
        try:
            thr = float(self.threshold_entry.get())
            if not (0 < thr < 1):
                raise ValueError("Threshold must be in (0, 1).")
            self.settings["dataset_path"] = self.dataset_entry.get().strip()
            self.settings["model_path"] = self.model_entry.get().strip()
            self.settings["export_dir"] = self.export_entry.get().strip()
            self.settings["prediction_threshold"] = thr
            save_settings(self.settings)
            messagebox.showinfo("Saved", "Settings updated.")
        except Exception as e:
            messagebox.showerror("Save Failed", str(e))

    def _backup_db(self):
        path = filedialog.asksaveasfilename(defaultextension=".db",
                                            filetypes=[("SQLite DB", "*.db")])
        if not path:
            return
        try:
            self.app.db.backup_to(path)
            messagebox.showinfo("Backup", f"Saved to {path}")
        except Exception as e:
            messagebox.showerror("Backup Failed", str(e))

    def _clear_history(self):
        if messagebox.askyesno("Confirm", "Delete all prediction history?"):
            self.app.db.clear_predictions()
            messagebox.showinfo("Done", "Prediction history cleared.")