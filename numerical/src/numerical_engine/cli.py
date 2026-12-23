"""Command line: python -m numerical_engine --easy 6 --medium 10 --hard 4 --out questions.docx"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path

from .engine import catalogue, generate
from .export import DEFAULT_TITLE, to_csv, to_docx, to_json


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="python -m numerical_engine",
                                     description="Make numerical reasoning questions with an answer key.")
    parser.add_argument("--easy", type=int, default=0, metavar="N", help="number of Easy questions")
    parser.add_argument("--medium", type=int, default=0, metavar="N", help="number of Medium questions")
    parser.add_argument("--hard", type=int, default=0, metavar="N", help="number of Hard questions")
    parser.add_argument("--topic", action="append", metavar="NAME", help="use only this topic (repeat for more)")
    parser.add_argument("--currency", default="$", help='"$" (default), "€", "USD", or a pattern such as "{} kr"')
    parser.add_argument("--seed", type=int, help="repeat an earlier run")
    parser.add_argument("--title", default=DEFAULT_TITLE, help="title of the Word document")
    parser.add_argument("--out", default="questions.docx", metavar="FILE", help=".docx (default), .csv or .json")
    parser.add_argument("--list", action="store_true", help="list the templates and stop")
    args = parser.parse_args(argv)

    if args.list:
        for t in catalogue():
            print(f"{t['template']:<26}{t['difficulty']:<8}{t['topic']:<39}{t['description']}")
        return 0
    if not (args.easy or args.medium or args.hard):
        parser.error("ask for at least one question, for example --easy 6 --medium 10 --hard 4")
    out = Path(args.out)
    if out.suffix.lower() not in (".docx", ".csv", ".json"):
        parser.error("--out must end in .docx, .csv or .json")

    seed = random.randrange(10**6) if args.seed is None else args.seed
    try:
        questions = generate({"Easy": args.easy, "Medium": args.medium, "Hard": args.hard},
                             topics=args.topic, seed=seed, currency=args.currency)
        if out.suffix.lower() == ".docx":
            to_docx(questions, out, title=args.title)
        elif out.suffix.lower() == ".csv":
            to_csv(questions, out)
        else:
            to_json(questions, out)
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(f"{len(questions)} question{'' if len(questions) == 1 else 's'} saved to {out} (seed {seed})")
    return 0
