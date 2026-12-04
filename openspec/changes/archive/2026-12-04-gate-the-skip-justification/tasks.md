# Tasks

- [x] 1.1 A skipped spec must say why
- [x] 1.2 A skipped spec must not ship a delta
- [x] 1.3 The test is partitioned and the gate stays at 13 checks

## Evidence

| task | claim | command | result |
|---|---|---|---|
| 1.1 | the test can fail | `python -m pytest tests/test_skip_specs.py` before the justification existed | `FAILED test_a_skipped_spec_says_why`, naming `gate-the-skip-justification` |
| 1.1 | and passes once the reason is written | same command after | `3 passed` |
| 1.2 | skipping and shipping a delta is refused | `python -m pytest tests/test_skip_specs.py -k delta` | pass; the assertion reads `change/specs/**` |
| 1.3 | an unpartitioned test file is refused | `nix flake check` while the file was untracked | `test partitions must name every test file exactly once (unknown: tests/test_skip_specs.py)` |
| 1.3 | the partition is satisfied and the gate is green | `nix flake check --keep-going` | exit 0, `all checks passed!` |
| 1.3 | the check count is unchanged | `nix eval .#checks.x86_64-linux --apply 'x: builtins.length (builtins.attrNames x)'` | `13` |
