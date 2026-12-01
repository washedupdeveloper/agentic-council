{
  description = "council — a review is a claim until a check settles it";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/151fa4e8ddfdd8dd25d945ad94ed54a13de9f6e4";

  # What nixfmt cannot see: twenty rules over the flake, the scripts and the documents,
  # each resting on the parse tree, the lock file or an evaluated value rather than on
  # taste. It arrives as an input, so the rules are versioned with this flake and a rule
  # change is a `nix flake update` to review.
  inputs.nix-best-practices.url = "github:rokokol/nix-best-practices-skill";
  inputs.nix-best-practices.inputs.nixpkgs.follows = "nixpkgs";

  # Hygiene hooks. Its nixpkgs follows this one, so the hooks run against the same
  # package set as everything else rather than dragging a second revision in.
  inputs.git-hooks.url = "github:cachix/git-hooks.nix";
  inputs.git-hooks.inputs.nixpkgs.follows = "nixpkgs";

  # flake-parts, so the outputs are modules rather than one expression: `nix/*.nix` each
  # own one output family, and a later framework (Den, Gen) is an addition to `imports`
  # rather than a rewrite of this file.
  inputs.flake-parts.url = "github:hercules-ci/flake-parts";

  outputs =
    inputs:
    inputs.flake-parts.lib.mkFlake { inherit inputs; } {
      # bubblewrap is Linux-only, so Darwin is not advertised, and arm64 was closed with
      # it: a declared system is a promise the package and its checks evaluate for a
      # platform, and nothing here runs on a Pi. CI gates this one system, so the
      # declaration and the gate now agree.
      #
      # `tests/test_governance.py` holds this list against `gate.yml`, so a change here
      # without a matching matrix entry fails rather than drifting.
      systems = [ "x86_64-linux" ];

      imports = [ inputs.git-hooks.flakeModule ];

      perSystem = {
        # `./.` is lexical HERE, and a `_module.args` value keeps its type. A path passed
        # through an `import` argument is coerced to a store path, which is string-like,
        # and two consumers here build filesets from it.
        _module.args = {
          root = ./.;
          council = import ./nix/lib.nix {
            inherit (inputs) nix-best-practices self;
          };
        };

        imports = [
          ./nix/packages.nix
          ./nix/checks.nix
          ./nix/apps.nix
          ./nix/devshell.nix
          ./nix/hooks.nix
        ];
      };
    };
}
