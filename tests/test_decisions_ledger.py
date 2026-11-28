"""The ledger cannot fall behind the archive.

A row is written by hand because the decision is a judgement, not a derivation. What is
mechanical is the *set*: every archived change must have a row, every row must point at a
change that exists, and no change may be listed twice. That is what this test holds.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ARCHIVE = ROOT / "openspec" / "changes" / "archive"
INDEX = ROOT / "docs" / "README.md"

ROW = re.compile(
    r"^\|\s*(?P<date>\d{4}-\d{2}-\d{2})\s*\|"
    r"\s*\[`(?P<slug>[^`]+)`\]\((?:\.\./)?openspec/changes/archive/(?P<change>[^/]+)/design\.md\)\s*\|"
    r"\s*(?P<decision>.+?)\s*\|\s*$",
    re.M,
)


def rows() -> list[re.Match[str]]:
    return list(ROW.finditer(INDEX.read_text(encoding="utf-8")))


def test_every_archived_change_has_a_row() -> None:
    listed = {m.group("change") for m in rows()}
    archived = {p.name for p in ARCHIVE.iterdir() if p.is_dir()}
    missing = sorted(archived - listed)
    assert not missing, f"archived changes with no ledger row: {missing}"


def test_every_row_points_at_an_archived_change() -> None:
    listed = {m.group("change") for m in rows()}
    archived = {p.name for p in ARCHIVE.iterdir() if p.is_dir()}
    stale = sorted(listed - archived)
    assert not stale, f"ledger rows naming a change that is not archived: {stale}"


def test_no_change_is_listed_twice() -> None:
    names = [m.group("change") for m in rows()]
    duplicates = sorted({n for n in names if names.count(n) > 1})
    assert not duplicates, f"changes listed more than once: {duplicates}"


def test_the_date_matches_the_change_directory() -> None:
    for match in rows():
        change = match.group("change")
        assert change.startswith(match.group("date")), (
            f"{change} is dated {match.group('date')} in the ledger but not in its name")


def test_every_decision_is_one_line_and_says_something() -> None:
    for match in rows():
        decision = match.group("decision").strip()
        assert 20 <= len(decision) <= 140, (
            f"{match.group('change')}: a ledger line is a decision, not a paragraph "
            f"({len(decision)} chars)")
        assert not decision.endswith("."), (
            f"{match.group('change')}: the table cell is a phrase, not a sentence")


HISTORY = ROOT / "docs" / "history"
HISTORY_ROW = re.compile(r"^\|\s*\d{2}\s*\|\s*\[`(?P<name>M\d+\.md)`\]\(history/(?P<path>[^)]+)\)", re.M)


def history_rows() -> list[re.Match[str]]:
    return list(HISTORY_ROW.finditer(INDEX.read_text(encoding="utf-8")))


def test_every_history_record_has_a_row() -> None:
    """The milestone records moved out of `docs/`; this ledger is their only index."""
    listed = {m.group("path") for m in history_rows()}
    on_disk = {path.name for path in HISTORY.glob("*.md")}
    missing = sorted(on_disk - listed)
    assert not missing, f"history records with no ledger row: {missing}"


def test_every_history_row_points_at_a_record() -> None:
    stale = sorted({m.group("path") for m in history_rows()
                    if not (HISTORY / m.group("path")).exists()})
    assert not stale, f"ledger rows naming a missing history record: {stale}"
