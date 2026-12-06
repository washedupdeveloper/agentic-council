# Documents

Every document in this repository, what it is for, and which record decides what.
A file that is not linked from here is an orphan, and `tests/test_docs_index.py`
fails the gate when one exists.

## Start here

| document | what it is |
|---|---|
| [`../README.md`](../README.md) | the tool: the rule, the commands, the flags, the exit codes |
| [`../AGENTS.md`](../AGENTS.md) | the working contract: OpenSpec communication and weekly dependency maintenance |
| [`FOUNDATIONS.md`](FOUNDATIONS.md) | the seven decisions the tool rests on, each with its rejected alternative and what would make it wrong |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | the module map, the dependency rule, the run pipeline, the remaining debt |
| [`STATE-MACHINES.md`](STATE-MACHINES.md) | every state the CLI and the run engine can occupy, the invariants, the exit codes |
| [`../GLOSSARY.md`](../GLOSSARY.md) | the vocabulary, fixed: finding, proof, unit, window, sample, verdict, digest |
| [`CLAIMS.md`](CLAIMS.md) | generated: every claim this project makes and the command that would falsify it |
| [`VERIFICATION.md`](VERIFICATION.md) | the verification milestone: what must be proven, how, and what is proven so far |

## Reference

| document | what it is |
|---|---|
| [`SCOPE.md`](SCOPE.md) | what a review looks at, and that only the caller can change it |
| [`PORTABILITY.md`](PORTABILITY.md) | ephemeral execution beyond NixOS, host by host |
| [`SHELLS.md`](SHELLS.md) | bash, fish and PowerShell: how to invoke the scripts, and the shell a predicate runs under |
| [`BASELINE.md`](BASELINE.md) | accepting a proven blocking finding without hiding the evidence |
| [`VERSIONING.md`](VERSIONING.md) | the public surface, the semantic-version policy, the release procedure |
| [`COMPARISON.md`](COMPARISON.md) | how council differs from coding agents, harnesses, workspaces and PR review tools, with dated sources |
| [`FEATURES.md`](FEATURES.md) | scope decisions for features borrowed from adjacent systems: what was adopted, deferred or rejected |
| [`AGENT-SERVER.md`](AGENT-SERVER.md) | install and configure the optional ACP and MCP adapters, with Zed, VS Code and OpenCode examples |
| [`EVIDENCE.md`](EVIDENCE.md) | local screenshots under a kept run: links, hashes, gitignored storage and missing files |
| [`AGENT-ADAPTERS.md`](AGENT-ADAPTERS.md) | add a reviewer agent adapter; the Hermes reference implementation and the protocol |
| [`../skills/council/SKILL.md`](../skills/council/SKILL.md) | the skill an agent follows: how to run a review, read the verdict, and what not to do |
| [`../src/council/prompts/reviewer.md`](../src/council/prompts/reviewer.md) | the reviewer prompt: what the model is asked, the six proof kinds, and the shape of the answer it must return |
| [`../CHANGELOG.md`](../CHANGELOG.md) | what changed, by release |
| [`ADOPTION.md`](ADOPTION.md) | the `pypa/sampleproject` adoption run: the evidence that the tool works on a repository that is not this one |
| [`UPSTREAM.md`](UPSTREAM.md) | defects in dependencies that the gate routes around: what we do instead, the measurements, and when to re-check |
| [`PERF.md`](PERF.md) | what the gate costs and why: the measured shape of the campaign, what moved, and what was measured and rejected |
| [`sdd.md`](sdd.md) | how a change is authored: the loop, what the gate enforces, and the testing contract that makes a spec real |

## Decision records

Decisions are recorded where they were made, in two eras. Every row below answers "what
was decided" with one line and links the reasoning it came from.

- **From 2026-11-20**, a change directory under `openspec/changes/`, with `design.md`
  written before the code, validated with the change and archived with its evidence.
- **Before that**, the milestone records in [`history/`](history/), which predate the
  container and are the only record of that period.

Both are indexed below. The milestone series has gaps — `M21`–`M24` and `M27` have no
record — and this page does not invent one after the fact.

