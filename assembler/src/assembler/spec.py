"""The test specification: what goes in a test and what is printed around the questions."""

from __future__ import annotations

import base64
import dataclasses
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from .questions import DIFFICULTIES, AssemblerError, Problem, readable
from .typeset import normalise, unsupported

MAX_QUESTIONS = 200
MAX_SETS = 26
PAPER_SIZES = ("A4", "Letter")

DEFAULT_MIX = {"Easy": 30, "Medium": 50, "Hard": 20}
DEFAULT_INSTRUCTIONS = [
    "Each question has one correct answer. Choose the best option and circle its letter. To change an "
    "answer, cross out your first choice clearly so that only one letter is circled.",
    "Switch off your phone and all other electronic devices, and put them away.",
]
DEFAULT_CANDIDATE_FIELDS = ["Full name", "Date"]

# Directions that suit common question types; a front end can offer them as a starting point.
SUGGESTED_DIRECTIONS = {
    "numerical": "Work out the answer to each question and choose the correct option.",
    "abstract": "In each question the figures follow a rule. Work out the rule, then choose the lettered figure that fits.",
    "sentence-correction": "Part of each sentence is underlined. Choose the option that best replaces the underlined part. "
    "If the original is best, choose the option that repeats it.",
    "error-identification": "Each sentence has four underlined parts. Choose the part that contains an error. If the sentence is correct, choose “No error”.",
    "sentence-completion": "Each sentence has one or two words missing. Choose the option that best fits the meaning of the whole sentence.",
    "rhetorical-synthesis": "Each question gives a set of notes and a goal. Choose the sentence that best uses the notes to reach that goal.",
    "logic-puzzles": "Each question describes a situation and its conditions. Choose the answer that follows from them. A rough sketch may help.",
    "reading-comprehension": "Read each passage and answer the question that follows it, using only what the passage states or implies.",
    "critical-reasoning": "Each question is based on a short argument or set of facts. Choose the option that best answers the question.",
}


@dataclass
class Source:
    """Questions to take from one pool. `pool` is the name the pool is passed to build() under."""

    pool: str
    count: int
    topics: list[str] = field(default_factory=list)  # empty means any topic
    directions: str = ""  # printed above this source's questions


@dataclass
class Section:
    name: str
    sources: list[Source]
    directions: str = ""  # printed once, at the start of the section
    difficulty: dict[str, int] | None = None  # percentages; None uses the test's mix


@dataclass
class Marking:
    correct: float = 1
    wrong: float = 0  # marks taken off for a wrong answer, e.g. 0.25


