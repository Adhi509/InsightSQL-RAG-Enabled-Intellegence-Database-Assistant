# utils/llm.py  -  InsightSQL v2.0
# SQL Generation Engine (Rule-Based ONLY - No API Key Required)

import re
import textwrap

import pandas as pd


# ─────────────────────────────────────────────────────────────
# SCOPE KEYWORDS
# ─────────────────────────────────────────────────────────────

DB_SCOPE_KEYWORDS = [
    "employee", "employees", "staff", "worker", "workers",
    "department", "departments", "dept", "team",
    "customer", "customers", "client", "clients",
    "order", "orders", "purchase", "purchases", "sale", "sales",
    "product", "products", "item", "items",
    "region", "regions",
    "salary", "salaries", "pay", "wage", "wages", "compensation",
    "revenue", "income", "profit", "earnings",
    "hire", "hired", "hiring", "joined",
    "manager", "manages",
    "price", "cost",
    "quantity", "qty", "stock",
    "category", "categories",
    "total", "average", "avg", "sum", "count",
    "highest", "lowest", "top", "bottom", "max", "min",
    "trend", "monthly", "yearly", "annual",
    "database", "data", "table", "record", "records",
    "show", "list", "give", "display", "find", "get",
    "who", "which", "what", "how many", "how much",
]


def is_relevant_query(query):
    q = query.lower()
    return any(kw in q for kw in DB_SCOPE_KEYWORDS)


def out_of_scope_response(query):
    return {
        "answer": (
            "I can only answer questions about the demo database. "
            "This question does not appear to relate to employees, "
            "salaries, departments, orders, products, or customers.\n\n"
            "Try asking something like:\n"
            "- *Show total salary by department*\n"
            "- *Top 5 products by revenue*\n"
            "- *How many employees per region?*"
        ),
        "sql": None,
        "dataframe": pd.DataFrame(),
        "chart_type": None,
        "pipeline": ["OUT-OF-SCOPE GUARD -> query rejected"],
    }


# ─────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────

def _tokens(query):
    return re.findall(r"\w+", query.lower())

def _has(q, *words):
    return any(w in q for w in words)


# ─────────────────────────────────────────────────────────────
# RULE-BASED SQL PATTERNS
# ─────────────────────────────────────────────────────────────

def _rule_salary_by_dept(q, toks):
    has_salary = _has(q, "salary", "salaries", "pay", "wage", "wages", "compensation")
    has_dept   = _has(q, "department", "departments", "dept", "team")
    if has_salary and has_dept:
        return textwrap.dedent("""
            SELECT d.name AS department,
                   COUNT(e.id)             AS headcount,
                   ROUND(SUM(e.salary), 2) AS total_salary,
                   ROUND(AVG(e.salary), 2) AS avg_salary,
                   ROUND(MAX(e.salary), 2) AS max_salary,
                   ROUND(MIN(e.salary), 2) AS min_salary
            FROM employees e
            JOIN departments d ON e.department_id = d.id
            GROUP BY d.name
            ORDER BY total_salary DESC
        """).strip()
    return None


def _rule_dept_avg_salary(q, toks):
    if _has(q, "average", "avg", "mean") and \
       _has(q, "salary", "salaries", "pay", "wage"):
        return textwrap.dedent("""
            SELECT d.name AS department,
                   ROUND(AVG(e.salary), 2) AS avg_salary,
                   COUNT(e.id)             AS headcount
            FROM employees e
            JOIN departments d ON e.department_id = d.id
            GROUP BY d.name
            ORDER BY avg_salary DESC
        """).strip()
    return None


def _rule_top_earners(q, toks):
    limit = 5
    m = re.search(r"top\s+(\d+)", q)
    if m:
        limit = int(m.group(1))
    if _has(q, "department", "departments", "dept", "team"):
        return None
    if _has(q, "highest", "top", "most", "best", "maximum") and \
       _has(q, "salary", "salaries", "earner", "earners", "paid", "earn", "wage"):
        return textwrap.dedent(f"""
            SELECT e.name AS employee, d.name AS department,
                   e.salary, e.region, e.hire_date
            FROM employees e
            JOIN departments d ON e.department_id = d.id
            ORDER BY e.salary DESC
            LIMIT {limit}
        """).strip()
    return None


