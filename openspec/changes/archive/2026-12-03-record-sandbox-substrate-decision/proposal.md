# record-sandbox-substrate-decision

## Why

Every proof command runs under `bwrap`. Whether that boundary should instead be a virtual
machine was raised and answered — no — and the answer rests on measurements taken on the
workstation. Left in a conversation it is not a decision: the next person re-opens the
question, or assumes the cheap boundary was chosen without looking.

## What Changes

- `design.md` records the substrate measurements, the options rejected and what would reopen
  the question.
- A short **Substrate** paragraph in `docs/FOUNDATIONS.md` §6 says what the boundary is and
  what it is not, where the refusal policy already lives.
- No code, no requirement, no observable behaviour change: `skip_specs: true`.

## Capabilities

None. The review's behaviour is unchanged; this records why it stays unchanged, which is
what `skip_specs: true` is for.

## Impact

`docs/FOUNDATIONS.md` only.
