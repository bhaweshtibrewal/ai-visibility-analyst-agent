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


def paste(*blocks):
    return "\n".join(f"=== answers/{n} | X, new chat ===\nq\n{ac.UNDER}\n{text}\n" for n, text in blocks)


def test_two_copies_in_one_second_are_both_kept():
    with tempfile.TemporaryDirectory() as tmp:
        f = pathlib.Path(tmp, "a.txt")
        with contextlib.redirect_stderr(io.StringIO()):
            for text in ("one", "two", "three"):
                f.write_text(text)
                ac.keep_old(f)
        assert sorted(p.read_text() for p in pathlib.Path(tmp).iterdir()) == ["one", "three", "two"]


def test_a_name_that_stands_twice_stops_before_anything_is_saved():
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp)
        (d / "answers").mkdir()
        (d / "answers/a.txt").write_text("ORIGINAL-HAND")
        (d / "p.txt").write_text(paste(("b.txt", "x"), ("a.txt", "first"), ("a.txt", "second")))
        rc, out = run("split", d / "p.txt")
        assert rc == 2 and "stands twice" in out and [p.name for p in (d / "answers").iterdir()] == ["a.txt"] and (d / "answers/a.txt").read_text() == "ORIGINAL-HAND", out


def test_nothing_is_read_or_written_outside_the_run():
    with tempfile.TemporaryDirectory() as tmp:
        d, far = pathlib.Path(tmp, "run"), pathlib.Path(tmp, "far")
        d.mkdir()
        far.mkdir()
        (d / "answers").symlink_to(far)
        (d / "p.txt").write_text(paste(("a.txt", "x")))
        assert run("split", d / "p.txt")[0] == 2 and not list(far.iterdir())
        (d / "answers").unlink()
        (d / "answers").mkdir()
        (d / "answers/a.txt").symlink_to(far / "new.txt")
        assert run("split", d / "p.txt")[0] == 2 and not list(far.iterdir())
        (far / "secret.txt").write_text("https://acme.example/token")
        for name in (far / "secret.txt", "../far/secret.txt"):
            (d / "sheet.csv").write_text(f"engine,qid,kind,named,cited,answer_file\nX,1,category,,,{name}\n")
            rc, out = run("detect", d / "sheet.csv", "--brand", "Acme", "--domain", "acme.example", "--profile", "none")
            assert rc == 2 and not (d / "sheet.detected.csv").exists(), out


def test_score_and_plan_never_write_over_a_file():
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp, "r")
        s, old = pathlib.Path(tmp, "s.csv"), pathlib.Path(tmp, "note.md")
        s.write_text("engine,qid,kind,named,cited\nX,1,category,y,n\n")
        before = s.read_text()
        assert run("score", s, "--out", s)[0] == 2 and s.read_text() == before
        old.write_text("MINE")
        assert run("score", s, "--out", old)[0] == 0 and any(p.read_text() == "MINE" for p in pathlib.Path(tmp).glob("note.md.*.bak"))
        d.mkdir()
        (d / "run.json").write_text("MY RUN")
        (d / "questions.md").write_text("MY QUESTIONS")
        assert plan(d)[0] == 0 and {p.read_text() for p in d.glob("*.bak")} == {"MY RUN", "MY QUESTIONS"}
