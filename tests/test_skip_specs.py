"""A skipped spec is a claim that behaviour did not change, and a claim needs a reason.

`skip_specs: true` removes the delta that would otherwise be required, so the
record has to carry the justification instead -- otherwise the reader infers it,
or re-opens the question the change already answered. Measured before this was
written: four archived changes set the flag and one said why in so many words.

The rule governs *open* changes. Archived ones are immutable and were reviewed
when they landed; rewriting them to satisfy a later convention would edit the
record, which is the thing this repository refuses everywhere else.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANGES = ROOT / "openspec" / "changes"

JUSTIFIED = re.compile(
    r"no behaviou?r changes?|behaviou?r does not change|documentation only|"
    r"no spec-level behaviou?r",
    re.IGNORECASE,
)


def open_changes() -> list[Path]:
    return sorted(p for p in CHANGES.iterdir() if p.is_dir() and p.name != "archive")


def skips_specs(change: Path) -> bool:
    spec = change / ".openspec.yaml"
    return spec.exists() and "skip_specs: true" in spec.read_text(encoding="utf-8")


def test_a_skipped_spec_says_why() -> None:
    """The flag is a declaration; a declaration without a reason is a shortcut."""
    missing = [
        change.name
        for change in open_changes()
        if skips_specs(change)
        and not JUSTIFIED.search((change / "proposal.md").read_text(encoding="utf-8"))
    ]
    assert not missing, (
        "skip_specs is set but the proposal never says behaviour does not change: "
        + ", ".join(missing)
    )


def test_a_skipped_spec_ships_no_delta() -> None:
    """Skipping the spec and shipping a delta is a contradiction, not a shortcut."""
    contradictory = [
        change.name
        for change in open_changes()
        if skips_specs(change) and any((change / "specs").rglob("*.md"))
    ]
    assert not contradictory, (
        "skip_specs is set but the change carries spec deltas: " + ", ".join(contradictory)
    )


def test_an_open_change_has_a_proposal() -> None:
    """A directory holding only `.openspec.yaml` is an empty change, not a scaffold."""
    empty = [c.name for c in open_changes() if not (c / "proposal.md").exists()]
    assert not empty, "change directories with no proposal: " + ", ".join(empty)
