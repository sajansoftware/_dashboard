"""Biotechnology dashboard — sidebar menu of color-coded biotech branches."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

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


def render_branch(folder: str) -> None:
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

    st.title("Biotechnology")
    st.write("Select a color-coded branch from the sidebar menu to view its description.")
    st.divider()
    render_branch(selected_folder)


if __name__ == "__main__":
    main()
