# Tasks

## 1. The classifier

- [ ] 1.1 `tools/spec_entry.py` takes a git range and prints the changed paths that count
      as behaviour, the change directories in the range, and the trailers found.
- [ ] 1.2 It exits 0 when the rule holds and 1 with the offending commits named when it
      does not; it never touches the network.
- [ ] 1.3 A `--self-test` mode builds a synthetic range in a temporary repository and
      asserts both outcomes, so the check's own failure path is exercised.

## 2. The gate

- [ ] 2.1 A `checks.spec-entry` derivation runs the classifier over the pushed range passed
      as an argument, and is wired into `gate-fast` so a violation fails before the
      expensive tier.
- [ ] 2.2 The CI job passes `github.event.before` and `github.sha`; a first push or a force
      push falls back to the merge base with the default branch, and the fallback is named
      in the output.
- [ ] 2.3 `docs/sdd.md` states the entry rule and the trailer, beside the loop it already
      describes.

## 3. The proof

- [ ] 3.1 A pytest test drives the classifier against three synthetic ranges: code with a
      change (pass), code without one (fail, naming the commit), docs only (pass).
- [ ] 3.2 A negative control proves the test can fail: the same range with the change
      directory removed must flip the verdict.
- [ ] 3.3 The claim `a-code-edit-names-its-change` cites the test, and the registry check
      passes.

## Evidence

| claim | command | result |
|---|---|---|
| the classifier refuses a code edit with no change | `nix develop -c python tools/spec_entry.py --self-test` | to record |
| the check is wired into the fast tier | `nix build .#checks.x86_64-linux.spec-entry` | to record |
| a docs-only range passes | `nix develop -c python -m pytest tests/test_spec_entry.py -q` | to record |
| the rule is documented beside the loop | `grep -n "Skip-Spec" docs/sdd.md` | to record |
