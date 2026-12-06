## ADDED Requirements

### Requirement: A review is never unconfined unless the caller accepts it

A review SHALL refuse to start when the reviewer would run outside a sandbox and the
caller has not explicitly opted out. The absence of a flag SHALL NOT be read as an
opt-out.

#### Scenario: No bubblewrap and no flag

- **WHEN** a review is requested without a sandbox flag and bubblewrap is not on `PATH`
- **THEN** the review is refused before the reviewer is asked
- **AND** the exit code is `3`
- **AND** the reason names bubblewrap and the opt-out flag

#### Scenario: The caller accepts an unconfined review

- **WHEN** a review is requested with the explicit opt-out and bubblewrap is absent
- **THEN** the review proceeds
- **AND** the verdict records that the reviewer was not sandboxed

#### Scenario: Bubblewrap is present

- **WHEN** a review is requested without a sandbox flag and bubblewrap is on `PATH`
- **THEN** the reviewer runs in the sandbox

### Requirement: Doctor reports an unusable sandbox as a failure

Where bubblewrap is expected to be available, `doctor` SHALL report its absence as a
failure rather than a warning, so an install that cannot run a review says so before
one is started.

#### Scenario: Bubblewrap is missing on Linux

- **WHEN** `doctor` runs on Linux and bubblewrap is not on `PATH`
- **THEN** that check fails and `doctor` exits non-zero

#### Scenario: Bubblewrap is missing on a platform without it

- **WHEN** `doctor` runs on a platform where bubblewrap does not exist
- **THEN** the check warns and `doctor` exits zero
