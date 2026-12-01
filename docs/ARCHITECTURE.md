# Architecture: a pure kernel in an effect shell

**Status:** accepted.

## Shape

Three layers, one direction. The kernel holds the review's decisions as pure
functions; orchestration composes them; adapters perform the effects.

```
council.domain.*                     pure: imports nothing from the shell
council.findings, verdict, merge, schema, vocabulary, prompt, changes,
council.context, sarif               pure decisions and renderers
        ^ imports
council.adjudicate, run, request, planning, prepare, sampling, runstore
                                     orchestration; effects through calls
        ^ imports
council.repo, runner, agents, proofs, pr, doctor, config, baseline, paths,
council.sample, sandbox, artifacts, cli, cli_parser, cli_output, version
                                     effect adapters
```

The arrow points from the adapter to the decision. `tests/test_architecture.py`
parses the imports and fails when a kernel module imports an adapter, calls a
known effectful method, or when an effectful module is not named as an adapter.

Every claim this design makes is a row in `claims.toml`, which the gate executes.
There is no second list here: a table in prose drifts, and this one had already
drifted (the same row twice) before it was removed.

## Fail fast, in the domain

| Boundary | Invalid input | Result |
|---|---|---|
| Run id | empty, `.`/`..`, separators, reserved characters, Cc/Cf/Cs/Zl/Zp, overlong | `ValueError` from `domain.run_id.validate_run_id`, before any directory |
| Configuration | malformed TOML, unknown key, wrong type, sandbox disabled by an untrusted repo | `ConfigError` from `domain.config.parse` |
| Adjudication | a different number of outcome groups and findings | `ValueError`, not a silent `zip` |
| Review request | samples < 1, bad depth, negative budget, empty agent/profile/base, bad run id | `ReviewError`, exit 3, no run directory |
| Proof | bad params, missing regular file, unsupported kind | `UNRUNNABLE`, never `REFUTED`, never a traceback |

A **start failure** is exit 3 and has no evidence. `INCOMPLETE` is exit 2: the
review ran, evidence is missing. They are not interchangeable.

## Debts

1. **`proofs.py` mixes execution and semantics.** The `ProofOutcome` value and the
   decision are in the kernel; six executors, file reads and subprocesses remain.
2. **`paths.state_root` is impure on purpose.** The symlink guard runs immediately
   before a write; making it pure would remove the safety property. The pure part
   is the run-id name check.
3. **`adjudicate` has one executor, not a port.** The seam had no caller and was
   removed. A second executor earns it back.
4. **`council.__version__` is a lazy view.** `version.current_version()` resolves
   the installed distribution; importing the package reads no metadata.
5. **`runstore` owns the verdict payload, `run` chooses its inputs.** Open question:
   whether the payload should derive from one `Report` value.
6. **`prepare` reads git/config/prompt/references in one adapter.** Splitting it
   further would create pass-through ports. It is the module to inspect when
   changing what is reviewed.

## Evidence

Grouped by what would break silently. Every name is a test function in `tests/`,
and the doc-citation test fails if one stops existing.

- Kernel purity — `test_a_pure_module_imports_nothing_that_acts`,
  `test_a_pure_module_calls_nothing_that_acts`,
  `test_a_pure_module_does_not_import_an_adapter`,
  `test_every_module_is_either_kernel_or_adapter`,
  `test_every_module_that_acts_is_named_as_an_adapter`.
- Pure decisions — `test_run_id_validation_is_a_pure_decision`,
  `test_config_parse_reads_text_not_a_file`,
  `test_adjudication_is_reproducible_from_outcomes`,
  `test_adjudication_refuses_a_mismatched_outcome_group`,
  `test_sandbox_command_is_built_from_resolved_inputs`,
  `test_sandbox_command_masks_user_homes`.
- Cheap failure first — `test_malformed_config_is_found_before_the_reviewer`,
  `test_a_missing_prompt_is_found_before_a_context_fetch`,
  `test_an_empty_change_is_found_before_a_context_fetch`.
- Inputs validated once — `test_a_boolean_request_number_is_refused`,
  `test_a_symlinked_config_is_refused`.
- Scope is caller-owned, excludes win — `test_a_repository_cannot_set_a_scope`,
  `test_exclude_wins`, `test_filter_names_every_dropped_path`,
  `test_the_cli_scope_reaches_the_reviewer`,
  `test_a_scope_that_removes_everything_is_a_start_failure`,
  `test_plan_names_paths_outside_the_scope`.
- Staged review reads the index — `test_staged_diff_reads_only_the_index`,
  `test_staged_review_records_the_index_source`,
  `test_the_cli_staged_mode_reaches_the_reviewer`.
- A baseline suppresses only proven blockers —
  `test_an_unsettled_finding_cannot_be_suppressed`,
  `test_an_unrunnable_finding_cannot_be_suppressed`,
  `test_a_matching_proven_finding_is_suppressed_after_the_verdict`,
  `test_an_expired_entry_does_not_suppress`,
  `test_a_severity_escalation_is_not_covered_by_an_old_baseline`,
  `test_a_baselined_finding_is_not_a_sarif_alert`.
- A PR cannot edit its own evidence —
  `test_load_at_reads_the_base_revision_not_the_worktree`,
  `test_a_baseline_cannot_be_edited_by_the_diff_it_judges`.
- Rules, profiles, artifacts — `test_a_rule_document_reaches_the_prompt`,
  `test_a_rule_document_that_cannot_be_read_is_a_start_failure`,
  `test_the_fingerprint_names_the_profile_configuration`,
  `test_a_changed_model_changes_the_fingerprint`,
  `test_adding_a_screenshot_writes_a_relative_link`,
  `test_a_deleted_screenshot_is_listed_as_missing_without_failure`,
  `test_a_run_id_cannot_escape_the_state_root`,
  `test_the_package_import_reads_no_metadata`.

## Verification

```sh
nix develop -c python -m pytest -q
nix develop -c mypy src
nix develop -c pyright
nix flake check
nix develop -c ./bin/council-verify --check docs/CLAIMS.md
```

Kernel decisions are tested with literals in `tests/test_domain_kernel.py`.
