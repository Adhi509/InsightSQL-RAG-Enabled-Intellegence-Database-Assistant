"""
utils/database.py  |  v2.0
SQLite demo database setup + schema introspection helpers.

Tables created:
  departments  — 8 rows
  products     — 10 rows
  employees    — 120 rows
  customers    — 60 rows
  orders       — 600 rows
  order_items  — ~1 400 rows
"""

import random, datetime
import sqlalchemy as sa
from sqlalchemy import inspect, text
import pandas as pd

# ── seed data ─────────────────────────────────────────────────────────────────
random.seed(42)

DEPARTMENTS = [
    (1,"Engineering"),(2,"Marketing"),(3,"Sales"),(4,"HR"),
    (5,"Finance"),(6,"Operations"),(7,"Product"),(8,"Support"),
]
PRODUCTS = [
    (1,"DataCore Pro",    "Software", 4999.00),
    (2,"InsightBoard",   "Software", 1299.00),
    (3,"CloudSync Plus", "Software",  799.00),
    (4,"SecureVault",    "Software", 2499.00),
    (5,"AnalyticsPilot", "Software", 3499.00),
    (6,"ServerRack X10", "Hardware",12999.00),
    (7,"WorkStation Pro","Hardware", 8599.00),
    (8,"NetSwitch 48",   "Hardware", 3299.00),
    (9,"SupportDesk",    "Service",   999.00),
    (10,"Consulting Pack","Service", 15000.00),
]
REGIONS     = ["North","South","East","West","Central"]
FIRST_NAMES = ["Alice","Bob","Carol","David","Emma","Frank","Grace","Henry",
               "Iris","Jack","Karen","Leo","Maya","Nolan","Olivia","Peter",
               "Quinn","Rachel","Sam","Tanya","Uma","Victor","Wendy","Xander",
               "Yara","Zoe","Aaron","Beth","Chris","Diana"]
LAST_NAMES  = ["Smith","Johnson","Williams","Brown","Jones","Davis","Wilson",
               "Moore","Taylor","Anderson","Thomas","Jackson","White","Harris",
               "Martin","Thompson","Garcia","Martinez","Robinson","Clark"]
COMPANIES   = [
    "Tata Consulting","Infosys Ltd","Wipro Tech","HCL Systems",
    "Reliance Digital","HDFC Ventures","ICICI Solutions","Bajaj Tech",
    "Mahindra Corp","L&T InfoTech","Mphasis Inc","Cognizant India",
    "Hexaware Tech","Mindtree Ltd","Persistent Sys","Coforge Ltd",
    "Mastech Digital","KPIT Tech","Zensar Tech","Cyient Ltd",
]
TITLES = {
    1:["Software Engineer","Senior Engineer","Engineering Manager","Tech Lead"],
    2:["Marketing Analyst","Brand Manager","CMO","Content Strategist"],
    3:["Sales Executive","Account Manager","Sales Director","BDR"],
    4:["HR Generalist","Recruiter","HR Manager","HRBP"],
    5:["Financial Analyst","Accountant","CFO","Controller"],
    6:["Operations Analyst","Logistics Manager","COO","Process Lead"],
    7:["Product Manager","Product Owner","VP Product","UX Researcher"],
    8:["Support Agent","Customer Success","Support Lead","Technical Writer"],
}
STATUSES = ["completed","completed","completed","pending","cancelled"]


def _rdate(y0=2019, y1=2024) -> str:
    s = datetime.date(y0,1,1)
    return str(s + datetime.timedelta(days=random.randint(0,(datetime.date(y1,12,31)-s).days)))


# ── DB initialisation ─────────────────────────────────────────────────────────

