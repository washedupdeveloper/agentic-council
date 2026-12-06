# direct-reviewer-adapter Specification

## Purpose
A reviewer adapter that answers each sample with one OpenAI-compatible request instead of
booting an agent. Configuration is explicit (`COUNCIL_DIRECT_*`), the key never enters the
identity or the report, and one request per sample keeps the sampling policy honest.

## Requirements

### Requirement: The adapter uses explicit endpoint configuration

The direct adapter SHALL resolve the model and endpoint from `COUNCIL_DIRECT_*` environment variables and SHALL NOT parse another program's profile.

#### Scenario: A review selects the direct adapter

- **WHEN** a review runs with `--agent direct`
- **THEN** the adapter reads `COUNCIL_DIRECT_MODEL` and `COUNCIL_DIRECT_BASE_URL` and sends no request to any other model

### Requirement: One request per sample

The adapter SHALL answer each sample with exactly one provider request and SHALL NOT start an agent process.

#### Scenario: A review has three samples

- **WHEN** a review requests three samples
- **THEN** exactly three provider requests are made and no agent subprocess is started

### Requirement: Failures are distinguishable

The adapter SHALL report missing configuration as `ReviewerMissing` and any other failure as `OSError`.

#### Scenario: The configuration is missing

- **WHEN** the model, the endpoint or the API key is absent
- **THEN** the adapter raises `ReviewerMissing`, names each missing input and where to set
  it, and makes no request

#### Scenario: The provider fails

- **WHEN** the provider returns a non-2xx response, an empty answer or a timeout
- **THEN** the adapter raises `OSError` and the existing retry path records the sample failure

### Requirement: Identity covers the instrument

The adapter SHALL include the model, the base URL, the prompt version and the temperature in its identity hash, and SHALL exclude the API key.

#### Scenario: Two endpoints use different models

- **WHEN** two configurations with different models are used for the same prompt
- **THEN** their identity hashes differ

### Requirement: The adapter does not use tools

The adapter SHALL send only the review prompt and SHALL NOT read or write repository files.

#### Scenario: A review runs

- **WHEN** the adapter answers a sample
- **THEN** it returns the provider's raw text and leaves the repository unchanged

### Requirement: No default endpoint

The adapter SHALL NOT name an endpoint or a model on the caller's behalf. Both MUST come
from `[reviewer]` in `council.toml` or the environment, and an explicit value MUST win over
the environment. A vendor default is unrepresentable in the identity, which hashes model and
endpoint: a review that never chose its instrument cannot be compared with one that did.

#### Scenario: A vendor is never assumed

- **WHEN** no endpoint is configured anywhere
- **THEN** the review is a start failure whose message names `[reviewer].base_url` and
  `COUNCIL_DIRECT_BASE_URL`, and no host is contacted

#### Scenario: The file names the instrument

- **WHEN** `council.toml` carries `[reviewer].model` and `[reviewer].base_url`
- **THEN** the request goes to that endpoint with that model, and the identity reflects both