@dataclass
class TestSpec:
    __test__ = False  # not a pytest class

    title: str = "Aptitude Test"
    organisation: str = ""
    logo: bytes | None = None
    duration_minutes: int = 60
    sets: int = 1
    sections: list[Section] = field(default_factory=list)
    difficulty: dict[str, int] | None = field(default_factory=lambda: dict(DEFAULT_MIX))  # None: any difficulty
    marking: Marking | None = None  # None: the paper doesn't mention marks
    instructions: list[str] = field(default_factory=lambda: list(DEFAULT_INSTRUCTIONS))
    candidate_fields: list[str] = field(default_factory=lambda: list(DEFAULT_CANDIDATE_FIELDS))
    paper_size: str = "A4"
    shuffle_options: bool = False
    explanations: bool = True  # add explanations after the key grid
    seed: int | None = None  # None: a new test every time

    @property
    def total_questions(self) -> int:
        return sum(source.count for section in self.sections for source in section.sources)

    # --- Saving and loading -------------------------------------------------------------------

    def to_dict(self) -> dict[str, Any]:
        """Plain data for JSON or YAML. The logo becomes base64 text under `logo_base64`."""
        data = dataclasses.asdict(self)
        logo = data.pop("logo")
        if logo:
            data["logo_base64"] = base64.b64encode(logo).decode()
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any], *, folder: str | Path = ".") -> TestSpec:
        """The reverse of to_dict. `logo` may also be a path to a picture, relative to `folder`.
        Raises AssemblerError listing unknown and missing settings; problems() checks the values."""
        problems: list[Problem] = []
        spec = _read(cls, {k: v for k, v in data.items() if k != "logo_base64"} if isinstance(data, dict) else data, "", problems)
        if problems:
            raise AssemblerError(problems)
        if data.get("logo_base64"):
            try:
                spec.logo = base64.b64decode(data["logo_base64"])
            except ValueError:
                raise AssemblerError("The saved logo can't be read.", "logo") from None
        elif isinstance(spec.logo, str):
            try:
                spec.logo = Path(folder, spec.logo).read_bytes()
            except OSError:
                raise AssemblerError(f"The logo file {spec.logo} can't be opened.", "logo") from None
        return spec

    def to_yaml(self) -> str:
        return yaml.safe_dump(self.to_dict(), sort_keys=False, allow_unicode=True, width=100)

    @classmethod
    def from_yaml(cls, text: str, *, folder: str | Path = ".") -> TestSpec:
        """Reads YAML or JSON (JSON is valid YAML)."""
        try:
            data = yaml.safe_load(text)
        except yaml.YAMLError as error:
            raise AssemblerError(f"The specification isn't valid YAML: {error}") from None
        return cls.from_dict(data, folder=folder)

    # --- Checking -----------------------------------------------------------------------------

    def problems(self) -> list[Problem]:
        """Everything wrong with the specification; empty when it is ready to use."""
        return _Checker(self).run()


_NESTED = {("sections",): Section, ("sources",): Source}


def _read(cls: type, data: Any, where: str, problems: list[Problem]):
    """Plain data to a dataclass, noting unknown and missing names."""
    label = where or "The specification"
    if not isinstance(data, dict):
        problems.append(Problem(where, f"{label} should be a list of named settings."))
        return None
    prefix = f"{where}." if where else ""
    fields = {f.name: f for f in dataclasses.fields(cls)}
    values = {}
    for name, value in data.items():
        path = f"{prefix}{name}"
        if name not in fields:
            problems.append(Problem(path, f"{path} is not a setting. The settings are: {', '.join(fields)}."))
        elif (name,) in _NESTED:
            if not isinstance(value, list):
                problems.append(Problem(path, f"{path} should be a list."))
                continue
            values[name] = [_read(_NESTED[name,], item, f"{path}[{i}]", problems) for i, item in enumerate(value)]
        elif name == "marking" and value is not None:
            values[name] = _read(Marking, value, path, problems)
        else:
            values[name] = value
    for name, f in fields.items():
        if name not in data and f.default is dataclasses.MISSING and f.default_factory is dataclasses.MISSING:
            problems.append(Problem(f"{prefix}{name}", f"{prefix}{name} is missing."))
    return None if problems else cls(**values)