def _rule_lowest_earners(q, toks):
    limit = 5
    m = re.search(r"bottom\s+(\d+)|lowest\s+(\d+)", q)
    if m:
        limit = int(m.group(1) or m.group(2))
    if _has(q, "department", "departments", "dept", "team"):
        return None
    if _has(q, "lowest", "bottom", "least", "minimum", "min") and \
       _has(q, "salary", "salaries", "earner", "paid", "wage"):
        return textwrap.dedent(f"""
            SELECT e.name AS employee, d.name AS department,
                   e.salary, e.region, e.hire_date
            FROM employees e
            JOIN departments d ON e.department_id = d.id
            ORDER BY e.salary ASC
            LIMIT {limit}
        """).strip()
    return None


def _rule_employees_by_dept(q, toks):
    has_dept = _has(q, "department", "departments", "dept", "team")
    has_emp  = _has(q, "employee", "employees", "staff", "worker",
                      "workers", "people", "count", "how many", "number")
    if has_dept and has_emp:
        return textwrap.dedent("""
            SELECT d.name AS department,
                   COUNT(e.id)             AS employee_count,
                   ROUND(AVG(e.salary), 2) AS avg_salary
            FROM employees e
            JOIN departments d ON e.department_id = d.id
            GROUP BY d.name
            ORDER BY employee_count DESC
        """).strip()
    return None


def _rule_employees_by_region(q, toks):
    has_region = _has(q, "region", "regions")
    has_emp    = _has(q, "employee", "employees", "staff", "count",
                       "how many", "per", "by", "each", "number")
    if has_region and has_emp:
        return textwrap.dedent("""
            SELECT e.region,
                   COUNT(e.id)             AS employee_count,
                   ROUND(AVG(e.salary), 2) AS avg_salary
            FROM employees e
            GROUP BY e.region
            ORDER BY employee_count DESC
        """).strip()
    return None


def _rule_headcount(q, toks):
    if (_has(q, "how many", "total", "count") and
            _has(q, "employee", "employees", "staff")) or \
       _has(q, "headcount", "workforce"):
        return textwrap.dedent("""
            SELECT COUNT(*)                      AS total_employees,
                   COUNT(DISTINCT department_id) AS departments,
                   ROUND(AVG(salary), 2)         AS avg_salary,
                   ROUND(MIN(salary), 2)         AS min_salary,
                   ROUND(MAX(salary), 2)         AS max_salary
            FROM employees
        """).strip()
    return None


def _rule_hiring_trend(q, toks):
    has_hire = _has(q, "hire", "hiring", "hired", "join", "joined", "onboard")
    has_time = _has(q, "trend", "year", "annual", "over time",
                      "by year", "when", "monthly", "month")
    if has_hire and has_time:
        return textwrap.dedent("""
            SELECT strftime('%Y', hire_date) AS year,
                   COUNT(*)                  AS new_hires
            FROM employees
            GROUP BY year
            ORDER BY year
        """).strip()
    return None


def _rule_all_employees(q, toks):
    if _has(q, "list", "show", "all", "every", "display") and \
       _has(q, "employee", "employees", "staff"):
        if not _has(q, "salary", "department", "region", "count"):
            return textwrap.dedent("""
                SELECT e.name, d.name AS department,
                       e.salary, e.region, e.hire_date
                FROM employees e
                JOIN departments d ON e.department_id = d.id
                ORDER BY e.name
                LIMIT 50
            """).strip()
    return None


def _rule_revenue_by_product(q, toks):
    limit = 10
    m = re.search(r"top\s+(\d+)", q)
    if m:
        limit = int(m.group(1))
    has_product = _has(q, "product", "products", "item", "items")
    has_revenue = _has(q, "revenue", "sales", "earning", "sold",
                        "sell", "selling", "money")
    # year filter
    year_match = re.search(r"\b(20\d{2})\b", q)
    year_filter = f"AND strftime('%Y', o.order_date) = '{year_match.group(1)}'" \
                  if year_match else ""
    if has_product and has_revenue:
        return textwrap.dedent(f"""
            SELECT p.name AS product, p.category,
                   SUM(oi.quantity)                             AS units_sold,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2)  AS total_revenue
            FROM order_items oi
            JOIN products p ON oi.product_id = p.id
            JOIN orders o   ON oi.order_id   = o.id
            WHERE 1=1 {year_filter}
            GROUP BY p.name, p.category
            ORDER BY total_revenue DESC
            LIMIT {limit}
        """).strip()
    return None


