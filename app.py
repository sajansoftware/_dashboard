"""Biotechnology dashboard — sidebar menu of color-coded biotech branches.

Each branch shows a curated universe filtered live via yfinance to:
- price between $1 and $20
- free float under 20M shares
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from data import MAX_FLOAT, MAX_PRICE, MIN_PRICE, Quote, filtered_by_category, tv_num
from universe import INFO

ROOT = Path(__file__).parent
BIOTECH_DIR = ROOT / "Biotechnology"

# Folder name -> (display label, hex color, emoji marker)
BRANCHES: dict[str, tuple[str, str, str]] = {
    "Red_Medical_Pharmaceutical": ("Red — Medical / Pharmaceutical", "#D7263D", "🔴"),
    "Green_Agricultural":         ("Green — Agricultural",           "#2E933C", "🟢"),
    "White_Industrial":           ("White — Industrial",              "#E5E5E5", "⚪"),
    "Blue_Marine":                ("Blue — Marine",                   "#1E6FBA", "🔵"),
    "Grey_Environmental":         ("Grey — Environmental",            "#6C757D", "⚫"),
    "Yellow_Food_Nutrition":      ("Yellow — Food / Nutrition",       "#F4C430", "🟡"),
    "Gold_Bioinformatics":        ("Gold — Bioinformatics",           "#C9A227", "🟠"),
}


def load_description(folder: str) -> str:
    path = BIOTECH_DIR / folder / "description.md"
    if not path.exists():
        return f"_No description.md found in `{folder}`._"
    return path.read_text(encoding="utf-8")


def quotes_to_df(rows: list[Quote]) -> pd.DataFrame:
    out = []
    for q in rows:
        meta = INFO.get(q.ticker)
        if meta is not None:
            company = f"{meta.name} — {meta.blurb}"
        else:
            company = q.industry or ""
        out.append(
            {
                "Ticker":      q.ticker,
                "Close":       q.close,
                "Float":       q.float_shares,
                "Mkt Cap":     q.market_cap,
                "Description": company,
            }
        )
    return pd.DataFrame(out)


def _price_color(v: float) -> str:
    if pd.isna(v):
        return ""
    if v < 5:
        return "color:#22c55e; font-weight:600;"   # green: cheap
    if v < 10:
        return "color:#eab308; font-weight:600;"   # yellow: mid
    return "color:#f97316; font-weight:600;"       # orange: upper end


def _float_bg(v: float) -> str:
    """Lower float -> brighter green. Linear in 0..MAX_FLOAT."""
    if pd.isna(v):
        return ""
    norm = max(0.0, min(1.0, float(v) / MAX_FLOAT))
    alpha = 0.65 - norm * 0.55           # 0.65 (low float) -> 0.10 (near cap)
    return (
        f"background-color: rgba(34, 197, 94, {alpha:.2f}); "
        f"color:#0b1220; font-weight:600;"
    )


def style_table(df: pd.DataFrame):
    if df.empty:
        return df
    s = df.style.format(
        {
            "Close":   lambda v: f"${v:.2f}" if pd.notna(v) else "—",
            "Float":   tv_num,
            "Mkt Cap": tv_num,
        }
    )
    s = s.map(_float_bg, subset=["Float"])
    s = s.map(_price_color, subset=["Close"])
    s = s.set_properties(subset=["Ticker"], **{"font-weight": "700", "color": "#e5e7eb"})
    s = s.set_properties(**{"text-align": "right"})
    s = s.set_properties(subset=["Ticker"], **{"text-align": "left"})
    s = s.set_properties(
        subset=["Description"],
        **{
            "text-align": "left",
            "color": "#9ca3af",
            "font-size": "0.86rem",
            "max-width": "440px",
            "white-space": "normal",
            "line-height": "1.35",
        },
    )
    s = s.set_table_styles(
        [
            {"selector": "th",
             "props": "background-color:#111827; color:#e5e7eb; "
                      "font-weight:600; text-align:right; padding:10px 14px; "
                      "border-bottom:1px solid #1f2937;"},
            {"selector": "th.col_heading.level0:nth-child(1), "
                         "th.col_heading.level0:nth-child(5)",
             "props": "text-align:left;"},
            {"selector": "td", "props": "padding:9px 14px; font-size:0.95rem; vertical-align:top;"},
            {"selector": "tbody tr:nth-child(odd)",
             "props": "background-color:rgba(255,255,255,0.025);"},
            {"selector": "tbody tr:hover",
             "props": "background-color:rgba(59,130,246,0.10);"},
            {"selector": "",
             "props": "border-collapse:separate; border-spacing:0; "
                      "border-radius:10px; overflow:hidden; "
                      "border:1px solid #1f2937; width:100%;"},
        ]
    )
    s = s.hide(axis="index")
    return s


def render_branch(folder: str, rows: list[Quote]) -> None:
    label, color, emoji = BRANCHES[folder]
    st.markdown(
        f"""
        <div style="
            background:{color};
            color:{'#111' if color in ('#E5E5E5', '#F4C430') else '#fff'};
            padding:18px 22px;
            border-radius:10px;
            margin-bottom:18px;
            font-size:1.5rem;
            font-weight:600;">
            {emoji} &nbsp; {label}
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(f"Source folder: `Biotechnology/{folder}/`")
    st.markdown(load_description(folder))

    st.subheader(f"Candidates ({len(rows)})")
    st.caption(
        f"Live filter: price ${MIN_PRICE:.0f}–${MAX_PRICE:.0f}, "
        f"free float < {MAX_FLOAT/1_000_000:.0f}M. Quotes via yfinance, cached 15 min."
    )
    if not rows:
        st.info("No tickers in this category currently pass the filter.")
        return

    df = quotes_to_df(rows)
    st.markdown(style_table(df).to_html(), unsafe_allow_html=True)


def main() -> None:
    st.set_page_config(page_title="Biotechnology Dashboard", page_icon="🧬", layout="wide")

    st.sidebar.title("🧬 Menu")
    st.sidebar.markdown("**📁 Biotechnology**")

    options = [f"{emoji}  {label}" for label, _, emoji in BRANCHES.values()]
    folder_keys = list(BRANCHES.keys())
    choice = st.sidebar.radio(
        label="Branches",
        options=options,
        label_visibility="collapsed",
    )
    selected_folder = folder_keys[options.index(choice)]

    st.sidebar.divider()
    if st.sidebar.button("🔄 Refresh quotes"):
        st.cache_data.clear()
        st.rerun()
    st.sidebar.caption(f"Last load: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    st.title("Biotechnology")
    st.write(
        "Select a color-coded branch from the sidebar. "
        "Each branch lists tickers from a curated universe that currently pass: "
        f"**${MIN_PRICE:.0f} ≤ price ≤ ${MAX_PRICE:.0f}** and **free float < {MAX_FLOAT/1_000_000:.0f}M**."
    )
    st.divider()

    with st.spinner("Loading quotes from yfinance…"):
        by_cat = filtered_by_category()

    render_branch(selected_folder, by_cat.get(selected_folder, []))


if __name__ == "__main__":
    main()