class _Checker:
    def __init__(self, spec: TestSpec):
        self.spec = spec
        self.found: list[Problem] = []

    def add(self, where: str, message: str) -> None:
        self.found.append(Problem(where, message))

    def text(self, where: str, name: str, value: Any, *, required: bool = False) -> None:
        if not isinstance(value, str):
            self.add(where, f"{name} should be text.")
        elif required and not value.strip():
            self.add(where, f"{name} is empty.")
        elif bad := unsupported(value):
            self.add(where, f"{name} uses characters the fonts can't print: {' '.join(bad[:5])}")

    def texts(self, where: str, name: str, values: Any) -> None:
        if not isinstance(values, list):
            self.add(where, f"{name}: this should be a list.")
            return
        for i, value in enumerate(values):
            self.text(f"{where}[{i}]", f"{name}, line {i + 1}", value, required=True)

    def whole(self, where: str, name: str, value: Any, low: int, high: int) -> bool:
        if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
            self.add(where, f"{name} should be a whole number from {low} to {high}.")
            return False
        return True

    def mix(self, where: str, name: str, mix: Any) -> None:
        if mix is None:
            return
        whole = isinstance(mix, dict) and all(isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 100 for v in mix.values())
        if not whole or not set(mix) <= set(DIFFICULTIES):
            self.add(where, f"{name} should give whole percentages for Easy, Medium and Hard.")
        elif sum(mix.values()) != 100:
            self.add(where, f"{name} adds up to {sum(mix.values())}%, not 100%.")

    def run(self) -> list[Problem]:
        spec = self.spec
        self.text("title", "The title", spec.title, required=True)
        self.text("organisation", "The organisation name", spec.organisation)
        self.whole("duration_minutes", "The duration in minutes", spec.duration_minutes, 1, 1440)
        self.whole("sets", "The number of sets", spec.sets, 1, MAX_SETS)
        self.mix("difficulty", "The difficulty mix", spec.difficulty)
        self.texts("instructions", "Instructions", spec.instructions)
        self.texts("candidate_fields", "Candidate details", spec.candidate_fields)
        if spec.paper_size not in PAPER_SIZES:
            self.add("paper_size", f"The paper size should be {' or '.join(PAPER_SIZES)}.")
        for name in ("shuffle_options", "explanations"):
            if not isinstance(getattr(spec, name), bool):
                self.add(name, f"{name} should be true or false.")
        if spec.seed is not None:
            self.whole("seed", "The seed", spec.seed, 0, 2**63 - 1)
        if spec.marking is not None:
            for name, value, low in (("correct", spec.marking.correct, 0.01), ("wrong", spec.marking.wrong, 0)):
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= 100:
                    words = "for a correct answer" if name == "correct" else "taken off for a wrong answer"
                    self.add(f"marking.{name}", f"The marks {words} should be a number {'above' if name == 'correct' else 'from'} 0.")
        if spec.logo is not None:
            if not readable(spec.logo):
                self.add("logo", "The logo isn't a picture that can be read. Use a PNG or JPEG file.")
        self.sections()
        return self.found

    def sections(self) -> None:
        if not isinstance(self.spec.sections, list) or not self.spec.sections:
            self.add("sections", "The test needs at least one section.")
            return
        counts_ok = True
        names = set()
        for i, section in enumerate(self.spec.sections):
            where, label = f"sections[{i}]", f"Section {i + 1}"
            self.text(f"{where}.name", f"{label}: the name", section.name, required=True)
            if isinstance(section.name, str):
                if section.name.strip().casefold() in names:
                    self.add(f"{where}.name", f"{label}: another section is already called “{section.name}”.")
                names.add(section.name.strip().casefold())
            self.text(f"{where}.directions", f"{label}: the directions", section.directions)
            self.mix(f"{where}.difficulty", f"{label}: the difficulty mix", section.difficulty)
            if not section.sources:
                self.add(f"{where}.sources", f"{label} needs at least one source of questions.")
            for j, source in enumerate(section.sources):
                at, name = f"{where}.sources[{j}]", f"{label}, source {j + 1}"
                self.text(f"{at}.pool", f"{name}: the pool name", source.pool, required=True)
                self.text(f"{at}.directions", f"{name}: the directions", source.directions)
                counts_ok &= self.whole(f"{at}.count", f"{name}: the number of questions", source.count, 1, MAX_QUESTIONS)
                if not isinstance(source.topics, list) or not all(isinstance(t, str) for t in source.topics):
                    self.add(f"{at}.topics", f"{name}: topics should be a list of topic names.")
        if counts_ok and self.spec.total_questions > MAX_QUESTIONS:
            self.add("sections", f"The test has {self.spec.total_questions} questions; the most is {MAX_QUESTIONS}.")


def printable(spec: TestSpec) -> TestSpec:
    """The specification with every printed text normalised."""

    def each(value: Any) -> Any:
        if isinstance(value, str):
            return normalise(value).strip()
        if isinstance(value, list):
            return [each(v) for v in value]
        if dataclasses.is_dataclass(value):
            return dataclasses.replace(value, **{f.name: each(getattr(value, f.name)) for f in dataclasses.fields(value)})
        return value

    return each(spec)


Progress = Callable[[str, float], None]
