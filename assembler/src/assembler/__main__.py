"""The command line: python -m assembler build | rebuild | template"""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

from . import AssemblerError, TestPack, TestSpec, blank_template, build, import_bank, rebuild


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m assembler", description="Builds printable test papers and answer keys.")
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("build", help="build a test from a specification and a question file")
    p.add_argument("spec", type=Path, help="the test specification (.yaml or .json)")
    p.add_argument("--bank", type=Path, required=True, action="append", help="a question file (.xlsx or .csv); may be given more than once")
    p.add_argument("--images", type=Path, help="a zip of the pictures the question files name")
    p.add_argument("--out", type=Path, required=True, help="the folder to write to")

    p = commands.add_parser("rebuild", help="build the same papers again from a saved record")
    p.add_argument("record", type=Path, help="the record.json saved with the papers")
    p.add_argument("--out", type=Path, required=True, help="the folder to write to")

    p = commands.add_parser("template", help="write a blank question file to fill in")
    p.add_argument("file", type=Path, help="the Excel workbook to write, e.g. questions.xlsx")

    args = parser.parse_args(argv)
    try:
        if args.command == "template":
            if args.file.exists():
                raise AssemblerError(f"{args.file} already exists. Choose another name.")
            args.file.write_bytes(blank_template())
            print(f"Wrote {args.file}")
        elif args.command == "rebuild":
            _finish(rebuild(args.record.read_bytes(), _show), args.out)
        else:
            _build(args)
    except AssemblerError as error:
        for problem in error.problems:
            print(f"- {problem.message}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"- {error.filename}: {error.strerror}", file=sys.stderr)
        return 1
    return 0


def _build(args: argparse.Namespace) -> None:
    spec = TestSpec.from_yaml(args.spec.read_text(encoding="utf-8"), folder=args.spec.parent)
    images = args.images.read_bytes() if args.images else None
    pools = defaultdict(list)  # a source's pool name is the question type
    for bank in args.bank:
        result = import_bank(bank, images=images)
        for problem in result.problems:
            print(f"{bank.name}: {problem}", file=sys.stderr)
        for q in result.questions:
            pools[q["type"]].append(q)
    _finish(build(spec, dict(pools), _show), args.out)


def _show(message: str, fraction: float) -> None:
    if sys.stdout.isatty():
        print(f"\r{message:<40} {fraction:4.0%}", end="\n" if fraction >= 1 else "", flush=True)


def _finish(pack: TestPack, folder: Path) -> None:
    pack.save(folder)
    for warning in pack.warnings:
        print(f"Note: {warning}", file=sys.stderr)
    print(f"Wrote {len(pack.files)} files to {folder}. Reference {pack.reference}.")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="replace")
    sys.exit(main())
