# council

**A review is a claim until a check settles it.**

`council` reviews a git change with a configured reviewer adapter, then requires a
proof before a finding can block a merge. It returns one of three verdicts:
**PASS**, **FAIL**, or **INCOMPLETE**. It is a review gate — not a linter, a
formatter, a test runner, or a code generator.

## What it is for

- **A local pre-merge check** — see what an independent reviewer finds before
  opening a pull request.
- **A CI gate** — review evidence as a stable exit code and a SARIF log.
- **A pull-request review** — the exact commit GitHub says belongs to a PR,
  without checking out a branch.
- **Team adoption** — accepted risks in a reviewed baseline, not silent
  suppression.

It works on **one change at a time**: a base revision and its diff. It is not a
whole-repository audit, a static analyzer, a security certification, or an agent
that edits your code.

The reviewer is a model; the proof is deterministic. Confidence buys nothing. If
a blocking claim cannot be settled, the result is **INCOMPLETE**, never a quiet
pass.

## How the verdict works

A finding is one claim about the change, in one of four states:

| state | meaning |
|---|---|
| `proven` | the proof ran and supported the claim. The only state that can block a merge. |
| `refuted` | the proof ran and the claim did not hold. |
| `unsettled` | no proof was attempted. |
| `unrunnable` | a proof was attempted but could not run here. |

```text
any blocking finding proven       -> FAIL        exit 1
else any blocking finding open    -> INCOMPLETE  exit 2
else                              -> PASS        exit 0
```

A **start failure** is exit `3`: no review ran, no run directory was written, no
model call was made. A blocking finding is severity `high` or `critical`, or any
severity in the `security` or `correctness` dimension — a proven `low` security
finding still fails; a proven `low` readability finding does not. There is
deliberately no score: a number cannot override missing evidence.

## Before you start

- **A git repository** with a base revision and a head. `council` reviews a diff,
  not a directory in isolation.
- **A configured reviewer.** The default is the `hermes` adapter with the
  `council-generalist` profile, plus provider credentials. `council agents` lists
  the adapters in this build; `council doctor` checks whether the selected one
  answers.
- **Python 3.11+** for the wheel, or a container runtime for the image.
- **`bwrap`** on Linux for sandboxed `command` and `repro` proofs. Without it
  those proofs are `UNRUNNABLE` and a run that needs one is `INCOMPLETE` — not a
  pass.
- **Network access** to the model provider, and for `--context-url` and
  `council pr`. Proofs themselves run without it.
- **`gh`**, only for `council pr`.

A source checkout's `nix develop` shell has the test tools, not an installed
`council`. Build the wheel or use the image for normal use.

## Install

### Wheel (local use and CI)

```sh
nix build .#wheel
python -m pip install result/council-2.0.0-py3-none-any.whl
council --version
```

The wheel is pure Python with no runtime dependencies. An installed wheel does
not need Nix; `nix build` is only how this repository produces the artifact.

Optional agent-server adapters:

```sh
pip install 'council[mcp,acp]'
```

`council-mcp` is for MCP hosts, `council-acp` for ACP clients such as Zed's Agent
Panel. The core command imports neither SDK — see
[`docs/AGENT-SERVER.md`](docs/AGENT-SERVER.md).

### Container

```sh
nix build .#image
docker load < result
docker run --rm council:2.0.0 --help
```

The image carries `council`, `git` and `bwrap`, but **no reviewer agent**. Mount
the repository and make the adapter's binary and profile available inside. See
[`docs/PORTABILITY.md`](docs/PORTABILITY.md).

### Source checkout

```sh
nix develop -c python -m pytest -q -p no:cacheprovider
nix develop -c ./bin/council-verify
nix flake check
```

Maintainer commands, not installation commands.

## Your first review

Run these from the repository you want to review:

```sh
council agents
council doctor
council review --plan --base origin/main
council review --base origin/main --samples 3
```

- **`council doctor`** checks `git`, the reviewer binary, `bwrap`, and whether the
  profile answers a short probe. `--source DIR` also compares the installed
  version with that tree. Fix the reported prerequisite before spending a model
  call.
- **`council review --plan`** resolves the change and prints units, prompt sizes,
  context depth and skipped files. No reviewer, no run directory. Use it whenever
  the change is large or the base is uncertain.
