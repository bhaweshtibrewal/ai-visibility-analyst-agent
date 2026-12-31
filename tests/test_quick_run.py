"""The quick run: plan --quick, split and the verdict on a change."""
import contextlib
import csv
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "ai-visibility-analyst-agent" / "scripts"))
import answer_check as ac  # noqa: E402


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = ac.main([str(a) for a in args])
    return rc, out.getvalue() + err.getvalue()


def plan(folder, *more):
    return run("plan", "--quick", "--brand", "Quillnest", "--category", "docs hosting, for small teams", "--problem", "where do I put docs",
               "--buyer", 'which "free" docs host is best', "--profile", "none", "--out", folder, *more)


def fill(folder, named):
    """Paste an answer into every place. named(engine, qid, repeat) says whether the brand is in it."""
    p = pathlib.Path(folder, "paste-here.txt")
    out = []
    for line in p.read_text().split("\n"):
        out.append(line)
        if line.startswith("=== "):
            slug, qid = line.split("/")[1].split(".txt")[0].split("__")[:2]
            rep = line.split("__r")[1][0] if "__r" in line else "1"
        if line == ac.UNDER:
            out.append("1. Pagehold\n2. " + ("Quillnest" if named(slug, qid, rep) else "Sheetwise"))
    p.write_text("\n".join(out))


def test_quick_run_from_plan_to_verdict():
    with tempfile.TemporaryDirectory() as tmp:
        for month, hit in (("a", lambda e, q, r: False), ("b", lambda e, q, r: q != "cat-1")):
            d = pathlib.Path(tmp, month)
            assert plan(d)[0] == 0
            assert len(list(csv.DictReader(open(d / "sheet.csv", encoding="utf-8")))) == 18
            fill(d, hit)
            assert "18 answers saved, 0 empty" in run("split", d / "paste-here.txt")[1]
            assert run("detect", d / "sheet.csv", "--brand", "Quillnest", "--domain", "quillnest.example", "--profile", "none")[0] == 0
        rc, out = run("score", pathlib.Path(tmp, "b", "sheet.detected.csv"), "--previous", pathlib.Path(tmp, "a", "sheet.detected.csv"))
        assert "MORE NAMED" in out and "6 up, 0 down, 2 equal" in out and "12/16 (75%)" in out, out


def rows(cells):
    return [dict(engine=e, qid=q, kind="category", repeat="1", named=n, cited="n") for (e, q), marks in cells.items() for n in marks]


def test_verdict_needs_six_pairs_the_same_way():
    keys = [(e, q) for e in ("A", "B") for q in ("1", "2", "3", "4")]
    old = rows({k: "nn" for k in keys})
    assert ac.verdict(old, rows({k: "yy" if i < 5 else "nn" for i, k in enumerate(keys)})).startswith("CANNOT TELL")
    assert ac.verdict(old, rows({k: "yn" if i < 6 else "nn" for i, k in enumerate(keys)})).startswith("MORE NAMED")
    assert ac.verdict(rows({k: "yy" for k in keys}), old).startswith("LESS NAMED")
    assert "0 up, 0 down, 8 equal" in ac.verdict(old, old)
    assert ac.verdict(old, rows({("C", "9"): "yy"})).startswith("CANNOT TELL: no question")
    assert "no change can be told" in ac.verdict(rows({("A", "1"): "n"}), rows({("A", "1"): "y"}))


def test_split_never_calls_an_empty_paste_done():
    with tempfile.TemporaryDirectory() as tmp:
        plan(tmp)
        assert run("split", pathlib.Path(tmp, "paste-here.txt"))[0] == 2
        other = pathlib.Path(tmp, "x.txt")
        for text in ("", "hello", "=== answers/../../x.txt | A ===\nq\n" + ac.UNDER + "\nhi", "=== answers/x.txt | A ===\nno line"):
            other.write_text(text)
            assert run("split", other)[0] == 2, text
        assert run("split", pathlib.Path(tmp, "gone.txt"))[0] == 2


def test_split_twice_keeps_the_old_answer():
    with tempfile.TemporaryDirectory() as tmp:
        plan(tmp)
        p = pathlib.Path(tmp, "paste-here.txt")
        p.write_text(p.read_text().replace(ac.UNDER, ac.UNDER + "\nfirst, 1,234.50", 1))
        rc, out = run("split", p)
        assert rc == 0 and "1 answers saved, 17 empty" in out
        run("split", p)
        assert not list(pathlib.Path(tmp, "answers").glob("*.bak"))
        p.write_text(p.read_text().replace("first,", "second,"))
        run("split", p)
        assert len(list(pathlib.Path(tmp, "answers").glob("*.bak"))) == 1


def test_quick_needs_a_buyer_question_and_from_keeps_it_quick():
    with tempfile.TemporaryDirectory() as tmp:
        assert run("plan", "--quick", "--brand", "Q", "--category", "c", "--problem", "p", "--profile", "none", "--out", tmp)[0] == 2
        a, b = pathlib.Path(tmp, "a"), pathlib.Path(tmp, "b")
        plan(a)
        assert run("plan", "--from", a, "--out", b)[0] == 0
        assert (a / "paste-here.txt").read_text() == (b / "paste-here.txt").read_text()
