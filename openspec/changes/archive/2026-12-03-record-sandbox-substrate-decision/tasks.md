# Tasks

- [x] 1.1 Measure the incumbent boundary with this repository's own sandbox module, rather
      than quoting a number from elsewhere.
- [x] 1.2 Record the rejected substrates, what each would cost, and the condition that would
      reopen the question.
- [x] 1.3 State the substrate and its ceiling in `docs/FOUNDATIONS.md` §6.
- [x] 1.4 `nix run .#openspec -- validate record-sandbox-substrate-decision --strict`
- [x] 1.5 `nix flake check` green, and the archive row present if the repo keeps a ledger.

## Evidence

| Claim | Command | Result |
| --- | --- | --- |
| the incumbent costs milliseconds, not seconds | `nix shell nixpkgs#python3 nixpkgs#bubblewrap -c env PYTHONPATH=src python3 /tmp/bench2.py` | `spawns=40 median=5.82ms p90=6.36ms`, `bwrap=bubblewrap-0.12.0` |
| the guest costs seconds | measured on the workstation 2026-12-02, cloud-hypervisor and qemu (`storeOnDisk` on and off) | 6.70 s / 8.2 s / 29.1 s to a service |
| the boundary is a non-claim, not a promise | `grep -n 'security boundary' docs/COMPARISON.md` | `210:- a sandbox is a complete security boundary;` in the non-claims list |
| the refusal policy exists | `grep -n -A6 '^## 6' docs/FOUNDATIONS.md` | "A sandbox requested but unavailable is a start failure." |
| the gate, and the ledger it guards | `nix flake check --keep-going` | exit 0; with the ledger row absent it named the change and failed, so the guard is not vacuous |