def _rule_revenue_by_category(q, toks):
    has_cat     = _has(q, "category", "categories")
    has_revenue = _has(q, "revenue", "sales", "earning", "sold")
    year_match  = re.search(r"\b(20\d{2})\b", q)
    year_filter = f"AND strftime('%Y', o.order_date) = '{year_match.group(1)}'" \
                  if year_match else ""
    if has_cat and has_revenue:
        return textwrap.dedent(f"""
            SELECT p.category,
                   COUNT(DISTINCT p.id)                        AS products,
                   SUM(oi.quantity)                            AS units_sold,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2)  AS total_revenue
            FROM order_items oi
            JOIN products p ON oi.product_id = p.id
            JOIN orders o   ON oi.order_id   = o.id
            WHERE 1=1 {year_filter}
            GROUP BY p.category
            ORDER BY total_revenue DESC
        """).strip()
    return None


def _rule_monthly_revenue(q, toks):
    has_monthly = _has(q, "monthly", "month", "per month", "over time", "trend")
    has_revenue = _has(q, "revenue", "sales", "income", "earning")
    year_match  = re.search(r"\b(20\d{2})\b", q)
    year_filter = f"AND strftime('%Y', o.order_date) = '{year_match.group(1)}'" \
                  if year_match else ""
    if has_monthly and has_revenue:
        return textwrap.dedent(f"""
            SELECT strftime('%Y-%m', o.order_date)             AS month,
                   COUNT(DISTINCT o.id)                        AS order_count,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2)  AS monthly_revenue
            FROM orders o
            JOIN order_items oi ON oi.order_id = o.id
            WHERE 1=1 {year_filter}
            GROUP BY month
            ORDER BY month
        """).strip()
    return None


def _rule_revenue_by_region(q, toks):
    has_region  = _has(q, "region", "regions")
    has_revenue = _has(q, "revenue", "sales", "income", "earning")
    year_match  = re.search(r"\b(20\d{2})\b", q)
    year_filter = f"AND strftime('%Y', o.order_date) = '{year_match.group(1)}'" \
                  if year_match else ""
    if has_region and has_revenue:
        return textwrap.dedent(f"""
            SELECT c.region,
                   COUNT(DISTINCT o.id)                        AS orders,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2)  AS total_revenue
            FROM orders o
            JOIN customers c   ON o.customer_id = c.id
            JOIN order_items oi ON oi.order_id  = o.id
            WHERE 1=1 {year_filter}
            GROUP BY c.region
            ORDER BY total_revenue DESC
        """).strip()
    return None


def _rule_total_revenue(q, toks):
    year_match  = re.search(r"\b(20\d{2})\b", q)
    year_filter = f"AND strftime('%Y', o.order_date) = '{year_match.group(1)}'" \
                  if year_match else ""
    if _has(q, "total", "overall", "grand") and \
       _has(q, "revenue", "sales", "income"):
        return textwrap.dedent(f"""
            SELECT COUNT(DISTINCT o.id)                        AS total_orders,
                   COUNT(DISTINCT o.customer_id)               AS customers,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2)  AS total_revenue
            FROM orders o
            JOIN order_items oi ON oi.order_id = o.id
            WHERE 1=1 {year_filter}
        """).strip()
    return None


def _rule_orders_by_customer(q, toks):
    limit = 10
    m = re.search(r"top\s+(\d+)", q)
    if m:
        limit = int(m.group(1))
    has_customer = _has(q, "customer", "customers", "client", "clients")
    has_order    = _has(q, "order", "orders", "purchase", "purchases",
                          "spent", "spend", "buy", "buying")
    year_match   = re.search(r"\b(20\d{2})\b", q)
    year_filter  = f"AND strftime('%Y', o.order_date) = '{year_match.group(1)}'" \
                   if year_match else ""
    if has_customer and has_order:
        return textwrap.dedent(f"""
            SELECT c.name AS customer, c.region,
                   COUNT(DISTINCT o.id)                        AS order_count,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2)  AS total_spent
            FROM orders o
            JOIN customers c   ON o.customer_id = c.id
            JOIN order_items oi ON oi.order_id  = o.id
            WHERE 1=1 {year_filter}
            GROUP BY c.name, c.region
            ORDER BY total_spent DESC
            LIMIT {limit}
        """).strip()
    return None


def _rule_recent_orders(q, toks):
    year_match  = re.search(r"\b(20\d{2})\b", q)
    year_filter = f"AND strftime('%Y', o.order_date) = '{year_match.group(1)}'" \
                  if year_match else ""
    if _has(q, "recent", "latest", "last", "new") and \
       _has(q, "order", "orders", "purchase"):
        return textwrap.dedent(f"""
            SELECT o.id AS order_id, c.name AS customer,
                   o.order_date, o.status,
                   ROUND(SUM(oi.quantity * oi.unit_price), 2)  AS order_total
            FROM orders o
            JOIN customers c   ON o.customer_id = c.id
            JOIN order_items oi ON oi.order_id  = o.id
            WHERE 1=1 {year_filter}
            GROUP BY o.id, c.name, o.order_date, o.status
            ORDER BY o.order_date DESC
            LIMIT 20
        """).strip()
    return None


