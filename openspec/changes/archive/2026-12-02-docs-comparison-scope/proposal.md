# docs-comparison-scope

## Why

`docs/COMPARISON.md` is 407 lines, and the first 155 of them do not compare
anything: they restate what `council` is, what it aims at, how its nine-step
pipeline works and what it does not do. Every one of those facts is already in
`README.md` and `FOUNDATIONS.md`, including the verdict table, which appeared for
the third time. A comparison page that spends 38% of its length describing its
own subject is not comparing.

The same section carried a restated count — "the registry held 234 claims, with
64 mutations" — which the registry says is 269.

## What Changes

- Replace the four restatement sections with one short orientation that points at
  `README.md` and `FOUNDATIONS.md` for the contract.
- Remove the stale claim and mutation counts; the registry is `claims.toml` and
  the campaign is `tools/mutation_check.py`.
- Correct the PR-Agent source: `qodo-ai/pr-agent` now resolves to
  `The-PR-Agent/pr-agent`, and its README says it is not the Qodo free tier.

Everything that *is* comparison survives untouched: the comparison set, the
at-a-glance table, the six per-system sections with their `[S#]` citations,
"Choosing between them", "What council does not claim", the sources and the
maintenance rule.

## Capabilities

None. `skip_specs: true` — documentation only.

## Impact

Documentation. No CLI flag, exit code, spec or public surface changes.
