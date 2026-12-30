"""Build a test: settings on the left, the real paper on the right."""

from __future__ import annotations

import io
from html import escape

import streamlit as st
from assembler import allocation
from assembler.spec import MAX_SETS, PAPER_SIZES
from PIL import Image

from .. import draft, pools, show, storage
from ..viewer import pages, results

state = st.session_state
KEEP = {"persist_state": "session"}
MORE = ("instructions", "candidate_fields", "marking", "paper_size", "currency", "seed", "shuffle_options", "explanations")


def render() -> None:
    draft.start()
    test = draft.spec()
    mark = draft.signature(test)
    found = draft.problems(test, mark)
    under = _Messages(found)

    show.heading("Build a test", "Fill in the settings. The preview is the real paper and changes as you go.")
    with st.container(key="desk"):
        left, right = st.columns([5, 7], gap="large")
        with left, st.container(key="settings"):
            _about(under)
            _sections(under)
            _difficulty(test, found, under)
            _more(under)
            pressed, progress = _action(test, mark)
        with right, st.container(key="paper"):
            _paper(test, mark, found, pressed, progress)


class _Messages:
    """Puts each problem under the field it belongs to."""

    def __init__(self, found):
        self.found = found

    def __call__(self, *fields: str) -> None:
        show.problem(*(p.message for p in self.found if p.field.split("[")[0].split(".")[0] in fields))

    def exactly(self, *fields: str) -> None:
        show.problem(*(p.message for p in self.found if p.field in fields))


# --- Settings ---------------------------------------------------------------------------------


def _about(under: _Messages) -> None:
    show.subheading("About the test")
    st.text_input("Test title", key="t_title", **KEEP)
    under("title")
    st.text_input("Organisation (optional)", key="t_organisation", **KEEP)
    under("organisation")
    _logo(under)
    minutes, sets = st.columns(2, wrap=False)
    with minutes:
        st.number_input("Minutes allowed", 1, 1440, step=5, key="t_minutes", **KEEP)
        under("duration_minutes")
    with sets:
        st.number_input("Number of sets", 1, MAX_SETS, key="t_sets", **KEEP)
        under("sets")
    show.quiet("Every set has the same questions in a different order.")


def _logo(under: _Messages) -> None:
    if state.t_logo:
        with st.container(key="logo", horizontal=True, vertical_alignment="center"):
            st.image(state.t_logo["data"], width=96, alt="Your logo")
            st.html(f"<p class='quiet'>{escape(state.t_logo['name'])}</p>", width="content")
            st.button("Remove logo", key="logo_remove", type="tertiary", on_click=state.update, args=({"t_logo": None},))
    else:
        n = state.setdefault("logo_upload", 0)
        st.file_uploader("Logo (optional, PNG or JPEG)", ["png", "jpg", "jpeg"], key=f"logo_{n}", on_change=_take_logo, args=(n,), max_upload_size=5)
        if message := state.pop("logo_message", ""):
            show.problem(message)
    under("logo")


def _take_logo(n: int) -> None:
    """Keeps a copy of the picture, because the uploader forgets its file when the page changes."""
    if not (file := state.get(f"logo_{n}")):
        return
    data = file.getvalue()
    state.logo_upload = n + 1
    try:
        Image.open(io.BytesIO(data)).load()
    except Exception:  # Pillow raises many kinds for a file that isn't a picture
        state.logo_message = f"{file.name} can't be read as a picture. Use a PNG or JPEG file."
        return
    state.t_logo = {"name": file.name, "data": data}


def _sections(under: _Messages) -> None:
    show.subheading("Sections")
    with st.container(key="sections"):
        for at, row in enumerate(state.t_rows):
            _section(at, row, under)
    under.exactly("sections")
    with st.container(horizontal=True, vertical_alignment="center", key="add_section"):
        st.button("Add a section", on_click=draft.add_section, key="section_add")
        if not storage.bank_types():
            show.quiet("To use your own questions, add them on the Question bank page first.")


