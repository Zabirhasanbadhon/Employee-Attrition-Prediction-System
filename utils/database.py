"""SQLite database utility."""
import os
import sqlite3
import threading
from contextlib import contextmanager

from utils.helpers import DIRS, now_iso
from utils.logger import setup_logger

logger = setup_logger(__name__)

DB_PATH = os.path.join(DIRS["database"], "employee.db")


class DatabaseManager:
    def __init__(self, db_path=DB_PATH):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._lock = threading.RLock()
        self._conn = None

    def _connect(self):
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA foreign_keys = ON")
        return self._conn

    def initialize(self):
        with self._lock:
            conn = self._connect()
            c = conn.cursor()
            c.executescript(
                """
                CREATE TABLE IF NOT EXISTS employees (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employee_id TEXT UNIQUE NOT NULL,
                    name TEXT,
                    age INTEGER,
                    gender TEXT,
                    department TEXT,
                    job_role TEXT,
                    monthly_income REAL,
                    job_satisfaction INTEGER,
                    environment_satisfaction INTEGER,
                    work_life_balance INTEGER,
                    years_at_company INTEGER,
                    years_in_current_role INTEGER,
                    years_since_last_promotion INTEGER,
                    total_working_years INTEGER,
                    overtime TEXT,
                    business_travel TEXT,
                    job_involvement INTEGER,
                    performance_rating INTEGER,
                    distance_from_home INTEGER,
                    stock_option_level INTEGER,
                    training_times_last_year INTEGER,
                    num_companies_worked INTEGER,
                    profile_picture TEXT,
                    created_at TEXT,
                    updated_at TEXT
                );

                CREATE TABLE IF NOT EXISTS prediction_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    employee_id TEXT,
                    employee_name TEXT,
                    predicted_outcome TEXT,
                    attrition_probability REAL,
                    stay_probability REAL,
                    risk_category TEXT,
                    model_name TEXT,
                    threshold REAL,
                    features_json TEXT,
                    explanation_json TEXT,
                    created_at TEXT
                );

                CREATE TABLE IF NOT EXISTS model_metadata (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_name TEXT,
                    trained_at TEXT,
                    metrics_json TEXT,
                    features_json TEXT,
                    dataset_rows INTEGER,
                    is_active INTEGER DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS application_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT
                );
                """
            )
            conn.commit()
            logger.info("Database initialized at %s", self.db_path)

    @contextmanager
    def cursor(self):
        with self._lock:
            conn = self._connect()
            cur = conn.cursor()
            try:
                yield cur
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                cur.close()

    def close(self):
        with self._lock:
            if self._conn is not None:
                try:
                    self._conn.close()
                except Exception:
                    pass
                self._conn = None

    # ---------- Employees ----------
    EMP_FIELDS = [
        "employee_id", "name", "age", "gender", "department", "job_role",
        "monthly_income", "job_satisfaction", "environment_satisfaction",
        "work_life_balance", "years_at_company", "years_in_current_role",
        "years_since_last_promotion", "total_working_years", "overtime",
        "business_travel", "job_involvement", "performance_rating",
        "distance_from_home", "stock_option_level", "training_times_last_year",
        "num_companies_worked", "profile_picture",
    ]

    def add_employee(self, data: dict):
        fields = [f for f in self.EMP_FIELDS if f in data]
        now = now_iso()
        cols = fields + ["created_at", "updated_at"]
        vals = [data.get(f) for f in fields] + [now, now]
        placeholders = ",".join("?" for _ in cols)
        with self.cursor() as cur:
            cur.execute(
                f"INSERT INTO employees ({','.join(cols)}) VALUES ({placeholders})",
                vals,
            )
            return cur.lastrowid

    def update_employee(self, employee_id, data: dict):
        fields = [f for f in self.EMP_FIELDS if f in data]
        set_clause = ",".join(f"{f}=?" for f in fields) + ",updated_at=?"
        vals = [data[f] for f in fields] + [now_iso(), employee_id]
        with self.cursor() as cur:
            cur.execute(
                f"UPDATE employees SET {set_clause} WHERE employee_id=?", vals
            )
            return cur.rowcount

    def delete_employee(self, employee_id):
        with self.cursor() as cur:
            cur.execute("DELETE FROM employees WHERE employee_id=?", (employee_id,))
            return cur.rowcount

    def get_employee(self, employee_id):
        with self.cursor() as cur:
            cur.execute("SELECT * FROM employees WHERE employee_id=?", (employee_id,))
            row = cur.fetchone()
            return dict(row) if row else None

    def list_employees(self, search=None, department=None):
        q = "SELECT * FROM employees WHERE 1=1"
        params = []
        if search:
            q += " AND (employee_id LIKE ? OR name LIKE ? OR job_role LIKE ?)"
            s = f"%{search}%"
            params += [s, s, s]
        if department and department != "All":
            q += " AND department=?"
            params.append(department)
        q += " ORDER BY id DESC"
        with self.cursor() as cur:
            cur.execute(q, params)
            return [dict(r) for r in cur.fetchall()]

    def count_employees(self):
        with self.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM employees")
            return cur.fetchone()[0]

    # ---------- Predictions ----------
    def add_prediction(self, payload: dict):
        cols = [
            "employee_id", "employee_name", "predicted_outcome",
            "attrition_probability", "stay_probability", "risk_category",
            "model_name", "threshold", "features_json", "explanation_json",
            "created_at",
        ]
        vals = [payload.get(c) for c in cols[:-1]] + [now_iso()]
        placeholders = ",".join("?" for _ in cols)
        with self.cursor() as cur:
            cur.execute(
                f"INSERT INTO prediction_history ({','.join(cols)}) VALUES ({placeholders})",
                vals,
            )
            return cur.lastrowid

    def list_predictions(self, search=None, outcome=None, limit=500):
        q = "SELECT * FROM prediction_history WHERE 1=1"
        params = []
        if search:
            q += " AND (employee_id LIKE ? OR employee_name LIKE ?)"
            s = f"%{search}%"
            params += [s, s]
        if outcome and outcome != "All":
            q += " AND predicted_outcome=?"
            params.append(outcome)
        q += " ORDER BY id DESC LIMIT ?"
        params.append(limit)
        with self.cursor() as cur:
            cur.execute(q, params)
            return [dict(r) for r in cur.fetchall()]

    def delete_prediction(self, pred_id):
        with self.cursor() as cur:
            cur.execute("DELETE FROM prediction_history WHERE id=?", (pred_id,))

    def clear_predictions(self):
        with self.cursor() as cur:
            cur.execute("DELETE FROM prediction_history")

    def count_predictions(self):
        with self.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM prediction_history")
            return cur.fetchone()[0]

    def prediction_stats(self):
        with self.cursor() as cur:
            cur.execute(
                "SELECT predicted_outcome, COUNT(*) c FROM prediction_history GROUP BY predicted_outcome"
            )
            return {r["predicted_outcome"]: r["c"] for r in cur.fetchall()}

    # ---------- Model metadata ----------
    def save_model_metadata(self, model_name, metrics, features, dataset_rows):
        import json
        with self.cursor() as cur:
            cur.execute("UPDATE model_metadata SET is_active=0")
            cur.execute(
                """INSERT INTO model_metadata
                (model_name, trained_at, metrics_json, features_json, dataset_rows, is_active)
                VALUES (?,?,?,?,?,1)""",
                (
                    model_name,
                    now_iso(),
                    json.dumps(metrics),
                    json.dumps(features),
                    dataset_rows,
                ),
            )

    def active_model_metadata(self):
        with self.cursor() as cur:
            cur.execute("SELECT * FROM model_metadata WHERE is_active=1 ORDER BY id DESC LIMIT 1")
            row = cur.fetchone()
            return dict(row) if row else None

    # ---------- Backup ----------
    def backup_to(self, dest_path):
        import shutil
        with self._lock:
            self._connect().commit()
            shutil.copy2(self.db_path, dest_path)