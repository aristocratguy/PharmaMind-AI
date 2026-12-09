"""PharmaMind AI - application entry point.
Run:  streamlit run app/app.py     (from the repository root)

Sets up the page, the theme (light by default, dark on request), the navigation bar and the footer.
Each page lives in views/. Model code is in model.py (unchanged API), chemistry in chem.py,
drawing in components.py."""
import streamlit as st

import components as ui
import theme

st.set_page_config(page_title="PharmaMind AI", page_icon="🧬", layout="wide", initial_sidebar_state="collapsed")

# Colour mode: light unless the visitor switches it on. Page links carry ?theme=dark so the choice
# survives moving between pages.
if "dark" not in st.session_state:
    st.session_state["dark"] = st.query_params.get("theme") == "dark"


def _flip_mode():
    st.session_state["dark"] = not st.session_state["dark"]


pages = [
    st.Page("views/home.py", title="Home", default=True),
    st.Page("views/screening.py", title="Compound Screening", url_path="screening"),
    st.Page("views/research.py", title="Research", url_path="research"),
    st.Page("views/about.py", title="About", url_path="about"),
]
pg = st.navigation(pages, position="hidden")      # our own navigation bar is drawn below

dark = st.session_state["dark"]
q = ui.theme_q(dark)
st.markdown(theme.css_block(dark), unsafe_allow_html=True)
_, mode_col = st.columns([12, 1])
mode_col.button("☀️" if dark else "🌙", key="mode_button", on_click=_flip_mode,
                help="Switch to light mode" if dark else "Switch to dark mode")
st.markdown(ui.nav_html(pg.url_path or "home", q), unsafe_allow_html=True)
pg.run()
st.markdown(ui.footer_html(q), unsafe_allow_html=True)