def init_db(db_path: str = "insightsql_demo.db") -> sa.engine.Engine:
    """Create (or reuse) the SQLite demo database. Returns an Engine."""
    engine = sa.create_engine(f"sqlite:///{db_path}", echo=False)

    # skip seeding if data already exists
    insp = inspect(engine)
    if "employees" in insp.get_table_names():
        return engine

    with engine.begin() as conn:
        conn.execute(text("PRAGMA foreign_keys = ON"))

        # ── DDL ──────────────────────────────────────────────────────────────
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS departments (
                id       INTEGER PRIMARY KEY,
                name     TEXT    NOT NULL,
                budget   REAL,
                location TEXT
            )"""))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS products (
                id         INTEGER PRIMARY KEY,
                name       TEXT    NOT NULL,
                category   TEXT,
                unit_price REAL    NOT NULL,
                stock_qty  INTEGER DEFAULT 0
            )"""))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS employees (
                id            INTEGER PRIMARY KEY,
                first_name    TEXT NOT NULL,
                last_name     TEXT NOT NULL,
                email         TEXT UNIQUE,
                department_id INTEGER REFERENCES departments(id),
                job_title     TEXT,
                salary        REAL,
                hire_date     DATE,
                region        TEXT,
                is_active     INTEGER DEFAULT 1
            )"""))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS customers (
                id           INTEGER PRIMARY KEY,
                company_name TEXT NOT NULL,
                contact_name TEXT,
                email        TEXT,
                region       TEXT,
                country      TEXT DEFAULT 'India',
                since_date   DATE
            )"""))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS orders (
                id           INTEGER PRIMARY KEY,
                customer_id  INTEGER REFERENCES customers(id),
                employee_id  INTEGER REFERENCES employees(id),
                order_date   DATE NOT NULL,
                status       TEXT DEFAULT 'completed',
                total_amount REAL,
                discount_pct REAL DEFAULT 0
            )"""))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS order_items (
                id         INTEGER PRIMARY KEY,
                order_id   INTEGER REFERENCES orders(id),
                product_id INTEGER REFERENCES products(id),
                quantity   INTEGER NOT NULL,
                unit_price REAL    NOT NULL,
                line_total REAL
            )"""))

        # ── departments ───────────────────────────────────────────────────────
        locs = ["Mumbai","Delhi","Bangalore","Hyderabad","Chennai"]
        for did, dname in DEPARTMENTS:
            conn.execute(text("INSERT INTO departments VALUES(:i,:n,:b,:l)"), {
                "i":did,"n":dname,
                "b":round(random.uniform(500_000,5_000_000),2),
                "l":random.choice(locs)})

        # ── products ──────────────────────────────────────────────────────────
        for pid,pname,cat,price in PRODUCTS:
            conn.execute(text("INSERT INTO products VALUES(:i,:n,:c,:p,:q)"), {
                "i":pid,"n":pname,"c":cat,"p":price,"q":random.randint(0,500)})

        # ── employees (120) ───────────────────────────────────────────────────
        for eid in range(1, 121):
            fn  = random.choice(FIRST_NAMES)
            ln  = random.choice(LAST_NAMES)
            did = random.choice([d[0] for d in DEPARTMENTS])
            conn.execute(text("""
                INSERT INTO employees
                (id,first_name,last_name,email,department_id,job_title,
                 salary,hire_date,region,is_active)
                VALUES(:id,:fn,:ln,:em,:did,:t,:s,:hd,:r,:a)"""), {
                "id":eid,"fn":fn,"ln":ln,
                "em":f"{fn.lower()}.{ln.lower()}{eid}@company.com",
                "did":did,"t":random.choice(TITLES[did]),
                "s":round(random.uniform(35_000,180_000),2),
                "hd":_rdate(2018,2024),"r":random.choice(REGIONS),
                "a":random.choices([1,0],weights=[90,10])[0]})

        # ── customers (60) ────────────────────────────────────────────────────
        for cid in range(1, 61):
            conn.execute(text("""
                INSERT INTO customers
                (id,company_name,contact_name,email,region,since_date)
                VALUES(:id,:cn,:cc,:em,:r,:sd)"""), {
                "id":cid,
                "cn":random.choice(COMPANIES)+f" #{cid}",
                "cc":f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
                "em":f"procurement{cid}@client.com",
                "r":random.choice(REGIONS),"sd":_rdate(2019,2022)})

        # ── orders + order_items (600 orders) ─────────────────────────────────
        prod_map = {pid:price for pid,_,_,price in PRODUCTS}
        oid = 1
        for _ in range(600):
            cid   = random.randint(1,60)
            empid = random.randint(1,120)
            odate = _rdate(2022,2024)
            disc  = random.choice([0,0,0,5,10,15])
            conn.execute(text("""
                INSERT INTO orders
                (id,customer_id,employee_id,order_date,status,discount_pct)
                VALUES(:id,:cid,:eid,:od,:st,:dp)"""), {
                "id":oid,"cid":cid,"eid":empid,"od":odate,
                "st":random.choice(STATUSES),"dp":disc})

            total = 0.0
            for _ in range(random.randint(1,4)):
                pid   = random.randint(1,10)
                qty   = random.randint(1,20)
                price = prod_map[pid]
                lt    = round(qty*price*(1-disc/100),2)
                total += lt
                conn.execute(text("""
                    INSERT INTO order_items
                    (order_id,product_id,quantity,unit_price,line_total)
                    VALUES(:oid,:pid,:qty,:p,:lt)"""),
                    {"oid":oid,"pid":pid,"qty":qty,"p":price,"lt":lt})

            conn.execute(text("UPDATE orders SET total_amount=:t WHERE id=:id"),
                         {"t":round(total,2),"id":oid})
            oid += 1

    return engine


# ── schema introspection ──────────────────────────────────────────────────────

def get_schema_info(engine: sa.engine.Engine) -> dict:
    """Return structured metadata for all tables."""
    insp   = inspect(engine)
    result = {}

    for tname in insp.get_table_names():
        pk_cols = set(insp.get_pk_constraint(tname).get("constrained_columns",[]))
        fk_map  = {fk["constrained_columns"][0]: fk
                   for fk in insp.get_foreign_keys(tname)
                   if fk["constrained_columns"]}
        columns = []
        for col in insp.get_columns(tname):
            ci = {"name":col["name"], "type":str(col["type"]),
                  "nullable":col.get("nullable",True),
                  "primary_key": col["name"] in pk_cols,
                  "foreign_key": col["name"] in fk_map}
            if col["name"] in fk_map:
                fk = fk_map[col["name"]]
                ci["fk_ref"] = f'{fk["referred_table"]}.{fk["referred_columns"][0]}'
            columns.append(ci)

        with engine.connect() as conn:
            row_count = conn.execute(text(f'SELECT COUNT(*) FROM "{tname}"')).scalar()

        fk_list = [{"column":fk["constrained_columns"][0],
                    "ref_table":fk["referred_table"],
                    "ref_column":fk["referred_columns"][0]}
                   for fk in insp.get_foreign_keys(tname)
                   if fk["constrained_columns"] and fk["referred_columns"]]

        result[tname] = {"columns":columns,"foreign_keys":fk_list,"row_count":row_count}

    return result


def get_schema_as_text(schema_info: dict) -> str:
    """Compact text representation of schema (for logging/debug)."""
    lines = []
    for tname, info in schema_info.items():
        lines.append(f"TABLE: {tname}")
        for c in info["columns"]:
            tag = " [PK]" if c["primary_key"] else (f' [FK→{c.get("fk_ref","")}]' if c["foreign_key"] else "")
            lines.append(f"  {c['name']} ({c['type']}){tag}")
        lines.append("")
    return "\n".join(lines)
