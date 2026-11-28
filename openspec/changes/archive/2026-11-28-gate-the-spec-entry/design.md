# Design

## The decision

Enforce the entry rule **where the range is visible**: a CI job that reads
`github.event.before..github.sha`, classifies each changed path, and requires a change
directory or a `Skip-Spec:` trailer in the same range.

## Why the pushed range, and not a hook

A pre-commit hook only sees the files a person staged; a pre-push hook can be bypassed with
`--no-verify`, and both run on the author's machine with the author's rules. The range CI
receives is the one that lands. It is also the only place that can see *both* halves —
the code and the change directory — in one expression.

## Why a trailer and not a label

A typo fix should not need a decision record. The escape hatch has to exist, or the rule
gets worked around by bundling unrelated edits into a "change". A trailer is chosen because
it lives in the commit it excuses: `git log` shows the reason next to the edit, and the
check can require the reason to be non-empty.

## What counts as behaviour

`src/`, `tools/`, `flake.nix`, `.github/workflows/`. These are the paths whose change can
alter what the gate does or how the tool behaves. Documentation, specs and the ledger are
excluded: requiring a change record for a record is a loop.

## Alternatives rejected

- **Require a change for every commit.** Noise; the first chore teaches people to use the
  trailer for everything, and the trailer becomes the rule.
- **Infer from the ledger.** The ledger is written after archiving, so it can only report a
  gap, never prevent one.
- **A pre-commit hook in the devshell.** Cheapest to write, weakest to hold: it does not run
  for a commit made outside the shell, which is most of them.

## The failure mode this accepts

A false positive blocks a push. The trailer clears it, and the reason it gives is recorded
in history — so the cost of being wrong is one line in a commit, not a blocked release.
