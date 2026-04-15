# utils/auth.py  —  InsightSQL v2.0  |  Role-Based Authentication
# Handles: user registration, login, password reset, session management

import hashlib
import os
import secrets
import sqlite3
from datetime import datetime
from typing import Optional

# ─────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────

AUTH_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "insightsql_auth.db")

ROLE_MANAGER  = "manager"
ROLE_ANALYST  = "analyst"

# Predefined Manager credentials (hardcoded — no registration needed)
MANAGER_CREDENTIALS = {
    "username": "admin",
    "password_hash": hashlib.sha256("Admin@123".encode()).hexdigest(),
    "email":    "admin@insightsql.com",
    "name":     "System Manager",
}

MANAGER_CREDENTIALS_LIST = [
    {
        "username": "admin",
        "password_hash": hashlib.sha256("Admin@123".encode()).hexdigest(),
        "email": "admin@insightsql.com",
        "name": "System Manager",
    },
    {
        "username": "manager",
        "password_hash": hashlib.sha256("Manager@2024".encode()).hexdigest(),
        "email": "manager@insightsql.com",
        "name": "Senior Manager",
    },
]


# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────

def _hash(password: str) -> str:
    return hashlib.sha256(password.strip().encode()).hexdigest()


def _get_conn():
    conn = sqlite3.connect(AUTH_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ─────────────────────────────────────────────────────────────
# INIT  —  create users table if not exists
# ─────────────────────────────────────────────────────────────

def init_auth_db():
    conn = _get_conn()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT    UNIQUE NOT NULL,
            email         TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL,
            full_name     TEXT    NOT NULL,
            role          TEXT    NOT NULL DEFAULT 'analyst',
            is_active     INTEGER NOT NULL DEFAULT 1,
            reset_token   TEXT,
            created_at    TEXT    NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────────────────────
# REGISTRATION  —  Data Analysts only
# ─────────────────────────────────────────────────────────────

def register_analyst(username: str, email: str, password: str, full_name: str) -> dict:
    """
    Register a new Data Analyst account.
    Returns {"success": True/False, "message": str}
    """
    username  = username.strip().lower()
    email     = email.strip().lower()
    full_name = full_name.strip()

    # Basic validation
    if not username or not email or not password or not full_name:
        return {"success": False, "message": "All fields are required."}

    if len(password) < 6:
        return {"success": False, "message": "Password must be at least 6 characters."}

    if "@" not in email:
        return {"success": False, "message": "Please enter a valid email address."}

    # Block registration with manager usernames
    reserved = {m["username"] for m in MANAGER_CREDENTIALS_LIST}
    reserved.add("admin")
    if username in reserved:
        return {"success": False, "message": "That username is reserved. Please choose another."}

    try:
        conn = _get_conn()
        c = conn.cursor()
        c.execute(
            """INSERT INTO users (username, email, password_hash, full_name, role, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (username, email, _hash(password), full_name, ROLE_ANALYST,
             datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        conn.close()
        return {"success": True, "message": f"Account created for {full_name}. You can now log in."}
    except sqlite3.IntegrityError as e:
        msg = str(e)
        if "username" in msg:
            return {"success": False, "message": "Username already taken. Please choose another."}
        if "email" in msg:
            return {"success": False, "message": "Email already registered. Try logging in or reset your password."}
        return {"success": False, "message": "Registration failed. Please try again."}


# ─────────────────────────────────────────────────────────────
# LOGIN
# ─────────────────────────────────────────────────────────────

def login(identifier: str, password: str) -> dict:
    """
    Authenticate a user (manager or analyst).
    identifier = username or email
    Returns {"success": bool, "role": str, "user": dict, "message": str}
    """
    identifier = identifier.strip().lower()
    pw_hash    = _hash(password)

    # ── Check hardcoded manager credentials first ──
    for mgr in MANAGER_CREDENTIALS_LIST:
        if identifier in (mgr["username"], mgr["email"]):
            if pw_hash == mgr["password_hash"]:
                return {
                    "success": True,
                    "role":    ROLE_MANAGER,
                    "user": {
                        "username":  mgr["username"],
                        "email":     mgr["email"],
                        "full_name": mgr["name"],
                        "role":      ROLE_MANAGER,
                    },
                    "message": f"Welcome back, {mgr['name']}!",
                }
            else:
                return {"success": False, "role": None, "user": None,
                        "message": "Incorrect password for manager account."}

    # ── Check registered analysts ──
    try:
        conn = _get_conn()
        c = conn.cursor()
        c.execute(
            "SELECT * FROM users WHERE (username=? OR email=?) AND is_active=1",
            (identifier, identifier)
        )
        row = c.fetchone()
        conn.close()

        if not row:
            return {"success": False, "role": None, "user": None,
                    "message": "Account not found. Please register first or check your credentials."}

        if row["password_hash"] != pw_hash:
            return {"success": False, "role": None, "user": None,
                    "message": "Incorrect password. Please try again or use Forgot Password."}

        return {
            "success": True,
            "role":    row["role"],
            "user": {
                "username":  row["username"],
                "email":     row["email"],
                "full_name": row["full_name"],
                "role":      row["role"],
            },
            "message": f"Welcome back, {row['full_name']}!",
        }
    except Exception as e:
        return {"success": False, "role": None, "user": None,
                "message": f"Login error: {e}"}


# ─────────────────────────────────────────────────────────────
# FORGOT PASSWORD
# ─────────────────────────────────────────────────────────────

def request_password_reset(identifier: str) -> dict:
    """
    Verify account exists and return a reset token.
    In production this would email a link; here we return the token directly
    for the in-app reset flow.
    """
    identifier = identifier.strip().lower()

    # Block managers from using forgot password (credentials are hardcoded)
    for mgr in MANAGER_CREDENTIALS_LIST:
        if identifier in (mgr["username"], mgr["email"]):
            return {
                "success": False,
                "message": "Manager credentials are system-managed and cannot be reset here. Contact your system administrator.",
                "token":   None,
                "email":   None,
            }

    try:
        conn = _get_conn()
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE (username=? OR email=?) AND is_active=1",
                  (identifier, identifier))
        row = c.fetchone()

        if not row:
            conn.close()
            return {"success": False, "message": "No account found with that username or email.",
                    "token": None, "email": None}

        token = secrets.token_hex(4).upper()  # 8-char code shown in UI
        c.execute("UPDATE users SET reset_token=? WHERE id=?", (token, row["id"]))
        conn.commit()
        conn.close()

        return {
            "success": True,
            "message": f"Account verified! Your reset code is shown below.",
            "token":   token,
            "email":   row["email"],
            "user_id": row["id"],
        }
    except Exception as e:
        return {"success": False, "message": f"Error: {e}", "token": None, "email": None}


def reset_password(token: str, new_password: str) -> dict:
    """Reset password using the token from request_password_reset()."""
    if len(new_password) < 6:
        return {"success": False, "message": "Password must be at least 6 characters."}

    try:
        conn = _get_conn()
        c = conn.cursor()
        c.execute("SELECT id FROM users WHERE reset_token=?", (token,))
        row = c.fetchone()

        if not row:
            conn.close()
            return {"success": False, "message": "Invalid or expired reset code."}

        c.execute("UPDATE users SET password_hash=?, reset_token=NULL WHERE id=?",
                  (_hash(new_password), row["id"]))
        conn.commit()
        conn.close()
        return {"success": True, "message": "Password reset successfully! You can now log in."}
    except Exception as e:
        return {"success": False, "message": f"Reset failed: {e}"}


# ─────────────────────────────────────────────────────────────
# PERMISSION HELPERS
# ─────────────────────────────────────────────────────────────

def can_write(role: str) -> bool:
    """Return True only for manager role."""
    return role == ROLE_MANAGER


def get_access_denied_message() -> str:
    return (
        "🔒 **Access Restricted**\n\n"
        "You are logged in as a **Data Analyst**. "
        "Your role permits only data querying and analysis. "
        "Add, Update, and Delete operations are available only to the Manager."
    )