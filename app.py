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

from data import MAX_FLOAT, MAX_PRICE, MIN_PRICE, Quote, filtered_by_category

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
    return pd.DataFrame(
        [
            {
                "Ticker":      q.ticker,
                "Price":       q.price,
                "Float (M)":   round(q.float_shares / 1_000_000, 2) if q.float_shares else None,
                "Mkt Cap (M)": round(q.market_cap / 1_000_000, 1) if q.market_cap else None,
                "Industry":    q.industry or "",
                "Yahoo":       f"https://finance.yahoo.com/quote/{q.ticker}",
            }
            for q in rows
        ]
    )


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
    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Price":       st.column_config.NumberColumn(format="$%.2f"),
            "Float (M)":   st.column_config.NumberColumn(format="%.2f"),
            "Mkt Cap (M)": st.column_config.NumberColumn(format="%.1f"),
            "Yahoo":       st.column_config.LinkColumn(display_text="open ↗"),
        },
    )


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
