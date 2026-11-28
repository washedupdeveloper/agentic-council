# Spec Delta

## ADDED Requirements

### Requirement: A code edit names the change that carries it

An edit to `src/`, `tools/`, `flake.nix` or `.github/workflows/` MUST be accompanied in the
same pushed range by a change directory under `openspec/changes/`, or by a commit whose
message carries a `Skip-Spec:` trailer with a non-empty reason. The gate MUST refuse a
range that satisfies neither, and MUST name the commit it refused.

#### Scenario: A source edit with a change directory

- **WHEN** a push edits `src/council/verdict.py` and adds `openspec/changes/<name>/`
- **THEN** the check exits 0 and the push proceeds

#### Scenario: A source edit with no change and no trailer

- **WHEN** a push edits `tools/mutation_check.py` and adds no change directory
- **THEN** the check exits non-zero and names the commit that carried the edit

#### Scenario: A documentation-only push

- **WHEN** a push edits only `docs/`, `CHANGELOG.md` or an OpenSpec spec
- **THEN** the check exits 0, because a record does not need a record

#### Scenario: A trailer with a reason

- **WHEN** a push edits `src/` and its commit carries `Skip-Spec: rename a local variable`
- **THEN** the check exits 0 and the reason appears in its output

#### Scenario: A trailer with no reason

- **WHEN** a commit carries `Skip-Spec:` with nothing after the colon
- **THEN** the check exits non-zero, because an unnamed exception is not one
