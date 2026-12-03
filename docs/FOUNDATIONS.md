# Foundations

The seven decisions this tool is built on: the alternative each rejects, what
would make it wrong, and where it lives. §8 lists what this page cannot defend —
read that first if you are deciding whether to trust the tool.

Counts are not restated here: they drift. `claims.toml` is the registry;
`nix flake check` is the state.

## 1. A finding is a claim until a check settles it

**Decision.** Every finding carries a proof from a closed set — `absent`, `present`,
`command`, `repro`, `json`, `diff` — and the tool executes it. State is `PROVEN`
when a proof held, `REFUTED` when one ran and failed, `UNRUNNABLE` when none could
run here, `UNSETTLED` when it was never asked.

**Rejected.** Prose review: the model states a defect, a human decides whether to
believe it. A confident sentence costs nothing to produce, so the output is
dominated by sentences rather than defects.

**Wrong if.** The proof set cannot express most real defects, and the rule becomes
a filter for what is easy to prove: unused imports and `TODO`s pass, race
conditions do not. Live risk — §8.1.

**Where.** `proofs.py` (executors), `domain/adjudication.py:decide`,
`domain/findings.py:State`.

## 2. The verdict is a pure function of states

**Decision.** `judge(findings)` reads states and decides. No threshold, no score,
no clock, no model call. Same findings, same repository, same verdict.

**Rejected.** A weighted score with a cut-off — v1 had one, with curves and a
calibration set. A score lets a bad finding be averaged away by good ones, which
is the one arithmetic a merge decision must not do.

**Wrong if.** Two runs disagree because the *inputs* differ in a way the function
cannot see (model, profile, prompt). "Pure" would then mean "deterministic given a
black box" — hence decision 5.

**Where.** `domain/verdict.py:judge`, `domain/verdict.py:Result`.

## 3. Three outcomes, not two

**Decision.** `PASS` (exit 0), `FAIL` (1), `INCOMPLETE` (2). A blocking finding
whose proof could not run, a sample that returned nothing usable, or a unit the
time budget never reached makes the run `INCOMPLETE`, never `PASS`.

**Rejected.** Boolean pass/fail with a warning list. A boolean forces missing
evidence into one of two lies — "fine" or "broken" — and the distinction is the
difference between a defect to fix and evidence to obtain.

**Wrong if.** `INCOMPLETE` becomes the normal outcome; a check that always says
"could not tell" is a check nobody wires into CI. Mitigated by measurement, not
hope: `council doctor` fails before a run when the machine cannot produce
evidence, and the time budget stops a slow provider converting every run.

**Where.** `domain/verdict.py:Verdict`, `domain/verdict.py:exit_code`,
`domain/adjudication.py:verdict`, `cli.py` exit paths.

## 4. Severity ranks a defect; the tool decides what blocks

**Decision.** `BLOCKING = {high, critical}`; `ALWAYS_BLOCKING = {security,
correctness}` — a proven finding in those dimensions blocks at any severity. The
model may rank a defect; it may not decide a proven security or correctness defect
is mergeable.

**Rejected.** Let the model say whether a finding should block. That imports the
model's judgement into the one place the tool exists to keep it out of.

**Wrong if.** Two ways, both real:

- *Misclassification.* Nothing checks that a `dimension` is apt: a model filing a
  style nit under `correctness` makes it blocking, and the proof cannot help — it
  settles existence, not category. One claim is one finding, labelled with the most
  blocking dimension any sample used (M29), so a merge cannot duplicate or weaken a
  defect; a single mislabelled finding still blocks.
- *Severity inflation by omission.* A model that never writes `low` for a
  correctness finding turns every typo into a gate failure.

Both argue for a counterweight the tool does not have: a per-run count of blocking
findings by dimension, and a baseline that can carry an accepted `low` correctness
finding. `--baseline` exists; an adjudicated "accepted" state does not.

**Where.** `domain/findings.py:BLOCKING`, `:ALWAYS_BLOCKING`, `Finding.blocks`,
`domain/verdict.py:judge`.

## 5. The instrument is part of the evidence

**Decision.** A run records a digest over the reviewer prompt, the profile name,
the profile's configuration bytes, the reasoning level, and the diff's sha256. A
second run against a different model is a different instrument, and says so.

**Rejected.** Record the model name only. The same prompt against the same model at
a different reasoning level is not the same evidence, and a verdict that cannot
tell them apart invites comparing them.

**Wrong if.** The digest covers things that do not change the answer; it becomes
noise that makes every run look unique. The rule: hash what changes the prompt or
the decoding, nothing else. Transport (`stream`/`plain`) is excluded and recorded
separately.

**Where.** `domain/prompt.py:instrument_digest`, `agents/hermes.py:profile_fingerprint`,
`prepare.py`, `verdict.json:digest`, `agent_config_sha256`, `profile_config_sha256`.

The trail per finding: `findings[].evidence` names the sample files whose answers
asserted it. That chain — finding → evidence file → raw answer → prompt → digest —
is why `verdict.json` has no sentence a reader must take on trust (M30).

## 6. Refuse rather than degrade