def _section(at: int, row: int, under: _Messages) -> None:
    where, last = f"sections[{at}]", len(state.t_rows) - 1
    source = state[draft.key(row, "source")]
    with st.container(key=f"section_{row}"):
        with st.container(horizontal=True, vertical_alignment="center", key=f"section_head_{row}"):
            st.html(f"<h3 class='section'>Section {at + 1}</h3>", width="content")
            if last:
                st.button("Move up", key=draft.key(row, "up"), type="tertiary", disabled=at == 0, on_click=draft.move_section, args=(row, -1))
                st.button("Move down", key=draft.key(row, "down"), type="tertiary", disabled=at == last, on_click=draft.move_section, args=(row, 1))
                st.button("Remove", key=draft.key(row, "remove"), type="tertiary", on_click=draft.remove_section, args=(row,))
        name, count = st.columns([3, 2], wrap=False)
        with name:
            st.text_input("Name", key=draft.key(row, "name"), **KEEP)
        with count:
            st.number_input("Questions", 1, 200, key=draft.key(row, "count"), **KEEP)
        under.exactly(f"{where}.name", f"{where}.sources[0].count")
        st.selectbox(
            "Take questions from",
            pools.sources(also=source),
            key=draft.key(row, "source"),
            format_func=pools.label,
            on_change=draft.source_changed,
            args=(row,),
            **KEEP,
        )
        under.exactly(f"{where}.sources[0]", f"{where}.sources[0].pool", f"{where}.sources", f"pools.{pools.pool_name(source)}")
        known = pools.topics(source)
        state[draft.key(row, "topics")] = chosen = [t for t in state[draft.key(row, "topics")] if t in known]
        topics = f"Topics ({len(chosen) or 'all'}) and directions" if known else "Directions"
        with st.popover(topics, type="tertiary", key=f"section_more_{row}"):
            if known:
                st.multiselect("Topics (blank means all)", known, key=draft.key(row, "topics"), **KEEP)
            st.text_area("Directions printed above these questions", key=draft.key(row, "directions"), height=110, **KEEP)
        under.exactly(f"{where}.directions", f"{where}.sources[0].topics", f"{where}.sources[0].directions")


def _difficulty(test, found, under: _Messages) -> None:
    show.subheading("Difficulty")
    if not state.t_any:
        st.slider(
            "Share of easy, medium and hard questions",
            0,
            100,
            step=5,
            key="t_mix",
            help="Move the left handle to set the easy share and the right handle to set the hard share. The rest are medium.",
            **KEEP,
        )
        totals = dict.fromkeys(("Easy", "Medium", "Hard"), 0)
        for counts in allocation(test):
            for level, n in counts.items():
                totals[level] += n
        shares = draft.mix()
        cells = "".join(f"<div><b>{level}</b> {shares[level]}%<br>{show.count(totals[level], 'question')}</div>" for level in totals)
        st.html(f"<div class='mix'>{cells}</div>")
    st.checkbox("Use questions of any difficulty", key="t_any", help="Useful when your question bank is small.", **KEEP)
    under("difficulty")
    if not state.t_any and any(p.message.endswith(("can be used.", "but has none.")) for p in found):
        show.quiet("Add more questions, change the mix, or tick the box above.")


def _more(under: _Messages) -> None:
    inside = any(p.field.split("[")[0].split(".")[0] in MORE for p in under.found)
    with st.expander("More options", expanded=inside, key="more"):
        st.checkbox("Print marks on the cover", key="t_marks", **KEEP)
        if state.t_marks:
            right, wrong = st.columns(2)
            with right:
                st.number_input("Marks for a correct answer", 0.25, 100.0, step=0.25, key="t_right", **KEEP)
            with wrong:
                st.number_input("Marks lost for a wrong answer", 0.0, 100.0, step=0.25, key="t_wrong", **KEEP)
            under("marking")
        st.checkbox("Shuffle the options from set B onwards", key="t_shuffle", **KEEP)
        st.checkbox("Add explanations to the answer key", key="t_explain", **KEEP)
        st.text_area("Instructions on the cover, one to a line", key="t_instructions", height=150, **KEEP)
        under("instructions")
        st.text_area("Details the candidate fills in, one to a line", key="t_fields", height=80, **KEEP)
        under("candidate_fields")
        st.radio("Paper size", PAPER_SIZES, key="t_paper", horizontal=True, **KEEP)
        currency_field("t_currency")
        under("currency")
        st.text_input(
            "Seed",
            key="t_seed",
            placeholder=f"Blank uses {state.t_drawn}",
            help="The same seed with the same settings gives the same questions.",
            **KEEP,
        )
        under("seed")


