# utils/emp_history.py  —  InsightSQL v3.1
# Employee History Module  |  Manager-only access
# Stores and retrieves employee activity/history records.

import os
import sqlite3
from datetime import datetime
from typing import Optional
import pandas as pd

# ─────────────────────────────────────────────────────────────
# DB PATH — sits alongside insightsql_auth.db
# ─────────────────────────────────────────────────────────────
_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HIST_DB_PATH = os.path.join(_BASE, "insightsql_emp_history.db")


# ─────────────────────────────────────────────────────────────
# ACTIVITY CATALOGUE
# ─────────────────────────────────────────────────────────────
ACTIVITY_TYPES = [
    "Onboarding",
    "Department Transfer",
    "Promotion / Role Change",
    "Salary Revision",
    "Performance Review",
    "Training Completed",
    "Leave Taken",
    "Project Assignment",
    "Project Completion",
    "Warning Issued",
    "Appreciation / Award",
    "Resignation / Offboarding",
    "Record Update",
    "Other",
]

STATUS_OPTIONS = [
    "Completed",
    "Pending",
    "In Progress",
    "Approved",
    "Rejected",
    "Under Review",
    "Cancelled",
]


# ─────────────────────────────────────────────────────────────
# DB HELPERS
# ─────────────────────────────────────────────────────────────
def _conn():
    c = sqlite3.connect(HIST_DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_history_db():
    """Create employee_history table and seed sample records on first run."""
    c = _conn()
    cur = c.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS employee_history (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id   TEXT    NOT NULL,
            employee_name TEXT    NOT NULL,
            department    TEXT    NOT NULL,
            designation   TEXT    NOT NULL,
            activity      TEXT    NOT NULL,
            description   TEXT,
            activity_date TEXT    NOT NULL,
            activity_time TEXT    NOT NULL,
            recorded_by   TEXT    NOT NULL DEFAULT 'Manager',
            status        TEXT    NOT NULL DEFAULT 'Completed',
            remarks       TEXT,
            created_at    TEXT    NOT NULL
        )
    """)
    c.commit()

    # Seed sample data only if table is empty
    if cur.execute("SELECT COUNT(*) FROM employee_history").fetchone()[0] == 0:
        _seed_sample_data(cur)
        c.commit()

    c.close()


def _seed_sample_data(cur):
    """Insert realistic sample employee history records."""
    now = datetime.now()

    records = [
        # (emp_id, name, dept, designation, activity, description, date, time, recorded_by, status, remarks)
        ("EMP001","Arjun Sharma","Engineering","Senior Developer",
         "Promotion / Role Change","Promoted from Developer to Senior Developer",
         "2024-01-15","09:30:00","admin","Completed","Excellent performance in 2023"),
        ("EMP002","Priya Mehta","Marketing","Marketing Analyst",
         "Onboarding","New employee joined the Marketing team",
         "2024-02-01","10:00:00","admin","Completed","Graduate trainee batch 2024"),
        ("EMP003","Ravi Kumar","Sales","Sales Executive",
         "Performance Review","Quarterly performance review – Q1 2024",
         "2024-03-31","14:00:00","manager","Completed","Target achieved: 112%"),
        ("EMP004","Sunita Patel","Finance","Financial Analyst",
         "Training Completed","Advanced Excel & Power BI certification",
         "2024-04-10","11:00:00","admin","Completed","Score: 94/100"),
        ("EMP001","Arjun Sharma","Engineering","Senior Developer",
         "Project Assignment","Assigned to InsightSQL v3.0 backend module",
         "2024-04-15","09:00:00","manager","In Progress","Expected completion: June 2024"),
        ("EMP005","Meera Nair","HR","HR Executive",
         "Salary Revision","Annual salary increment – 12% hike",
         "2024-04-01","12:00:00","admin","Approved","Effective from April 2024"),
        ("EMP006","Deepak Joshi","Operations","Operations Manager",
         "Department Transfer","Transferred from Logistics to Operations",
         "2024-03-01","10:30:00","admin","Completed","Lateral transfer per request"),
        ("EMP002","Priya Mehta","Marketing","Marketing Analyst",
         "Leave Taken","Casual leave — personal reasons",
         "2024-04-22","08:00:00","manager","Approved","3 days CL approved"),
        ("EMP003","Ravi Kumar","Sales","Sales Executive",
         "Appreciation / Award","Best Performer Award – Q1 2024",
         "2024-04-05","16:00:00","admin","Completed","Certificate and ₹5000 bonus"),
        ("EMP007","Kavya Reddy","Product","Product Manager",
         "Project Completion","Launched InsightSQL v2.0 to production",
         "2024-03-20","17:30:00","admin","Completed","On-time delivery"),
        ("EMP008","Ankit Verma","Engineering","Junior Developer",
         "Warning Issued","Repeated late arrivals – first formal warning",
         "2024-04-18","10:00:00","manager","Completed","Employee counselled"),
        ("EMP005","Meera Nair","HR","HR Executive",
         "Training Completed","Labor Law compliance training",
         "2024-04-25","09:00:00","admin","Completed","Mandatory certification"),
        ("EMP007","Kavya Reddy","Product","Product Manager",
         "Promotion / Role Change","Promoted to Senior Product Manager",
         "2024-05-01","09:30:00","admin","Completed","Based on Q1 evaluation"),
        ("EMP004","Sunita Patel","Finance","Senior Financial Analyst",
         "Project Assignment","Assigned to FY2025 budget planning",
         "2024-05-05","11:00:00","manager","In Progress","Deadline: June 30"),
        ("EMP009","Rohit Singh","Legal","Legal Counsel",
         "Onboarding","Joined Legal department as Counsel",
         "2024-05-10","10:00:00","admin","Completed","Experienced hire – 5 years"),
        ("EMP006","Deepak Joshi","Operations","Operations Manager",
         "Performance Review","Annual performance review 2023–24",
         "2024-05-15","14:00:00","manager","Completed","Rating: Outstanding"),
        ("EMP001","Arjun Sharma","Engineering","Senior Developer",
         "Project Completion","Completed InsightSQL v3.0 backend implementation",
         "2024-06-10","18:00:00","manager","Completed","Delivered 2 days early"),
        ("EMP010","Lata Iyer","Marketing","Marketing Manager",
         "Onboarding","Joined as Marketing Manager – senior hire",
         "2024-06-01","10:00:00","admin","Completed","15 years industry experience"),
        ("EMP008","Ankit Verma","Engineering","Junior Developer",
         "Training Completed","React.js & TypeScript certification course",
         "2024-06-15","09:00:00","admin","Completed","Score: 88/100"),
        ("EMP009","Rohit Singh","Legal","Legal Counsel",
         "Project Assignment","Reviewing data privacy policy for GDPR compliance",
         "2024-06-20","11:00:00","manager","In Progress","Deadline: July 31"),
    ]

    for r in records:
        cur.execute("""
            INSERT INTO employee_history
              (employee_id,employee_name,department,designation,activity,description,
               activity_date,activity_time,recorded_by,status,remarks,created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, (*r, now.strftime("%Y-%m-%d %H:%M:%S")))


# ─────────────────────────────────────────────────────────────
# READ
# ─────────────────────────────────────────────────────────────
def get_all_history(
    search: str = "",
    filter_emp: str = "All",
    filter_dept: str = "All",
    filter_status: str = "All",
    filter_date_from: Optional[str] = None,
    filter_date_to: Optional[str] = None,
    sort_order: str = "Latest First",
) -> pd.DataFrame:
    """
    Return employee history as a DataFrame, applying optional filters.
    """
    c = _conn()
    df = pd.read_sql("""
        SELECT id,employee_id,employee_name,department,designation,
               activity,description,activity_date,activity_time,
               recorded_by,status,remarks
        FROM employee_history
        ORDER BY activity_date DESC, activity_time DESC
    """, c)
    c.close()

    if df.empty:
        return df

    # Search across text columns
    if search.strip():
        s = search.strip().lower()
        mask = (
            df["employee_name"].str.lower().str.contains(s, na=False) |
            df["employee_id"].str.lower().str.contains(s, na=False) |
            df["department"].str.lower().str.contains(s, na=False) |
            df["designation"].str.lower().str.contains(s, na=False) |
            df["activity"].str.lower().str.contains(s, na=False) |
            df["description"].str.lower().str.contains(s, na=False) |
            df["remarks"].str.lower().str.contains(s, na=False)
        )
        df = df[mask]

    # Dropdown filters
    if filter_emp != "All":
        df = df[df["employee_name"] == filter_emp]
    if filter_dept != "All":
        df = df[df["department"] == filter_dept]
    if filter_status != "All":
        df = df[df["status"] == filter_status]

    # Date range
    if filter_date_from:
        df = df[df["activity_date"] >= str(filter_date_from)]
    if filter_date_to:
        df = df[df["activity_date"] <= str(filter_date_to)]

    # Sort
    asc = (sort_order == "Oldest First")
    df = df.sort_values(
        ["activity_date", "activity_time"], ascending=[asc, asc]
    ).reset_index(drop=True)

    return df


def get_filter_options() -> dict:
    """Return unique values for filter dropdowns."""
    c = _conn()
    df = pd.read_sql(
        "SELECT DISTINCT employee_name, department, status FROM employee_history", c
    )
    c.close()
    return {
        "employees": ["All"] + sorted(df["employee_name"].dropna().unique().tolist()),
        "departments": ["All"] + sorted(df["department"].dropna().unique().tolist()),
        "statuses": ["All"] + sorted(df["status"].dropna().unique().tolist()),
    }


def get_summary_stats() -> dict:
    """Return key counts for the metric cards."""
    c = _conn()
    cur = c.cursor()
    stats = {
        "total": cur.execute("SELECT COUNT(*) FROM employee_history").fetchone()[0],
        "employees": cur.execute(
            "SELECT COUNT(DISTINCT employee_id) FROM employee_history").fetchone()[0],
        "departments": cur.execute(
            "SELECT COUNT(DISTINCT department) FROM employee_history").fetchone()[0],
        "pending": cur.execute(
            "SELECT COUNT(*) FROM employee_history WHERE status IN ('Pending','In Progress','Under Review')"
        ).fetchone()[0],
    }
    c.close()
    return stats


# ─────────────────────────────────────────────────────────────
# CREATE
# ─────────────────────────────────────────────────────────────
def add_history_record(
    employee_id: str,
    employee_name: str,
    department: str,
    designation: str,
    activity: str,
    description: str,
    activity_date: str,
    activity_time: str,
    recorded_by: str,
    status: str,
    remarks: str,
) -> dict:
    """Insert a new employee history record."""
    for field, label in [(employee_id, "Employee ID"), (employee_name, "Employee Name"),
                          (department, "Department"), (designation, "Designation"),
                          (activity, "Activity"), (activity_date, "Date")]:
        if not str(field).strip():
            return {"success": False, "message": f"{label} is required."}
    try:
        c = _conn()
        c.execute("""
            INSERT INTO employee_history
              (employee_id,employee_name,department,designation,activity,description,
               activity_date,activity_time,recorded_by,status,remarks,created_at)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
        """, (employee_id.strip(), employee_name.strip(), department.strip(),
              designation.strip(), activity, description.strip(),
              str(activity_date), str(activity_time), recorded_by, status,
              remarks.strip(), datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        c.commit()
        c.close()
        return {"success": True, "message": f"History record added for {employee_name}."}
    except Exception as e:
        return {"success": False, "message": f"Failed to add record: {e}"}


# ─────────────────────────────────────────────────────────────
# DELETE
# ─────────────────────────────────────────────────────────────
def delete_history_record(record_id: int) -> dict:
    """Delete a history record by its ID."""
    try:
        c = _conn()
        cur = c.execute("DELETE FROM employee_history WHERE id=?", (record_id,))
        c.commit()
        c.close()
        if cur.rowcount == 0:
            return {"success": False, "message": f"No record found with ID {record_id}."}
        return {"success": True, "message": f"Record #{record_id} deleted successfully."}
    except Exception as e:
        return {"success": False, "message": f"Delete failed: {e}"}