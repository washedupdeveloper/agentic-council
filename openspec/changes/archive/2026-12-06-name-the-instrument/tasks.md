# Tasks

Each task names the command that proves it.

- [x] 1.1 `council.toml` accepts an optional `[reviewer]` table and refuses unknown keys.
      Prove: `PYTHONPATH=src python3 -m unittest tests.test_reviewer_config` → 4 pass
- [x] 1.2 An explicit value wins over the environment.
      Prove: `test_config_value_wins_over_environment`
- [x] 1.3 The direct adapter has no default endpoint; absence names both places to set it.
      Prove: `test_there_is_no_default_endpoint` — the message contains `[reviewer].base_url`
      and does not contain a vendor host
- [x] 2.1 The loaded configuration reaches the adapter, not just the parser.
      Prove: `prepare.py` builds `AgentOptions(model=config.reviewer.model,
      base_url=config.reviewer.base_url)`; the probe resolves
      `https://user.example/v1/chat/completions`
- [x] 2.2 `hermes` still infers its model from the profile.
      Prove: `profile_fingerprint` reads `profiles/<name>/config.yaml` and hashes it; no model
      is required from `[reviewer]`
- [x] 3.1 Docs and changelog state the rule, not the accident.
      Prove: `grep -n "no default endpoint" docs/AGENT-ADAPTERS.md`
- [x] 3.2 The gate is green.
      Prove: `nix run .#gate-ci` → exit 0

## Evidence

| Claim | Command | Result |
| --- | --- | --- |
| No vendor endpoint in source | `grep -rn surplusintelligence src/` | no matches |
| Config reaches the endpoint | probe through `parse` + `config_from_env` | `https://user.example/v1/chat/completions`, `user-chosen-model` |
| Absence is a start failure | `config_from_env({"COUNCIL_DIRECT_API_KEY": "k"})` | `ReviewerMissing` naming `[reviewer].model`, `[reviewer].base_url` |
| Suites pass | `gate-fast` | lint + types + pyright + tests |
| Full gate | `gate-ci` | exit 0 |