def _rule_order_status(q, toks):
    if _has(q, "status") and _has(q, "order", "orders"):
        return textwrap.dedent("""
            SELECT status,
                   COUNT(*) AS order_count
            FROM orders
            GROUP BY status
            ORDER BY order_count DESC
        """).strip()
    return None


def _rule_product_price(q, toks):
    has_product = _has(q, "product", "products", "item", "items")
    has_price   = _has(q, "price", "cost", "cheap", "expensive", "costly")
    if has_product and has_price:
        return textwrap.dedent("""
            SELECT name, category,
                   ROUND(price, 2) AS price,
                   stock_quantity  AS stock
            FROM products
            ORDER BY price DESC
        """).strip()
    return None


def _rule_low_stock(q, toks):
    if _has(q, "low stock", "out of stock", "running out") or \
       (_has(q, "stock") and _has(q, "low", "less", "below", "short")):
        return textwrap.dedent("""
            SELECT name, category,
                   stock_quantity  AS stock,
                   ROUND(price, 2) AS price
            FROM products
            WHERE stock_quantity < 20
            ORDER BY stock_quantity ASC
        """).strip()
    return None


def _rule_all_products(q, toks):
    if _has(q, "list", "show", "all", "every", "display") and \
       _has(q, "product", "products"):
        return textwrap.dedent("""
            SELECT name, category,
                   ROUND(price, 2) AS price,
                   stock_quantity  AS stock
            FROM products
            ORDER BY category, name
        """).strip()
    return None


def _rule_all_customers(q, toks):
    if _has(q, "list", "show", "all", "every", "display") and \
       _has(q, "customer", "customers"):
        return textwrap.dedent("""
            SELECT name, region, email
            FROM customers
            ORDER BY name
            LIMIT 50
        """).strip()
    return None


def _rule_departments(q, toks):
    if _has(q, "list", "show", "all", "every", "display") and \
       _has(q, "department", "departments", "dept"):
        return textwrap.dedent("""
            SELECT d.name AS department,
                   d.budget,
                   COUNT(e.id) AS employee_count
            FROM departments d
            LEFT JOIN employees e ON e.department_id = d.id
            GROUP BY d.name, d.budget
            ORDER BY d.name
        """).strip()
    return None


# Order matters: more specific rules first
_RULES = [
    _rule_salary_by_dept,
    _rule_dept_avg_salary,
    _rule_top_earners,
    _rule_lowest_earners,
    _rule_employees_by_dept,
    _rule_employees_by_region,
    _rule_headcount,
    _rule_hiring_trend,
    _rule_all_employees,
    _rule_revenue_by_product,
    _rule_revenue_by_category,
    _rule_monthly_revenue,
    _rule_revenue_by_region,
    _rule_total_revenue,
    _rule_orders_by_customer,
    _rule_recent_orders,
    _rule_order_status,
    _rule_product_price,
    _rule_low_stock,
    _rule_all_products,
    _rule_all_customers,
    _rule_departments,
]


def _apply_rules(query):
    q   = query.lower()
    tok = _tokens(query)
    for rule_fn in _RULES:
        sql = rule_fn(q, tok)
        if sql:
            return sql
    return None


# ─────────────────────────────────────────────────────────────
# SAFE SQL EXECUTION  (with visible error reporting)
# ─────────────────────────────────────────────────────────────

def _safe_execute(engine, sql):
    from sqlalchemy import text
    clean = sql.strip().lstrip(";").strip()
    first_word = re.match(r"\w+", clean)
    if not first_word or first_word.group().upper() != "SELECT":
        return pd.DataFrame(), "Blocked: only SELECT queries are allowed."
    try:
        with engine.connect() as conn:
            df = pd.read_sql(text(clean), conn)
            return df, None
    except Exception as e:
        return pd.DataFrame(), str(e)


# ─────────────────────────────────────────────────────────────
# NLG  -  Plain-English Answer
# ─────────────────────────────────────────────────────────────

