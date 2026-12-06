{ root, ... }:
{
  pre-commit = {
    # `pre-commit run --all-files` runs inside `nix flake check`. A hook that invoked the
    # gate would recurse, so the check stays on and no gate hook is declared here.
    check.enable = true;

    settings = {
      # `root`, not `self`: git-hooks sets `fileset.toSource { root = src; … }`, and a
      # store path is string-like, which `toSource` refuses.
      src = root;
      hooks = {
        # Note the plurals: the catalogue renames several hooks relative to pre-commit
        # upstream, and a wrong name reads as a missing option rather than a typo ("entry
        # was accessed but has no value defined"). Verified against modules/hooks.nix in
        # the pinned input, not from memory.
        mixed-line-endings = {
          enable = true;
          args = [ "--fix=lf" ];
        };
        trim-trailing-whitespace.enable = true;
        end-of-file-fixer.enable = true;
        check-merge-conflicts.enable = true;
        check-case-conflicts.enable = true;
        detect-private-keys.enable = true;
        check-added-large-files = {
          enable = true;
          args = [ "--maxkb=512" ];
        };
      };
    };
  };
}
