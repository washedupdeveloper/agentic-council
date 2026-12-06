# How council compares

**What this document is.** A comparison between `council` and adjacent
agentic coding/review systems. It explains the problem `council` targets, the
mechanism it uses, and where its documented behaviour differs from the
documented behaviour of the other systems here.

**What this document is not.** A benchmark, a product ranking, or a claim that
one system is better than another. It does not assess model quality, pricing,
latency, security, or real-world defect rates. Those are not measured here.

**Evidence rule.** Statements about another system are limited to what its
official documentation says. When the reviewed documentation does not define a
behaviour, this page says **“the reviewed documentation does not describe …”**
rather than inferring that the behaviour is impossible. The source list and
access date are at the end.

## What council is, in one paragraph

`council` reviews a git diff, settles each finding with an executed proof, and
returns `PASS`, `FAIL` or `INCOMPLETE` with an exit code. It does not write code,
host a PR conversation, or run an open-ended agent task. The contract — proof
kinds, finding states, the blocking rule, the exit codes — is in
[`README.md`](../README.md) and [`FOUNDATIONS.md`](FOUNDATIONS.md); it is not
restated here, because a comparison is about the other systems.

## The comparison set

The named systems are not all direct substitutes. They fall into three groups:

- **Agent harnesses and coding agents:** DeepSeek Harness (DSH), OpenCode.
- **An agent control surface:** T3 Code.
- **A self-hosted AI workspace:** Odysseus.
- **Dedicated pull-request review tools:** CodeRabbit and PR-Agent, included
  because they are closer to `council`’s review job than the harnesses are.

The comparison asks what each system’s documentation says it is for, how it
handles a change, and whether it documents an evidence-based review decision.
It does not claim that a system cannot do something merely because its
documentation does not mention it.

## At a glance

| System | Documented category | Primary job in its docs | Changes code? | Documented review decision | License |
|---|---|---|---|---|---|
| **council** | Review gate | Review a git diff and return PASS/FAIL/INCOMPLETE | No | Closed proof kinds, four finding states, blocking rule, exit codes | MIT |
| **DeepSeek Harness** | Agent harness | Run coding, everyday, research and background tasks through plugins and tools | Through its coding agent/tools | Not documented as an evidence-state merge gate | MIT |
| **T3 Code** | Agent control surface | Control external coding agents from desktop, web and mobile; inspect diffs and manage source control | Through the agents it controls | Review UI and permission modes; no proof-state gate documented | MIT |
| **OpenCode** | Coding agent | Build, plan and explore code in a terminal, desktop or web app | Yes, through its build agent | Custom reviewer agents are documented; no proof-state gate documented | MIT |
| **Odysseus** | Self-hosted AI workspace | Chat, agents, research, documents, email, notes and local-model workflows | Agents can use files, shell and tools | No review gate documented | AGPL-3.0-or-later |
| **CodeRabbit** | AI PR review | Automated pull-request reviews, issue context and one-click fixes | Can generate/apply fixes | AI review comments and analysis; no proof-state gate documented | Not stated in reviewed docs |
| **PR-Agent** | Open-source PR reviewer | `/review`, `/describe`, `/ask` and `/improve` on pull requests | Suggests changes; does not document direct edits | LLM review feedback; no proof-state gate documented | MIT |

## DeepSeek Harness (DSH)

**Documented role.** DSH is “an open-source agent harness” built on an
“everything-is-a-plugin” architecture. Its product page describes coding,
everyday work, research, background tasks and plugins; it runs as a desktop app
or web UI. The README labels it a developer preview with compatibility-breaking
changes. [S1][S2]

**Where it overlaps with council.** Both put a model in front of repository
work, and both expose tool execution and extensibility. DSH is broader: its
documented job is to run agent tasks, including coding work, not to return a
merge verdict on a diff.

**Where it differs.** DSH is an execution environment. Its documentation
describes an agent that can explore repositories, fix bugs, build features and
run tests; it does not document a closed proof vocabulary, four evidence
states, a blocking rule or PASS/FAIL/INCOMPLETE exit semantics. The reviewed
docs describe review-adjacent work as agent tasks; they do not define a
built-in evidence gate. [S1][S2]

