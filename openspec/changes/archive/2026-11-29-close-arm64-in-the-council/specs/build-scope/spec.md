# Platform Scope

## ADDED Requirements

### Requirement: The flake declares only what the gate runs

`systems` SHALL declare exactly the platforms CI gates, so a declared system is one the
gate actually builds rather than an evaluation path nothing exercises.

#### Scenario: One declared platform

- **WHEN** the flake's `systems` is read
- **THEN** it is `[ "x86_64-linux" ]`

#### Scenario: The arm leg stays reachable

- **WHEN** a reader wants the arm leg back
- **THEN** `gate.yml` names the runner entry and `flake.nix` is the one declaration to add
- **AND** no check, job or matrix has to be rewritten
