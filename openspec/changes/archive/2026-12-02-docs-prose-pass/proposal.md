# docs-prose-pass

## Why

`docs/UNTANGLE.md` and `docs/UNTANGLE2.md` are decision logs: 230 lines recording
what was changed, at which commit, and what it cost. `git log` carries the same
content, and the rule this repository adopted for documents — history is not
reference — refuses it in a current page. They are the only two files in the set
that are history end to end, so they are the only two that should not exist.

## What Changes

- Delete `docs/UNTANGLE.md` and `docs/UNTANGLE2.md`.
- Remove their entries from `docs/README.md`, which the index test binds.
- No behaviour change: no CLI flag, exit code, spec or public surface is touched.

## Capabilities

None. `skip_specs: true` — this is a documentation change with no observable
behaviour.

## Impact

Documentation only. 230 fewer lines; the content remains in `git log`.