**What the reviewed docs do not establish.** They do not define an evidence
ledger, accepted-risk baseline, reviewer-profile digest, or a deterministic
proof executor as a review gate.

## T3 Code

**Documented role.** T3 Code calls itself an “agent harness control surface.”
It controls coding agents already installed on your machine — the README names
Claude Code, Codex, Cursor, Grok Build, OpenCode and Google Antigravity — and
provides desktop, web and mobile clients. It is MIT-licensed and explicitly
early (“expect bugs”). [S3]

**Where it overlaps with council.** Both deal with a git change and both care
about review. T3’s source-control documentation describes reviewing a turn’s
changed files and diff, reviewing commits, and committing, pushing and opening
a pull request. Its permission modes control when an agent may run commands or
edit files. [S3][S4]

**Where it differs.** T3 is a control surface over other agents, not a reviewer
with its own evidence model. Its documented review surface is a human diff and
commit view plus provider-specific permission/approval behaviour. The reviewed
docs do not define finding states, proof execution, a blocking rule, a proof
vocabulary, or a merge exit code. [S3][S4]

**What the reviewed docs do not establish.** They do not define a
repository-independent proof vocabulary, a review baseline, or an auditable
instrument digest. The provider’s own “auto” review is a permission mechanism,
not the same decision as a proof-backed merge verdict.

## OpenCode

**Documented role.** OpenCode is “an open source coding agent” available as a
terminal interface, desktop app and web app. It supports many model providers,
ships a full-access `build` agent and a read-only `plan` agent, and documents
custom agents, subagents, plugins and MCP servers. It is MIT-licensed. [S5][S6]

**Where it overlaps with council.** OpenCode’s documentation includes a
read-only reviewer subagent example: a custom agent with edit and shell
permissions denied, asked to “review the current changes” and list findings
with file and line references. That is the closest documented overlap with a
review workflow. [S6]

**Where it differs.** The reviewer is a configured agent with a prompt and
permission rules. OpenCode does not document a closed proof set, deterministic
proof execution, four finding states, a blocking rule or a PASS/FAIL/INCOMPLETE
gate. Its primary job is to write, understand and modify code; review is a
custom agent pattern inside that coding environment. [S5][S6]

**What the reviewed docs do not establish.** They do not define an evidence
ledger, accepted-risk baseline, instrument digest, or a review-specific CI exit
contract.

## Odysseus

**Documented role.** Odysseus is a “self-hosted AI workspace for chat, agents,
research, documents, email, notes, calendar, and local model workflows.” Its
documented features include local/API models, tools, MCP, files, shell, skills
and memory. It is AGPL-3.0-or-later and is deployed with Docker Compose. [S7][S8]

**Where it overlaps with council.** Both can put model-driven tools in front of
repository files and shell commands, and both care about self-hosting and
private operation. Odysseus is much broader: it is a workspace for many kinds
of work, not a repository review gate.

**Where it differs.** Odysseus’s documented features are chat, agents,
research, documents, email, notes, tasks and calendar. The reviewed
documentation does not describe a proof-based code-review verdict, a review
baseline, or a merge gate. It is an environment in which an agent might perform
a review as one task among many, not a review-specific decision system. [S7][S8]

**What the reviewed docs do not establish.** They do not define finding
states, a closed proof vocabulary, a blocking rule, or a review-specific exit
code.

## Dedicated pull-request review tools

These are closer to `council`’s job than the harnesses, but their documented
model is still different.

### CodeRabbit

CodeRabbit’s documentation describes automated AI review of pull requests,
using repository context, issue links, review comments and one-click fixes. It
also documents IDE and CLI entry points. The reviewed pages do not describe a
closed proof vocabulary, evidence states, or a proof-backed merge verdict; they
describe AI review feedback and suggested or applied changes. [S9]

**Difference from council.** CodeRabbit is a review product with a
conversational PR workflow and fix generation. `council` is a self-hosted CLI
gate whose central object is a finding with a proof state; it does not generate
fixes or host a PR conversation.

### PR-Agent

