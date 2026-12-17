"""Employee Management: CRUD + pictures."""
import os
import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import ImageTk

from src.theme import COLORS, FONTS, card, label, primary_button, secondary_button, danger_button, entry, dropdown
from utils.validators import validate_employee
from utils.image_handler import circular_avatar, to_ctk_image
from utils.helpers import DIRS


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
        self._avatar_cache = []

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=24, pady=(20, 8))
        label(hdr, "Employee Management", style="title").pack(side="left")
        primary_button(hdr, "+ Add Employee", command=self._open_add, width=150).pack(side="right")

        # Search
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=24, pady=4)
        self.search_entry = entry(bar, "Search by ID, name, or role...")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.search_entry.bind("<Return>", lambda e: self._refresh())

        self.dept_filter = dropdown(bar, ["All"] + DEPARTMENTS, default="All")
        self.dept_filter.pack(side="left", padx=6)
        secondary_button(bar, "Search", command=self._refresh, width=100).pack(side="left", padx=6)

        # List frame
        self.list_container = ctk.CTkScrollableFrame(
            self, fg_color="transparent",
            scrollbar_button_color=COLORS["bg_secondary"],
        )
        self.list_container.pack(fill="both", expand=True, padx=24, pady=10)

        self._refresh()

    def _refresh(self):
        for w in self.list_container.winfo_children():
            w.destroy()
        self._avatar_cache.clear()

        employees = self.db.list_employees(
            search=self.search_entry.get().strip() or None,
            department=self.dept_filter.get(),
        )

        if not employees:
            label(self.list_container, "No employees found.",
                  text_color=COLORS["text_secondary"]).pack(pady=20)
            return

        for emp in employees:
            self._build_row(emp)

    def _build_row(self, emp):
        row = card(self.list_container, height=72)
        row.pack(fill="x", pady=4)
        row.pack_propagate(False)

        # Avatar
        avatar = circular_avatar(
            emp.get("profile_picture"), 44,
            (emp.get("name") or "?")[:2],
        )
        photo = to_ctk_image(avatar)
        self._avatar_cache.append(photo)
        av_label = ctk.CTkLabel(row, image=photo, text="")
        av_label.pack(side="left", padx=(12, 6), pady=12)

        # Info
        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=6, pady=8)
        label(info, f"{emp.get('name') or 'Unknown'}  •  {emp['employee_id']}",
              style="body_bold").pack(anchor="w")
        label(info, f"{emp.get('department') or '-'}  |  {emp.get('job_role') or '-'}",
              style="small", text_color=COLORS["text_secondary"]).pack(anchor="w")

        # Actions
        btns = ctk.CTkFrame(row, fg_color="transparent")
        btns.pack(side="right", padx=12)
        secondary_button(btns, "View", width=70,
                        command=lambda: self._view(emp)).pack(side="left", padx=4)
        secondary_button(btns, "Edit", width=70,
                        command=lambda: self._open_edit(emp)).pack(side="left", padx=4)
        danger_button(btns, "Delete", width=80,
                     command=lambda: self._delete(emp)).pack(side="left", padx=4)

    def _open_add(self):
        EmployeeForm(self, None, self._refresh)

    def _open_edit(self, emp):
        EmployeeForm(self, emp, self._refresh)

    def _delete(self, emp):
        if messagebox.askyesno("Confirm Delete",
                               f"Delete employee {emp['employee_id']}?"):
            self.db.delete_employee(emp["employee_id"])
            self._refresh()

    def _view(self, emp):
        dlg = ctk.CTkToplevel(self)
        dlg.title(f"Employee {emp['employee_id']}")
        dlg.geometry("500x620")
        dlg.configure(fg_color=COLORS["bg_main"])

        body = ctk.CTkScrollableFrame(dlg, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=20)

        avatar = circular_avatar(emp.get("profile_picture"), 100, (emp.get("name") or "?")[:2])
        photo = to_ctk_image(avatar)
        lbl = ctk.CTkLabel(body, image=photo, text="")
        lbl.image = photo
        lbl.pack(pady=10)

        label(body, emp.get("name") or "Unknown", style="h1").pack()
        label(body, emp["employee_id"], style="small",
              text_color=COLORS["text_secondary"]).pack(pady=(0, 20))

        fields = [
            ("Age", emp.get("age")),
            ("Gender", emp.get("gender")),
            ("Department", emp.get("department")),
            ("Job Role", emp.get("job_role")),
            ("Monthly Income", emp.get("monthly_income")),
            ("Job Satisfaction", emp.get("job_satisfaction")),
            ("Environment Satisfaction", emp.get("environment_satisfaction")),
            ("Work-Life Balance", emp.get("work_life_balance")),
            ("Years at Company", emp.get("years_at_company")),
            ("Years in Current Role", emp.get("years_in_current_role")),
            ("Years Since Last Promotion", emp.get("years_since_last_promotion")),
            ("Total Working Years", emp.get("total_working_years")),
            ("Overtime", emp.get("overtime")),
            ("Business Travel", emp.get("business_travel")),
            ("Job Involvement", emp.get("job_involvement")),
            ("Performance Rating", emp.get("performance_rating")),
            ("Distance From Home", emp.get("distance_from_home")),
            ("Stock Option Level", emp.get("stock_option_level")),
            ("Training Times Last Year", emp.get("training_times_last_year")),
            ("Num Companies Worked", emp.get("num_companies_worked")),
        ]
        for k, v in fields:
            r = ctk.CTkFrame(body, fg_color="transparent")
            r.pack(fill="x", pady=2)
            label(r, f"{k}:", style="small",
                  text_color=COLORS["text_secondary"]).pack(side="left")
            label(r, str(v if v is not None else "-"), style="small").pack(side="right")


