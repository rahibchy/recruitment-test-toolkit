"""Finished papers on screen: the pages, and the files to download."""

from __future__ import annotations

import streamlit as st
from assembler import TestPack

from . import paper, show

MIME = {
    "pdf": "application/pdf",
    "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    "json": "application/json",
    "csv": "text/csv",
    "zip": "application/zip",
}


@st.fragment
def pages(pdf: bytes, name: str, *, key: str, still: bool = False) -> None:
    """One page at a time, with page numbers above, where they stay in view while the settings
    scroll. `still` leaves the numbers out."""
    total = paper.page_count(pdf)
    chosen, number = f"{key}_page", 1
    if st.session_state.get(chosen, 1) > total:
        st.session_state[chosen] = total
    if total > 1 and not still:
        number = st.pagination(total, key=chosen, max_visible_pages=5)
    with st.container(key=f"{key}_sheet"):
        st.image(paper.page_picture(pdf, number), width="stretch", alt=f"{name}, page {number} of {total}")


def download(label: str, name: str, data, *, key: str, **options) -> None:
    ending = name.rsplit(".", 1)[-1]
    st.download_button(label, data, name, MIME[ending], key=key, on_click="ignore", **options)


@st.fragment
def results(pack: TestPack, *, current: bool) -> None:
    """A finished test: everything at once, then file by file for the set on show."""
    title = pack.record["spec"]["title"]
    if current:
        show.note(f"Test made. Its papers and answer keys carry the reference {pack.reference}.", kind="good")
    else:
        show.note(f"The settings have changed since test {pack.reference} was made, so its papers are out of date. Press Make test to make new ones.", kind="bad")
        download(f"Download the papers of {pack.reference}", show.file_name(f"{title} {pack.reference}", ".zip"), pack.zip, key="all_old")
        return
    download("Download everything", show.file_name(f"{title} {pack.reference}", ".zip"), pack.zip, key="all", type="primary")
    show.quiet("Papers and answer keys for every set, and a record that reprints the same test later. Print the PDFs. The Word files are for editing.")
    if pack.warnings:
        show.note("Worth knowing", pack.warnings)

    letters = [s.label for s in pack.sets]
    chosen = pack.sets[0]
    if len(letters) > 1:
        letter = st.segmented_control("Set", letters, key="set_shown", default=letters[0], required=True)
        chosen = pack.sets[letters.index(letter)]
    prefix = f"Set {chosen.label} - " if chosen.label else ""
    with st.container(key="files"):
        for kind in ("Question paper", "Answer key"):
            with st.container(horizontal=True, vertical_alignment="center"):
                st.html(f"<p class='file'>{kind}</p>", width="content")
                for ending, words in (("pdf", "PDF"), ("docx", "Word")):
                    name = f"{prefix}{kind}.{ending}"
                    download(words, name, pack.files[name], key=f"{kind}_{ending}")
        with st.container(horizontal=True, vertical_alignment="center"):
            st.html("<p class='file'>Record for reprinting</p>", width="content")
            download("JSON", f"record {pack.reference}.json", pack.files["record.json"], key="record")
    kind = st.segmented_control("Show", ["Question paper", "Answer key"], key="kind_shown", default="Question paper", required=True, label_visibility="collapsed")
    pages(pack.files[f"{prefix}{kind}.pdf"], f"{prefix}{kind}", key="made")
