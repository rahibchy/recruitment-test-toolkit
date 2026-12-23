import io
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))

from assembler import Marking, Section, Source, TestSpec, build, sample_bank
from samples import all_levels, figures, numbers


def full_spec(**changes) -> TestSpec:
    settings = dict(
        title="Trainee Aptitude Test", sets=3, seed=11, duration_minutes=60, marking=Marking(1, 0.25), shuffle_options=True,
        sections=[
            Section("Numbers", [Source("numerical", 15, directions="Choose the correct answer.")]),
            Section("Words", [Source("sentence-correction", 4, directions="Correct the sentence."), Source("reading-comprehension", 4), Source("critical-reasoning", 4)]),
            Section("Figures", [Source("abstract", 8)], directions="Find the rule."),
        ],
    )  # fmt: skip
    return TestSpec(**{**settings, **changes})


def full_pools() -> dict:
    pools = {"numerical": all_levels(numbers, 8), "abstract": all_levels(figures, 4)}
    for q in sample_bank():
        pools.setdefault(q["type"], []).append(q)
    return pools


@pytest.fixture(scope="session")
def pools():
    return full_pools()


@pytest.fixture(scope="session")
def pack(pools):
    """A three-set test with every kind of question and shuffled options."""
    return build(full_spec(), pools)


@pytest.fixture
def pdf_pages():
    import pdfplumber

    def read(data: bytes):
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            return [page.extract_words(extra_attrs=["fontname", "size"], keep_blank_chars=False) for page in pdf.pages]

    return read
