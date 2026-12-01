# Refuse an unsandboxed review

## Why

`claims.toml` already asserts *"the sandbox fails rather than running unsandboxed when
bwrap is absent"*, and `the-reviewer-sandbox-defaults-on-when-bwrap-exists` asserts the
reviewer is sandboxed by default. Both are true of the *runner*. Neither is true of the
**CLI**, which is the path a person and a CI job actually take.

Measured on a PATH stripped of bubblewrap:

| invocation | reviewer sandbox | outcome |
| --- | --- | --- |
| `council review` | `False` | **reached the reviewer** |
| `council review --sandbox` | — | refused, exit 3 |
| `council review --no-sandbox` | `False` | reached the reviewer |

An explicit `--sandbox` fails closed. **The absence of any flag does not.** So a host
without bubblewrap — every macOS checkout, a slim container, a CI image that forgot the
package — runs a full agent against the repository with the user's own rights, and the
only trace afterwards is `"reviewer_sandbox": false` in a verdict nobody reads for that.

The claim's text describes the behaviour we require. The code does not implement it. That
is a defect, not a design choice.

## What changes

The resolution distinguishes three states instead of collapsing two of them:

- **unset** — sandbox when bubblewrap is present; **refuse** when it is not.
- **`--sandbox`** — sandbox, or refuse (unchanged).
- **`--no-sandbox`** — run unconfined. This is now the only way to get an unconfined
  review, and it is deliberate.

`council doctor` stops treating a missing bubblewrap as a warning on Linux, where it is
expected to be present: it becomes a failure, so an install that cannot run a review
says so before someone starts one.

## Non-goals

- Forcing a sandbox where bubblewrap cannot exist. macOS has no bubblewrap; `doctor`
  keeps warning there, and `--no-sandbox` remains the documented opt-out.
- Changing the proof sandbox, which already fails closed with `UNRUNNABLE`.
