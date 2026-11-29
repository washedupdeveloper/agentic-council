# Tasks

- [x] 1.1 `systems` is `[ "x86_64-linux" ]`.
      Prove: `grep -A 3 'systems = \[' flake.nix`
- [x] 1.2 The guard asserts one platform rather than two.
      Prove: `python3 -m pytest tests/test_governance.py::test_the_gate_runs_x86_64_and_documents_how_to_add_arm -q`
- [x] 1.3 The claim describes the new state, and no claim contradicts it.
      Prove: `./bin/council-verify`
- [x] 1.4 The gate is green.
      Prove: `nix flake check --keep-going`

## Evidence

| Claim | Command | Result |
| --- | --- | --- |
| one declared platform | `pytest tests/test_governance.py -q` | passes |
| every claim holds | `./bin/council-verify` | see the gate row |
| the suite | `python -m pytest -q -p no:cacheprovider` | passes |
