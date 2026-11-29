# Design

## D1. The guard had to flip, not be deleted

`test_the_gate_runs_x86_64_and_documents_how_to_add_arm` asserted
`'"aarch64-linux"' in flake`. Deleting the assertion would leave the file unguarded;
inverting it keeps a guard on the same fact — the declaration and the gate must agree on
how many platforms exist. The test name stays, so `docs/M*.md` acceptance rows that cite
the node id keep resolving.

## D2. Only the declaration moves

CI already gated one system, and every check was already scoped to it. The change is
therefore one line in `flake.nix` plus the comment that explains it, which is the cheapest
possible version of "declare only what you run".

## D3. The arm runner entry stays

`gate.yml` keeps the commented `ubuntu-24.04-arm` entry. It is the whole recipe for
restoring the leg, and deleting it would make re-enabling an archaeology exercise — the
same reason phoenix keeps its matrix of one.
