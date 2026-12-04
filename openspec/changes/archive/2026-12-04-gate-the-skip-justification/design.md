# Design

**Decision: check the declaration, and only for open changes.** The weakness is
that `skip_specs` is prose in two places (a YAML key and a Why) with nothing
tying them together. The test ties them.

**Rejected: apply it to archived changes.** Archiving is what makes a change a
record; three legitimate archived changes predate the rule. Editing them to pass
would produce a true-looking history, which is worse than a gap. The rule is
prospective and says so in its docstring.

**Rejected: a phrase list alone.** The second test is structural rather than
prose: a change that skips the spec *and* ships a delta is a contradiction, not a
shortcut, and that one is checkable without reading English.

**Rejected: a new gate check.** The file joins an existing partition, so the
check count stays 13 and the aggregate `tests` check keeps its meaning.

**What would falsify this.** A change that sets the flag, states a reason, and
still alters behaviour — the test cannot see that. It is a guard on the record,
not a proof about the code; the behavioural claims in `claims.toml` remain the
thing that proves behaviour.

**Proof that the test can fail.** Written before the justification existed and run
against it: `FAILED test_a_skipped_spec_says_why — skip_specs is set but the
proposal never says behaviour does not change: gate-the-skip-justification`.
