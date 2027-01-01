"""lilypond-pdf-score: per-staff barlines are only a second attempt, for a file that does not read without them."""

import sys

import pytest
from helpers import ROOT, load_script

SCRIPTS = ROOT / ".claude/skills/lilypond-pdf-score/scripts"
pytest.importorskip("pymupdf")
pytest.importorskip("fontTools")
sys.path.insert(0, str(SCRIPTS))
mxl = load_script(SCRIPTS / "mxl.py", "lilypond_pdf_mxl")
extract = sys.modules["extract"]


def _fake_build(monkeypatch, fails_without=None):
    seen = []

    def build(*args):
        seen.append(extract.STAFF_BARLINES)
        if fails_without and not extract.STAFF_BARLINES:
            raise SystemExit(fails_without)

    monkeypatch.setattr(mxl, "build", build)
    monkeypatch.setattr(extract, "STAFF_BARLINES", False)
    return seen


def test_a_readable_file_is_read_once_without_them(monkeypatch) -> None:
    seen = _fake_build(monkeypatch)
    mxl.build_retrying(False)
    assert seen == [False]


def test_overlapping_notes_are_retried_with_them(monkeypatch) -> None:
    seen = _fake_build(monkeypatch, "notes overlap at beat 4 in voice 1")
    mxl.build_retrying(False)
    assert seen == [False, True]


def test_other_errors_are_not_retried(monkeypatch) -> None:
    seen = _fake_build(monkeypatch, "no staves found")
    with pytest.raises(SystemExit):
        mxl.build_retrying(False)
    assert seen == [False]


def test_the_option_reads_with_them_at_once(monkeypatch) -> None:
    seen = _fake_build(monkeypatch)
    mxl.build_retrying(True)
    assert seen == [True]
