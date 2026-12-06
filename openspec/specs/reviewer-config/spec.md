# reviewer-config Specification

## Purpose

How a review names its instrument: an optional `[reviewer]` section in `council.toml`, the
adapters it selects, and the rule that an explicit value wins over the environment. Nothing
here invents a model or an endpoint — a review that does not say what it used cannot be
reproduced.

## Requirements

### Requirement: The reviewer section is optional and typed

`council.toml` MAY carry a `[reviewer]` table with `agent`, `profile`, `model` and
`base_url`. Every key is optional; every value MUST be a string; an unknown key MUST be a
configuration error.

#### Scenario: A repository pins its instrument

- **WHEN** `council.toml` contains `[reviewer]` with `model` and `base_url`
- **THEN** the loaded `Config` carries both, and the review resolves them without any
  environment variable for the endpoint or the model

#### Scenario: A typo does not become a silent default

- **WHEN** `[reviewer]` contains a key the tool does not know
- **THEN** loading raises `ConfigError` naming the key

#### Scenario: An absent section changes nothing

- **WHEN** `council.toml` has no `[reviewer]` table
- **THEN** the configuration is the same as an empty section, and each adapter falls back to
  its own inference

### Requirement: An explicit value wins over the environment

Resolution order for `model` and `base_url` MUST be: the `[reviewer]` value, then the
environment (`COUNCIL_DIRECT_MODEL`, `COUNCIL_DIRECT_BASE_URL`), then the adapter's own
inference. The API key MUST stay environment-only and MUST NOT be read from the file.

#### Scenario: A checked-in instrument with a private key

- **WHEN** `council.toml` names a model and an endpoint, and the environment carries only
  `COUNCIL_DIRECT_API_KEY`
- **THEN** the review uses the file's model and endpoint and the environment's key

#### Scenario: The environment overrides nothing that is explicit

- **WHEN** both the file and the environment name a model
- **THEN** the file's value is used

### Requirement: Inference only where the agent knows

An adapter whose agent already decides its model MUST NOT be asked for one. The `hermes`
adapter infers from the profile's `config.yaml` and hashes that file into its identity; a
`[reviewer].model` there is an override, not a requirement.

#### Scenario: A hermes profile decides its own model

- **WHEN** `--agent hermes` runs with no `[reviewer].model`
- **THEN** the review proceeds and the identity reflects the profile's configuration

#### Scenario: A direct endpoint refuses to guess

- **WHEN** `--agent direct` runs with no model or endpoint in the file or the environment
- **THEN** the adapter raises `ReviewerMissing` naming `[reviewer].model` and
  `[reviewer].base_url`, and no request is made