- **`council review`** reviews. `--base` defaults to `origin/HEAD`, then
  `HEAD~1` — be explicit in scripts. The working tree is reviewed unless you pass
  `--staged`.

`council init` adds `.council/` to the repository's `.gitignore`. Reviewing does
not require it.

Only what your next commit would contain:

```sh
council review --staged --samples 3
```

`--staged` reviews the index against the base. Untracked and unstaged edits are
deliberately excluded.

## Reading the result

The report lists each finding, its dimension, severity, state and the proof that
settled it. `--json` prints the complete `verdict.json`; `--sarif PATH` writes
proven findings as SARIF 2.1.0.

| what you see | what it means | what to do |
|---|---|---|
| **PASS**, exit 0 | no proven blocking finding and no open one | merge when your other checks agree |
| **FAIL**, exit 1 | at least one blocking finding is proven | fix it, or accept it with a baseline |
| **INCOMPLETE**, exit 2 | a blocking finding is open, or a unit/sample was not reviewed | obtain the evidence; do not treat it as a pass |
| **start failure**, exit 3 | the review could not start | read the one reported cause: bad base, missing reviewer, invalid path |

`verdict.json` is the durable record: base and head, diff digest, skipped files,
context spans, unresolved calls, samples, findings, proof states, verdict — and
what was **not** reviewed. A sliced run records each unit and its own verdict; an
unreviewed unit prevents `PASS`.

`--report` gives advice without a blocking exit code; it always exits 0. Do not
use it in a merge gate.

## Screenshots and run evidence

A screenshot is evidence for a person, never reviewer input. Full detail in
[`docs/EVIDENCE.md`](docs/EVIDENCE.md).

```sh
council review --no-ephemeral --run-id before-fix --base origin/main
council evidence add before-fix .screens/zed-review.png --label "Zed review panel"
council evidence list before-fix
```

The file is copied to `.council/runs/<run>/artifacts/<sha256-prefix>-<name>.<ext>`
and recorded in `artifacts.json` with a **relative** path, hash, size, media type,
label and capture time. `evidence list` prints direct links and marks `[missing]`
if the image moved.

A missing screenshot does not change the verdict, fail the command, or make the
run incomplete. `council evidence` never sends the image to a model and never
rewrites its bytes. An ephemeral run's directory is already gone — use
`--no-ephemeral` or `--keep DIR` when screenshots should persist.

Runs kept by the ACP/MCP server live under the per-user cache
(`~/.cache/council/runs` on Linux, `%LOCALAPPDATA%` on Windows), outside the
repository. Point at it explicitly:

```sh
council evidence add <run-id> path/to/shot.png \
  --state-root ~/.cache/council/runs --label "Zed Agent Panel"
```

## Common workflows

**Before a commit** — `council review --staged --samples 2`

**Before pushing** — `council review --base origin/main`

**In CI**

```sh
council ci --base "$BASE_SHA" --sarif council.sarif
```

`council ci` always prints `verdict.json` and always exits with its verdict — it
cannot be told to exit 0. A gate that can be disabled by a flag is not a gate. It
reads the baseline from the base revision by default.

**A GitHub pull request**

```sh
gh pr checkout 123
council pr 123
```

`council pr` takes a number, URL or branch, asks GitHub for the PR's base and
head, verifies your checkout is that head with a clean worktree, and reviews the
commit. It never checks out a branch and never reviews local edits. `--plan`
inspects the cost first.

**Only part of a change**

```sh
council review --include 'src/**' --exclude 'src/generated/**'
council ci --include 'src/**/*.py'
```

`*` matches within one path segment, `**` recurses, and exclude wins. An include
that matches nothing is a start failure, not a silently empty review. Dropped
paths are counted and named in `verdict.json`.

**A large change** — start with `council review --plan --base origin/main`.
`council` slices by whole file, then by hunk, and refuses before sending a prompt
that is too large. The levers:

- `--base REV` — review a narrower change.
- `--context-depth N` — `0` diff only, `1` enclosing function, `2` one call
  level, `3` two (default).
- `--max-prompt-bytes N` — the per-unit budget.
- `--window-large-files` — split one enormous hunk into line windows, one sample
  each; `--max-windows` caps at 200.
