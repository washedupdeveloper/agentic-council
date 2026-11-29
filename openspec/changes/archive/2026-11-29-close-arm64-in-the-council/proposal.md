# Close arm64 in the council

## Why

`flake.nix` declares `x86_64-linux` and `aarch64-linux`, and the second exists only so
the package evaluates for a Raspberry Pi nobody runs. CI gates `x86_64-linux` alone and
always has; `gate.yml` already keeps the arm runner entry commented out.

Darwin was closed in `2026-11-22-close-review-breakpoints` for the same reason — a
platform advertised without a machine behind it. arm64 is the remaining half, and it is
the half the test suite actively pins: `test_the_gate_runs_x86_64_and_documents_how_to_add_arm`
asserts `"aarch64-linux"` appears in `flake.nix`, so the guard encodes the decision that
this change reverses.

## What changes

`systems` becomes `[ "x86_64-linux" ]`, and the test asserts the opposite of what it did:
one declared platform, with the arm runner entry still documented in `gate.yml` as the
edit that would restore it.

Nothing else moves. The CI matrix, the gate job and every check are untouched, because
they were already scoped to one system.

## Re-enabling

Declare the platform in `systems`, then add the matrix entry `gate.yml` already names.
`docs/history/M34.md` records why Darwin was removed; the same reasoning is why arm64
needs a machine behind it before it comes back.
