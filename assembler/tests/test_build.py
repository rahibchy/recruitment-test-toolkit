import hashlib
import io
import json
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest
from conftest import full_spec
from samples import numbers

from assembler import AssemblerError, Section, Source, TestSpec, build, rebuild
from assembler.__main__ import main


def test_rebuilding_gives_identical_files(pack):
    again = rebuild(pack.files["record.json"])
    assert again.files == pack.files
    assert (again.sets, again.warnings, again.reference) == (pack.sets, pack.warnings, pack.reference)


def test_rebuilding_in_another_process_gives_identical_files(pack, tmp_path):
    record = tmp_path / "record.json"
    record.write_bytes(pack.files["record.json"])
    code = (
        "import sys, hashlib, pathlib, assembler;"
        "p = assembler.rebuild(pathlib.Path(sys.argv[1]).read_bytes());"
        "print(hashlib.sha256(p.zip()).hexdigest())"
    )
    done = subprocess.run([sys.executable, "-c", code, str(record)], capture_output=True, text=True, env={**os.environ, "PYTHONHASHSEED": "7"})
    assert done.stdout.strip() == hashlib.sha256(pack.zip()).hexdigest(), done.stderr


def small(seed):
    return build(TestSpec(sections=[Section("Numbers", [Source("a", 5)])], difficulty=None, seed=seed), {"a": numbers(20)})


def test_the_seed_decides_the_test():
    one, two = small(None), small(None)
    assert one.record["spec"]["seed"] != two.record["spec"]["seed"]
    assert one.reference != two.reference
    assert small(one.record["spec"]["seed"]).files == one.files


def test_a_changed_or_foreign_record_is_refused(pack):
    record = json.loads(pack.files["record.json"])
    record["questions"][0]["key"] = "A" if record["questions"][0]["key"] != "A" else "B"
    with pytest.raises(AssemblerError, match="has been changed"):
        rebuild(record)
    for bad in (b"no", "{}", "[]", {"reference": "x", "sets": [], "format": 9}):
        with pytest.raises(AssemblerError):
            rebuild(bad)


def test_progress_goes_from_start_to_finish(pools):
    seen = []
    build(full_spec(sets=2), pools, lambda message, fraction: seen.append((message, fraction)))
    fractions = [f for _, f in seen]
    assert fractions == sorted(fractions) and fractions[0] == 0 and fractions[-1] == 1
    assert {"Choosing questions", "Arranging set B", "Printing set B"} <= {m for m, _ in seen}


def test_zip_and_folder(pack, tmp_path):
    with zipfile.ZipFile(io.BytesIO(pack.zip())) as archive:
        assert {n: archive.read(n) for n in archive.namelist()} == pack.files
    paths = pack.save(tmp_path / "new" / "folder")
    assert {p.name: p.read_bytes() for p in paths} == pack.files


def test_bad_specs_raise_with_every_problem():
    with pytest.raises(AssemblerError) as error:
        build(TestSpec(title="", sets=0), {})
    assert [p.field for p in error.value.problems] == ["title", "sets", "sections"]


ROOT = Path(__file__).parent.parent


def test_command_line(tmp_path, capsys):
    bank = str(ROOT / "src/assembler/data/sample_bank.xlsx")
    spec = str(ROOT / "examples/verbal_test.yaml")
    papers, again, mine = tmp_path / "papers", tmp_path / "again", tmp_path / "mine.xlsx"

    assert main(["build", spec, "--bank", bank, "--out", str(papers)]) == 0
    out, err = capsys.readouterr()
    assert "Wrote 9 files" in out and err == ""
    assert main(["rebuild", str(papers / "record.json"), "--out", str(again)]) == 0
    for file in papers.iterdir():
        assert file.read_bytes() == (again / file.name).read_bytes()

    assert main(["template", str(mine)]) == 0
    assert main(["template", str(mine)]) == 1  # never overwrites
    capsys.readouterr()
    assert main(["build", spec, "--bank", str(mine), "--out", str(tmp_path / "x")]) == 1
    assert "there is no pool of questions called" in capsys.readouterr().err
    assert main(["build", str(tmp_path / "none.yaml"), "--bank", bank, "--out", str(tmp_path)]) == 1


def test_the_module_runs():
    done = subprocess.run([sys.executable, "-m", "assembler", "--help"], capture_output=True, text=True)
    assert done.returncode == 0 and "rebuild" in done.stdout
