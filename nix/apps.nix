{
  config,
  lib,
  pkgs,
  ...
}:
# The commands, as apps: `nix run .#<name>`.
let
  # The cheap half of the gate, ordered by how fast a failure is found and how likely it
  # is. `nix run .#gate-fast` builds exactly this list and stops there: a typo costs 22
  # ms, a type error 3.6 s, a broken suite ~10 s (it is three partitions, built in
  # parallel) -- and the mutation campaign never starts. `tests/test_governance.py` holds
  # the workflow to this list.
  fastChecks = [
    "lint"
    "types"
    "pyright"
    "tests"
  ];
in
{
  apps = {
    # The spec CLI, resolved through `flake.lock`: `nix run .#openspec -- …`. `npx`
    # resolves outside the lock and leaves a second version on PATH that the lockfile
    # does not describe, which is the drift the pin exists to prevent.
    openspec = {
      type = "app";
      program = "${pkgs.openspec}/bin/openspec";
    };

    # Everything except the campaign, for CI: the shard jobs own that. Local
    # `nix flake check` remains the one full gate, so nothing here weakens what a
    # contributor runs before a push.
    gate-ci = {
      type = "app";
      program = toString (
        pkgs.writeShellScript "council-gate-ci" ''
          set -euo pipefail
          exec nix build --no-link --keep-going --print-build-logs \
            ${lib.concatStringsSep " " (
              map (c: "\".#checks.${pkgs.stdenv.hostPlatform.system}.${c}\"") (
                builtins.attrNames (builtins.removeAttrs config.checks [ "mutations" ])
              )
            )}
        ''
      );
    };

    # One command for the inner loop: `nix run .#gate-fast`.
    gate-fast = {
      type = "app";
      program = toString (
        pkgs.writeShellScript "council-gate-fast" ''
          set -euo pipefail
          exec nix build --no-link --keep-going --print-build-logs \
            ${lib.concatStringsSep " " (
              map (c: "\".#checks.${pkgs.stdenv.hostPlatform.system}.${c}\"") fastChecks
            )}
        ''
      );
    };
  };
}
