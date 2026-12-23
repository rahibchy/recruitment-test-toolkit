"""Builds printable multiple-choice test papers and answer keys. See README.md for an example."""

__version__ = "2.0.0"

from .bank import Added, BankStore, ImportResult, RowProblem, blank_template, import_bank, sample_bank  # noqa: E402
from .build import SetSummary, TestPack, build, check, rebuild  # noqa: E402
from .questions import DIFFICULTIES, AssemblerError, Problem, Question  # noqa: E402
from .select import allocation  # noqa: E402
from .spec import SUGGESTED_DIRECTIONS, Marking, Section, Source, TestSpec  # noqa: E402

__all__ = [
    "DIFFICULTIES", "SUGGESTED_DIRECTIONS", "Added", "AssemblerError", "BankStore", "ImportResult", "Marking", "Problem", "Question",
    "RowProblem", "Section", "SetSummary", "Source", "TestPack", "TestSpec", "allocation", "blank_template", "build", "check",
    "import_bank", "rebuild", "sample_bank",
]  # fmt: skip
