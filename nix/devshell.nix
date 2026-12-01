{
  config,
  pkgs,
  council,
  ...
}:
# The shell a contributor works in.
{
  devShells.default = pkgs.mkShell {
    packages = [
      (council.pythonEnv pkgs)
      pkgs.git
      pkgs.ruff
      pkgs.jq
      pkgs.bubblewrap
      pkgs.pyright
      (council.nixBestPracticesCheck pkgs.stdenv.hostPlatform.system)
    ];
    shellHook = ''
      # To stderr: `nix develop -c council review --json > verdict.json` must write JSON
      # and nothing else. On stdout this banner lands in front of the verdict and every
      # consumer that parses it fails on line 1 column 1.
      {
        echo "council devshell — $(python --version 2>&1)"
        echo "  python -m pytest     the suite"
        echo "  mypy src             strict types"
        echo "  pyright               LSP diagnostics"
        echo "  ./bin/council-verify every claim"
        echo "  ./bin/spec-entry       what this branch adds, before you push"
        echo "  nix flake check       every check, including the Nix sources"
      } >&2
    ''
    + config.pre-commit.installationScript;
  };
}
