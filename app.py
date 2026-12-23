"""Aptitude test toolkit. Start it with: streamlit run app.py"""

from pathlib import Path

import streamlit as st

from ui import show
from ui.views import abstract, bank, build, numerical, papers, written

STATIC = Path(__file__).parent / "static"

st.set_page_config(page_title="Aptitude Test Toolkit", page_icon=str(STATIC / "icon.svg"), layout="wide")
show.style()
st.logo(str(STATIC / "name.svg"), size="large")
st.navigation(
    [
        st.Page(build.render, title="Build a test", url_path="build", default=True),
        st.Page(numerical.render, title="Numerical", url_path="numerical"),
        st.Page(written.english, title="English", url_path="english"),
        st.Page(written.reasoning, title="Reasoning", url_path="reasoning"),
        st.Page(abstract.render, title="Abstract reasoning", url_path="abstract"),
        st.Page(bank.render, title="Question bank", url_path="bank"),
        st.Page(papers.render, title="Papers", url_path="papers"),
    ],
    position="top",
).run()
