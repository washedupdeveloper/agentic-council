"""A ratchet on the tree's size, because a stated budget was not a gate.

M11 argued the 4,000-line cap was the constraint that prevented multi-reason
modules, and then the tree passed it: 5,515 source lines at `dda59bc`, with no
test to notice. A budget that lives only in a milestone page is a wish. These two
numbers are ratchets: crossing one is a decision taken in a diff, with a commit
message that says why, not a drift nobody sees.
"""

from __future__ import annotations

from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "src" / "council"

#: Raise a ratchet deliberately, in the diff that needs the room.
#: The adapter seam adds an explicit package boundary; the evidence sidecar
#: adds one local-only module without touching the review loop. The direct
#: reviewer adapter adds one effect module at the same seam. The doctor source
#: check and the single-sample opt-in add one guard each. The review-reliability
#: fixes add the proof-cause, rule-trust and sandbox guards.
#: The claim registry's skip guard: a pytest node that skips exits 0, so a skip used to
#: count as a holding claim. The verdict, its reason line and `re` add 31 lines.
# 7125 as of the claim batching: 108 lines that turn 251 pytest processes into 45.
# The ratchet moves only when the line count moves, and this is the line that says so.
# 7142: refusing an unsandboxed review. The three-state resolution and the comment
# that explains why two states were a defect cost 17 lines; nothing else did.
# 7194: the [reviewer] section. A vendor endpoint and a model were baked into the
# direct adapter; they are now optional configuration, and the parser that types
# them is 52 lines. The endpoint default is gone, not moved.
SOURCE_LIMIT = 7194
MODULE_LIMIT = 50


def modules() -> list[Path]:
    return sorted(SOURCE.rglob("*.py"))


def test_the_source_stays_under_the_line_ratchet() -> None:
    lines = sum(len(path.read_text(encoding="utf-8").splitlines()) for path in modules())
    assert lines <= SOURCE_LIMIT, f"{lines} source lines; the ratchet is {SOURCE_LIMIT}"


def test_the_module_count_stays_under_the_ratchet() -> None:
    count = len(modules())
    assert count <= MODULE_LIMIT, f"{count} modules; the ratchet is {MODULE_LIMIT}"