PR-Agent describes itself as an open-source, AI-powered code review agent and a
community-maintained legacy project of Qodo. Its documented commands include
`/review` for feedback, `/describe` for PR descriptions and `/improve` for code
suggestions, across GitHub, GitLab, Bitbucket, Azure DevOps and Gitea. It is
MIT-licensed. [S10][S11]

**Difference from council.** PR-Agent’s documented review output is LLM
feedback and suggestions. The reviewed documentation does not define a closed
proof set or evidence-state verdict. `council` does not describe itself as a PR
comment bot; it returns a local/CI verdict and an evidence document.

## Choosing between them

This section is an **assessment**, not a claim from the vendors’ documentation.

- **Choose `council`** when the question is “may this change merge?” and the
  answer must name the evidence, distinguish a defect from missing evidence,
  and produce a stable exit code in CI.
- **Choose DSH or OpenCode** when the question is “perform the work”: explore a
  repository, write a change, run tests, or build a feature. They are coding
  agents/harnesses; review is a task you can ask them to perform.
- **Choose T3 Code** when you already use several coding agents and want one
  remote/desktop/mobile control surface with diff review and permission
  handling.
- **Choose Odysseus** when you want a self-hosted workspace for chat, research,
  documents and agents, not a narrow merge gate.
- **Choose CodeRabbit or PR-Agent** when you want review comments and fix
  suggestions inside a pull-request workflow, rather than a local proof-backed
  gate.

None of these choices is exclusive. A coding agent can produce a change and
`council` can review that change as a separate step; that is a workflow
composition, not a documented integration between the products.

## What council does not claim

`council` does not claim that:

- every defect can be expressed as one of its proof kinds;
- a `PASS` proves the absence of defects;
- a model review is deterministic;
- a proof command is safe merely because it is allowlisted;
- a sandbox is a complete security boundary;
- a baseline makes a defect acceptable outside the team that accepted it;
- a green review replaces tests, static analysis, or human judgement.

The detailed contract is in [`FOUNDATIONS.md`](FOUNDATIONS.md),
[`ARCHITECTURE.md`](ARCHITECTURE.md) and the generated [`CLAIMS.md`](CLAIMS.md).

## Sources

All sources were accessed **2026-11-17**. The facts above are limited to these
pages.

- **[S1]** DeepSeek Harness README:
  <https://github.com/deepseek-ai/deepseek-harness>
- **[S2]** DeepSeek Harness product page:
  <https://www.deepseek.com/harness/en/>
- **[S3]** T3 Code README:
  <https://github.com/pingdotgg/t3code>
- **[S4]** T3 Code source-control documentation:
  <https://github.com/pingdotgg/t3code/blob/main/docs/user/source-control.md>;
  permission modes:
  <https://github.com/pingdotgg/t3code/blob/main/docs/user/permission-modes.md>
- **[S5]** OpenCode introduction:
  <https://opencode.ai/docs/>
- **[S6]** OpenCode agents documentation:
  <https://opencode.ai/docs/agents/>
- **[S7]** Odysseus README:
  <https://github.com/odysseus-dev/odysseus>
- **[S8]** Odysseus license:
  <https://github.com/odysseus-dev/odysseus/blob/dev/LICENSE>
- **[S9]** CodeRabbit pull-request review documentation:
  <https://docs.coderabbit.ai/overview/pull-request-review>
- **[S10]** PR-Agent README — `qodo-ai/pr-agent` now resolves to
  `The-PR-Agent/pr-agent`, whose README states the project is not the Qodo
  free tier: <https://github.com/qodo-ai/pr-agent>
- **[S11]** PR-Agent license:
  <https://github.com/qodo-ai/pr-agent/blob/main/LICENSE>

License facts were verified from each project’s `LICENSE` file. CodeRabbit’s
reviewed documentation did not state a source license, so no license is
asserted here.

## Keeping this document true

This is a dated comparison, not a permanent description of another project.
Vendor documentation changes. When a cited page changes, update the claim or
remove it; do not strengthen a claim beyond what the new source says. The
repository’s docs index test requires this page to stay linked from
[`README.md`](README.md).