## Decisions, by change

Every behaviour change is a directory under `openspec/changes/`, and its reasoning is the
`design.md` inside it — written before the code, validated with the change, archived with it.
This table is the index: one row per archived change, and the decision it settled.

| date | change | what was decided |
|---|---|---|
| 2026-11-20 | [`merge-development-branches`](../openspec/changes/archive/2026-11-20-merge-development-branches/design.md) | Linear history on `v2`; three feature branches confirmed ancestors, not merged |
| 2026-11-20 | [`openspec-communication-and-deps`](../openspec/changes/archive/2026-11-20-openspec-communication-and-deps/design.md) | OpenSpec is the durable artifact container; the review engine is not a document |
| 2026-11-22 | [`close-milestone-residuals`](../openspec/changes/archive/2026-11-22-close-milestone-residuals/design.md) | Fail closed where evidence is missing, rather than pass on a partial proof |
| 2026-11-22 | [`close-review-breakpoints`](../openspec/changes/archive/2026-11-22-close-review-breakpoints/design.md) | One reviewer call per sample; a breakpoint is a refusal, never a silent retry |
| 2026-11-22 | [`model-routing-selector`](../openspec/changes/archive/2026-11-22-model-routing-selector/design.md) | Route on price against a stated floor, and record the profile in the digest |
| 2026-11-26 | [`fix-council-review-findings`](../openspec/changes/archive/2026-11-26-fix-council-review-findings/design.md) | A finding is only blocking when its proof was executed, not quoted |
| 2026-11-26 | [`scope-the-gate-to-one-architecture`](../openspec/changes/archive/2026-11-26-scope-the-gate-to-one-architecture/design.md) | Gate `x86_64-linux`; `aarch64-linux` stays declared, and re-enabling is one word |
| 2026-11-26 | [`scope-the-gate-to-what-it-reads`](../openspec/changes/archive/2026-11-26-scope-the-gate-to-what-it-reads/design.md) | Scope each check to the files it reads, so an unrelated edit rebuilds nothing |
| 2026-11-28 | [`gate-the-spec-entry`](../openspec/changes/archive/2026-11-28-gate-the-spec-entry/design.md) | A code edit names the change that carries it; a trailer excuses its own commit, never a bundle |
| 2026-11-29 | [`refuse-an-unsandboxed-review`](../openspec/changes/archive/2026-11-29-refuse-an-unsandboxed-review/design.md) | An unconfined review is requested, never inherited; the absence of a flag is not an opt-out |
| 2026-11-29 | [`close-arm64-in-the-council`](../openspec/changes/archive/2026-11-29-close-arm64-in-the-council/design.md) | Declare only the platform the gate runs; arm64 and Darwin are closed, not pending |
| 2026-12-02 | [`2026-12-02-docs-prose-pass`](../openspec/changes/archive/2026-12-02-docs-prose-pass/design.md) | History-only pages are deleted, not compressed; a shorter account of a past tree is still a past tree |
| 2026-12-02 | [`2026-12-02-docs-comparison-scope`](../openspec/changes/archive/2026-12-02-docs-comparison-scope/design.md) | A comparison compares; it points at the contract rather than restating it a third time |
| 2026-12-04 | [`2026-12-04-gate-the-skip-justification`](../openspec/changes/archive/2026-12-04-gate-the-skip-justification/design.md) | A flag that turns off a requirement must state why, and an open change is where that is checked |
| 2026-12-03 | [`record-sandbox-substrate-decision`](../openspec/changes/archive/2026-12-03-record-sandbox-substrate-decision/design.md) | A 5.82 ms bwrap spawn stays; a microVM boots in seconds and would be bypassed |
| 2026-12-06 | [`2026-12-06-name-the-instrument`](../openspec/changes/archive/2026-12-06-name-the-instrument/design.md) | No default endpoint and no default model: the identity hashes both, so a default would certify a comparison it cannot support |

An open change is not listed here; it is in `openspec/changes/`. A decision that outlives
its change and has no change to live in belongs in a short ADR instead, which this
repository does not yet need.

## Before the container

