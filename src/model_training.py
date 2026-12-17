"""Model Training module."""
import os
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox

from src.theme import COLORS, card, label, primary_button, secondary_button, dropdown
from ml.data_loader import load_dataset, dataset_summary
from ml.trainer import train_all, save_best, ALGORITHMS
from utils.helpers import DIRS


class Page(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.settings = app.settings
        self._df = None
        self._training_out = None

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20, 8))
        label(hdr, "Model Training", style="title").pack(side="left")

        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=24, pady=4)
        primary_button(bar, "Load Dataset", command=self._load, width=140).pack(side="left", padx=4)
        secondary_button(bar, "Validate", command=self._validate, width=110).pack(side="left", padx=4)
        primary_button(bar, "Train Models", command=self._train, width=140).pack(side="left", padx=4)
        primary_button(bar, "Save Best Model", command=self._save, width=160).pack(side="left", padx=4)

        self.info = ctk.CTkTextbox(self, fg_color=COLORS["bg_card"], height=180,
                                   font=("Consolas", 11))
        self.info.pack(fill="x", padx=24, pady=8)

        self.progress = ctk.CTkProgressBar(self, height=12)
        self.progress.pack(fill="x", padx=24, pady=(0, 6))
        self.progress.set(0)

        self.status = label(self, "Idle.", style="small",
                            text_color=COLORS["text_secondary"])
        self.status.pack(anchor="w", padx=24)

        self.results = ctk.CTkTextbox(self, fg_color=COLORS["bg_card"],
                                      font=("Consolas", 11))
        self.results.pack(fill="both", expand=True, padx=24, pady=(4, 20))

    def _log(self, txt):
        self.info.insert("end", txt + "\n")
        self.info.see("end")

    def _load(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            self._df = load_dataset(path, drop_sensitive=True)
            self.settings["dataset_path"] = path
            from utils.helpers import save_settings
            save_settings(self.settings)
            s = dataset_summary(self._df)
            self.info.delete("1.0", "end")
            self._log(f"Loaded: {path}")
            self._log(f"Rows: {s['rows']}  Columns: {s['columns']}")
            self._log(f"Target distribution: {s['target_distribution']}")
            self._log(f"Missing: {s['missing']}  Duplicates dropped: {s['duplicates']}")
            self.status.configure(text="Dataset loaded.")
        except Exception as e:
            messagebox.showerror("Load Failed", str(e))

    def _validate(self):
        if self._df is None:
            # try load from settings
            if os.path.exists(self.settings["dataset_path"]):
                try:
                    self._df = load_dataset(self.settings["dataset_path"], drop_sensitive=True)
                except Exception as e:
                    messagebox.showerror("Validate", str(e))
                    return
            else:
                messagebox.showwarning("Validate", "No dataset loaded.")
                return
        s = dataset_summary(self._df)
        self.status.configure(
            text=f"Valid: {s['rows']} rows, target counts {s['target_distribution']}"
        )

    def _train(self):
        if self._df is None:
            if not os.path.exists(self.settings["dataset_path"]):
                messagebox.showerror("No Data", "Load a dataset first.")
                return
            self._df = load_dataset(self.settings["dataset_path"], drop_sensitive=True)

        self.results.delete("1.0", "end")
        self.status.configure(text="Training...")
        self.progress.set(0)

        def cb(done, total, msg):
            self.after(0, lambda: (
                self.progress.set(done / max(total, 1)),
                self.status.configure(text=msg),
                self._log(msg),
            ))

        def work():
            try:
                out = train_all(self._df, progress_cb=cb)
                self.after(0, lambda: self._display_results(out))
            except Exception as e:
                import traceback
                traceback.print_exc()
                self.after(0, lambda: messagebox.showerror("Training Failed", str(e)))

        threading.Thread(target=work, daemon=True).start()

    def _display_results(self, out):
        self._training_out = out
        lines = []
        for name, r in out["results"].items():
            if "error" in r:
                lines.append(f"{name}: FAILED — {r['error']}")
                continue
            m = r["metrics"]
            lines.append(
                f"{name:20s} acc={m['accuracy']:.3f} prec={m['precision']:.3f} "
                f"rec={m['recall']:.3f} f1={m['f1']:.3f} auc={m['roc_auc']:.3f}"
            )
        lines.append(f"\n★ Best model (F1-weighted): {out['best']}")
        self.results.insert("1.0", "\n".join(lines))
        self.status.configure(text=f"Training complete. Best: {out['best']}")

    def _save(self):
        if self._training_out is None:
            messagebox.showwarning("Save", "Train models first.")
            return
        try:
            meta = save_best(self._training_out, self.settings)
            messagebox.showinfo("Saved",
                                f"Best model saved: {meta['model_name']}\n"
                                f"F1={meta['metrics']['f1']:.3f}")
        except Exception as e:
            messagebox.showerror("Save Failed", str(e))