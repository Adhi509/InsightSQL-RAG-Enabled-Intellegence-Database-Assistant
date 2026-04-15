"""
utils/visualizer.py  |  v2.0
Inline chart rendering for chat responses.

Requires plotly (optional dependency — imported lazily).
"""

import re
import pandas as pd


# Dark theme layout shared across all charts
_LAYOUT = dict(
    paper_bgcolor="#080b12",
    plot_bgcolor="#0e1420",
    font=dict(family="DM Sans, sans-serif", color="#dde6f0", size=11),
    title_font=dict(family="Syne, sans-serif", size=13, color="#dde6f0"),
    xaxis=dict(gridcolor="#1c2638", linecolor="#1c2638", tickfont=dict(size=10)),
    yaxis=dict(gridcolor="#1c2638", linecolor="#1c2638", tickfont=dict(size=10)),
    margin=dict(l=10, r=10, t=42, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="#1c2638"),
    colorway=[
        "#00d4ff","#7c5cfc","#00ffa3","#ffb84d",
        "#ff4f6e","#34d399","#f472b6","#60a5fa",
    ],
)


def render_chart(df: pd.DataFrame, query: str, container=None) -> None:
    """
    Choose and render the most appropriate Plotly chart for *df* + *query*.

    Parameters
    ----------
    df        : Result DataFrame from the SQL query.
    query     : Original plain-English query (used for chart-type decision).
    container : Streamlit container (st module or a column). Falls back to
                importing streamlit directly if None.
    """
    try:
        import plotly.express as px
        import streamlit as st
    except ImportError:
        return

    ctx = container if container is not None else st

    if df is None or df.empty or len(df) < 2:
        return

    q        = query.lower()
    cols     = list(df.columns)
    num_cols = [c for c in cols if pd.api.types.is_numeric_dtype(df[c])]
    lbl_cols = [c for c in cols if not pd.api.types.is_numeric_dtype(df[c])]

    if not num_cols or not lbl_cols:
        return

    x_col = lbl_cols[0]
    y_col = num_cols[0]

    try:
        # ── line chart: time-series / trend ───────────────────────────────────
        if re.search(r'(trend|month|over time|quarter|year|annual|period)', q):
            fig = px.line(
                df, x=x_col, y=y_col,
                title=f"{y_col.replace('_',' ').title()} Over Time",
                markers=True,
            )
            fig.update_traces(line_color="#00d4ff", line_width=2.5,
                              marker=dict(color="#7c5cfc", size=6))
            fig.update_layout(**_LAYOUT)
            ctx.plotly_chart(fig, use_container_width=True)

        # ── horizontal bar: rankings ───────────────────────────────────────────
        elif re.search(r'(top|rank|best|highest|lowest|bottom)', q) and len(df) <= 20:
            fig = px.bar(
                df.sort_values(y_col), x=y_col, y=x_col,
                orientation="h",
                title=f"{y_col.replace('_',' ').title()} Ranking",
                color=y_col,
                color_continuous_scale=["#1c2638","#00d4ff"],
            )
            fig.update_coloraxes(showscale=False)
            fig.update_layout(**_LAYOUT)
            ctx.plotly_chart(fig, use_container_width=True)

        # ── donut chart: categories / proportions ─────────────────────────────
        elif re.search(r'(proportion|share|percentage|distribution|category)', q) \
             and len(df) <= 10:
            fig = px.pie(
                df, names=x_col, values=y_col,
                title=f"{y_col.replace('_',' ').title()} by {x_col.replace('_',' ').title()}",
                hole=0.40,
            )
            fig.update_layout(**_LAYOUT)
            ctx.plotly_chart(fig, use_container_width=True)

        # ── grouped bar: multiple numeric cols ────────────────────────────────
        elif len(num_cols) >= 2 and len(df) <= 15:
            fig = px.bar(
                df, x=x_col, y=num_cols[:2],
                barmode="group",
                title=f"Comparison: {' vs '.join(c.replace('_',' ').title() for c in num_cols[:2])}",
            )
            fig.update_layout(**_LAYOUT)
            ctx.plotly_chart(fig, use_container_width=True)

        # ── default: vertical bar ─────────────────────────────────────────────
        else:
            fig = px.bar(
                df, x=x_col, y=y_col,
                title=f"{y_col.replace('_',' ').title()} by {x_col.replace('_',' ').title()}",
                color=y_col,
                color_continuous_scale=["#1c2638","#7c5cfc"],
            )
            fig.update_coloraxes(showscale=False)
            fig.update_layout(**_LAYOUT)
            ctx.plotly_chart(fig, use_container_width=True)

    except Exception:
        pass   # silently skip chart on any rendering error
