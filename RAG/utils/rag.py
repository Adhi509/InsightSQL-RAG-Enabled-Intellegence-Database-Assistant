"""
utils/rag.py  |  v2.0
Schema Retrieval (RAG Layer)

Matches a plain-English query to the most relevant tables/columns using
keyword taxonomy + token overlap scoring.

Production upgrade path:
  Replace _score() with a vector-store similarity search
  (Chroma, pgvector, Pinecone, FAISS) over embedded table/column descriptions.
"""

import re

# ── keyword taxonomy ──────────────────────────────────────────────────────────
TABLE_KEYWORDS: dict[str, list[str]] = {
    "employees": [
        "employee","staff","worker","hire","hired","salary","salaries","payroll",
        "headcount","workforce","team","people","person","job","title","role",
        "position","active","join","joined","region","engineer","analyst",
        "manager","director","executive",
    ],
    "departments": [
        "department","dept","division","group","unit","engineering","marketing",
        "sales","hr","human resources","finance","operations","product","support",
        "budget","location","org","organisation",
    ],
    "customers": [
        "customer","client","buyer","account","company","firm","corporation",
        "purchaser","region","since","contact","procurement","b2b","partner",
        "organisation","business","enterprise",
    ],
    "orders": [
        "order","purchase","transaction","sale","deal","contract","invoice",
        "revenue","discount","amount","total","spend","placed","2022","2023",
        "2024","q1","q2","q3","q4","monthly","quarterly","annual","yearly",
        "period","completed","pending","cancelled",
    ],
    "order_items": [
        "item","line item","order item","detail","quantity","qty","unit",
        "breakdown","line total","product breakdown",
    ],
    "products": [
        "product","item","catalogue","catalog","category","price","stock",
        "inventory","software","hardware","service","unit price","offering",
        "sku","goods","merchandise","best seller","top product",
    ],
}

INTENT_KEYWORDS: dict[str, list[str]] = {
    "aggregation":  ["total","sum","count","average","avg","mean","max","maximum",
                     "min","minimum","how many","how much"],
    "ranking":      ["top","bottom","highest","lowest","best","worst",
                     "most","least","rank","leading"],
    "trend":        ["trend","over time","monthly","quarterly","yearly","annual",
                     "growth","change","compare","vs","versus","period",
                     "last 12","last year","this year"],
    "filter":       ["where","only","with","having","specific","active",
                     "status","completed","pending","cancelled"],
    "comparison":   ["compare","difference","between","vs","versus",
                     "against","relative","better","worse"],
    "distribution": ["by","per","each","breakdown","split","group",
                     "distribution","proportion","share","percentage"],
}


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _score(qtokens: list[str], kws: list[str]) -> float:
    kw_set  = set(_tokens(" ".join(kws)))
    hits    = sum(1 for t in qtokens if t in kw_set)
    q_lower = " ".join(qtokens)
    # bonus for multi-word keyword matches
    for kw in kws:
        if len(kw) > 5 and kw.lower() in q_lower:
            hits += 0.5
    return hits / max(len(qtokens), 1)


def retrieve_schema_context(query: str, schema_info: dict, top_k: int = 4) -> dict:
    """
    Return the most relevant subset of schema_info for *query*.

    Returns:
        {
          "tables":  {table_name: info_dict, ...},
          "intent":  ["aggregation", "ranking", ...],
          "matched": ["orders", "products", ...],
        }
    """
    tokens = _tokens(query)
    scores: dict[str, float] = {}

    # keyword scoring
    for tname, kws in TABLE_KEYWORDS.items():
        if tname in schema_info:
            scores[tname] = _score(tokens, kws)

    # boost: exact table name in query
    for tname in schema_info:
        if tname.lower() in query.lower():
            scores[tname] = scores.get(tname, 0.0) + 2.0

    # boost: column name appears verbatim in query
    q_lower = query.lower()
    for tname, info in schema_info.items():
        for col in info["columns"]:
            if col["name"].lower() in q_lower or \
               col["name"].lower().replace("_"," ") in q_lower:
                scores[tname] = scores.get(tname, 0.0) + 0.3

    ranked   = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    selected = [t for t, s in ranked if s > 0.0][:top_k]

    # one-hop FK expansion — pull in joined tables
    extras = []
    for tname in list(selected):
        for fk in schema_info.get(tname,{}).get("foreign_keys",[]):
            ref = fk["ref_table"]
            if ref not in selected and ref not in extras and ref in schema_info:
                extras.append(ref)
    selected = (selected + extras)[: top_k + 2]

    # fallback
    if not selected:
        selected = list(schema_info.keys())[:3]

    # intent detection
    intent = []
    for iname, kws in INTENT_KEYWORDS.items():
        kw_set = set(_tokens(" ".join(kws)))
        if any(t in kw_set for t in tokens):
            intent.append(iname)

    return {
        "tables":  {t: schema_info[t] for t in selected if t in schema_info},
        "intent":  intent or ["lookup"],
        "matched": selected,
    }


def format_schema_for_prompt(schema_context: dict) -> str:
    """Format retrieved schema as a concise text block for the LLM prompt."""
    lines = ["RELEVANT DATABASE SCHEMA (SQLite):\n"]
    for tname, info in schema_context["tables"].items():
        lines.append(f"TABLE: {tname}")
        for col in info["columns"]:
            pk  = " [PRIMARY KEY]"             if col["primary_key"] else ""
            fk  = f' [FK→{col.get("fk_ref","")}]' if col["foreign_key"] else ""
            nn  = " [NOT NULL]"                 if not col.get("nullable",True) else ""
            lines.append(f"  - {col['name']} : {col['type']}{pk}{fk}{nn}")
        for fk in info.get("foreign_keys",[]):
            lines.append(f"  JOIN HINT: {tname}.{fk['column']} = {fk['ref_table']}.{fk['ref_column']}")
        lines.append("")
    lines.append(f"DETECTED INTENT: {', '.join(schema_context['intent'])}")
    lines.append("NOTE: Use SQLite syntax. Date: strftime('%Y', col), strftime('%m', col).")
    return "\n".join(lines)
