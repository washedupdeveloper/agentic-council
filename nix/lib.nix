{ nix-best-practices, self }:
rec {
  # The source, named once. `self` is a store path here, which is what a derivation
  # `src` wants; nothing turns it into a fileset root.
  src = self;

  # The version is written once, in pyproject.toml; the package, the image and the wheel
  # check read it from there.
  version = (builtins.fromTOML (builtins.readFile (self + "/pyproject.toml"))).project.version;

  # Defined once: the package and the image ship the same application.
  base =
    pkgs:
    pkgs.python3Packages.buildPythonApplication {
      pname = "council";
      inherit version;
      format = "pyproject";
      src = self;
      nativeBuildInputs = with pkgs; [ python3Packages.setuptools ];
      doCheck = false;
      meta = {
        description = "A review is a claim until a check settles it.";
        mainProgram = "council";
      };
    };

  # bwrap is on the binary's own PATH: a sandboxed proof must not depend on whatever the
  # caller's environment happens to contain.
  app =
    pkgs:
    pkgs.runCommand "council-${version}" { nativeBuildInputs = with pkgs; [ makeWrapper ]; } ''
      mkdir -p $out/bin
      makeWrapper ${base pkgs}/bin/council $out/bin/council \
        --prefix PATH : ${pkgs.bubblewrap}/bin
      # `council-verify` runs pytest and the claim registry; those are development
      # inputs, not runtime dependencies. Shipping the plain application wrapper here
      # made `council-verify` fail everywhere outside the devshell. The source-tree
      # `./bin/council-verify` is the only supported entry point.
    '';

  # One interpreter with the tools the checks need. The protocol SDKs are dev
  # dependencies because the server adapters are tested here; the core `council` package
  # itself still has no runtime dependencies.
  pythonEnv =
    pkgs:
    pkgs.python3.withPackages (ps: [
      ps.pytest
      ps.hypothesis
      ps.mypy
      ps.setuptools
      ps.pip
      ps.wheel
      ps.mcp
      ps.agent-client-protocol
      ps.pyyaml
    ]);

  # The optional protocol servers use the same source and version. Their Python closures
  # differ: the core package must not gain MCP/ACP deps.
  serverBase =
    pkgs: deps:
    pkgs.python3Packages.buildPythonApplication {
      pname = "council-server";
      inherit version;
      format = "pyproject";
      src = self;
      nativeBuildInputs = with pkgs; [ python3Packages.setuptools ];
      dependencies = deps;
      doCheck = false;
      meta = {
        description = "council's optional ACP and MCP adapters";
        mainProgram = "council";
      };
    };

  serverApp =
    pkgs: deps: commands:
    pkgs.runCommand "council-server-${version}" { nativeBuildInputs = with pkgs; [ makeWrapper ]; } ''
      mkdir -p $out/bin
      for name in council ${commands}; do
        makeWrapper ${serverBase pkgs deps}/bin/$name $out/bin/$name \
          --prefix PATH : ${pkgs.bubblewrap}/bin
      done
    '';

  # Configuration that travels with every scope. Without it a scoped copy silently falls
  # back to defaults: pyright reported type errors in the build sandbox that it does not
  # report in the checkout, because its copy had no `pyrightconfig.json`.
  #
  # `nix` travels too: the flake is split into modules under it, and the governance tests
  # parse those modules to assert the gate's shape. A scoped copy without them would run
  # those tests against a flake that is not there and pass for the wrong reason.
  toolConfig = [
    "pyproject.toml"
    "pyrightconfig.json"
    "check-nix.allow"
    "nix"
  ];

  # The Python package and the suite that exercises it.
  codeScope = [
    "src"
    "tests"
  ]
  ++ toolConfig;

  # `pytest` also opens the governance and documentation fixtures.
  testScope = codeScope ++ [
    # The suite reads the flake itself: the governance tests assert its matrix and
    # systems, and `tests/test_build_scope.py` parses the scope lists.
    "flake.nix"
    "flake.lock"
    ".github"
    "docs"
    "openspec"
    "fixtures"
    "skills"
    "claims.toml"
    "README.md"
    "CHANGELOG.md"
    "AGENTS.md"
    "GLOSSARY.md"
    "LICENSE"
    "Dockerfile"
    "bin"
    "tools"
  ];

  # `tools/release.py` reads the changelog, the version and the tree layout.
  releaseScope = [
    "CHANGELOG.md"
    "src"
    "tools"
    "docs"
    "README.md"
    "openspec"
  ]
  ++ toolConfig;

  # `--static` inside the library's checker: the sandbox has no network, so the rules
  # that need the flake's inputs are the half a contributor runs by hand.
  #
  # `root` is passed in as a path, not `self`: the checker builds a fileset and
  # `fileset.toSource` refuses a store path, which is string-like.
  mkNixCheck =
    { pkgs, root }:
    nix-best-practices.lib.mkCheck {
      inherit pkgs root;
      namespaces = [ ];
    };

  nixBestPracticesCheck = system: nix-best-practices.packages.${system}.check-nix;
}
