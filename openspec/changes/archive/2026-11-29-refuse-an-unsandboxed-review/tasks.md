# Tasks

Each task names the command that proves it.

## 1. The refusal

- [x] 1.1 `_review` refuses when the sandbox was not requested and bubblewrap is absent,
      naming bubblewrap and the opt-out.
      Prove: `python3 -m pytest tests/test_cli.py::test_a_review_refuses_when_bwrap_is_absent_without_an_opt_out -q`
- [x] 1.2 The refusal happens before the reviewer is asked.
      Prove: the same test asserts the fake reviewer was never called.
- [x] 1.3 `--no-sandbox` still runs unconfined.
      Prove: `python3 -m pytest tests/test_cli.py::test_no_sandbox_runs_without_bwrap_when_the_caller_accepts_it -q`

## 2. Existing behaviour preserved

- [x] 2.1 The default is still on when bubblewrap exists, and `--no-sandbox` still turns it off.
      Prove: `python3 -m pytest tests/test_cli.py::test_the_sandbox_defaults_on_when_bwrap_exists_and_can_be_disabled -q`
- [x] 2.2 `--sandbox` with no bubblewrap still refuses (exit 3).
      Prove: `python3 -m pytest tests/test_cli.py -q -k sandbox`

## 3. Doctor

- [x] 3.1 A missing bubblewrap is a failure on Linux and still a warning elsewhere.
      Prove: `python3 -m pytest tests/test_doctor.py::test_bwrap_missing_is_a_failure_on_linux_and_a_warning_elsewhere -q`
- [x] 3.2 `doctor` exits non-zero when that check fails.
      Prove: `python3 -m pytest tests/test_doctor.py -q`

## 4. Claims

- [x] 4.1 The new behaviour has a claim whose check names one test node.
      Prove: `./bin/council-verify`
- [x] 4.2 `docs/CLAIMS.md` is regenerated.
      Prove: `./bin/council-verify --write docs/CLAIMS.md` then the file check.

## 5. Gate

- [x] 5.1 Everything green.
      Prove: `nix develop -c python -m pytest -q -p no:cacheprovider`

## Evidence

| Claim | Command | Result |
| --- | --- | --- |
| a review with no flag and no bwrap is refused before the reviewer runs | `pytest tests/test_cli.py::test_a_review_refuses_when_bwrap_is_absent_without_an_opt_out` | exit 3, reviewer never called |
| the refusal was real, not hypothetical | same test, run before the implementation (RED) | failed: the reviewer was reached |
| `--no-sandbox` still runs unconfined | `pytest tests/test_cli.py::test_no_sandbox_runs_without_bwrap_when_the_caller_accepts_it` | passes, `request.sandbox is False` |
| the default still sandboxes when bwrap exists | `pytest tests/test_cli.py::test_the_sandbox_defaults_on_when_bwrap_exists_and_can_be_disabled` | passes |
| doctor fails on Linux without bwrap | `pytest tests/test_doctor.py::test_bwrap_missing_is_a_failure_on_linux_and_a_warning_elsewhere` | FAIL on Linux, WARN elsewhere |
| no regression across the suite | `python -m pytest -q -p no:cacheprovider` | see the gate row below |
| the refusal, end to end, with the real CLI | `python -m council.cli review -C <repo>` on a PATH with every bubblewrap entry removed | exit 3, `no bubblewrap on PATH: refusing to run a review with the reviewer unconfined` |
| the opt-out actually proceeds | same command with `--no-sandbox` | passed the sandbox check, then failed on `no base revision` — i.e. past it |
| the whole gate | `nix flake check --keep-going` | `all checks passed!` |

## Out of scope

- Making macOS require a sandbox it cannot provide.
- Routing the reviewer through a container runtime instead of bubblewrap.
