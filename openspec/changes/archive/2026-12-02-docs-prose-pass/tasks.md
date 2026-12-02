# Tasks

- [x] 1.1 Delete the two decision logs
- [x] 1.2 Remove their entries from the index
- [x] 1.3 `nix flake check` green at 13 checks

## Evidence

| task | claim | command | result |
|---|---|---|---|
| 1.1 | both pages are gone from the tree | `ls docs/UNTANGLE*.md` | `No such file or directory` (both) |
| 1.2 | the index no longer names them | `grep -c UNTANGLE docs/README.md` | `0` |
| 1.2 | no other current document links them | `git grep -n UNTANGLE -- ':!openspec/changes'` | only `tests/test_doc_citations.py`, an exemption pattern, not a path |
| 1.3 | the gate is green and not empty | `nix flake check --keep-going` | exit 0, `all checks passed!` |
| 1.3 | the check count did not silently drop | `nix eval .#checks.x86_64-linux --apply 'x: builtins.length (builtins.attrNames x)'` | `13` |
| 1.3 | the doc index still binds | `nix build .#checks.x86_64-linux.tests` | pass — `test_every_document_is_linked_from_the_index` and `test_the_index_lists_more_than_a_handful_of_documents` included |
