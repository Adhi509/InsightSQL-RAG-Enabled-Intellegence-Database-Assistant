# 🔷 InsightSQL — RAG-Enabled Intelligent Database Assistant
### v2.0 · Python · Streamlit · SQLite · Plotly

A production-grade, fully local Streamlit application that lets you query a
database in plain English. No SQL knowledge required.

---

## 🏗 Architecture

```
User Question (Plain English)
         ↓
 Natural Language Understanding
         ↓
 Schema Retrieval — RAG Layer     ← keyword/semantic matching over schema metadata
         ↓
 SQL Generation Engine            ← 20+ rule-based patterns + Anthropic API fallback
         ↓
 Query Execution (SQLite)
         ↓
 Plain-English Response + Inline Chart
```

---

## 📂 Project Structure

```
insightsql/
├── app.py                   Main Streamlit application (v2.0)
├── requirements.txt
├── README.md
└── utils/
    ├── __init__.py
    ├── database.py          DB initialisation & schema introspection
    ├── rag.py               Schema RAG layer (keyword + token-overlap scoring)
    ├── llm.py               SQL generation + plain-English formatter
    └── visualizer.py        Plotly chart renderer (dark theme)
```

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. (Optional) Add Anthropic API key for complex queries
export ANTHROPIC_API_KEY="sk-ant-..."

# 3. Launch
streamlit run app.py
```

The app auto-creates `insightsql_demo.db` with 6 tables and ~2 200 rows of
realistic business data on first launch. Subsequent launches reuse it instantly.

---

## 🗃 Demo Database

| Table        | Rows   | Description                              |
|-------------|--------|------------------------------------------|
| departments  | 8      | Company departments with budgets         |
| employees    | 120    | Staff — salary, hire date, region, title |
| products     | 10     | Product catalogue with pricing           |
| customers    | 60     | Client companies by region               |
| orders       | 600    | Sales orders with totals & discount      |
| order_items  | ~1 400 | Line items per order                     |

---

## 💬 Sample Questions

| Category        | Example                                              |
|----------------|------------------------------------------------------|
| Aggregation     | Which department has the highest total salary?       |
| Ranking         | Show top 5 products by revenue in 2024               |
| Trend           | Show monthly revenue trend for 2023                  |
| Time Series     | Compare quarterly sales for 2024                     |
| Distribution    | What is revenue by product category?                 |
| Filter          | List departments with more than 10 employees         |
| Comparison      | What is the average order value by customer region?  |
| Headcount       | How many employees joined each year?                 |

---

## ⚙️ UI Features

| Feature              | Where                        |
|---------------------|------------------------------|
| Show generated SQL  | Sidebar toggle → Chat tab    |
| Show charts         | Sidebar toggle → inline chat |
| Show pipeline trace | Sidebar toggle → debug steps |
| Anthropic API key   | Sidebar text field           |
| Export CSV          | Every result table           |
| Export history      | History tab                  |
| Analytics Dashboard | Tab 3 — 6 pre-built charts   |
| Schema Explorer     | Tab 2 — browse all tables    |

---

## 🔒 Safety & Compliance

- Read-only SQL execution via pattern matching (no DDL/DML)
- No schema hallucination — strict schema compliance enforced
- SQL hidden from users by default
- Anthropic API key stored only in session memory, never persisted
- Professional plain-English tone throughout

---

## 🔧 Extending

**Swap to a real vector store (production RAG):**
Edit `utils/rag.py` → replace `_score()` with a similarity search over
embedded table/column descriptions using Chroma, pgvector, or Pinecone.

**Connect to your own database:**
Edit `utils/database.py` → replace `init_db()` with a connection to your
PostgreSQL / MySQL / cloud DB via SQLAlchemy.

**Add more SQL patterns:**
Edit `utils/llm.py` → add new `if has(...):` blocks inside `_rule_sql()`.
