# Proposal

## Why

`AGENTS.md` says a behaviour change starts with `openspec/changes/<name>/`. The gate guards
the **exit** from that container and nothing guards the **entrance**.

Measured this week: the campaign fast path, the verdict cache, the three test partitions,
the devshell probe and the decision ledger touched `src/`, `tools/`, `flake.nix` and
`.github/workflows/` across a dozen commits. Not one had a change directory until one was
written afterwards. The archive holds 8 changes; the tree moved 154 commits in three weeks.

That gap is the mechanism that produced the twenty-one milestone records now in
`docs/history/`: work nobody could later ask "why?" about, reconstructed as narrative
instead of recorded as a decision.

## What Changes

- A check compares the pushed range. Any edit under `src/`, `tools/`, `flake.nix` or
  `.github/workflows/` MUST be accompanied, in the same range, by a change directory, or by
  a commit carrying a `Skip-Spec:` trailer that names a reason.
- Enforcement is in CI, on the range GitHub reports for the push. No git hook: a hook is
  bypassed with `--no-verify` and cannot see what CI sees.
- The rule gets a negative control: a synthetic range with a source edit and no change is
  refused, so a check that cannot fail is visible as one.

## Impact

- `tools/spec_entry.py` (new), one CI job, one claim, one test with both controls.
- No change to what a review does; this gates authoring, not reviewing.
- `docs/sdd.md` gains the entry rule beside the loop it already describes.