**Decision.** A prompt over budget is not sent. A file too large for one prompt is
refused unless the caller opts into windows. A rule whose document cannot be read
stops the run. A sandbox requested but unavailable is a start failure. A proof that
cannot run is `UNRUNNABLE`, not "assume fine". A missing reviewer is exit 3 before
any sample.

**Rejected.** Best effort: truncate the prompt, skip the unreadable document, run
unsandboxed, treat a timeout as a pass. Each makes the output cheaper to obtain and
worth less.

**Substrate.** The boundary is `bwrap`, not a virtual machine: a spawn measures 5.82 ms
median over 40 runs, where a `microvm.nix` guest took 6.70 s to reach a service. It is a
provenance boundary — the repository readable, the user's home not — and not a containment
claim; `COMPARISON.md` lists "a sandbox is a complete security boundary" among the
non-claims. A boundary slow enough to be bypassed proves nothing, and the pipeline runs
tens of proofs per review.

**Wrong if.** Refusal is the common case; the tool becomes unusable and people
route around it. So a refusal must name the cost and the way out —
`--max-prompt-bytes`, `--window-large-files`, `--base` — and that is why the
interactive dialogue exists. A refusal that does not say what would work is a bug,
not a stance.

**Where.** `planning.py:PromptTooLarge`, `planning.py:_windowed`,
`planning.py:rules_block`, `cli_parser.py` (`--sandbox`), `repo.py:ReviewError`.

## 7. The tool must be able to fail its own tests

**Decision.** Every claim names a command that decides it, and the ones a mutant
could silently break name a *falsifier*. Mutations of the rules the claims protect
run against a copy of the source, with the requirement that every mutation break at
least one claim and every declared falsifier break its own.

**Rejected.** Coverage. A line can be executed by a test that asserts nothing about
it; a surviving mutation is a rule nobody is checking, which is strictly more
informative than 100% coverage of a decorative suite.

**Wrong if.** The mutations are chosen to be easy — flip `>=` to `>`, never
restructure — and the check measures the mutation author, not the suite. The honest
form is to mutate the rule a claim exists to protect and to add a mutation with
each claim. Both are habits, not gates.

**Where.** `claims.toml`, `docs/CLAIMS.md` (generated), `tools/mutation_check.py`,
`bin/council-verify`.

## 8. What this page cannot defend

Listed because a foundations document that only lists strengths is marketing.

1. **Proof coverage is uneven.** `present`, `absent`, `json`, `diff` are text
   proofs; they establish that a line or a pattern exists, not that the code
   misbehaves. Only `command` and `repro` demonstrate behaviour, and they need a
   runnable command — which on a TypeScript repository means `pnpm`, and on a
   repository with no test runner means nothing. The default still lets a quotation
   block a merge; `--require-executed-proofs` is the strict reading and is not the
   default. Under strict mode a quotation-only blocker is INCOMPLETE, not a silent
   pass.
2. **Context is Python-only.** The context builder parses Python (`ast`,
   `python_files`). On any other language, depth silently collapses to 0: the
   reviewer sees the diff and nothing else. It is recorded in `context_depth`, but
   nothing warns that a run on a TypeScript tree is single-file by construction.
3. **Dimension classification is unchecked, and bounded.** One claim is one
   finding, labelled with the most blocking dimension any sample used, at the
   highest severity (M29), so a merge cannot duplicate or weaken a defect. A single
   mislabelled finding still blocks, and no proof can independently classify a
   defect: the model chooses the category.
4. **The 32 KiB prompt default is one provider's measurement** — a 2.8 KB prompt was
   answered, a 60 KB prompt was not, on one profile on one day. A starting point,
   not a property of models.
5. **The ADR series stopped at M20.** M25–M28 changed the proof set, the unit
   ladder, the prompt contents and the verdict document without a decision record.
   Three are written now (`docs/history/M25.md`, `M26.md`, `M28.md`); the gap is
   named rather than backfilled with fiction.
6. **`verdict.json` has a format number and no schema.** Consumers are told to
   refuse a format they do not know, and there is no published JSON Schema to
   validate against. `docs/VERSIONING.md` is prose.
7. **Ephemeral is the default, and evidence is the product.** A default run removes
   its own run directory, so the artefact that makes a verdict auditable is opt-in
   (`--no-ephemeral`, `--keep`). M19 argues this is right because the verdict is
   what people want; the argument is defensible and it makes audits the exception.
   A third-party reviewer cannot re-examine a run nobody kept.

## 9. What owns what

| Question | Document |
|---|---|
| What does the tool do, and how do I run it? | `README.md` |
| Why is it built this way? | this page |
| What was decided, when, and what did it cost? | `docs/history/M11.md` … `docs/history/M28.md` |
| What does each state mean? | `docs/STATE-MACHINES.md` |
| What is in scope, and what is silently dropped? | `docs/SCOPE.md` |
| What is public and may not change silently? | `docs/VERSIONING.md` |
| What is accepted, and by what evidence? | `docs/BASELINE.md`, `claims.toml` |
| What is true of this machine? | `council doctor`, `docs/PORTABILITY.md` |
| What has been reviewed with it, and what did it find? | `docs/ADOPTION.md`, `fixtures/adoption/` |
