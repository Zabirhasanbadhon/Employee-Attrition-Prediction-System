"""
Application shell — light theme variant.
Slim sidebar, minimal topbar, modern content area.
"""
import importlib
import customtkinter as ctk

from src.theme import COLORS, FONTS, RADIUS, label
from utils.image_handler import generate_logo


NAV_ITEMS = [
    ("Dashboard",      "src.dashboard",            "◉"),
    ("Employees",      "src.employee_management",  "◫"),
    ("Predict",        "src.prediction",           "✦"),
    ("Bulk Predict",   "src.bulk_prediction",      "▤"),
    ("Analytics",      "src.analytics",            "▥"),
    ("Training",       "src.model_training",       "◈"),
    ("Evaluation",     "src.model_evaluation",     "◐"),
    ("History",        "src.prediction_history",   "◷"),
    ("Reports",        "src.report_generator",     "▦"),
    ("Settings",       "src.settings",             "⚙"),
    ("About",          "src.about",                "ⓘ"),
]


class AppShell(ctk.CTk):
    def __init__(self, db, settings):
        super().__init__()
        self.db = db
        self.settings = settings

        self.title("ZaBir 👥 Employee Attrition Prediction System")
        self.geometry("1440x880")
        self.minsize(1200, 760)
        self.configure(fg_color=COLORS["bg_main"])

        self._current_key = None
        self._nav_rows = {}

        self._build_layout()
        self._navigate("Dashboard")

    # ------------------------------------------------------------------ layout
    def _build_layout(self):
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()

        right = ctk.CTkFrame(self, fg_color=COLORS["bg_main"], corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        self._build_topbar(right)

        self.content = ctk.CTkFrame(right, fg_color="transparent", corner_radius=0)
        self.content.grid(row=1, column=0, sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

    # ------------------------------------------------------------------ sidebar
    def _build_sidebar(self):
        # outer wrapper to draw a 1px separator
        wrap = ctk.CTkFrame(self, fg_color=COLORS["bg_sidebar"], corner_radius=0, width=250)
        wrap.grid(row=0, column=0, sticky="nsew")
        wrap.grid_propagate(False)
        wrap.grid_columnconfigure(0, weight=1)
        wrap.grid_rowconfigure(0, weight=1)

        sb = ctk.CTkFrame(wrap, fg_color=COLORS["bg_sidebar"], corner_radius=0)
        sb.grid(row=0, column=0, sticky="nsew")

        sep = ctk.CTkFrame(wrap, width=1, fg_color=COLORS["border"])
        sep.grid(row=0, column=1, sticky="ns")

        # ---- brand
        brand = ctk.CTkFrame(sb, fg_color="transparent", height=72)
        brand.pack(fill="x", padx=20, pady=(18, 0))
        brand.pack_propagate(False)

        logo = generate_logo(30)
        from PIL import ImageTk
        self._logo_photo = ImageTk.PhotoImage(logo)
        ctk.CTkLabel(brand, image=self._logo_photo, text="").pack(side="left")

        brand_text = ctk.CTkFrame(brand, fg_color="transparent")
        brand_text.pack(side="left", padx=(10, 0))
        label(brand_text, "ZaBir HaSan", style="h2").pack(anchor="w")
        label(brand_text, "HR Analytics", style="tiny",
              text_color=COLORS["text_dim"]).pack(anchor="w")

        ctk.CTkFrame(sb, height=1, fg_color=COLORS["border"]).pack(
            fill="x", padx=18, pady=(14, 10)
        )

        label(sb, "WORKSPACE", style="tiny",
              text_color=COLORS["text_dim"]).pack(anchor="w", padx=26, pady=(6, 6))

        # ---- nav
        nav = ctk.CTkScrollableFrame(
            sb, fg_color="transparent",
            scrollbar_button_color=COLORS["bg_secondary"],
            scrollbar_button_hover_color=COLORS["border"],
        )
        nav.pack(fill="both", expand=True, padx=10, pady=0)

        for name, module, icon in NAV_ITEMS:
            row = ctk.CTkFrame(nav, fg_color="transparent", height=38, corner_radius=8)
            row.pack(fill="x", pady=1)
            row.pack_propagate(False)

            bar = ctk.CTkFrame(row, width=3, fg_color="transparent", corner_radius=2)
            bar.pack(side="left", fill="y")

            icon_lbl = ctk.CTkLabel(row, text=icon, width=24, font=FONTS["body"],
                                    text_color=COLORS["text_dim"])
            icon_lbl.pack(side="left", padx=(10, 8))

            text_lbl = ctk.CTkLabel(row, text=name, font=FONTS["body"],
                                    text_color=COLORS["text_secondary"], anchor="w")
            text_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))

            def _on_enter(e, r=row, i=icon_lbl, t=text_lbl, n=name):
                if not self._nav_rows.get(n, {}).get("active"):
                    r.configure(fg_color=COLORS["bg_hover"])
                    i.configure(text_color=COLORS["text_main"])
                    t.configure(text_color=COLORS["text_main"])

            def _on_leave(e, r=row, i=icon_lbl, t=text_lbl, n=name):
                if not self._nav_rows.get(n, {}).get("active"):
                    r.configure(fg_color="transparent")
                    i.configure(text_color=COLORS["text_dim"])
                    t.configure(text_color=COLORS["text_secondary"])

            def _click(e, n=name):
                self._navigate(n)

            for w in (row, icon_lbl, text_lbl):
                w.bind("<Enter>", _on_enter)
                w.bind("<Leave>", _on_leave)
                w.bind("<Button-1>", _click)

            self._nav_rows[name] = {
                "row": row, "bar": bar, "icon": icon_lbl, "text": text_lbl,
                "active": False,
            }

        # ---- footer
        ctk.CTkFrame(sb, height=1, fg_color=COLORS["border"]).pack(
            fill="x", padx=18, pady=(10, 8)
        )
        footer = ctk.CTkFrame(sb, fg_color="transparent")
        footer.pack(fill="x", padx=20, pady=(0, 16))
        label(footer, "Signed in as", style="tiny",
              text_color=COLORS["text_dim"]).pack(anchor="w")
        label(footer, "Administrator", style="body_bold").pack(anchor="w", pady=(2, 0))
        label(footer, "v1.0.0 · build 240", style="tiny",
              text_color=COLORS["text_dim"]).pack(anchor="w", pady=(6, 0))

    # ------------------------------------------------------------------ topbar
    def _build_topbar(self, parent):
        bar = ctk.CTkFrame(parent, height=64, fg_color=COLORS["bg_main"], corner_radius=0)
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)

        inner = ctk.CTkFrame(bar, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=28, pady=14)

        self._topbar_title = label(inner, "Dashboard", style="h1")
        self._topbar_title.pack(side="left")

        pill_frame = ctk.CTkFrame(inner, fg_color="transparent")
        pill_frame.pack(side="right")

        # light pill
        self._status_pill = ctk.CTkLabel(
            pill_frame, text="● Online",
            fg_color=COLORS["bg_card"],
            text_color=COLORS["success"],
            corner_radius=RADIUS["sm"],
            font=FONTS["tiny"],
            padx=10, pady=4,
            border_width=1,
            border_color=COLORS["border"],
        )
        self._status_pill.pack(side="right")

    # ------------------------------------------------------------------ nav
    def _navigate(self, key):
        if key == self._current_key:
            return

        for name, refs in self._nav_rows.items():
            if name == key:
                refs["active"] = True
                refs["row"].configure(fg_color=COLORS["bg_hover"])
                refs["bar"].configure(fg_color=COLORS["accent_primary"])
                refs["icon"].configure(text_color=COLORS["accent_primary"])
                refs["text"].configure(text_color=COLORS["text_main"])
            else:
                refs["active"] = False
                refs["row"].configure(fg_color="transparent")
                refs["bar"].configure(fg_color="transparent")
                refs["icon"].configure(text_color=COLORS["text_dim"])
                refs["text"].configure(text_color=COLORS["text_secondary"])

        self._topbar_title.configure(text=key)

        for w in self.content.winfo_children():
            w.destroy()

        try:
            module = self._load_module(key)
            page = module.Page(self.content, app=self)
            page.pack(fill="both", expand=True)
        except Exception as e:
            import traceback; traceback.print_exc()
            err = ctk.CTkFrame(self.content, fg_color=COLORS["bg_card"],
                               corner_radius=RADIUS["md"], border_width=1,
                               border_color=COLORS["border"])
            err.pack(fill="both", expand=True, padx=28, pady=28)
            label(err, f"Failed to load '{key}': {e}",
                  text_color=COLORS["danger"]).pack(pady=40)

        self._current_key = key

    def _load_module(self, key):
        for name, path, _ in NAV_ITEMS:
            if name == key:
                return importlib.import_module(path)
        raise KeyError(key)