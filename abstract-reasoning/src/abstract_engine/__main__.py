"""Command line: python -m abstract_engine --series 5 --matrix 5 --difficulty Medium --out questions.docx"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

from . import LEVELS, catalogue, generate_plan, to_docx, to_json, to_png_zip, to_svg_zip

FLAGS = {"Series": "series", "Matrix": "matrix", "Analogy": "analogy", "Set classification": "sets"}


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="abstract_engine", description="Make abstract reasoning questions.")
    for topic, flag in FLAGS.items():
        p.add_argument(f"--{flag}", type=int, default=0, metavar="N", help=f"number of {topic.lower()} questions")
    p.add_argument("--difficulty", default="mixed", choices=[*LEVELS, "mixed"], help="default: mixed")
    p.add_argument("--seed", help="the same seed and options give the same questions")
    p.add_argument("--title", default="Abstract reasoning test", help="title of the Word document")
    p.add_argument("--out", default="questions.docx", metavar="FILE",
                   help=".docx, .json, or .zip (default: questions.docx)")
    p.add_argument("--svg", action="store_true", help="put SVG files in the .zip instead of PNG")
    p.add_argument("--list", action="store_true", help="list the rule families and stop")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.list:
        for row in catalogue():
            print(f"{row['topic']:<19}{row['difficulty']:<8}{row['description']}")
        return 0
    wanted = {topic: getattr(args, flag) for topic, flag in FLAGS.items()}
    if min(wanted.values()) < 0 or not sum(wanted.values()):
        parser.error("say how many questions to make, for example --series 5 --matrix 5")
    suffix = Path(args.out).suffix.lower()
    if suffix not in (".docx", ".json", ".zip"):
        parser.error("--out must end in .docx, .json or .zip")
    levels = LEVELS if args.difficulty == "mixed" else (args.difficulty,)
    topics = [topic for topic, n in wanted.items() for _ in range(n)]  # levels are dealt across topics, not within each
    plan = [(topic, levels[i % len(levels)]) for i, topic in enumerate(topics)]
    plan.sort(key=lambda x: LEVELS.index(x[1]))

    seed = random.randrange(10**6) if args.seed is None else args.seed

    def progress(done, total):
        print(f"\r{done} of {total}", end="" if done < total else "\n", file=sys.stderr, flush=True)
    try:
        questions = generate_plan(plan, seed=seed, on_progress=progress)
        if suffix == ".docx":
            to_docx(questions, args.out, title=args.title)
        elif suffix == ".json":
            to_json(questions, args.out)
        else:
            (to_svg_zip if args.svg else to_png_zip)(questions, args.out)
    except (ValueError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Saved {len(questions)} questions to {args.out} (seed {seed})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
