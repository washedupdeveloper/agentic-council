# gate-the-skip-justification

## Why

`skip_specs: true` removes the delta OpenSpec would otherwise require, and the
only thing standing behind it is a sentence in the proposal. Measured before this
was written: four archived changes set the flag, and one said why in so many
words. The other three are legitimate — branch cleanup, a recorded decision, a
docs pass — but a reader has to infer it, and nothing enforced the declaration.

A flag that turns off a requirement should be the most reviewed line in the
change, not the least explained.

## What Changes

- Add `tests/test_skip_specs.py`, three tests over *open* changes:
  a skipped spec must say why, a skipped spec must not ship a delta, and an open
  change must have a proposal at all.
- Register the file in a test partition; the gate refuses an unpartitioned test.

No behaviour change to the CLI or to any spec: this adds a check on the change
record itself, and the rule governs open changes only. Archived changes are
immutable — rewriting three of them to satisfy a later convention would edit the
record, which is the thing this repository refuses everywhere else.

## Capabilities

None. This constrains how a change is *written*, not what the tool does.

## Impact

Tests only. The check count stays at 13: the new file joins the existing `tests`
partitions rather than naming a check of its own.
