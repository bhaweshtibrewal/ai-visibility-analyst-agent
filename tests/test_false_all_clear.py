"""Hard inputs that once gave a wrong number without a word."""
import contextlib
import csv
import io
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "skills" / "ai-visibility-analyst-agent" / "scripts"))
import answer_check as ac  # noqa: E402

BLANK = {f: "" for f in ac.FIELDS}


def row(text, names=("Aim",), domain="aim.example"):
    return ac.detect_row(dict(BLANK), text, list(names), domain)


def run(files, *args):
    with tempfile.TemporaryDirectory() as d:
        for name, body in files.items():
            pathlib.Path(d, name).write_bytes(body if isinstance(body, bytes) else body.encode("utf-8"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = ac.main([a.replace("@", d + "/") for a in args] + ([] if args[0] == "score" else ["--profile", d + "/none"]))
        made = {p.name: p.read_text(encoding="utf-8", errors="replace") for p in pathlib.Path(d).iterdir() if p.is_file()}
        return code, out.getvalue(), made


def sheet(*rows):
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=ac.FIELDS)
    w.writeheader()
    w.writerows(dict(BLANK, engine="E", kind="category", qid="cat-1", repeat="1", **r) for r in rows)
    return out.getvalue()


def test_an_ordinary_word_is_not_the_brand():
    assert row("our aim is to help")["named"] == "" and row("Nothing here")["named"] == "n"
    assert row("I like Aim a lot")["named"] == "y" and row("Example\nLabs is fine", ["Example Labs"])["named"] == "y"
    assert row("1. we aim high\n2. Aim")["position"] == "2"


def test_detect_lists_the_rows_to_look_at():
    files = {"s.csv": sheet({"answer_file": "a.txt"}, {"answer_file": "b.txt"}), "a.txt": "our aim is", "b.txt": "Aim is good"}
    code, text, made = run(files, "detect", "@s.csv", "--brand", "Aim", "--domain", "aim.example")
    assert code == 0 and text.count("LOOK:") == 1 and "a.txt" in text, text


def test_domain_in_any_form_and_only_as_the_host():
    for domain in ("https://www.aim.example/", "www.aim.example", "AIM.example"):
        assert row("see https://docs.aim.example/x", domain=domain)["cited"] == "y", domain
    assert row("see https://other.example/aim.example")["cited"] == "n" and row("x", domain="")["cited"] == ""


def test_yes_in_every_spelling_and_unknown_words():
    rows = [{"named": v, "cited": "TRUE"} for v in ("y", "Yes", "TRUE", "x", "1")] + [{"named": "NO", "cited": "n"}]
    code, text, _ = run({"s.csv": sheet(*rows)}, "score", "@s.csv")
    assert code == 0 and "| 5/6 (83%) |" in text, text
    code, text, _ = run({"s.csv": sheet({"named": "maybe", "cited": "n"}, {"named": "y", "cited": ""}, {"named": "y", "cited": "y"})}, "score", "@s.csv")
    assert code == 1 and "row 2: named is 'maybe'" in text and "row 3: cited is empty" in text and "1/1 (100%)" in text, text


def test_accuracy_and_kind_in_any_case():
    code, text, _ = run({"s.csv": sheet({"named": "y", "cited": "n", "accurate": "Yes"}).replace("category", "Brand")}, "score", "@s.csv")
    assert code == 0 and "| 1/0/0 |" in text, text
    code, text, _ = run({"s.csv": sheet({"named": "y", "cited": "n"}).replace("category", "categry") + sheet({"named": "y", "cited": "n"}).split("\n", 1)[1]}, "score", "@s.csv")
    assert code == 1 and "unknown kind" in text, text


def test_sheet_saved_by_excel():
    body = sheet({"named": "y", "cited": "n"})
    for raw in (body.encode("utf-8-sig"), body.encode("utf-16"), body.replace(",", ";").encode()):
        code, text, _ = run({"s.csv": raw}, "score", "@s.csv")
        assert code == 0 and "1/1 (100%)" in text, text


def test_nothing_checked_is_exit_2():
    empty = sheet()
    for files, args in (({}, ("score", "@s.csv")), ({"s.csv": ""}, ("score", "@s.csv")), ({"s.csv": empty}, ("score", "@s.csv")),
                        ({"s.csv": sheet({"named": ""})}, ("score", "@s.csv")), ({"s.csv": "a,b\n1,2\n"}, ("score", "@s.csv")),
                        ({"s.csv": sheet({"answer_file": "gone.txt"})}, ("detect", "@s.csv", "--brand", "Aim")),
                        ({"s.csv": sheet({"named": "y", "cited": "n"})}, ("score", "@s.csv", "--previous", "@gone.csv"))):
        code, text, made = run(files, *args)
        assert code == 2 and "nothing was checked" in text and "s.detected.csv" not in made, (args, code, text)


def test_force_keeps_the_old_sheet():
    files = {"s.csv": sheet({"answer_file": "a.txt"}), "a.txt": "Aim", "s.detected.csv": "judged by hand"}
    code, text, made = run(files, "detect", "@s.csv", "--brand", "Aim", "--force")
    kept = [v for k, v in made.items() if k.startswith("s.detected.csv.") and k.endswith(".bak")]
    assert code == 0 and kept == ["judged by hand"] and "NOT CHECKED: 'cited'" in text, text