def currency_field(key: str, label: str = "Currency in numerical questions") -> None:
    st.selectbox(
        label,
        list(dict.fromkeys([*pools.CURRENCIES, state[key]])),
        key=key,
        accept_new_options=True,
        help="Choose one or type your own, such as CHF. Put {} where the amount goes if the symbol comes after it. Only the symbol changes, not the amounts.",
        **KEEP,
    )


def _action(test, mark: str):
    """The bar with the one main button. Returns whether it was pressed, and a place for progress."""
    made = state.get("t_made")
    current = bool(made) and made["mark"] == mark
    with st.container(key="action"):
        row = st.container(key="action_row", horizontal=True, vertical_alignment="center")
        progress = st.empty()
    with row:
        parts = [show.count(test.total_questions, "question"), show.count(test.sets, "set"), show.count(test.duration_minutes, "minute")]
        st.html(f"<p class='tally'>{', '.join(parts)}</p>", width="content")
        pressed = st.button("Make test", type="secondary" if current else "primary", key="make")
    return pressed, progress


# --- The paper --------------------------------------------------------------------------------


def _paper(test, mark: str, found, pressed: bool, progress) -> None:
    if pressed and not found:
        _make(test, mark, progress)
    made = state.get("t_made")
    current = bool(made) and made["mark"] == mark
    if made:
        if current:  # the preview, which has this button too, is hidden now
            _redraw_button()
        results(made["pack"], current=current)
        if unsaved := state.pop("t_unsaved", ""):
            show.note(unsaved, kind="bad")
        if state.pop("t_just_made", False):
            show.bring_into_view(".st-key-paper")
    if found:
        if pressed:
            show.note("The test wasn't made. These need fixing first:", [p.message for p in found], "bad")
        else:
            show.note("The preview is waiting for these to be fixed:", [p.message for p in found], "bad")
        return
    if not current:
        _preview(test, mark)


def _progress(place):
    bar = place.progress(0.0, "Starting")
    return lambda message, fraction: bar.progress(min(1.0, fraction), message)


def _make(test, mark: str, place) -> None:
    held = state.get("t_preview")
    if held and held["mark"] == mark and test.sets <= 2:
        pack = held["pack"]  # the preview is already the whole test
    else:
        pack = draft.make(test, mark, _progress(place))
        place.empty()
    if pack is None:
        st.rerun()
    try:
        storage.keep(pack)
    except OSError as error:
        state.t_unsaved = f"The test could not be saved on this computer ({error}). Download it now."
    state.t_made = {"mark": mark, "pack": pack}
    state.t_just_made = True
    state.pop("set_shown", None)
    st.rerun()


def _preview(test, mark: str) -> None:
    with st.container(horizontal=True, vertical_alignment="center", key="preview_head"):
        st.html("<h2 class='part'>Preview</h2>", width="content")
        _redraw_button()
    status, sheet = st.empty(), st.empty()
    held = state.get("t_preview")
    if not held or held["mark"] != mark:
        if held:
            with sheet.container(key="stale"):
                pages(held["pack"].files[_paper_name(held["pack"])], "Question paper", key="stale", still=True)
        pack = draft.make(draft.for_preview(test), mark, _progress(status))
        if pack is None:
            st.rerun()
        held = state.t_preview = {"mark": mark, "pack": pack}
        status.empty()
    with sheet.container(key="fresh"):
        pages(held["pack"].files[_paper_name(held["pack"])], "Question paper", key="preview")
        if test.sets > 2:
            show.quiet("The reference at the foot of the cover changes when you make the test.")
        if held["pack"].warnings:
            show.note("Worth knowing", held["pack"].warnings)


def _paper_name(pack) -> str:
    return next(name for name in pack.files if name.endswith("Question paper.pdf"))


def _redraw_button() -> None:
    st.button("Use different questions", key="redraw", type="tertiary", on_click=_redraw, help="Draws a new set of questions with the same settings.")


def _redraw() -> None:
    state.t_seed = ""
    state.t_drawn = draft.new_seed()


