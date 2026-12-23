"""The user's own questions: import, look through, delete."""

from __future__ import annotations

import streamlit as st
from assembler import DIFFICULTIES, AssemblerError, blank_template, import_bank, sample_bank

from .. import pools, show, storage
from ..viewer import download

state = st.session_state
KEEP = {"persist_state": "session"}
ALL = "All"
AT_A_TIME = 10


def render() -> None:
    show.heading("Question bank", "Your own questions, ready to use in a test.")
    with st.container(key="desk"):
        left, right = st.columns([4, 8], gap="large")
        with left, st.container(key="controls"):
            _add()
        with right:
            _report()
            _browse()


def _add() -> None:
    show.subheading("Add questions")
    show.quiet("Fill in the template in Excel, one question to a row, then upload it here. A CSV file with the same columns works too.")
    download("Download the template", "Question template.xlsx", blank_template, key="template")
    n = state.setdefault("bank_upload", 0)
    file = st.file_uploader("Filled-in template (.xlsx or .csv)", ["xlsx", "csv"], key=f"bank_file_{n}")
    pictures = st.file_uploader(
        "Pictures the questions use (optional)", ["png", "jpg", "jpeg", "gif", "zip"], accept_multiple_files=True, key=f"bank_pictures_{n}", help="Choose the picture files, or one zip that holds them."
    )
    if st.button("Add to the bank", type="primary", key="bank_add"):
        if file:
            _import(file, pictures or [])
            state.bank_upload = n + 1
            st.rerun()
        show.problem("Choose a filled-in template first.")

    show.subheading("Try it with sample questions")
    show.quiet("The sample bank has 24 questions in three types. They are marked as samples and can be deleted together.")
    if st.button("Load the sample bank", key="bank_sample"):
        added = storage.bank().add({**q, "source": storage.SAMPLE} for q in sample_bank())
        state.bank_report = {"title": f"{show.count(added.new, 'sample question')} added." if added.new else "The sample questions are already in the bank.", "kind": "good"}
        st.rerun()

    if samples := [q["id"] for q in storage.bank().questions(source=storage.SAMPLE)]:
        st.button("Delete the sample questions", key="bank_unsample", on_click=_delete, args=(samples,))

    show.subheading("Where questions are kept")
    if storage.saving():
        show.quiet(f"In a file on this computer: {storage.DATA / 'bank.sqlite'}. The app does not send them anywhere.")
    else:
        show.quiet("In the app's memory, until you reload or close this page. The app does not save them or pass them to any other service.")
        show.quiet("To keep them on your own computer, start the app with this command instead:")
        st.code(storage.SAVE_COMMAND, language=None, wrap_lines=True)


def _import(file, pictures) -> None:
    zips = [p for p in pictures if p.name.lower().endswith(".zip")]
    if zips and len(pictures) > 1:
        state.bank_report = {"title": "Nothing was added. Choose either picture files or one zip, not both.", "kind": "bad"}
        return
    images = zips[0].getvalue() if zips else {p.name: p.getvalue() for p in pictures}
    result = import_bank(file.getvalue(), file.name, images)
    try:
        added = storage.bank().add(result.questions)
    except AssemblerError as error:
        state.bank_report = {"title": "Nothing was added.", "lines": [p.message for p in error.problems], "kind": "bad"}
        return
    parts = [f"{show.count(added.new, 'question')} added from {file.name}."]
    if added.updated:
        parts.append(f"{added.updated} replaced with a corrected version.")
    if same := len(result.questions) - added.new - added.updated:
        parts.append(f"{same} already in the bank.")
    rows = [[str(p.row) if p.row else "File", p.column, p.message] for p in result.problems]
    state.bank_report = {"title": " ".join(parts), "rows": rows, "kind": "good" if result.questions else "bad"}


def _report() -> None:
    if not (report := state.get("bank_report")):
        return
    show.note(report["title"], report.get("lines"), report["kind"])
    if rows := report.get("rows"):
        show.subheading("Rows to look at", "Rows with a problem were left out. Correct them in your file and upload it again. Questions already in the bank won't be added twice.")
        show.table(["Row", "Column", "What to fix"], rows, label="Problems in the file")
    st.button("Close this message", key="report_close", type="tertiary", on_click=state.pop, args=("bank_report",))


def _browse() -> None:
    types = storage.bank_types()
    everything = [q for held in types.values() for q in held]
    if not everything:
        show.note("The bank is empty. Download the template to add your own questions, or load the sample bank to see how it works.")
        return
    show.subheading(f"{show.count(len(everything), 'question')} in the bank")
    with st.container(key="filters"):
        kind_at, topic_at, level_at, search_at = st.columns(4, gap="small")
        with kind_at:
            kind = _choice("Type", sorted(types), "bank_type", pools.type_name)
        within = types[kind] if kind != ALL else everything
        with topic_at:
            topic = _choice("Topic", sorted({q["topic"] for q in within if q["topic"]}), "bank_topic")
        with level_at:
            level = _choice("Difficulty", list(DIFFICULTIES), "bank_level")
        with search_at:
            search = st.text_input("Words in the question", key="bank_search", **KEEP)
    chosen = {"type": kind, "topic": topic, "difficulty": level}
    shown = storage.bank().questions(search=search.strip(), **{k: v for k, v in chosen.items() if v != ALL})
    if not shown:
        show.note("No questions match these filters. Change a filter to see more.")
        return
    pages = -(-len(shown) // AT_A_TIME)
    if state.get("bank_page", 1) > pages:
        state.bank_page = pages
    first = (state.get("bank_page", 1) - 1) * AT_A_TIME
    with st.container(key="bank_bar", horizontal=True, vertical_alignment="center"):
        answers = st.toggle("Show answers", key="bank_answers", **KEEP)
        if st.button(f"Delete {'all ' if len(shown) == len(everything) else 'the '}{show.count(len(shown), 'question')} shown", key="bank_delete", type="tertiary"):
            _confirm([q["id"] for q in shown])
    for number, q in enumerate(shown[first : first + AT_A_TIME], start=first + 1):
        with st.container(key=f"held_{q['id']}"):
            sample = "Sample question" if q["source"] == storage.SAMPLE else q["source"]
            st.html(show.question(q, number, answers=answers, extra=[pools.type_name(q["type"]), sample]))
            st.button(f"Delete {number}", key=f"delete_{q['id']}", type="tertiary", on_click=_delete, args=([q["id"]],))
    if pages > 1:
        st.pagination(pages, key="bank_page")


def _choice(label: str, options: list[str], key: str, shown=str) -> str:
    if state.get(key, ALL) not in (ALL, *options):
        state[key] = ALL
    return st.selectbox(label, [ALL, *options], key=key, format_func=shown, **KEEP)


def _delete(ids: list[str]) -> None:
    gone = storage.bank().delete(ids)
    state.bank_report = {"title": f"{show.count(gone, 'question')} deleted.", "kind": "plain"}


@st.dialog("Delete questions")
def _confirm(ids: list[str]) -> None:
    st.html(f"<p>{show.count(len(ids), 'question')} will be deleted from the bank. This can't be undone. Tests you have already made don't change.</p>")
    if st.button(f"Delete {show.count(len(ids), 'question')}", type="primary", key="confirm_delete"):
        _delete(ids)
        st.rerun()
