"""Model Evaluation."""
import json
import os
import numpy as np
import customtkinter as ctk
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from src.theme import COLORS, card, label
from ml.evaluator import confusion, roc, pr_curve, report
from ml.trainer import load_model


class Page(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.settings = app.settings

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20, 8))
        label(hdr, "Model Evaluation", style="title").pack(side="left")

        self.info = label(self, "", style="small", text_color=COLORS["text_secondary"])
        self.info.pack(anchor="w", padx=24)

        self.scroll = ctk.CTkScrollableFrame(self, fg_color="transparent",
                                             scrollbar_button_color=COLORS["bg_secondary"])
        self.scroll.pack(fill="both", expand=True, padx=24, pady=(4, 20))

        self._render()

    def _render(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        meta = None
        if os.path.exists(self.settings["metadata_path"]):
            with open(self.settings["metadata_path"]) as f:
                meta = json.load(f)

        if not meta:
            label(self.scroll, "No trained model yet.",
                  text_color=COLORS["warning"]).pack(pady=20)
            return

        self.info.configure(
            text=f"Model: {meta['model_name']}  |  Trained: {meta['trained_at']}  "
                 f"|  Train: {meta['n_train']}  Test: {meta['n_test']}"
        )

        m = meta["metrics"]
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", pady=8)
        for k in ["accuracy", "precision", "recall", "f1", "roc_auc"]:
            c = card(row, height=80)
            c.pack(side="left", fill="x", expand=True, padx=4)
            c.pack_propagate(False)
            label(c, k.upper(), style="tiny",
                  text_color=COLORS["text_secondary"]).pack(anchor="w", padx=12, pady=(10, 0))
            label(c, f"{m.get(k, 0):.3f}", style="h2").pack(anchor="w", padx=12)

        # Plots side-by-side (needs stored data)
        try:
            pipeline, _ = load_model(self.settings)
            from ml.data_loader import load_dataset
            from sklearn.model_selection import train_test_split
            df = load_dataset(self.settings["dataset_path"], drop_sensitive=True)
            X = df.drop(columns=["Attrition"], errors="ignore")
            y = df["Attrition"]
            _, X_test, _, y_test = train_test_split(X, y, test_size=0.2,
                                                    random_state=42, stratify=y)
            y_pred = pipeline.predict(X_test)
            y_prob = pipeline.predict_proba(X_test)[:, 1]

            cm = confusion(y_test, y_pred)
            self._confusion_card(cm)

            fpr, tpr, auc_ = roc(y_test, y_prob)
            prec, rec, ap = pr_curve(y_test, y_prob)
            self._roc_pr_cards(fpr, tpr, auc_, prec, rec, ap)

            # Report
            c = card(self.scroll)
            c.pack(fill="x", pady=6)
            label(c, "Classification Report", style="h3").pack(anchor="w", padx=16, pady=(10, 4))
            txt = ctk.CTkTextbox(c, height=180, font=("Consolas", 10),
                                 fg_color=COLORS["bg_secondary"])
            txt.pack(fill="x", padx=12, pady=(0, 10))
            txt.insert("1.0", report(y_test, y_pred))
            txt.configure(state="disabled")
        except Exception as e:
            label(self.scroll, f"Could not reproduce evaluation: {e}",
                  text_color=COLORS["warning"]).pack(pady=10)

    def _confusion_card(self, cm):
        c = card(self.scroll)
        c.pack(fill="x", pady=6)
        label(c, "Confusion Matrix", style="h3").pack(anchor="w", padx=16, pady=(10, 4))
        fig = plt.Figure(figsize=(4, 3), dpi=90, facecolor=COLORS["bg_card"])
        ax = fig.add_subplot(111)
        ax.set_facecolor(COLORS["bg_card"])
        ax.imshow(cm, cmap="Purples")
        for i in range(2):
            for j in range(2):
                ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                        color="white" if cm[i, j] > cm.max() / 2 else "black",
                        fontsize=14)
        ax.set_xticks([0, 1]); ax.set_yticks([0, 1])
        ax.set_xticklabels(["Stay", "Leave"], color=COLORS["text_secondary"])
        ax.set_yticklabels(["Stay", "Leave"], color=COLORS["text_secondary"])
        ax.set_xlabel("Predicted", color=COLORS["text_secondary"])
        ax.set_ylabel("Actual", color=COLORS["text_secondary"])
        fig.tight_layout()
        cv = FigureCanvasTkAgg(fig, master=c)
        cv.draw()
        cv.get_tk_widget().configure(bg=COLORS["bg_card"], highlightthickness=0)
        cv.get_tk_widget().pack(padx=10, pady=10)

    def _roc_pr_cards(self, fpr, tpr, auc_, prec, rec, ap):
        row = ctk.CTkFrame(self.scroll, fg_color="transparent")
        row.pack(fill="x", pady=6)

        # ROC
        c = card(row)
        c.pack(side="left", fill="both", expand=True, padx=(0, 6))
        label(c, f"ROC Curve (AUC={auc_:.3f})", style="h3").pack(anchor="w", padx=16, pady=(10, 4))
        fig = plt.Figure(figsize=(4, 3), dpi=90, facecolor=COLORS["bg_card"])
        ax = fig.add_subplot(111); ax.set_facecolor(COLORS["bg_card"])
        ax.plot(fpr, tpr, color=COLORS["accent_primary"], lw=2)
        ax.plot([0, 1], [0, 1], "--", color=COLORS["text_secondary"])
        ax.set_xlabel("FPR", color=COLORS["text_secondary"])
        ax.set_ylabel("TPR", color=COLORS["text_secondary"])
        ax.tick_params(colors=COLORS["text_secondary"])
        for s in ax.spines.values():
            s.set_color(COLORS["border"])
        fig.tight_layout()
        cv = FigureCanvasTkAgg(fig, master=c)
        cv.draw()
        cv.get_tk_widget().configure(bg=COLORS["bg_card"], highlightthickness=0)
        cv.get_tk_widget().pack(padx=10, pady=10)

        # PR
        c2 = card(row)
        c2.pack(side="right", fill="both", expand=True, padx=(6, 0))
        label(c2, f"Precision-Recall (AP={ap:.3f})", style="h3").pack(anchor="w", padx=16, pady=(10, 4))
        fig2 = plt.Figure(figsize=(4, 3), dpi=90, facecolor=COLORS["bg_card"])
        ax2 = fig2.add_subplot(111); ax2.set_facecolor(COLORS["bg_card"])
        ax2.plot(rec, prec, color=COLORS["accent_secondary"], lw=2)
        ax2.set_xlabel("Recall", color=COLORS["text_secondary"])
        ax2.set_ylabel("Precision", color=COLORS["text_secondary"])
        ax2.tick_params(colors=COLORS["text_secondary"])
        for s in ax2.spines.values():
            s.set_color(COLORS["border"])
        fig2.tight_layout()
        cv2 = FigureCanvasTkAgg(fig2, master=c2)
        cv2.draw()
        cv2.get_tk_widget().configure(bg=COLORS["bg_card"], highlightthickness=0)
        cv2.get_tk_widget().pack(padx=10, pady=10)