Milestones M11–M36 predate `openspec/`. They are kept in [`history/`](history/) because
they are the only record of that period, and they are indexed here rather than in the
documents table so that one row answers "what was decided" for every era.

| # | record | what was decided |
|---|---|---|
| 11 | [`M11.md`](history/M11.md) | A verdict derived from evidence states, not a score, with a parity corpus against 1.9.0 |
| 12 | [`M12.md`](history/M12.md) | Slice by file, then by hunk, and refuse rather than truncate |
| 13 | [`M13.md`](history/M13.md) | A run ends at a deadline a person chose, and says when it ran out |
| 14 | [`M14.md`](history/M14.md) | Installable where the user is: wheel, image, action, and a real external repo |
| 15 | [`M15.md`](history/M15.md) | A silent reviewer costs the idle timeout, never the sample |
| 16 | [`M16.md`](history/M16.md) | The launch surface: install, version, types, config, CI output, licence |
| 17 | [`M17.md`](history/M17.md) | Two doors, one review: a pull request, and a plan that names the units |
| 18 | [`M18.md`](history/M18.md) | Sandboxed: a review leaves nothing on the host it did not choose to leave |
| 19 | [`M19.md`](history/M19.md) | Ephemeral by default; keeping a run is an explicit act |
| 20 | [`M20.md`](history/M20.md) | A bad request fails before the expensive part |
| 25 | [`M25.md`](history/M25.md) | Evidence must be able to fail: three defects found by reviewing another repository |
| 26 | [`M26.md`](history/M26.md) | Line windows as the third rung, so a large file is split rather than refused |
| 28 | [`M28.md`](history/M28.md) | Rules, proof strength and publication, taken from reviewing a real target |
| 29 | [`M29.md`](history/M29.md) | One place is one finding: the location is the merge key, not the dimension |
| 30 | [`M30.md`](history/M30.md) | Nothing is assumed: every assertion carries its source |
| 31 | [`M31.md`](history/M31.md) | A pull request target may be a number, a URL or a branch |
| 32 | [`M32.md`](history/M32.md) | Expose the gate over ACP and MCP without changing the core |
| 33 | [`M33.md`](history/M33.md) | One reviewer seam, with Hermes as the reference adapter |
| 34 | [`M34.md`](history/M34.md) | Verdict on the review breakpoints: claim merge, two-clean sampling, strict proof |
| 35 | [`M35.md`](history/M35.md) | Verdict on the residual breakpoints: both systems, doctor, sample opt-in, selector |
| 36 | [`M36.md`](history/M36.md) | Verdict on the Astra findings: action manifest, proof causes, rule trust, sandbox |

## Retired

Two documents were removed rather than left to drift. Both are in the history
(`git log --diff-filter=D -- docs/GRILL.md HANDOFF.md`):

- `GRILL.md` — an opinion page measured at `18b7043`. Its five points were audited
  and closed in `M29` and `M30`; keeping it meant keeping a second, stale account
  of the same tree.
- `HANDOFF.md` — a "verified state" note. It said 203 claims when the registry
  held 211, which is exactly the drift this repository refuses everywhere else.
  The state is not a document; it is `nix flake check`.

## What belongs in a doc

A page earns its place by being **specific and checkable**: which file, which
command, which failure. Three things are refused.

- **History.** "It was false", "fixed (M20)", "the earlier claim" — `git log` is
  the record. `STATE-MACHINES.md` carried 156 such lines across thirteen blocks.
- **Restated counts.** A number in prose is a moving piece nobody maintains; the
  four in `FOUNDATIONS.md` had drifted. `claims.toml` is the registry, and
  `nix flake check` is the state.
- **A second copy of a registry.** `ARCHITECTURE.md` listed thirty claims that
  `claims.toml` already executes, and the same row twice.

The exception is a **gotcha**: the thing that costs a day if it is unstated. Those
are kept at whatever length they need.

## How this page stays true

`tests/test_docs_index.py` checks both directions: every Markdown file outside
`fixtures/` is linked from this page, and every link on it resolves. Adding a
document without indexing it fails the gate, and so does deleting one and leaving
the link behind.
