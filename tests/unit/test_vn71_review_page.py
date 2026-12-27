"""Individual, offline, unscored review pages must not reveal the model mapping."""

import csv
import json
import runpy
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "eval/agents/vn_scope7_1"
review = runpy.run_path(str(HERE / "review_page.py"))
blind = review["B"]


def decode(page):
    return json.loads(
        page.partition('<script type="application/json" id="form">')[2].partition(
            "</script>"
        )[0]
    )


def test_offline_forms_are_complete_in_different_order_and_verified(tmp_path):
    source = tmp_path / "blank"
    output = tmp_path / "pages"
    assert blind["export"](source) == 1434
    assert review["build"](source, output) == 1434
    assert review["build"](source, output, True) == 1434
    pages = [(output / f"rater{i}.html").read_text(encoding="utf8") for i in (1, 2)]
    left, right = map(decode, pages)
    assert sorted(left["rows"]) == sorted(right["rows"])
    assert left["rows"] != right["rows"] and left["version"] != right["version"]
    for sheet, page in zip([left, right], pages, strict=True):
        assert all(len(row) == 3 for row in sheet["rows"])
        assert len({row[0] for row in sheet["rows"]}) == 1434
        assert "connect-src 'none'" in page
        for forbidden in (
            "VN51",
            "VN71",
            "fetch(",
            "XMLHttpRequest",
            "localStorage",
            "indexedDB",
        ):
            assert forbidden not in page
    with pytest.raises(FileExistsError):
        review["build"](source, output)
    (output / "rater1.html").write_text("modified", encoding="utf8")
    with pytest.raises(ValueError, match="drift"):
        review["build"](source, output, True)


def test_markup_stays_text_and_model_key_is_not_exported(tmp_path):
    history = "1. </script><b>minh họa</b> & lời kể"
    record = {"KEY": (history, "Đã rõ.", ["HIDDEN_MODEL"])}
    blind["forms"]["export"](tmp_path / "forms", record)
    page = review["render"](tmp_path / "forms/rater1.csv", record)
    assert "HIDDEN_MODEL" not in page and "</script><b>" not in page
    assert decode(page)["rows"] == [["KEY", history, "Đã rõ."]]


@pytest.mark.parametrize(
    "tamper", ["ratings", "order", "edited", "duplicate", "missing", "header", "extra"]
)
def test_refuse_altered_or_partially_rated_template(tmp_path, tamper):
    rows = {f"K{i}": (f"1. Tình huống {i}", "Câu thử", ["HIDDEN"]) for i in range(5)}
    blind["forms"]["export"](tmp_path / "forms", rows)
    path = tmp_path / "forms/rater1.csv"
    with path.open(encoding="utf-8-sig", newline="") as stream:
        cells = list(csv.reader(stream))
    if tamper == "ratings":
        cells[1][-1] = "YES"
    elif tamper == "order":
        cells[1], cells[2] = cells[2], cells[1]
    elif tamper == "edited":
        cells[1][1] += "x"
    elif tamper == "duplicate":
        cells[1] = cells[2]
    elif tamper == "missing":
        cells.pop()
    elif tamper == "header":
        cells[0][0] = "changed"
    else:
        cells[-1].append("extra")
    with path.open("w", encoding="utf8", newline="") as stream:
        csv.writer(stream).writerows(cells)
    with pytest.raises(ValueError):
        review["render"](path, rows)
