"""Input validation helpers."""

def is_int(v, lo=None, hi=None):
    try:
        iv = int(float(v))
    except (TypeError, ValueError):
        return False
    if lo is not None and iv < lo:
        return False
    if hi is not None and iv > hi:
        return False
    return True


def is_float(v, lo=None, hi=None):
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return False
    if lo is not None and fv < lo:
        return False
    if hi is not None and fv > hi:
        return False
    return True


def not_empty(v):
    return v is not None and str(v).strip() != ""


def validate_employee(data: dict):
    errors = []
    if not not_empty(data.get("employee_id")):
        errors.append("Employee ID is required.")
    if not not_empty(data.get("name")):
        errors.append("Name is required.")
    if not is_int(data.get("age"), 18, 100):
        errors.append("Age must be 18–100.")
    if not is_float(data.get("monthly_income"), 0):
        errors.append("Monthly income must be a positive number.")
    for f, lo, hi in [
        ("job_satisfaction", 1, 4),
        ("environment_satisfaction", 1, 4),
        ("work_life_balance", 1, 4),
        ("job_involvement", 1, 4),
        ("performance_rating", 1, 4),
        ("stock_option_level", 0, 3),
    ]:
        if not is_int(data.get(f), lo, hi):
            errors.append(f"{f.replace('_', ' ').title()} must be {lo}–{hi}.")
    for f in [
        "years_at_company", "years_in_current_role",
        "years_since_last_promotion", "total_working_years",
        "distance_from_home", "training_times_last_year",
        "num_companies_worked",
    ]:
        if not is_int(data.get(f), 0):
            errors.append(f"{f.replace('_', ' ').title()} must be a non-negative integer.")
    return errors