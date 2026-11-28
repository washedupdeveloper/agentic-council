# Tasks

## 1. The classifier

- [x] 1.1 `tools/spec_entry.py` takes `--range BASE..HEAD` and prints the commits, how many
      touch behaviour, and which change directories cover them.
- [x] 1.2 It exits 0 when the rule holds, 1 naming the uncovered commits, and 3 when the
      range cannot be resolved. A range nobody could read is never a pass.
- [x] 1.3 (dropped) A `--self-test` mode was planned and is not built. The synthetic
      repositories live in `tests/test_spec_entry.py` instead: a runtime self-test would be
      a second code path that can drift from the one the gate runs.

## 2. The gate

- [x] 2.1 (changed after grilling) Not a `nix flake check`. `mkCheck` builds every check
      from a scoped copy with a one-commit snapshot, so a range cannot exist inside the
      sandbox; the rule is a step in the `fast` CI job, before Nix, and it answers in about
      a second.
- [x] 2.2 The job checks out with `fetch-depth: 0`, because a depth-1 clone has no
      `before`. An unresolvable range exits 3 and fails the step.
- [x] 2.3 `docs/sdd.md` states the rule and its trailer beside the loop it already
      describes.

## 3. The proof

- [x] 3.1 `tests/test_spec_entry.py` drives nine synthetic histories: a change directory
      covering a range, a code edit with nothing else, a docs-only range, a trailer with a
      reason, an empty trailer, one trailer in a two-commit bundle, an unresolvable range,
      a test-only edit, and the negative control.
- [x] 3.2 The negative control is `test_the_change_directory_flips_the_verdict`: one
      history, two verdicts, differing only by the change directory.
- [x] 3.3 The claim `a-code-edit-names-its-change` cites the test, and the registry check
      passes.

## Evidence

| claim | command | result |
|---|---|---|
| the classifier refuses a code edit with no change and no reason | `nix develop -c python -m pytest tests/test_spec_entry.py -q` | 9 passed |
| one trailer cannot excuse a bundle | `nix develop -c python -m pytest tests/test_spec_entry.py -q -k bundle` | 1 passed |
| the verdict flips when the change directory is removed | `nix develop -c python -m pytest tests/test_spec_entry.py -q -k flips` | 1 passed |
| an unresolvable range fails closed | `nix develop -c python -m pytest tests/test_spec_entry.py -q -k unresolvable` | 1 passed |
| the step runs before the checks, on the pushed range | `grep -n "a code edit names its change" .github/workflows/gate.yml` | line 55, first step |
| the rule is documented with its trailer | `grep -n "Skip-Spec" docs/sdd.md` | present |
| the claim holds | `nix develop -c ./bin/council-verify` | 268/268 |
