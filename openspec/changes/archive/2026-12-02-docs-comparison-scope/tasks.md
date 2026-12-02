# Tasks

- [x] 1.1 Cut the four restatement sections, keep the comparison
- [x] 1.2 Remove the stale claim and mutation counts
- [x] 1.3 Correct the PR-Agent source after re-fetching it
- [x] 1.4 `nix flake check` green at 13 checks, every `[S#]` still referenced

## Evidence

| task | claim | command | result |
|---|---|---|---|
| 1.1 | the page lost the self-restatement, not the comparison | `wc -l docs/COMPARISON.md` | `258` (was 407) |
| 1.1 | the four restatement headings are gone | `grep -c "How council attempts to solve it\|The problem council targets" docs/COMPARISON.md` | `0` |
| 1.2 | the stale counts are gone | `grep -c "234 claims" docs/COMPARISON.md` | `0` |
| 1.2 | the real number is in the registry, not the prose | `grep -c "^\[\[claim\]\]" claims.toml` | `269` |
| 1.3 | the cited project moved organisation | `web_extract https://github.com/qodo-ai/pr-agent` | title `The-PR-Agent/pr-agent`, "not the Qodo free tier" |
| 1.3 | the other four sources resolve unchanged | `web_extract` on S1, S3, S5, S7 | titles match the page |
| 1.4 | every source in the body is still defined | `grep -oE "\[S[0-9]+\]" docs/COMPARISON.md \| sort -u` | `[S1]`…`[S11]`, 11 of 11 |
| 1.4 | the gate is green and not empty | `nix flake check --keep-going` | exit 0, `all checks passed!` |
| 1.4 | the check count did not drop | `nix eval .#checks.x86_64-linux --apply 'x: builtins.length (builtins.attrNames x)'` | `13` |