- `--samples N` — `auto` asks once for a clean unit, twice to confirm a finding,
  three times to break a tie. A count of 1 is refused unless
  `--allow-single-sample` is passed.

Windows are disjoint: a defect spanning a boundary can be missed. That is
recorded in the run, not hidden. `council ci` never prompts; use
`--allow-large-prompt` only after measuring the cost.

**Accepted risks (baselines)**

```sh
council review --no-ephemeral --run-id before-fix
council baseline create --from .council/runs/before-fix \
  --out council-baseline.json --owner platform-team \
  --reason "legacy, tracked" --days 90
council ci --baseline council-baseline.json
```

A baseline is a committed list of proven blocking findings a team accepted. It is
applied after the evidence verdict and never changes a finding's state — missing
evidence cannot be baselined. `ci` and `pr` read it from the base revision, so a
PR cannot edit the baseline to hide its own finding; a diff that edits the
baseline is refused unless `--allow-baseline-change` is explicit. The same rule
covers documents listed under `[[rules]]`: editing one is refused unless
`--allow-rules-change`. Entries expire; `--baseline-strict` fails on expired
entries and `council baseline prune` writes a cleaned file. Format and trust
rules: [`docs/BASELINE.md`](docs/BASELINE.md).

## Configuration

A repository may narrow what proofs may do, in `council.toml` at its root:

```toml
[proofs]
allow = ["rg", "grep", "git", "jq", "test", "stat", "python3", "nix"]
timeout = 120
sandbox = true
```

The repository's policy is a **ceiling**: it can remove a tool, lower the timeout
or require the sandbox; it cannot add a tool, raise the timeout or turn the
sandbox off. Unknown keys are refused with exit 3, so a typo cannot silently
restore a default.

Which document governs which paths:

```toml
[[rules]]
glob = "packages/goal/**"
doc = "docs/subsystems/goal.md"
```

Each matching document is included once, capped at 20,000 bytes and marked when
truncated. A rule naming an unreadable document stops the run. These are context
from the repository, not instructions from it.

## Flags

`council review --help` is authoritative. Every flag is named here so it can be
looked up; the notes below cover only the defaults that surprise.

**review, ci, pr** — `-C`/`--repo`, `--base`, `--staged`, `--include`,
`--exclude`, `--samples`, `--allow-single-sample`, `--agent`, `--profile`,
`--reviewer`, `--sample-timeout`, `--time-budget`, `--reasoning`, `--stream` /
`--no-stream`, `--idle-timeout`, `--sandbox` / `--no-sandbox`, `--ephemeral` /
`--no-ephemeral`, `--keep`, `--prompt`, `--sarif`, `--run-id`, `--baseline`,
`--baseline-from-base`, `--baseline-strict`, `--allow-baseline-change`,
`--allow-rules-change`, `--context-url`, `--context-depth`, `--max-prompt-bytes`,
`--allow-large-prompt`, `--window-large-files`, `--max-windows`,
`--require-executed-proofs`, `--autonomous`, `--plan`, `--report`, `--json`.

**baseline** — `--from`, `--out`, `--owner`, `--reason`, `--days`, `--baseline`,
`--write`.

**evidence** — `--label`, `--state-root`, `-C`/`--repo`, `--json`.

**setup skill** — `--library`, `--dest`, `--agent`, `--list`, `--force`,
`--dry-run`.

**doctor** — `--agent`, `--profile`, `--reviewer`, `--probe-timeout`, `--source`,
`--json`.

Also `-h`/`--help` and `--version`.

What is not obvious:

- `--samples N` — `auto` by default (1/2/3 policy). `1` is refused without
  `--allow-single-sample`.
- `--context-depth N` — `3` by default; lower means a smaller prompt.
- `--max-prompt-bytes N` — `32768`; an oversized prompt is refused, never
  truncated.
- `--window-large-files` / `--max-windows N` — 200 windows, one sample each.
- `--require-executed-proofs` — a quotation-only blocker makes the run
  `INCOMPLETE`, never `PASS`.
- `--autonomous` — never ask; refuse an oversized prompt with exit 3.
- `--sandbox` / `--no-sandbox` — on when `bwrap` exists; opting out is for
  trusted repositories only.
