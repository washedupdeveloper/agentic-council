# Design

**Decision: delete, not compress.** These pages are history end to end. Compressing
them produces a shorter account of a past tree, which is still an account of a
past tree — and one a reader would have to check against `git log` anyway. The
rule in `docs/README.md` says history belongs to `git log`; deleting is the only
edit that satisfies it.

**Rejected: keep them as ADRs.** An ADR records a decision that still governs the
tree. These record a refactor that is already visible in the code; nothing in
them constrains a future choice.

**Rejected: rewrite them as reference.** The reference content they contain —
which links were needless, which pieces were surplus — is a one-off analysis, not
a rule. Promoting it would invent a standard the code does not follow.

**What would falsify this.** A current document linking to either page, or a test
that asserts a path inside them. Checked before deletion: `git grep` for both
filenames returns only `docs/README.md`.
