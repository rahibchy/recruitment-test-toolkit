"""Finished tests, and rebuilding one from its record."""

from __future__ import annotations

import io
import zipfile
from datetime import datetime

import streamlit as st
from assembler import AssemblerError, rebuild

from .. import show, storage
from ..viewer import download

state = st.session_state


def render() -> None:
    show.heading("Papers", "Tests you have made. Download them again, or print an old one from its record.")
    with st.container(key="desk"):
        left, right = st.columns([4, 8], gap="large")
        with left, st.container(key="controls"):
            _rebuild()
            _where()
        with right:
            _list()


def _rebuild() -> None:
    show.subheading("Reprint from a record", "Every download includes a file called record.json. Upload it to get the same papers and answer keys again.")
    n = state.setdefault("record_upload", 0)
    file = st.file_uploader("Record file (.json)", ["json"], key=f"record_{n}")
    pressed = st.button("Rebuild the papers", type="primary", key="rebuild")
    if pressed and not file:
        show.problem("Choose a record file first.")
    if pressed and file:
        bar = st.progress(0.0, "Reading the record")
        try:
            pack = rebuild(file.getvalue(), lambda message, fraction: bar.progress(min(1.0, fraction), message))
        except AssemblerError as error:
            bar.empty()
            show.problem(*(p.message for p in error.problems))
            return
        except (KeyError, TypeError, ValueError, AttributeError, IndexError, OSError, RecursionError):
            bar.empty()
            show.problem("This record is damaged, so the papers can't be rebuilt from it.")
            return
        storage.keep(pack)
        state.record_upload = n + 1
        state.papers_note = {"title": f"Test {pack.reference} rebuilt. It is first in the list.", "lines": pack.warnings}
        st.rerun()


def _where() -> None:
    show.subheading("Where tests are kept")
    if storage.saving():
        show.quiet(f"In a folder on this computer: {storage.DATA / 'papers'}. It holds answer keys, so keep it private.")
    else:
        show.quiet(f"The last {storage.SESSION_TESTS} tests stay here until you reload or close this page. Download the ones you need.")
        show.quiet("To keep every test on your own computer, start the app with this command instead:")
        st.code(storage.SAVE_COMMAND, language=None, wrap_lines=True)


def _list() -> None:
    if note := state.pop("papers_note", None):
        show.note(note["title"], note.get("lines"), "good")
    tests = storage.tests()
    if not tests:
        show.note("No tests yet. Make one on the Build a test page and it will be listed here.")
        return
    show.subheading(show.count(len(tests), "test"))
    for test in tests:
        _row(test)


def _row(test: dict) -> None:
    reference = test["reference"]
    with st.container(key=f"test_{reference}", horizontal=True, vertical_alignment="center"):
        made = datetime.fromisoformat(test["made"])
        facts = [show.count(test["questions"], "question"), show.count(test["sets"], "set"), show.count(test["minutes"], "minute")]
        lines = [", ".join(facts), f"Reference {reference}, made {made.day} {made:%B %Y at %H:%M}"]
        if test["organisation"]:
            lines.insert(0, test["organisation"])
        st.html(show.record(test["title"], lines), width="content")
        name = f"{test['title']} {reference}"
        download("Download everything", show.file_name(name, ".zip"), lambda: _zip(storage.test_files(test)), key=f"zip_{reference}")
        if st.button("Delete", key=f"forget_{reference}", type="tertiary"):
            _confirm(test)


def _zip(files: dict[str, bytes]) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in files.items():
            archive.writestr(name, data)
    return out.getvalue()


@st.dialog("Delete this test")
def _confirm(test: dict) -> None:
    st.html(show.record(test["title"], [f"Reference {test['reference']}. Its papers, answer keys and record will be deleted. This can't be undone."]))
    if st.button("Delete the test", type="primary", key="confirm_forget"):
        storage.forget(test)
        st.rerun()
