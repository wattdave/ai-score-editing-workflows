"""Tests for the vector-pdf-score reader's dots and ledger ownership, hidden-staff layouts and repeat barlines."""

import sys
from types import SimpleNamespace as P

import pytest
from helpers import ROOT, load_script

SCRIPTS = ROOT / ".claude/skills/vector-pdf-score/scripts"
sys.path.insert(0, str(SCRIPTS))
pytest.importorskip("pymupdf")
reader = load_script(SCRIPTS / "vecscore.py", "vecscore_layout")
post = load_script(SCRIPTS / "vecscore_post.py", "vecscore_post_layout")


def test_double_dot_length() -> None:
    n = reader.count_dots(100, 50, [(107, 50), (110, 50)], 4.5, 2.6, 0.9)
    assert n == 2 and reader.dotted(8, n) == 14
    assert reader.count_dots(100, 50, [(107, 50)], 4.5, 2.6, 0.9) == 1
    assert reader.count_dots(100, 50, [(140, 50)], 4.5, 2.6, 0.9) == 0


def test_ledger_note_stays_with_its_own_staff() -> None:
    upper, lower = dict(top=0, bottom=16, sp=4), dict(top=30, bottom=46, sp=4)
    ledgers = [{"items": [("l", P(x=99, y=y), P(x=107, y=y))]} for y in (20, 24)]
    assert reader.owns_head(100, 24, upper, [upper, lower], ledgers)
    assert not reader.owns_head(100, 24, lower, [upper, lower], ledgers)
    assert reader.owns_head(100, 24, lower, [upper, lower], [])


def _staff(part, bars=2):
    return dict(page=0, sys=0, part=part, bars=[[] for _ in range(bars)], edges=[0, 1, 2][: bars + 1])


def test_layout_fills_hidden_parts_with_rests() -> None:
    out = post.apply_layout([_staff(0), _staff(1)], {(0, 0): [0, 2]}, 3)
    assert [s["part"] for s in out] == [0, 1, 2]
    assert [b[0]["rest"] for b in out[1]["bars"]] == [True, True]


def test_layout_must_match_the_page() -> None:
    with pytest.raises(SystemExit):
        post.apply_layout([_staff(0)], {(0, 0): [0, 1]}, 2)
    with pytest.raises(SystemExit):
        post.apply_layout([_staff(0)], {}, 2)


def test_repeat_barlines_move_to_the_following_bar() -> None:
    bars = [((0, 0, i), i + 1, {0: "repeat-start", 2: "repeat-end"}, 4, False) for i in range(4)]
    assert post.repeat_barlines(bars) == [(2, "repeat-start"), (3, "repeat-end")]
