# Design: name the review instrument

## Context

Three facts decide this.

1. The identity is `model + endpoint + prompt version`. A default endpoint is invisible to
   that hash, so a review that never named its endpoint is indistinguishable from one that
   named it explicitly. The digest would certify a comparison it cannot support.
2. `council.toml` already carried `[proofs]` and `[rules]`, and the adapter ignored it
   entirely. Configuration existed; the choice did not.
3. Adapters differ in what they can know. `hermes` runs a profile whose `config.yaml` names
   the model, so the model is already decided before the adapter starts. `direct` speaks to
   an OpenAI-compatible endpoint, which has no portable way to report "the model I will use".

## Decision

**No default endpoint. No default model. Infer only where the agent knows.**

- `[reviewer]` in `council.toml`: `agent`, `profile`, `model`, `base_url` — all optional,
  all typed as strings, unknown keys refused.
- Resolution is **explicit value > environment**, so a repository can pin the instrument
  while the environment supplies the secret.
- `direct` requires `model` and `base_url`; absent either, it raises `ReviewerMissing` naming
  `[reviewer].model`, `[reviewer].base_url` and their environment equivalents.
- `hermes` needs neither: the profile's `config.yaml` carries the model, and
  `profile_fingerprint` already hashes it into the identity.
- The API key stays environment-only.

## Rejected

- **Keep the vendor default as a convenience.** It makes the digest lie, and it shipped a
  competitor's endpoint in a tool other people run. A default that is never printed is worse
  than a missing value that is.
- **Discover the model from the endpoint's `/models`.** Not every compatible server has it,
  and of those that do, many list dozens. Choosing one is a guess wearing a lookup's clothes —
  the same defect as the default, one layer down.
- **Require a model for every adapter.** It would break the one path that genuine inference
  serves: a hermes profile already decides its model, and asking again invites drift between
  the profile and the review.

## Falsifier

Revisit the `direct` requirement if a provider adopts a standards-based response that reports
the model actually served (for example a `model` field echoed per completion with a documented
guarantee). At that point the endpoint can be inferred and the model verified, rather than
asserted. Until then, asking is the honest option.

## Consequences

- One more required field for `direct` deployments; a migration note in
  `docs/AGENT-ADAPTERS.md`.
- `council doctor` reports the endpoint and model it resolved, so a wrong instrument is
  visible before a review runs.
- The line ratchet moves 7142 → 7194: the parser and its tests are the cost, and the vendor
  default is gone rather than relocated.