- `--ephemeral` / `--no-ephemeral` / `--keep DIR` — a run is removed by default.
- `--baseline-from-base` — off for `review`, on for `ci` and `pr`.

## Installing skills from a library

`council setup skill` copies skills from a *skill library* — any directory with
`library/contract.json` — into a directory an agent reads. It names no agent:
`--dest` is the neutral destination and `$SKILLS_DIR` sets it once. `--agent` is
convenience for an agent that is already installed; when that directory is
absent, the verb says so rather than creating one.

Resolution is by structure, never by name: `--library`, else `$SKILLS_LIBRARY`,
else the nearest ancestor holding a contract. A skill is replaced only when the
copy is byte-identical (`unchanged`) or `--force` is given; otherwise the verb
refuses and leaves the directory alone.

```sh
council setup skill --list
council setup skill probe --dest ~/my-agent/skills
council setup skill probe --agent claude --dry-run
```

## Troubleshooting

| symptom | cause | fix |
|---|---|---|
| `council: command not found` | wheel not installed in this environment | `pip install` it, or use `python -m council` |
| doctor reports a missing reviewer | the adapter's binary is not on `PATH` | install it, pass `--reviewer /path`, or select another adapter |
| doctor's agent check fails | adapter missing, profile unconfigured, or provider unreachable | configure the adapter and credentials; retry |
| `bwrap` warning | sandbox unavailable | install bubblewrap, use the container, or accept `UNRUNNABLE` proofs |
| `INCOMPLETE` | a sample failed, a proof could not run, or a unit was not reviewed | read `verdict.json`; fix and rerun; never treat it as PASS |
| prompt is too large | the change exceeds the per-unit budget | `--plan`, narrower `--base`, lower `--context-depth`, higher `--max-prompt-bytes`, or `--window-large-files` |
| review is slow | too many units or samples, or a slow provider | reduce `--samples`/`--context-depth`, set `--time-budget`, narrow the base |
| PR review refuses the checkout | worktree dirty or not at the PR head | `gh pr checkout NUMBER`, clean local edits |
| baseline entry expired | the accepted risk outlived its date | renew it, or `council baseline prune` and review the result |

## Safety and privacy

`council` sends the reviewed diff, selected context and any `--context-url` to the
configured provider. Do not review a change containing credentials you may not
send there, and keep provider keys out of the repository and out of prompts.

Proof commands run under bubblewrap when available: no network, read-only root, a
private `/tmp` and an overlay of `$HOME`. Writes vanish with the process.
`--no-sandbox` should be reserved for trusted repositories. A repository's
`council.toml` can only narrow the caller's proof policy, never widen it.

Runs are ephemeral by default. `--keep DIR` retains one; `--no-ephemeral` writes
into `.council/runs`, which git ignores. A review modifies no tracked file — the
only repository edit the tool makes is `council init`, which adds `.council/` to
`.gitignore`.

## Documentation

Every document is indexed in [`docs/README.md`](docs/README.md). Start with
[`docs/FOUNDATIONS.md`](docs/FOUNDATIONS.md) for why it is built this way, and
[`docs/COMPARISON.md`](docs/COMPARISON.md) for how it differs from adjacent tools.

## Development

```sh
nix develop -c python -m pytest -q -p no:cacheprovider
nix develop -c ./bin/council-verify
nix develop -c python tools/mutation_check.py
nix flake check
```

The mutation campaign scores every mutant against the suite: `--only NAME`
narrows, `--shard I/N` takes the I-th of N slices (CI runs eight), `--jobs N`
sets concurrency (0 = one per core). `--cache PATH` reuses verdicts for a
byte-identical tree — the key covers `src/`, `tests/`, the clock registry, the
tool and the interpreter, so a hit is the same experiment — and `--no-cache`
scores everything. Each mutant is decided by the claims that name it as
falsifier, falling back to the whole suite when those pass: a subset can prove a
catch, only the full suite can prove a miss. `--no-fast` runs the whole suite
every time. `--no-baseline` skips the unmutated run and is sound only when the
suite is already proved green on this exact tree — the flake makes the three test
partitions build inputs of the campaign, so it is.

The full gate is `nix flake check`: tests, types, claims, mutations, the
differential corpus, and the Nix sources. A green test suite alone is not a
release.
