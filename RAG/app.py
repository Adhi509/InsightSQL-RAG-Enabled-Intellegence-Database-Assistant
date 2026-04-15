"""
InsightSQL v3.0  —  Role-Based Intelligent Database Assistant
Run: streamlit run app.py
Roles: Manager (admin/Admin@123 or manager/Manager@2024), Data Analyst (register first)
"""
import sys, os
APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

import streamlit as st
import re as _re
import pandas as pd

st.set_page_config(
    page_title="InsightSQL v3.0 — Role-Based DB Assistant",
    page_icon="🔷",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════
# GLOBAL CSS
# ══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700&family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap');
:root{--bg:#080b12;--surface:#0e1420;--surface2:#131a28;--border:#1c2638;--border2:#243045;
      --accent:#00d4ff;--accent2:#7c5cfc;--accent3:#00ffa3;--warn:#ffb84d;--red:#ff4f6e;
      --text:#dde6f0;--muted:#5a6a82;--muted2:#3d4f66;
      --fh:'Syne',sans-serif;--fm:'Space Mono',monospace;--fb:'DM Sans',sans-serif;--r:12px;--rs:8px;}
html,body,[class*="css"]{font-family:var(--fb);color:var(--text);}
.stApp,.main .block-container{background-color:var(--bg)!important;}
.block-container{padding-top:1rem!important;max-width:1200px;}
[data-testid="stSidebar"]{background:var(--surface)!important;border-right:1px solid var(--border);}
[data-testid="stSidebar"] .stMarkdown,[data-testid="stSidebar"] label,[data-testid="stSidebar"] p{color:var(--text)!important;}

/* Auth */
.auth-card{background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:40px 44px;width:100%;max-width:440px;box-shadow:0 0 60px rgba(0,212,255,.06);}
.auth-logo-ring{width:64px;height:64px;border-radius:16px;background:linear-gradient(135deg,#00d4ff,#7c5cfc);display:inline-grid;place-items:center;font-size:30px;box-shadow:0 0 30px rgba(0,212,255,.3);}
.auth-title{font-family:var(--fh);font-size:26px;font-weight:800;background:linear-gradient(90deg,var(--accent),var(--accent2));-webkit-background-clip:text;-webkit-text-fill-color:transparent;text-align:center;margin-bottom:4px;}
.auth-sub{font-family:var(--fm);font-size:9px;letter-spacing:2px;color:var(--muted);text-align:center;margin-bottom:24px;}
.divider-or{display:flex;align-items:center;gap:10px;margin:16px 0;color:var(--muted);font-size:12px;}
.divider-or::before,.divider-or::after{content:'';flex:1;height:1px;background:var(--border);}
.mgr-hint{background:rgba(0,212,255,.05);border:1px solid rgba(0,212,255,.15);border-radius:var(--rs);padding:12px 16px;font-family:var(--fm);font-size:10px;color:var(--muted);line-height:2.2;margin-top:16px;}
.reset-token-box{text-align:center;padding:20px;background:rgba(0,212,255,.08);border:2px solid rgba(0,212,255,.3);border-radius:12px;font-family:Space Mono,monospace;font-size:32px;color:#00d4ff;letter-spacing:8px;margin:16px 0;}

/* Badges */
.role-badge-mgr{display:inline-block;padding:3px 12px;border-radius:20px;font-family:var(--fm);font-size:9px;letter-spacing:1.5px;background:rgba(0,212,255,.08);color:var(--accent);border:1px solid rgba(0,212,255,.2);}
.role-badge-ana{display:inline-block;padding:3px 12px;border-radius:20px;font-family:var(--fm);font-size:9px;letter-spacing:1.5px;background:rgba(0,255,163,.07);color:var(--accent3);border:1px solid rgba(0,255,163,.2);}

/* App Header */
.i-header{display:flex;align-items:center;gap:14px;padding:12px 0 16px;border-bottom:1px solid var(--border);margin-bottom:24px;}
.i-logo{width:44px;height:44px;background:linear-gradient(135deg,var(--accent),var(--accent2));border-radius:11px;display:grid;place-items:center;font-size:22px;box-shadow:0 0 20px rgba(0,212,255,.25);}
.i-title{font-family:var(--fh);font-size:30px;font-weight:800;letter-spacing:-.8px;background:linear-gradient(90deg,var(--accent),var(--accent2));-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1;}
.i-sub{font-family:var(--fm);font-size:9px;letter-spacing:2px;color:var(--muted);margin-top:4px;}

/* Chat */
.msg-wrap{display:flex;gap:12px;margin-bottom:20px;animation:msgIn .25s ease;}
@keyframes msgIn{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}
.m-av{width:32px;height:32px;border-radius:8px;flex-shrink:0;display:grid;place-items:center;font-size:15px;margin-top:2px;}
.m-av.user{background:rgba(124,92,252,.12);border:1px solid rgba(124,92,252,.25);}
.m-av.bot{background:rgba(0,212,255,.08);border:1px solid rgba(0,212,255,.2);}
.m-body{flex:1;min-width:0;}
.m-lbl{font-family:var(--fm);font-size:9px;letter-spacing:1.5px;opacity:.45;margin-bottom:6px;}
.m-bub{background:var(--surface2);border:1px solid var(--border);border-radius:var(--r);padding:14px 18px;font-size:14px;line-height:1.75;}
.m-bub.user{border-color:rgba(124,92,252,.18);}
.m-bub.bot{border-color:rgba(0,212,255,.12);}

/* SQL */
.sql-view{background:#07090e;border:1px solid rgba(0,212,255,.12);border-left:3px solid var(--accent);border-radius:var(--rs);padding:14px 18px;font-family:var(--fm);font-size:11.5px;color:#8ecfd6;line-height:1.9;overflow-x:auto;white-space:pre;margin-top:8px;}
.sql-kw{color:#b49dff;font-weight:700;}.sql-str{color:#00ffa3;}.sql-num{color:#ffb84d;}

/* Schema */
.s-card{background:var(--surface2);border:1px solid var(--border);border-radius:var(--r);padding:14px 16px;margin-bottom:10px;}
.s-title{font-family:var(--fm);font-size:12px;font-weight:700;color:var(--accent);margin-bottom:10px;display:flex;align-items:center;justify-content:space-between;}
.c-pill{display:inline-block;font-family:var(--fm);font-size:10px;padding:2px 9px;margin:2px 3px 2px 0;border-radius:5px;background:rgba(255,255,255,.03);border:1px solid var(--border);color:var(--text);}
.c-pill.pk{color:#b49dff;border-color:rgba(124,92,252,.28);}.c-pill.fk{color:var(--accent3);border-color:rgba(0,255,163,.25);}
.fk-rel{font-size:11px;color:var(--accent3);margin-top:5px;opacity:.85;}

/* Metrics */
.m-row{display:flex;gap:10px;flex-wrap:wrap;margin:8px 0 20px;}
.m-card{flex:1;min-width:110px;background:var(--surface2);border:1px solid var(--border);border-radius:var(--r);padding:14px 16px;text-align:center;}
.m-val{font-family:var(--fh);font-size:28px;font-weight:800;background:linear-gradient(135deg,var(--accent),var(--accent2));-webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.m-lbl2{font-family:var(--fm);font-size:9px;letter-spacing:1.5px;color:var(--muted);margin-top:4px;}

/* CRUD */
.crud-card{background:var(--surface2);border:1px solid var(--border);border-radius:var(--r);padding:20px;margin-bottom:16px;}

/* History */
.h-card{background:var(--surface2);border:1px solid var(--border);border-radius:var(--rs);padding:12px 16px;margin-bottom:8px;display:flex;align-items:flex-start;gap:12px;}
.h-num{font-family:var(--fm);font-size:10px;color:var(--accent);opacity:.7;padding-top:2px;flex-shrink:0;}

/* Employee History Module */
.eh-metric-row{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:24px;}
.eh-metric{flex:1;min-width:130px;background:var(--surface2);border:1px solid var(--border);border-radius:var(--r);padding:16px 18px;text-align:center;transition:border-color .2s;}
.eh-metric:hover{border-color:rgba(0,212,255,.3);}
.eh-metric-val{font-family:var(--fh);font-size:32px;font-weight:800;background:linear-gradient(135deg,var(--accent),var(--accent2));-webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.eh-metric-lbl{font-family:var(--fm);font-size:9px;letter-spacing:1.5px;color:var(--muted);margin-top:6px;}
.eh-badge{display:inline-block;padding:2px 10px;border-radius:20px;font-family:var(--fm);font-size:10px;font-weight:700;letter-spacing:.5px;}
.eh-badge-completed{background:rgba(0,255,163,.1);color:#00ffa3;border:1px solid rgba(0,255,163,.25);}
.eh-badge-pending{background:rgba(255,184,77,.1);color:#ffb84d;border:1px solid rgba(255,184,77,.25);}
.eh-badge-inprogress{background:rgba(124,92,252,.1);color:#b49dff;border:1px solid rgba(124,92,252,.25);}
.eh-badge-approved{background:rgba(0,212,255,.1);color:#00d4ff;border:1px solid rgba(0,212,255,.25);}
.eh-badge-rejected{background:rgba(255,79,110,.1);color:#ff4f6e;border:1px solid rgba(255,79,110,.25);}
.eh-badge-review{background:rgba(255,184,77,.08);color:#ffb84d;border:1px solid rgba(255,184,77,.2);}
.eh-badge-cancelled{background:rgba(90,106,130,.12);color:#5a6a82;border:1px solid rgba(90,106,130,.2);}
.eh-row{background:var(--surface2);border:1px solid var(--border);border-radius:var(--r);padding:14px 18px;margin-bottom:10px;transition:border-color .2s,box-shadow .2s;}
.eh-row:hover{border-color:rgba(0,212,255,.22);box-shadow:0 0 14px rgba(0,212,255,.05);}
.eh-row-header{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:8px;}
.eh-emp-name{font-family:var(--fh);font-size:15px;font-weight:700;color:var(--text);}
.eh-emp-id{font-family:var(--fm);font-size:9px;color:var(--muted);margin-left:8px;}
.eh-dept{font-family:var(--fm);font-size:10px;color:var(--accent2);background:rgba(124,92,252,.08);border:1px solid rgba(124,92,252,.18);border-radius:5px;padding:2px 9px;}
.eh-desig{font-size:12px;color:var(--muted);font-style:italic;}
.eh-activity{font-family:var(--fh);font-size:13px;font-weight:700;color:var(--accent);margin-bottom:4px;}
.eh-desc{font-size:13px;color:var(--text);line-height:1.6;margin-bottom:6px;}
.eh-meta{display:flex;gap:16px;flex-wrap:wrap;font-family:var(--fm);font-size:10px;color:var(--muted);}
.eh-remarks{margin-top:6px;font-size:12px;color:var(--muted);background:rgba(255,255,255,.02);border-left:3px solid var(--border2);padding-left:10px;font-style:italic;}
.eh-no-data{text-align:center;padding:60px 20px;color:var(--muted2);}
.eh-section-title{font-family:var(--fh);font-size:17px;font-weight:700;color:var(--text);margin-bottom:4px;}
.eh-section-sub{font-size:13px;color:var(--muted);margin-bottom:20px;}
.add-form-card{background:var(--surface2);border:1px solid var(--border);border-radius:var(--r);padding:24px;margin-top:8px;}

/* Pipeline */
.pipe-bar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:12px;padding:9px 13px;background:var(--surface2);border:1px solid var(--border);border-radius:var(--rs);}
.p-chip{font-family:var(--fm);font-size:9px;padding:3px 10px;border-radius:20px;letter-spacing:.5px;}
.p-chip.ok{background:rgba(0,255,163,.08);color:var(--accent3);border:1px solid rgba(0,255,163,.2);}
.p-chip.warn{background:rgba(255,184,77,.08);color:var(--warn);border:1px solid rgba(255,184,77,.2);}
.p-chip.err{background:rgba(255,79,110,.08);color:var(--red);border:1px solid rgba(255,79,110,.2);}
.p-sep{color:var(--muted2);font-size:12px;}

/* Inputs */
.stTextInput>div>div>input{background:var(--surface2)!important;border:1px solid var(--border)!important;border-radius:var(--r)!important;color:var(--text)!important;font-size:14px!important;padding:12px 16px!important;}
.stTextInput>div>div>input:focus{border-color:rgba(0,212,255,.5)!important;box-shadow:0 0 0 3px rgba(0,212,255,.08)!important;}
.stButton>button{background:linear-gradient(135deg,var(--accent),var(--accent2))!important;color:#000!important;font-weight:700!important;border:none!important;border-radius:var(--rs)!important;font-family:var(--fh)!important;transition:opacity .2s,transform .1s!important;}
.stButton>button:hover{opacity:.88!important;}.stButton>button:active{transform:scale(.98)!important;}
.stSelectbox>div>div{background:var(--surface2)!important;border-color:var(--border)!important;color:var(--text)!important;}
.stExpander{border:1px solid var(--border)!important;border-radius:var(--r)!important;background:var(--surface2)!important;}
.stTabs [data-baseweb="tab-list"]{gap:0;background:transparent;border-bottom:1px solid var(--border);}
.stTabs [data-baseweb="tab"]{background:transparent;border:none!important;border-radius:0!important;color:var(--muted)!important;font-size:13px;padding:10px 18px;border-bottom:2px solid transparent!important;}
.stTabs [aria-selected="true"]{color:var(--accent)!important;border-bottom:2px solid var(--accent)!important;}
div[data-testid="stDataFrame"]{border:1px solid var(--border)!important;border-radius:var(--r)!important;overflow:hidden;}
hr,.stDivider{border-color:var(--border)!important;}
h1,h2,h3{font-family:var(--fh)!important;}
::-webkit-scrollbar{width:5px;height:5px;}
::-webkit-scrollbar-track{background:var(--bg);}
::-webkit-scrollbar-thumb{background:var(--border2);border-radius:3px;}
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# IMPORTS & INIT
# ══════════════════════════════════════════════════════════════
from utils.database   import init_db, get_schema_info
from utils.rag        import retrieve_schema_context
from utils.llm        import process_query
from utils.visualizer import render_chart
from utils.auth       import (
    init_auth_db, login, register_analyst,
    request_password_reset, reset_password,
    can_write, ROLE_MANAGER, ROLE_ANALYST,
)
from utils.emp_history import (
    init_history_db, get_all_history, get_filter_options,
    get_summary_stats, add_history_record, delete_history_record,
    ACTIVITY_TYPES, STATUS_OPTIONS,
)

init_auth_db()
init_history_db()

@st.cache_resource(show_spinner="Initialising database…")
def get_engine():
    return init_db(os.path.join(APP_DIR, "insightsql_demo.db"))

engine = get_engine()

# ── session defaults ──────────────────────────────────────────
DEFAULTS = {
    "logged_in": False, "user": None, "role": None,
    "auth_page": "login",
    "messages": [], "query_count": 0,
    "show_sql": False, "show_charts": True, "show_pipeline": False,
    "reset_token": None, "reset_step": 1,
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── SQL Highlighter ───────────────────────────────────────────
_KW = _re.compile(
    r'\b(SELECT|FROM|WHERE|JOIN|LEFT|RIGHT|INNER|ON|GROUP\s+BY|ORDER\s+BY|'
    r'HAVING|LIMIT|AS|AND|OR|NOT|IN|LIKE|IS|NULL|DISTINCT|COUNT|SUM|AVG|'
    r'MAX|MIN|ROUND|CASE|WHEN|THEN|ELSE|END|ASC|DESC|BY|STRFTIME|INSERT|'
    r'INTO|VALUES|UPDATE|SET|DELETE)\b', _re.I)

def _hl(sql):
    s = sql.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    s = _KW.sub(r'<span class="sql-kw">\1</span>', s)
    s = _re.sub(r"'([^']*)'", r"<span class='sql-str'>'\1'</span>", s)
    s = _re.sub(r'(?<!\w)(\d+\.?\d*)', r"<span class='sql-num'>\1</span>", s)
    return s


# ══════════════════════════════════════════════════════════════
# AUTH PAGES
# ══════════════════════════════════════════════════════════════
def show_auth():
    page = st.session_state.auth_page
    _, col, _ = st.columns([1, 2, 1])
    with col:
        # Logo / heading
        st.markdown("""
        <div style='text-align:center;margin:32px 0 24px;'>
            <div style='display:inline-grid;place-items:center;width:64px;height:64px;
                        border-radius:16px;background:linear-gradient(135deg,#00d4ff,#7c5cfc);
                        font-size:30px;box-shadow:0 0 30px rgba(0,212,255,.3);margin-bottom:12px;'>🔷</div>
            <div class='auth-title'>InsightSQL</div>
            <div class='auth-sub'>ROLE-BASED DATABASE ASSISTANT · v3.0</div>
        </div>
        """, unsafe_allow_html=True)

        # ── LOGIN ─────────────────────────────────────────────
        if page == "login":
            with st.container():
                st.markdown("#### 🔐 Sign In")
                identifier = st.text_input("Username or Email",
                    placeholder="Username or email", key="li_id")
                password = st.text_input("Password",
                    type="password", placeholder="Password", key="li_pw")

                c1, c2 = st.columns([3, 2])
                with c1:
                    login_btn = st.button("Login →", use_container_width=True, key="login_btn")
                with c2:
                    if st.button("Forgot Password?", use_container_width=True, key="fp_nav"):
                        st.session_state.auth_page = "forgot"
                        st.rerun()

                if login_btn:
                    if not identifier or not password:
                        st.error("Please enter username/email and password.")
                    else:
                        res = login(identifier, password)
                        if res["success"]:
                            st.session_state.logged_in = True
                            st.session_state.user = res["user"]
                            st.session_state.role = res["role"]
                            st.success(res["message"])
                            st.rerun()
                        else:
                            st.error(res["message"])

                st.markdown('<div class="divider-or">or</div>', unsafe_allow_html=True)
                st.info("**New Data Analyst?** Create your free account.")
                if st.button("📝 Register as Data Analyst", use_container_width=True, key="go_reg"):
                    st.session_state.auth_page = "register"
                    st.rerun()

                st.markdown("""
                <div class='mgr-hint'>
                    <strong style='color:#00d4ff;'>Manager Credentials (pre-configured)</strong><br>
                    Username: <strong>admin</strong> &nbsp;|&nbsp; Password: <strong>Admin@123</strong><br>
                    Username: <strong>manager</strong> &nbsp;|&nbsp; Password: <strong>Manager@2024</strong>
                </div>
                """, unsafe_allow_html=True)

        # ── REGISTER ──────────────────────────────────────────
        elif page == "register":
            st.markdown("#### 📝 Create Data Analyst Account")
            st.caption("Manager accounts are pre-configured and cannot self-register.")

            full_name = st.text_input("Full Name",       placeholder="e.g. Priya Sharma",      key="rg_name")
            email     = st.text_input("Email Address",   placeholder="e.g. priya@example.com", key="rg_email")
            username  = st.text_input("Username",        placeholder="e.g. priya_analyst",     key="rg_user")
            password  = st.text_input("Password",        type="password", placeholder="Min 6 characters", key="rg_pw")
            password2 = st.text_input("Confirm Password",type="password", placeholder="Re-enter password", key="rg_pw2")

            if st.button("✅ Create Account", use_container_width=True, key="reg_btn"):
                if password != password2:
                    st.error("Passwords do not match.")
                else:
                    res = register_analyst(username, email, password, full_name)
                    if res["success"]:
                        st.success(res["message"])
                        st.session_state.auth_page = "login"
                        st.rerun()
                    else:
                        st.error(res["message"])

            st.markdown('<div class="divider-or">already have an account?</div>', unsafe_allow_html=True)
            if st.button("← Back to Login", use_container_width=True, key="back_from_reg"):
                st.session_state.auth_page = "login"
                st.rerun()

        # ── FORGOT PASSWORD ───────────────────────────────────
        elif page == "forgot":
            st.markdown("#### 🔓 Reset Password")
            step = st.session_state.reset_step

            if step == 1:
                st.caption("Enter your registered username or email address.")
                fp_id = st.text_input("Username or Email",
                    placeholder="Enter your username or email", key="fp_id")
                if st.button("🔍 Verify Account", use_container_width=True, key="fp_verify"):
                    if not fp_id:
                        st.error("Please enter your username or email.")
                    else:
                        res = request_password_reset(fp_id)
                        if res["success"]:
                            st.session_state.reset_token = res["token"]
                            st.session_state.reset_step  = 2
                            st.rerun()
                        else:
                            st.error(res["message"])

            elif step == 2:
                token = st.session_state.reset_token
                st.success("Account verified! Your one-time reset code:")
                st.markdown(f'<div class="reset-token-box">{token}</div>',
                            unsafe_allow_html=True)
                st.caption("Enter this code plus your new password below.")

                entered = st.text_input("Reset Code", placeholder="8-char code", key="fp_entered")
                new_pw  = st.text_input("New Password", type="password", key="fp_new")
                conf_pw = st.text_input("Confirm New Password", type="password", key="fp_conf")

                if st.button("🔐 Reset Password", use_container_width=True, key="fp_do_reset"):
                    if entered.strip().upper() != token:
                        st.error("Incorrect reset code.")
                    elif new_pw != conf_pw:
                        st.error("Passwords do not match.")
                    else:
                        res = reset_password(token, new_pw)
                        if res["success"]:
                            st.success(res["message"])
                            st.session_state.reset_step  = 1
                            st.session_state.reset_token = None
                            st.session_state.auth_page   = "login"
                            st.rerun()
                        else:
                            st.error(res["message"])

            st.markdown('<div class="divider-or">remember your password?</div>', unsafe_allow_html=True)
            if st.button("← Back to Login", use_container_width=True, key="back_from_fp"):
                st.session_state.auth_page = "login"
                st.session_state.reset_step = 1
                st.rerun()


# ══════════════════════════════════════════════════════════════
# MAIN APPLICATION
# ══════════════════════════════════════════════════════════════
def show_app():
    user       = st.session_state.user
    role       = st.session_state.role
    is_manager = (role == ROLE_MANAGER)
    schema_info = get_schema_info(engine)

    # ── SIDEBAR ───────────────────────────────────────────────
    with st.sidebar:
        badge_cls  = "role-badge-mgr" if is_manager else "role-badge-ana"
        badge_text = "MANAGER" if is_manager else "DATA ANALYST"
        st.markdown(f"""
        <div style='padding:14px;background:var(--surface2);border:1px solid var(--border);
                    border-radius:12px;margin-bottom:16px;'>
            <div style='font-family:Syne,sans-serif;font-size:15px;font-weight:700;
                        color:var(--text);margin-bottom:4px;'>👤 {user['full_name']}</div>
            <div style='font-family:Space Mono,monospace;font-size:9px;
                        color:var(--muted);margin-bottom:8px;'>@{user['username']}</div>
            <span class="{badge_cls}">{badge_text}</span>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("**⚙️ Display Settings**")
        st.session_state.show_sql      = st.toggle("Show generated SQL",  value=st.session_state.show_sql)
        st.session_state.show_charts   = st.toggle("Show charts in chat", value=st.session_state.show_charts)
        st.session_state.show_pipeline = st.toggle("Show pipeline trace", value=st.session_state.show_pipeline)

        st.divider()
        st.markdown("**💡 Sample Questions**")
        _SAMPLES = [
            "Which department has the highest total salary?",
            "Show top 5 products by revenue",
            "How many employees per region?",
            "Show monthly revenue trend",
            "Which customers placed the most orders?",
            "Revenue by product category",
            "Average salary by department",
            "List recent orders",
            "Show low stock products",
            "How many employees hired each year?",
        ]
        for _q in _SAMPLES:
            if st.button(_q, key=f"sq_{hash(_q)}", use_container_width=True):
                st.session_state["_prefill"] = _q
                st.rerun()

        st.divider()
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🗑 Clear", use_container_width=True):
                st.session_state.messages    = []
                st.session_state.query_count = 0
                st.rerun()
        with c2:
            if st.button("🚪 Logout", use_container_width=True):
                for k in list(DEFAULTS.keys()):
                    st.session_state[k] = DEFAULTS[k]
                st.rerun()

        st.markdown("---")
        perms_html = """<div style='background:rgba(0,212,255,.05);border:1px solid rgba(0,212,255,.15);
                border-radius:8px;padding:12px;font-family:Space Mono,monospace;
                font-size:9px;color:#3d4f66;line-height:2.2;letter-spacing:.5px;'>
            ✅ Chat &amp; Query<br>✅ Analytics Dashboard<br>✅ Add Records<br>
            ✅ Update Records<br>✅ Delete Records<br>✅ Employee History<br>✅ Full System Access</div>""" \
            if is_manager else \
            """<div style='background:rgba(0,255,163,.04);border:1px solid rgba(0,255,163,.12);
                border-radius:8px;padding:12px;font-family:Space Mono,monospace;
                font-size:9px;color:#3d4f66;line-height:2.2;letter-spacing:.5px;'>
            ✅ Chat &amp; Query<br>✅ Analytics Dashboard<br>✅ View Charts<br>
            ❌ Add Records<br>❌ Update Records<br>❌ Delete Records<br>❌ Employee History</div>"""
        st.markdown(perms_html, unsafe_allow_html=True)

    # ── HEADER ────────────────────────────────────────────────
    badge_lbl = "◈ MANAGER — FULL ACCESS" if is_manager else "◈ DATA ANALYST — READ ONLY"
    badge_col = "#00d4ff" if is_manager else "#00ffa3"
    st.markdown(f"""
    <div class="i-header">
        <div class="i-logo">🔷</div>
        <div>
            <div class="i-title">InsightSQL</div>
            <div class="i-sub">ROLE-BASED INTELLIGENT DATABASE ASSISTANT · v3.0</div>
        </div>
        <div style="margin-left:auto;text-align:right;">
            <div style="font-family:Space Mono,monospace;font-size:9px;padding:4px 10px;
                 border-radius:20px;background:rgba(0,212,255,.06);color:{badge_col};
                 border:1px solid rgba(0,212,255,.2);letter-spacing:1px;margin-bottom:6px;">
                 {badge_lbl}</div>
            <div style="font-family:Space Mono,monospace;font-size:9px;color:#3d4f66;">
                {user['full_name']}</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── TABS ──────────────────────────────────────────────────
    if is_manager:
        tab_chat, tab_schema, tab_analytics, tab_add, tab_upd, tab_del, tab_emp_hist, tab_hist = st.tabs([
            "💬 Chat", "🗂 Schema", "📊 Analytics",
            "➕ Add Records", "✏️ Update Records", "🗑 Delete Records",
            "👥 Employee History", "📜 History"])
    else:
        tab_chat, tab_schema, tab_analytics, tab_hist = st.tabs([
            "💬 Chat", "🗂 Schema", "📊 Analytics", "📜 History"])

    # ══════════════════════════════════════════════════════════
    # CHAT TAB
    # ══════════════════════════════════════════════════════════
    with tab_chat:
        if not st.session_state.messages:
            st.markdown("""
            <div style='text-align:center;padding:48px 20px 32px;'>
                <div style='font-size:48px;margin-bottom:14px;'>🔷</div>
                <div style='font-family:Syne,sans-serif;font-size:20px;font-weight:700;
                            color:#dde6f0;margin-bottom:10px;'>Ask anything about your data</div>
                <div style='font-size:13px;color:#5a6a82;max-width:400px;margin:0 auto 24px;line-height:1.7;'>
                    Type a plain-English question. InsightSQL translates it to SQL,
                    executes it, and returns clear results with charts.
                </div>
                <div style='display:flex;flex-wrap:wrap;gap:8px;justify-content:center;'>
                    <span style='font-size:12px;padding:6px 14px;background:#131a28;border:1px solid #243045;border-radius:20px;'>📊 Aggregations</span>
                    <span style='font-size:12px;padding:6px 14px;background:#131a28;border:1px solid #243045;border-radius:20px;'>📈 Trends</span>
                    <span style='font-size:12px;padding:6px 14px;background:#131a28;border:1px solid #243045;border-radius:20px;'>🏆 Rankings</span>
                    <span style='font-size:12px;padding:6px 14px;background:#131a28;border:1px solid #243045;border-radius:20px;'>🔍 Filters</span>
                </div>
            </div>""", unsafe_allow_html=True)

        for msg in st.session_state.messages:
            rm = msg["role"]; is_usr = rm == "user"
            st.markdown(f"""
            <div class="msg-wrap">
                <div class="m-av {rm}">{'👤' if is_usr else '🔷'}</div>
                <div class="m-body">
                    <div class="m-lbl">{'YOU' if is_usr else 'INSIGHTSQL'}</div>
                    <div class="m-bub {rm}">{msg['content']}</div>
                </div>
            </div>""", unsafe_allow_html=True)

            if not is_usr:
                if st.session_state.show_pipeline and msg.get("pipeline"):
                    bar = '<div class="pipe-bar">'
                    for i, step in enumerate(msg["pipeline"]):
                        if i: bar += '<span class="p-sep">›</span>'
                        cls = ("ok"  if any(x in step.lower() for x in ["passed","matched","rows","done"])
                               else "err" if any(x in step.lower() for x in ["error","rejected","blocked"])
                               else "warn")
                        bar += f'<span class="p-chip {cls}">{step}</span>'
                    bar += "</div>"
                    st.markdown(bar, unsafe_allow_html=True)

                df_m = msg.get("dataframe")
                if df_m is not None and not df_m.empty:
                    ct, cb = st.columns([5, 1])
                    with ct:
                        st.dataframe(df_m, use_container_width=True,
                                     height=min(300, 38 + len(df_m)*35))
                    with cb:
                        st.download_button("⬇ CSV",
                            data=df_m.to_csv(index=False).encode(),
                            file_name="result.csv", mime="text/csv",
                            key=f"dl_{id(msg)}", use_container_width=True)
                    if st.session_state.show_charts:
                        try:
                            render_chart(df_m, msg.get("query",""), container=st)
                        except Exception:
                            pass

                if st.session_state.show_sql and msg.get("sql"):
                    with st.expander("🔍 View Generated SQL"):
                        st.markdown(
                            f'<div class="sql-view">{_hl(msg["sql"])}</div>',
                            unsafe_allow_html=True)

        st.divider()
        pf = st.session_state.pop("_prefill", "")
        ci, cb2 = st.columns([7, 1])
        with ci:
            user_input = st.text_input("q", value=pf,
                placeholder="e.g. Which department has the highest total salary?",
                label_visibility="collapsed", key="main_input")
        with cb2:
            send = st.button("Ask →", use_container_width=True)

        if send and user_input.strip():
            q = user_input.strip()
            st.session_state.messages.append({"role": "user", "content": q})
            st.session_state.query_count += 1
            with st.spinner("🔷 Analysing…"):
                ctx    = retrieve_schema_context(q, schema_info)
                result = process_query(q, engine, ctx)
            asst = {"role":"assistant","content":result["answer"],
                    "query":q,"pipeline":result.get("pipeline",[])}
            if result.get("sql"):              asst["sql"]       = result["sql"]
            if result.get("dataframe") is not None: asst["dataframe"] = result["dataframe"]
            st.session_state.messages.append(asst)
            st.rerun()

    # ══════════════════════════════════════════════════════════
    # SCHEMA TAB
    # ══════════════════════════════════════════════════════════
    with tab_schema:
        t_cols = sum(len(t["columns"])              for t in schema_info.values())
        t_rels = sum(len(t.get("foreign_keys",[])) for t in schema_info.values())
        t_rows = sum(t.get("row_count",0)           for t in schema_info.values())
        st.markdown(f"""
        <div class="m-row">
            <div class="m-card"><div class="m-val">{len(schema_info)}</div><div class="m-lbl2">TABLES</div></div>
            <div class="m-card"><div class="m-val">{t_cols}</div><div class="m-lbl2">COLUMNS</div></div>
            <div class="m-card"><div class="m-val">{t_rels}</div><div class="m-lbl2">RELATIONS</div></div>
            <div class="m-card"><div class="m-val">{t_rows:,}</div><div class="m-lbl2">TOTAL ROWS</div></div>
        </div>""", unsafe_allow_html=True)

        srch = st.text_input("Search","",placeholder="Filter tables / columns…",
                             label_visibility="collapsed",key="sch_srch")
        for tname, info in schema_info.items():
            if srch and srch.lower() not in tname.lower() and \
               not any(srch.lower() in c["name"].lower() for c in info["columns"]):
                continue
            pills,fk_html="",""
            for col in info["columns"]:
                pk=col.get("primary_key");fk=col.get("foreign_key")
                ec="pk" if pk else("fk" if fk else "")
                bg=" 🔑" if pk else(" ↗" if fk else "")
                pills+=f'<span class="c-pill {ec}">{col["name"]} <em style="opacity:.4">{col["type"]}</em>{bg}</span>'
            for fk in info.get("foreign_keys",[]):
                fk_html+=f'<div class="fk-rel">↗ {fk["column"]} → {fk["ref_table"]}.{fk["ref_column"]}</div>'
            st.markdown(f"""
            <div class="s-card">
                <div class="s-title"><span>⬡ {tname.upper()}</span>
                    <span style="font-family:Space Mono,monospace;font-size:9px;color:#3d4f66;">
                    {info.get('row_count',0):,} rows</span></div>
                <div>{pills}</div>{fk_html}
            </div>""", unsafe_allow_html=True)

        st.markdown("---"); st.markdown("**🔬 Live Table Preview**")
        tbl = st.selectbox("Table", list(schema_info.keys()),
                           label_visibility="collapsed", key="prev_tbl")
        lim = st.select_slider("Rows",[10,25,50,100],value=25,key="prev_lim")
        if tbl:
            try:
                with engine.connect() as conn:
                    pv = pd.read_sql(f'SELECT * FROM "{tbl}" LIMIT {lim}', conn)
                st.dataframe(pv,use_container_width=True)
                st.download_button("⬇ Export CSV",
                    data=pv.to_csv(index=False).encode(),
                    file_name=f"{tbl}.csv", mime="text/csv")
            except Exception as e:
                st.error(str(e))

    # ══════════════════════════════════════════════════════════
    # ANALYTICS TAB
    # ══════════════════════════════════════════════════════════
    with tab_analytics:
        st.markdown("""
        <div style='font-family:Syne,sans-serif;font-size:17px;font-weight:700;
                    color:#dde6f0;margin-bottom:20px;'>📊 Analytics Dashboard</div>""",
                    unsafe_allow_html=True)
        try:
            import plotly.express as px
            _L=dict(paper_bgcolor="#080b12",plot_bgcolor="#0e1420",
                    font=dict(family="DM Sans,sans-serif",color="#dde6f0",size=11),
                    title_font=dict(family="Syne,sans-serif",size=13,color="#dde6f0"),
                    xaxis=dict(gridcolor="#1c2638",linecolor="#1c2638"),
                    yaxis=dict(gridcolor="#1c2638",linecolor="#1c2638"),
                    margin=dict(l=10,r=10,t=42,b=10),
                    colorway=["#00d4ff","#7c5cfc","#00ffa3","#ffb84d","#ff4f6e"])
            with engine.connect() as cn:
                d1=pd.read_sql("SELECT d.name AS department,ROUND(AVG(e.salary),0) AS avg_salary FROM employees e JOIN departments d ON e.department_id=d.id GROUP BY d.name ORDER BY avg_salary DESC",cn)
                d2=pd.read_sql("SELECT strftime('%Y-%m',o.order_date) AS month,ROUND(SUM(oi.quantity*oi.unit_price),0) AS revenue FROM orders o JOIN order_items oi ON oi.order_id=o.id GROUP BY month ORDER BY month",cn)
                d3=pd.read_sql("SELECT p.name AS product,p.category,ROUND(SUM(oi.quantity*oi.unit_price),0) AS revenue FROM order_items oi JOIN products p ON oi.product_id=p.id GROUP BY p.name ORDER BY revenue DESC LIMIT 10",cn)
                d4=pd.read_sql("SELECT p.category,ROUND(SUM(oi.quantity*oi.unit_price),0) AS revenue FROM order_items oi JOIN products p ON oi.product_id=p.id GROUP BY p.category ORDER BY revenue DESC",cn)
                d5=pd.read_sql("SELECT c.region,ROUND(SUM(oi.quantity*oi.unit_price),0) AS revenue FROM orders o JOIN customers c ON o.customer_id=c.id JOIN order_items oi ON oi.order_id=o.id GROUP BY c.region ORDER BY revenue DESC",cn)
                d6=pd.read_sql("SELECT strftime('%Y',hire_date) AS year,COUNT(*) AS hired FROM employees GROUP BY year ORDER BY year",cn)

            charts=[
                (d1,lambda d:px.bar(d,x="department",y="avg_salary",title="Avg Salary by Department",color="avg_salary",color_continuous_scale=["#1c2638","#00d4ff"])),
                (d2,lambda d:px.line(d,x="month",y="revenue",title="Monthly Revenue Trend",markers=True)),
                (d3,lambda d:px.bar(d.sort_values("revenue"),x="revenue",y="product",orientation="h",title="Top 10 Products by Revenue",color="category")),
                (d4,lambda d:px.pie(d,names="category",values="revenue",title="Revenue by Category",hole=0.45)),
                (d5,lambda d:px.bar(d,x="region",y="revenue",title="Revenue by Region",color="revenue",color_continuous_scale=["#1c2638","#7c5cfc"])),
                (d6,lambda d:px.bar(d,x="year",y="hired",title="Hiring Trend by Year")),
            ]
            pairs=[(charts[i],charts[i+1] if i+1<len(charts) else None)
                   for i in range(0,len(charts),2)]
            for left,right in pairs:
                c1,c2=st.columns(2)
                for col,(df_,fn) in zip([c1,c2],[left,right] if right else [left,None]):
                    if df_ is None: continue
                    try:
                        fig=fn(df_); fig.update_layout(**_L); fig.update_coloraxes(showscale=False)
                        col.plotly_chart(fig,use_container_width=True)
                    except Exception: pass
        except ImportError:
            st.warning("Install plotly: `pip install plotly`")
        except Exception as e:
            st.error(f"Dashboard error: {e}")

    # ══════════════════════════════════════════════════════════
    # ADD / UPDATE / DELETE  — Manager only
    # ══════════════════════════════════════════════════════════
    if is_manager:
        # ── ADD ───────────────────────────────────────────────
        with tab_add:
            st.markdown("### ➕ Add New Record")
            add_tbl = st.selectbox("Select Table", list(schema_info.keys()), key="add_tbl")
            info = schema_info.get(add_tbl,{})
            cols = [c for c in info.get("columns",[]) if not c.get("primary_key")]
            if not cols:
                st.info("No writable columns found.")
            else:
                with st.container():
                    st.markdown(f"**Insert into `{add_tbl}`**")
                    vals={}
                    for col in cols:
                        vals[col["name"]]=st.text_input(
                            f"{col['name']} ({col['type']})",
                            key=f"add_{col['name']}",
                            placeholder=f"Enter {col['name']}")
                    if st.button("✅ Insert Record", key="add_sub", use_container_width=True):
                        cn=[c for c in vals.keys()]; vl=[vals[c] for c in cn]
                        if any(v.strip()=="" for v in vl):
                            st.warning("Please fill in all fields.")
                        else:
                            try:
                                from sqlalchemy import text as sqlt
                                ph=", ".join(f":{c}" for c in cn)
                                sql=f"INSERT INTO {add_tbl} ({', '.join(cn)}) VALUES ({ph})"
                                with engine.begin() as conn:
                                    conn.execute(sqlt(sql),dict(zip(cn,vl)))
                                st.success(f"✅ Record inserted into **{add_tbl}**!")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Insert failed: {e}")

        # ── UPDATE ────────────────────────────────────────────
        with tab_upd:
            st.markdown("### ✏️ Update Record")
            upd_tbl=st.selectbox("Select Table",list(schema_info.keys()),key="upd_tbl")
            u_info=schema_info.get(upd_tbl,{})
            pk_cols=[c["name"] for c in u_info.get("columns",[]) if c.get("primary_key")]
            wr_cols=[c for c in u_info.get("columns",[]) if not c.get("primary_key")]
            if not pk_cols:
                st.warning("No primary key — cannot update safely.")
            else:
                try:
                    with engine.connect() as conn:
                        prev=pd.read_sql(f'SELECT * FROM "{upd_tbl}" LIMIT 25',conn)
                    st.dataframe(prev,use_container_width=True)
                except Exception as e:
                    st.error(str(e))
                pk_v=st.text_input(f"Primary Key ({pk_cols[0]}) — row to update",key="upd_pk")
                upd_c=st.selectbox("Column to update",[c["name"] for c in wr_cols],key="upd_col")
                new_v=st.text_input("New value",key="upd_val")
                if st.button("💾 Apply Update",key="upd_sub",use_container_width=True):
                    if not pk_v or not new_v:
                        st.warning("Enter both primary key and new value.")
                    else:
                        try:
                            from sqlalchemy import text as sqlt
                            sql=f"UPDATE {upd_tbl} SET {upd_c}=:nv WHERE {pk_cols[0]}=:pk"
                            with engine.begin() as conn:
                                r=conn.execute(sqlt(sql),{"nv":new_v,"pk":pk_v})
                            if r.rowcount==0: st.warning("No matching row found.")
                            else:
                                st.success(f"✅ Updated {r.rowcount} row(s) in **{upd_tbl}**.")
                                st.rerun()
                        except Exception as e:
                            st.error(f"Update failed: {e}")

        # ── DELETE ────────────────────────────────────────────
        with tab_del:
            st.markdown("### 🗑 Delete Record")
            st.warning("⚠️ **Caution:** Deletion is permanent and cannot be undone.")
            del_tbl=st.selectbox("Select Table",list(schema_info.keys()),key="del_tbl")
            d_info=schema_info.get(del_tbl,{})
            d_pk=[c["name"] for c in d_info.get("columns",[]) if c.get("primary_key")]
            if not d_pk:
                st.warning("No primary key — cannot delete safely.")
            else:
                try:
                    with engine.connect() as conn:
                        prev=pd.read_sql(f'SELECT * FROM "{del_tbl}" LIMIT 25',conn)
                    st.dataframe(prev,use_container_width=True)
                except Exception as e:
                    st.error(str(e))
                pk_dv=st.text_input(f"Enter {d_pk[0]} of the row to delete",key="del_pk_v")
                confirm=st.checkbox(
                    f"Confirm permanent deletion of row where {d_pk[0]} = '{pk_dv or '?'}'",
                    key="del_confirm")
                if st.button("🗑 Delete Record",key="del_sub",use_container_width=True):
                    if not pk_dv:
                        st.warning("Enter the primary key value.")
                    elif not confirm:
                        st.warning("Tick the confirmation checkbox first.")
                    else:
                        try:
                            from sqlalchemy import text as sqlt
                            sql=f"DELETE FROM {del_tbl} WHERE {d_pk[0]}=:pk"
                            with engine.begin() as conn:
                                r=conn.execute(sqlt(sql),{"pk":pk_dv})
                            if r.rowcount==0: st.warning("No matching row found.")
                            else:
                                st.success(f"✅ Deleted {r.rowcount} row(s) from **{del_tbl}**.")
                                st.rerun()
                        except Exception as e:
                            st.error(f"Delete failed: {e}")

        # ══════════════════════════════════════════════════════
        # EMPLOYEE HISTORY TAB  —  Manager Only
        # ══════════════════════════════════════════════════════
        with tab_emp_hist:
            # ── Header ──────────────────────────────────────
            st.markdown("""
            <div style='display:flex;align-items:center;gap:14px;
                        padding-bottom:16px;border-bottom:1px solid #1c2638;margin-bottom:20px;'>
                <div style='width:42px;height:42px;border-radius:10px;
                            background:linear-gradient(135deg,#00d4ff,#7c5cfc);
                            display:grid;place-items:center;font-size:20px;
                            box-shadow:0 0 18px rgba(0,212,255,.25);'>👥</div>
                <div>
                    <div style='font-family:Syne,sans-serif;font-size:20px;font-weight:800;
                                background:linear-gradient(90deg,#00d4ff,#7c5cfc);
                                -webkit-background-clip:text;-webkit-text-fill-color:transparent;'>
                        Employee History Module</div>
                    <div style='font-family:Space Mono,monospace;font-size:9px;
                                color:#5a6a82;letter-spacing:1.5px;margin-top:3px;'>
                        MANAGER ACCESS · COMPLETE EMPLOYEE ACTIVITY LOG</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # ── Metric cards ─────────────────────────────────
            stats = get_summary_stats()
            st.markdown(f"""
            <div class="eh-metric-row">
                <div class="eh-metric">
                    <div class="eh-metric-val">{stats['total']}</div>
                    <div class="eh-metric-lbl">TOTAL RECORDS</div>
                </div>
                <div class="eh-metric">
                    <div class="eh-metric-val">{stats['employees']}</div>
                    <div class="eh-metric-lbl">EMPLOYEES TRACKED</div>
                </div>
                <div class="eh-metric">
                    <div class="eh-metric-val">{stats['departments']}</div>
                    <div class="eh-metric-lbl">DEPARTMENTS</div>
                </div>
                <div class="eh-metric">
                    <div style='font-family:Syne,sans-serif;font-size:32px;font-weight:800;
                                color:#ffb84d;'>{stats['pending']}</div>
                    <div class="eh-metric-lbl">PENDING / IN-PROGRESS</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("---")

            # ── SUB-TABS ──────────────────────────────────────
            eh_view, eh_add = st.tabs(["📋 View & Filter History", "➕ Add History Record"])

            # ────────────────────────────────────────────────
            # SUB-TAB 1: VIEW & FILTER
            # ────────────────────────────────────────────────
            with eh_view:
                # Filter bar
                opts = get_filter_options()
                fc1, fc2, fc3, fc4 = st.columns([3, 2, 2, 2])
                with fc1:
                    search_q = st.text_input(
                        "🔍 Search",
                        placeholder="Name, ID, dept, activity, remarks…",
                        key="eh_search", label_visibility="collapsed")
                with fc2:
                    fil_emp = st.selectbox("Employee", opts["employees"],
                                           key="eh_fil_emp", label_visibility="collapsed")
                with fc3:
                    fil_dept = st.selectbox("Department", opts["departments"],
                                            key="eh_fil_dept", label_visibility="collapsed")
                with fc4:
                    fil_status = st.selectbox("Status", opts["statuses"],
                                              key="eh_fil_status", label_visibility="collapsed")

                fc5, fc6, fc7 = st.columns([2, 2, 2])
                with fc5:
                    from datetime import date as _date
                    date_from = st.date_input("From Date", value=None,
                                              key="eh_date_from", label_visibility="collapsed")
                with fc6:
                    date_to = st.date_input("To Date", value=None,
                                            key="eh_date_to", label_visibility="collapsed")
                with fc7:
                    sort_ord = st.selectbox("Sort", ["Latest First", "Oldest First"],
                                            key="eh_sort", label_visibility="collapsed")

                st.markdown("<br>", unsafe_allow_html=True)

                # Fetch filtered data
                df_hist = get_all_history(
                    search=search_q,
                    filter_emp=fil_emp,
                    filter_dept=fil_dept,
                    filter_status=fil_status,
                    filter_date_from=str(date_from) if date_from else None,
                    filter_date_to=str(date_to) if date_to else None,
                    sort_order=sort_ord,
                )

                # Result count + export
                rc1, rc2 = st.columns([4, 2])
                with rc1:
                    st.markdown(
                        f"<span style='font-family:Space Mono,monospace;font-size:11px;"
                        f"color:#5a6a82;'>{len(df_hist)} record(s) found</span>",
                        unsafe_allow_html=True)
                with rc2:
                    if not df_hist.empty:
                        st.download_button(
                            "⬇ Export CSV",
                            data=df_hist.to_csv(index=False).encode(),
                            file_name="employee_history.csv",
                            mime="text/csv",
                            use_container_width=True)

                if df_hist.empty:
                    st.markdown("""
                    <div class="eh-no-data">
                        <div style='font-size:36px;margin-bottom:12px;'>📂</div>
                        <div style='font-family:Syne,sans-serif;font-size:15px;
                                    color:#5a6a82;'>No records match the current filters.</div>
                        <div style='font-size:12px;color:#3d4f66;margin-top:6px;'>
                            Try clearing the search or adjusting the filters.</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    # Status badge helper
                    def _badge(status):
                        s = status.lower().replace(" ","")
                        if s == "completed":   return f'<span class="eh-badge eh-badge-completed">{status}</span>'
                        elif s == "pending":   return f'<span class="eh-badge eh-badge-pending">{status}</span>'
                        elif s == "inprogress": return f'<span class="eh-badge eh-badge-inprogress">{status}</span>'
                        elif s == "approved":  return f'<span class="eh-badge eh-badge-approved">{status}</span>'
                        elif s == "rejected":  return f'<span class="eh-badge eh-badge-rejected">{status}</span>'
                        elif s in ("underreview","review"): return f'<span class="eh-badge eh-badge-review">{status}</span>'
                        elif s == "cancelled": return f'<span class="eh-badge eh-badge-cancelled">{status}</span>'
                        return f'<span class="eh-badge eh-badge-pending">{status}</span>'

                    # View toggle: cards or raw table
                    view_mode = st.radio(
                        "View as",
                        ["Card View", "Table View"],
                        horizontal=True, key="eh_view_mode",
                        label_visibility="collapsed")

                    if view_mode == "Table View":
                        display_df = df_hist.drop(columns=["id"], errors="ignore").rename(columns={
                            "employee_id":"Emp ID","employee_name":"Name",
                            "department":"Department","designation":"Designation",
                            "activity":"Activity","description":"Description",
                            "activity_date":"Date","activity_time":"Time",
                            "recorded_by":"Recorded By","status":"Status","remarks":"Remarks"
                        })
                        st.dataframe(display_df, use_container_width=True,
                                     height=min(520, 50 + len(display_df)*40))

                        # Delete row from table view
                        st.markdown("---")
                        st.markdown("**🗑 Delete a record** (enter Record ID):")
                        del_id = st.number_input("Record ID", min_value=1, step=1,
                                                  key="eh_del_id_tv", label_visibility="collapsed")
                        del_c = st.checkbox("Confirm deletion", key="eh_del_c_tv")
                        if st.button("Delete Record", key="eh_del_btn_tv"):
                            if del_c:
                                res = delete_history_record(int(del_id))
                                if res["success"]: st.success(res["message"]); st.rerun()
                                else: st.error(res["message"])
                            else:
                                st.warning("Tick the confirmation checkbox first.")

                    else:
                        # Card view
                        for _, row in df_hist.iterrows():
                            desc_html = (f'<div class="eh-desc">{row["description"]}</div>'
                                         if row.get("description") else "")
                            rmk_html  = (f'<div class="eh-remarks">💬 {row["remarks"]}</div>'
                                         if row.get("remarks") else "")

                            st.markdown(f"""
                            <div class="eh-row">
                                <div class="eh-row-header">
                                    <div style='display:flex;align-items:center;flex-wrap:wrap;gap:8px;'>
                                        <span class="eh-emp-name">{row['employee_name']}</span>
                                        <span class="eh-emp-id">#{row['employee_id']}</span>
                                        <span class="eh-dept">{row['department']}</span>
                                    </div>
                                    {_badge(row['status'])}
                                </div>
                                <div class="eh-desig">🏷 {row['designation']}</div>
                                <div style='height:8px;'></div>
                                <div class="eh-activity">⚡ {row['activity']}</div>
                                {desc_html}
                                {rmk_html}
                                <div class="eh-meta">
                                    <span>📅 {row['activity_date']}</span>
                                    <span>🕐 {row['activity_time']}</span>
                                    <span>📝 Recorded by: {row['recorded_by']}</span>
                                    <span style='margin-left:auto;color:#3d4f66;'>ID: {row['id']}</span>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)

                        # Delete from card view
                        st.markdown("---")
                        st.markdown("**🗑 Delete a record** — enter the Record ID shown at the bottom-right of each card:")
                        dc1, dc2 = st.columns([3, 1])
                        with dc1:
                            del_id_cv = st.number_input("Record ID to delete", min_value=1,
                                                         step=1, key="eh_del_id_cv",
                                                         label_visibility="collapsed")
                        with dc2:
                            del_c_cv = st.checkbox("Confirm", key="eh_del_c_cv")
                        if st.button("🗑 Delete", key="eh_del_btn_cv", use_container_width=True):
                            if del_c_cv:
                                res = delete_history_record(int(del_id_cv))
                                if res["success"]: st.success(res["message"]); st.rerun()
                                else: st.error(res["message"])
                            else:
                                st.warning("Tick Confirm checkbox first.")

            # ────────────────────────────────────────────────
            # SUB-TAB 2: ADD HISTORY RECORD
            # ────────────────────────────────────────────────
            with eh_add:
                st.markdown("""
                <div class="eh-section-title">➕ Add New Employee History Record</div>
                <div class="eh-section-sub">
                    Manually log an employee activity, event, or status change.
                </div>
                """, unsafe_allow_html=True)

                with st.container():
                    ah1, ah2 = st.columns(2)
                    with ah1:
                        ah_emp_id   = st.text_input("Employee ID *",
                                                     placeholder="e.g. EMP001", key="ah_id")
                        ah_emp_name = st.text_input("Employee Name *",
                                                     placeholder="e.g. Arjun Sharma", key="ah_name")
                        ah_dept     = st.text_input("Department *",
                                                     placeholder="e.g. Engineering", key="ah_dept")
                        ah_desig    = st.text_input("Designation / Role *",
                                                     placeholder="e.g. Senior Developer", key="ah_desig")
                    with ah2:
                        ah_activity = st.selectbox("Activity / Action *",
                                                    ACTIVITY_TYPES, key="ah_act")
                        ah_status   = st.selectbox("Status *",
                                                    STATUS_OPTIONS, key="ah_stat")
                        ah_date     = st.date_input("Activity Date *",
                                                     value=_date.today(), key="ah_date")
                        ah_time     = st.time_input("Activity Time *",
                                                     key="ah_time")

                    ah_desc    = st.text_area("Description",
                                               placeholder="Describe the activity in detail…",
                                               height=80, key="ah_desc")
                    ah_remarks = st.text_area("Remarks / Notes",
                                               placeholder="Additional remarks or observations…",
                                               height=60, key="ah_remarks")

                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("✅ Save History Record",
                                 use_container_width=True, key="ah_save"):
                        res = add_history_record(
                            employee_id   = ah_emp_id,
                            employee_name = ah_emp_name,
                            department    = ah_dept,
                            designation   = ah_desig,
                            activity      = ah_activity,
                            description   = ah_desc,
                            activity_date = str(ah_date),
                            activity_time = str(ah_time),
                            recorded_by   = user["username"],
                            status        = ah_status,
                            remarks       = ah_remarks,
                        )
                        if res["success"]:
                            st.success(f"✅ {res['message']}")
                            st.rerun()
                        else:
                            st.error(res["message"])

    # ══════════════════════════════════════════════════════════
    # HISTORY TAB
    # ══════════════════════════════════════════════════════════
    with tab_hist:
        u_msgs=[m for m in st.session_state.messages if m["role"]=="user"]
        st.markdown(f"""
        <div style='font-family:Syne,sans-serif;font-size:17px;font-weight:700;
                    color:#dde6f0;margin-bottom:4px;'>📜 Query History</div>
        <div style='font-size:13px;color:#5a6a82;margin-bottom:20px;'>
            {len(u_msgs)} question{"s" if len(u_msgs)!=1 else ""} this session
        </div>""", unsafe_allow_html=True)

        if not u_msgs:
            st.markdown("""<div style='text-align:center;padding:40px;color:#3d4f66;'>
                No queries yet.</div>""", unsafe_allow_html=True)
        else:
            st.download_button("⬇ Export history (.txt)",
                data="\n".join(f"{i+1}. {m['content']}" for i,m in enumerate(u_msgs)).encode(),
                file_name="history.txt", mime="text/plain")
            st.markdown("---")
            for i,m in enumerate(reversed(u_msgs)):
                st.markdown(f"""
                <div class="h-card">
                    <div class="h-num">#{len(u_msgs)-i:02d}</div>
                    <div style='font-size:13.5px;line-height:1.5;'>{m['content']}</div>
                </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════
if not st.session_state.logged_in:
    show_auth()
else:
    show_app()