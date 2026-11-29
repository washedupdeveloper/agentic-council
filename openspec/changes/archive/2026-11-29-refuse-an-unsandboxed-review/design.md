# Design

## D1. `None` is a state, not a missing value

`--sandbox` is `BooleanOptionalAction` with `default=None`, so argparse already
distinguishes three things: `None` (no flag), `True` (`--sandbox`), `False`
(`--no-sandbox`). The bug was that `_review` collapsed the first into a *decision*
before consulting the host:

```python
sandbox = args.sandbox
if sandbox is None:
    sandbox = shutil.which("bwrap") is not None   # False when bwrap is missing
```

`False` then meant both "the caller accepted an unconfined review" and "this host
cannot sandbox one". The second is not acceptance, and nothing downstream could tell
them apart — the reviewer ran in both cases.

The resolution keeps `None` until the host has been consulted, and refuses only in the
branch where the answer was "no bubblewrap" *and* no opt-out was given. `--no-sandbox`
short-circuits before that check, so it stays the one deliberate way in.

Rejected:

- **Warn and continue.** A warning is not a boundary. A cron job, a CI step or an agent
  reading its own output does not act on stderr, and the run has already happened by
  the time anyone could.
- **Refuse on every platform.** macOS has no bubblewrap at all, so this would make
  `council review` unusable there rather than safer. The opt-out covers it.

## D2. Doctor fails where bubblewrap is expected

`check_sandbox` returned `WARN` for a missing bubblewrap on every platform, so an
install that could not run a single sandboxed review reported success. The platform
decides: on Linux the absence is `FAIL` (and `doctor` already exits 1 for a fail); on
macOS it stays `WARN`, because there is nothing to install.

`sys.platform` is read once into `_LINUX` so the module is testable without patching
`sys`. A test that patched `sys.platform` globally would be measuring pytest.

## D3. The claim registry was already asserting the fix

`claims.toml` contained *"the sandbox fails rather than running unsandboxed when bwrap
is absent"*, checked against a **runner** test — not the CLI. The claim was true of the
runner and false of the path people take. That is the useful thing this change
recorded: a claim whose scope is narrower than its text reads as a guarantee it does
not provide.

Two claims moved: the new `a-review-is-refused-without-bwrap-unless-accepted`, and
`doctor-warns-when-bwrap-is-missing` became
`doctor-fails-without-bwrap-where-it-is-expected` — a claim whose text would otherwise
describe behaviour that no longer exists.

## D4. Cost

17 source lines, which is why `SOURCE_LIMIT` moved from 7125 to 7142 in this diff. The
ratchet's own comment says the number moves only when the line count moves; leaving it
silent would have made the ratchet the thing that fails instead of the thing that
records.
