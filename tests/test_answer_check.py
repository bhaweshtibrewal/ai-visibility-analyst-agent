import csv
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "ai-visibility-analyst-agent" / "scripts"))
import answer_check as ac  # noqa: E402


def test_question_kinds():
    qs = ac.build_questions("Example", "docs hosting", "how do I host docs", ["which docs host is cheapest"], ["Rival"])
    kinds = [k for _, k, _ in qs]
    assert kinds.count("brand") == 3 and "compare" in kinds and "buyer" in kinds
    assert all(t.endswith("?") or t.endswith(".") for _, _, t in qs)


def test_detect_named_and_cited():
    row = {f: "" for f in ac.FIELDS}
    text = "Good picks: Example Labs (https://www.example.com/docs) and another tool at https://notexample.com."
    out = ac.detect_row(row, text, ["Example Labs"], "example.com")
    assert out["named"] == "y" and out["cited"] == "y"
    assert out["cited_url"] == "https://www.example.com/docs"


def test_detect_link_at_sentence_end():
    row = {f: "" for f in ac.FIELDS}
    out = ac.detect_row(row, "See https://example.com.", ["Example"], "example.com")
    assert out["cited"] == "y" and out["cited_url"] == "https://example.com"


def test_detect_ignores_lookalike_domain_and_word_parts():
    row = {f: "" for f in ac.FIELDS}
    out = ac.detect_row(row, "Try Examples Hub at https://notexample.com", ["Example"], "example.com")
    assert out["named"] == "n" and out["cited"] == "n"


def test_detect_keeps_hand_values():
    row = dict({f: "" for f in ac.FIELDS}, named="y")
    assert ac.detect_row(row, "nothing here", ["Example"], "example.com")["named"] == "y"


def test_score_reach_excludes_brand_rows():
    rows = [
        {"engine": "E", "kind": "brand", "named": "y", "cited": "y", "accurate": "partly", "named_instead": ""},
        {"engine": "E", "kind": "category", "named": "n", "cited": "n", "accurate": "", "named_instead": "Rival A; Rival B"},
        {"engine": "E", "kind": "problem", "named": "y", "cited": "n", "accurate": "", "named_instead": "Rival A"},
        {"engine": "E", "kind": "buyer", "named": "", "cited": "", "accurate": "", "named_instead": ""},
    ]
    e = ac.summarise(rows)["E"]
    assert e["reach"] == [1, 2] and e["unfilled"] == 1
    assert e["acc"]["partly"] == 1 and e["rivals"]["Rival A"] == 2


def test_plan_then_detect_end_to_end():
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / "run"
        args = ["plan", "--brand", "Example", "--category", "docs hosting", "--problem", "host docs",
                "--engines", "EngineA", "--out", str(out)]
        assert ac.main(args) == 0
        assert ac.main(args) == 1  # refuses to overwrite a past run
        rows = list(csv.DictReader(open(out / "sheet.csv", encoding="utf-8")))
        (out / rows[3]["answer_file"]).write_text("Example is a solid choice, see https://example.com", encoding="utf-8")
        assert ac.main(["detect", str(out / "sheet.csv"), "--brand", "Example", "--domain", "example.com"]) == 0
        got = list(csv.DictReader(open(out / "sheet.detected.csv", encoding="utf-8")))
        assert got[3]["named"] == "y" and got[0]["named"] == ""
        again = ["detect", str(out / "sheet.csv"), "--brand", "Example", "--domain", "example.com"]
        assert ac.main(again) == 1  # keeps hand judgements
        assert ac.main(again + ["--force"]) == 0


def test_position_from_numbered_list():
    row = {f: "" for f in ac.FIELDS}
    text = "Top picks:\n1. Alpha Docs\n2. Example\n3. Gamma"
    assert ac.detect_row(row, text, ["Example"], "example.com")["position"] == "2"


def test_repeats_and_reuse_from_run_json():
    import json, tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as tmp:
        first = Path(tmp) / "m1"
        assert ac.main(["plan", "--brand", "Example", "--category", "docs hosting", "--problem", "where to host docs",
                        "--engines", "A,B", "--repeats", "3", "--out", str(first)]) == 0
        run = json.loads((first / "run.json").read_text())
        assert run["repeats"] == 3 and run["engines"] == "A,B"
        rows = ac.read_rows(first / "sheet.csv")
        assert len(rows) == 6 * 2 * 3 and rows[0]["answer_file"].endswith("__r1.txt")
        second = Path(tmp) / "m2"
        assert ac.main(["plan", "--from", str(first), "--out", str(second)]) == 0
        assert len(ac.read_rows(second / "sheet.csv")) == len(rows)


def test_score_reports_range_across_repeats():
    import tempfile
    from pathlib import Path
    rows = []
    for rep_, named in (("1", "y"), ("2", "n")):
        rows.append(dict({f: "" for f in ac.FIELDS}, engine="A", qid="cat-1", kind="category", repeat=rep_,
                         named=named, cited="n"))
    with tempfile.TemporaryDirectory() as tmp:
        sheet = Path(tmp) / "s.csv"
        import csv
        with open(sheet, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=ac.FIELDS)
            w.writeheader()
            w.writerows(rows)
        import contextlib, io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ac.main(["score", str(sheet)])
        assert "0% to 100%" in buf.getvalue()


def _in_empty_dir(body):
    import os
    import tempfile
    old = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            assert not os.path.exists(".crew")
            body(tmp)
        finally:
            os.chdir(old)


def test_scripts_run_with_no_crew_folder():
    import os
    import subprocess
    import sys as _sys
    scripts = sorted((pathlib.Path(__file__).resolve().parents[1] / "skills").glob("*/scripts/*.py"))
    assert scripts
    def body(tmp):
        for s in scripts:
            r = subprocess.run([_sys.executable, "-I", str(s), "--help"], capture_output=True, text=True, cwd=tmp,
                               timeout=60)
            assert r.returncode == 0, (s.name, r.stderr)
        assert not os.path.exists(".crew")
    _in_empty_dir(body)


def test_plan_reads_profile():
    import contextlib, io, os
    def body(tmp):
        with contextlib.redirect_stderr(io.StringIO()):
            assert ac.main(["plan", "--out", "r1", "--problem", "losing notes"]) == 2, "no brand without a profile"
        os.makedirs(".crew")
        pathlib.Path(".crew/profile.md").write_text("name: Example Notes\n", encoding="utf-8")
        pathlib.Path(".crew/ai-visibility-analyst-agent.md").write_text("category: note apps\nrepeats: 2\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()):
            assert ac.main(["plan", "--out", "r2", "--problem", "losing notes"]) == 0
        assert "Example Notes" in pathlib.Path("r2/run.json").read_text(encoding="utf-8")
    _in_empty_dir(body)


def test_position_skips_the_points_under_each_option():
    row = {f: "" for f in ac.FIELDS}
    text = "Top options:\n1. **Tool A**\n   - good for wikis\n   - free plan\n2. **Example**\n   - fast\n"
    assert ac.detect_row(row, text, ["Example"], "")["position"] == "2"