def plain_english(df, query):
    if df is None or df.empty:
        return (
            "The query ran successfully but returned **0 rows**. "
            "The database may not have data matching that filter "
            "(e.g. a specific year with no records)."
        )

    rows      = len(df)
    col_names = list(df.columns)
    num_cols  = df.select_dtypes(include="number").columns.tolist()
    main_col  = num_cols[0] if num_cols else None

    parts = []
    parts.append(
        f"Based on the available data, "
        f"**{rows} record{'s' if rows != 1 else ''}** were retrieved."
    )

    if main_col and rows > 0:
        col_label = main_col.replace("_", " ").title()
        total     = df[main_col].sum()
        avg       = df[main_col].mean()
        max_val   = df[main_col].max()
        min_val   = df[main_col].min()
        label_col = next((c for c in col_names if c not in num_cols), None)

        if label_col:
            max_row = df.loc[df[main_col].idxmax(), label_col]
            min_row = df.loc[df[main_col].idxmin(), label_col]
            parts.append(
                f"Highest - **{max_row}** recorded the top "
                f"{col_label} of **{max_val:,.2f}**."
            )
            parts.append(
                f"Lowest  - **{min_row}** recorded the lowest "
                f"{col_label} of **{min_val:,.2f}**."
            )
        else:
            parts.append(f"Maximum {col_label}: **{max_val:,.2f}**")
            parts.append(f"Minimum {col_label}: **{min_val:,.2f}**")

        if rows > 1:
            parts.append(
                f"Summary: Total = **{total:,.2f}** | "
                f"Average = **{avg:,.2f}** across {rows} records."
            )

    return "\n\n".join(parts)


# ─────────────────────────────────────────────────────────────
# CHART TYPE SELECTOR
# ─────────────────────────────────────────────────────────────

def pick_chart_type(query, df):
    if df is None or df.empty:
        return None
    q        = query.lower()
    num_cols = df.select_dtypes(include="number").columns.tolist()
    if not num_cols:
        return None
    if _has(q, "monthly", "trend", "over time", "by year", "by month", "hire"):
        return "line"
    if _has(q, "category", "categories", "breakdown", "proportion", "share"):
        return "donut"
    if _has(q, "top", "best", "worst", "highest", "lowest", "rank"):
        return "bar_h"
    if df.shape[1] >= 3 and len(num_cols) >= 2:
        return "bar_grouped"
    return "bar"


# ─────────────────────────────────────────────────────────────
# MAIN ENTRY POINT
# ─────────────────────────────────────────────────────────────

def process_query(query, engine, schema_context, api_key=""):
    """
    Process a natural language query using rule-based SQL only.
    api_key parameter is accepted for compatibility but never used.
    """
    pipeline = []

    # 1. OUT-OF-SCOPE GUARD
    if not is_relevant_query(query):
        return out_of_scope_response(query)

    pipeline.append("SCOPE CHECK -> passed")

    # 2. RULE-BASED ENGINE
    sql = _apply_rules(query)
    if sql:
        pipeline.append(f"RULE ENGINE -> matched")
    else:
        pipeline.append("RULE ENGINE -> no match")

    # 3. NO MATCH - helpful message
    if not sql:
        pipeline.append("NO MATCH -> returning suggestions")
        return {
            "answer": (
                "I could not find a matching query pattern for your question.\n\n"
                "Here are some questions I can answer:\n"
                "- *Which department has the highest total salary?*\n"
                "- *Show top 5 products by revenue*\n"
                "- *Show top 5 products by revenue in 2024*\n"
                "- *How many employees per region?*\n"
                "- *Show monthly revenue trend*\n"
                "- *List recent orders*\n"
                "- *Which customers spent the most?*\n"
                "- *Show low stock products*\n"
                "- *Average salary by department*\n\n"
                "Try rephrasing using keywords like: "
                "salary, department, employee, revenue, product, "
                "order, customer, region."
            ),
            "sql": None,
            "dataframe": pd.DataFrame(),
            "chart_type": None,
            "pipeline": pipeline,
        }

    # 4. EXECUTE SQL
    df, error = _safe_execute(engine, sql)
    if error:
        pipeline.append(f"SQL ERROR -> {error}")
        return {
            "answer": (
                f"A database error occurred while running the query:\n\n"
                f"`{error}`\n\n"
                f"The generated SQL was:\n```sql\n{sql}\n```"
            ),
            "sql": sql,
            "dataframe": pd.DataFrame(),
            "chart_type": None,
            "pipeline": pipeline,
        }

    pipeline.append(f"EXECUTE -> {len(df)} rows returned")

    # 5. NLG + CHART TYPE
    answer     = plain_english(df, query)
    chart_type = pick_chart_type(query, df)
    pipeline.append(f"NLG -> done | chart={chart_type}")

    return {
        "answer"    : answer,
        "sql"       : sql,
        "dataframe" : df,
        "chart_type": chart_type,
        "pipeline"  : pipeline,
    }