class EmployeeForm(ctk.CTkToplevel):
    def __init__(self, parent, existing, on_saved):
        super().__init__(parent)
        self.db = parent.db
        self.existing = existing
        self.on_saved = on_saved
        self._picture_path = existing.get("profile_picture") if existing else None
        self._avatar_photo = None

        self.title("Edit Employee" if existing else "Add Employee")
        self.geometry("720x760")
        self.configure(fg_color=COLORS["bg_main"])
        self.grab_set()

        self._build()

    def _build(self):
        container = ctk.CTkScrollableFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # Profile picture
        avatar_row = ctk.CTkFrame(container, fg_color="transparent")
        avatar_row.pack(fill="x", pady=10)
        self._render_avatar(avatar_row)
        self.avatar_row = avatar_row

        # Fields
        self.fields = {}
        def add_field(parent, key, label_text, widget_kind="entry", **kw):
            row = ctk.CTkFrame(parent, fg_color="transparent")
            row.pack(fill="x", pady=4)
            label(row, label_text, style="small").pack(anchor="w")
            if widget_kind == "entry":
                w = entry(row)
            elif widget_kind == "dropdown":
                w = dropdown(row, kw["values"], default=kw.get("default", ""))
            w.pack(fill="x", pady=(2, 0))
            val = None
            if self.existing:
                val = self.existing.get(key)
            if val is not None:
                w.insert(0, str(val)) if widget_kind == "entry" else w.set(str(val))
            self.fields[key] = w

        add_field(container, "employee_id", "Employee ID *")
        add_field(container, "name", "Full Name *")
        add_field(container, "age", "Age *")

        self.fields["gender"] = self._dropdown_row(container, "Gender", GENDERS)
        self.fields["department"] = self._dropdown_row(container, "Department", DEPARTMENTS)
        self.fields["job_role"] = self._dropdown_row(container, "Job Role", JOB_ROLES)

        add_field(container, "monthly_income", "Monthly Income *")

        add_field(container, "job_satisfaction", "Job Satisfaction (1-4)")
        add_field(container, "environment_satisfaction", "Environment Satisfaction (1-4)")
        add_field(container, "work_life_balance", "Work-Life Balance (1-4)")
        add_field(container, "job_involvement", "Job Involvement (1-4)")
        add_field(container, "performance_rating", "Performance Rating (1-4)")
        add_field(container, "years_at_company", "Years at Company")
        add_field(container, "years_in_current_role", "Years in Current Role")
        add_field(container, "years_since_last_promotion", "Years Since Last Promotion")
        add_field(container, "total_working_years", "Total Working Years")
        add_field(container, "distance_from_home", "Distance From Home")
        add_field(container, "stock_option_level", "Stock Option Level (0-3)")
        add_field(container, "training_times_last_year", "Training Times Last Year")
        add_field(container, "num_companies_worked", "Num Companies Worked")

        self.fields["overtime"] = self._dropdown_row(container, "Overtime", OVERTIME)
        self.fields["business_travel"] = self._dropdown_row(container, "Business Travel", BUSINESS_TRAVEL)

        # Save button
        btns = ctk.CTkFrame(container, fg_color="transparent")
        btns.pack(fill="x", pady=20)
        primary_button(btns, "Save Employee", command=self._save).pack(side="right", padx=4)
        secondary_button(btns, "Cancel", command=self.destroy).pack(side="right", padx=4)

    def _dropdown_row(self, container, text, values):
        row = ctk.CTkFrame(container, fg_color="transparent")
        row.pack(fill="x", pady=4)
        label(row, text, style="small").pack(anchor="w")
        cb = dropdown(row, values, default=values[0])
        cb.pack(fill="x", pady=(2, 0))
        if self.existing and self.existing.get(text.lower().replace(" ", "_")) is not None:
            cb.set(str(self.existing[text.lower().replace(" ", "_")]))
        return cb

    def _render_avatar(self, parent):
        for w in parent.winfo_children():
            w.destroy()
        initials = ""
        name_w = self.fields.get("name") if hasattr(self, "fields") else None
        avatar = circular_avatar(self._picture_path, 72, initials)
        photo = to_ctk_image(avatar)
        self._avatar_photo = photo
        lbl = ctk.CTkLabel(parent, image=photo, text="")
        lbl.pack(side="left", padx=10)
        secondary_button(parent, "Upload Photo", width=130,
                        command=self._pick_photo).pack(side="left", padx=4)

    def _pick_photo(self):
        path = filedialog.askopenfilename(
            title="Select employee photo",
            filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.gif")],
        )
        if not path:
            return
        dest_dir = os.path.join(DIRS["images"], "employees")
        os.makedirs(dest_dir, exist_ok=True)
        ext = os.path.splitext(path)[1]
        import shutil, uuid
        dest = os.path.join(dest_dir, f"{uuid.uuid4().hex}{ext}")
        shutil.copy2(path, dest)
        self._picture_path = dest
        self._render_avatar(self.avatar_row)

    def _collect(self):
        data = {}
        for k, w in self.fields.items():
            if isinstance(w, ctk.CTkComboBox):
                data[k] = w.get()
            else:
                v = w.get().strip()
                data[k] = v
        # convert numeric fields
        for k in ["age", "job_satisfaction", "environment_satisfaction",
                  "work_life_balance", "job_involvement", "performance_rating",
                  "years_at_company", "years_in_current_role",
                  "years_since_last_promotion", "total_working_years",
                  "distance_from_home", "stock_option_level",
                  "training_times_last_year", "num_companies_worked"]:
            try:
                data[k] = int(float(data[k])) if data[k] != "" else None
            except Exception:
                data[k] = None
        try:
            data["monthly_income"] = float(data["monthly_income"])
        except Exception:
            data["monthly_income"] = None
        data["profile_picture"] = self._picture_path
        return data

    def _save(self):
        data = self._collect()
        errors = validate_employee(data)
        if errors:
            messagebox.showerror("Validation Error", "\n".join(errors))
            return
        try:
            if self.existing:
                self.db.update_employee(self.existing["employee_id"], data)
            else:
                self.db.add_employee(data)
            self.on_saved()
            self.destroy()
        except Exception as e:
            messagebox.showerror("Save Failed", str(e))