"""Abstract reasoning questions, generated from rules and checked for a single answer.

    from abstract_engine import generate, to_docx
    questions = generate({"Easy": 5, "Medium": 5}, seed=1)
    to_docx(questions, "test.docx", title="Practice test")
"""
from .api import (
    LEVELS,
    TOPICS,
    catalogue,
    check_question,
    figure_parts,
    generate,
    generate_plan,
    question_png,
    question_svg,
)
from .export import to_docx, to_json, to_png_zip, to_svg_zip

__version__ = "1.0.0"
__all__ = ["LEVELS", "TOPICS", "catalogue", "check_question", "figure_parts", "generate", "generate_plan",
           "question_png", "question_svg", "to_docx", "to_json", "to_png_zip", "to_svg_zip"]
