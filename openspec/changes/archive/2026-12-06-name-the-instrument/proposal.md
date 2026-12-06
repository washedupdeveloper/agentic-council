# Proposal: name the review instrument

## Why

The direct adapter shipped `DEFAULT_BASE_URL = "https://api.surplusintelligence.ai/v1"`.
A tool that documents itself as endpoint-agnostic silently reviewed against one vendor's
host, and `council.toml` — the file that exists for exactly this — could not name a model
or an endpoint at all.

The identity hash is model + endpoint + prompt version. A default endpoint therefore makes
two genuinely different deployments hash identically: the instrument digest claims
reproducibility while the thing it digests was never chosen.

## What changes

1. `council.toml` gains an optional `[reviewer]` table: `agent`, `profile`, `model`,
   `base_url`.
2. The direct adapter has no default endpoint and no default model. Both are required, and
   the failure names both places to supply them.
3. An explicit value wins over the environment, so a checked-in file can pin the instrument
   while a shell keeps a personal key.
4. The hermes adapter keeps inferring its model from the profile's `config.yaml`; `[reviewer]`
   only selects and overrides.

## What does not change

The API key stays environment-only. A secret does not belong in a file that is committed
to a repository.
