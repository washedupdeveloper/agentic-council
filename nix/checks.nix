{
  lib,
  pkgs,
  council,
  root,
  ...
}:
# The gate: every claim this repository makes, settled by a derivation.
#
# Each check runs in a writable copy of a *scoped* subset of the tree, so an edit
# outside a check's inputs leaves its derivation cached. The lists live in
# `nix/lib.nix`; `copyPaths` below turns one into a source.
let
  inherit (council)
    version
    pythonEnv
    codeScope
    testScope
    releaseScope
    ;

  py = pythonEnv pkgs;

  # The copy is per path, not through `lib.fileset`: `fileset.toSource` requires its
  # `root` to be a genuine path, and a root that has crossed a module boundary can
  # arrive as a store path, which is string-like and which it refuses. Interpolating
  # `${root}/${p}` is a plain store-path reference, so it cannot be the wrong type, and
  # it is *finer* grained than a union: an edit to a path a check does not list cannot
  # rebuild it.
  #
  # `lib.unique`: a scope may name a path twice (`claims` scopes `testScope ++ [ "bin" ]`
  # and `testScope` already contains `bin`), and the second `cp -r` would write into a
  # directory the first one created read-only -- "Permission denied" on a build that
  # looks like a sandbox problem and is a duplicated argument.
  copyPaths =
    name: paths:
    pkgs.runCommandLocal "${name}-src" { } (
      "mkdir -p $out\n"
      + lib.concatMapStringsSep "\n" (p: "cp -r ${root}/${p} $out/") (lib.unique paths)
      + "\nchmod -R u+w $out\n"
    );

  mkCheck =
    name: paths: command:
    pkgs.runCommand name
      {
        nativeBuildInputs = with pkgs; [
          py
          git
          bubblewrap
          ruff
          pyright
        ];
        src = copyPaths name paths;
      }
      ''
        cp -r $src work
        chmod -R u+w work
        cd work
        set -e
        export HOME=$TMPDIR
        # A scoped copy carries no history, and the claims registry and several tests ask
        # the repository questions. A one-commit snapshot is enough for every one of them.
        if [ ! -d .git ]; then
          git init -q .
          git add -A
          git -c user.email=council@example.invalid \
              -c user.name=council commit -qm snapshot
        fi
        # The subshell matters: `set -e` does not fire for the left side of a `&&` list,
        # so a failing check joined with `&&` would fall through to `touch $out` and
        # report success. In a subshell the list's failure is the subshell's status, and
        # `set -e` sees it.
        ( ${command} )
        touch $out
      '';

  testPartitions = [
    # part 1: 9.32s measured
    [
      "tests/test_acp_agent.py"
      "tests/test_adjudicate.py"
      "tests/test_architecture.py"
      "tests/test_baseline.py"
      "tests/test_changes.py"
      "tests/test_direct_adapter.py"
      "tests/test_evidence.py"
      "tests/test_files.py"
      "tests/test_image_tools.py"
      "tests/test_mutation_check.py"
      "tests/test_pr.py"
      "tests/test_repo.py"
      "tests/test_reviewer_config.py"
      "tests/test_rules.py"
      "tests/test_sample.py"
      "tests/test_server_cli.py"
      "tests/test_skip_specs.py"
      "tests/test_strength.py"
      "tests/test_temp_roots.py"
      "tests/test_verdict.py"
    ]
    # part 2: 9.32s measured
    [
      "tests/test_agents.py"
      "tests/test_base.py"
      "tests/test_build_scope.py"
      "tests/test_claims.py"
      "tests/test_context.py"
      "tests/test_differential.py"
      "tests/test_docs_index.py"
      "tests/test_decisions_ledger.py"
      "tests/test_spec_entry.py"
      "tests/test_mcp_server.py"
      "tests/test_milestone.py"
      "tests/test_mutation_fastpath.py"
      "tests/test_packaging.py"
      "tests/test_paths.py"
      "tests/test_pipeline.py"
      "tests/test_proof_params.py"
      "tests/test_sandbox_script.py"
      "tests/test_scope.py"
      "tests/test_shell_scripts.py"
      "tests/test_skill.py"
      "tests/test_windows.py"
    ]
    # part 3: 9.32s measured
    [
      "tests/test_cli.py"
      "tests/test_cli_scope.py"
      "tests/test_config.py"
      "tests/test_doc_citations.py"
      "tests/test_docs.py"
      "tests/test_doctor.py"
      "tests/test_domain_kernel.py"
      "tests/test_governance.py"
      "tests/test_location.py"
      "tests/test_merge.py"
      "tests/test_mutation_cache.py"
      "tests/test_openspec_state.py"
      "tests/test_profile.py"
      "tests/test_prompt.py"
      "tests/test_proofs.py"
      "tests/test_reference.py"
      "tests/test_release.py"
      "tests/test_run.py"
      "tests/test_runner.py"
      "tests/test_sarif.py"
      "tests/test_schema.py"
      "tests/test_size.py"
      "tests/test_skill_install.py"
    ]
  ];

  testsTree =
    let
      walk =
        dir:
        lib.concatMap (
          name:
          let
            path = dir + "/${name}";
          in
          if builtins.readFileType path == "directory" then
            walk path
          else
            [ (lib.removePrefix "${toString root}/" (toString path)) ]
        ) (builtins.attrNames (builtins.readDir dir));
    in
    builtins.filter (p: lib.hasSuffix ".py" p && lib.hasPrefix "test_" (baseNameOf p)) (
      walk (root + "/tests")
    );

  declaredTests = lib.concatLists testPartitions;
  missingTests = lib.filter (f: !(builtins.elem f declaredTests)) testsTree;
  extraTests = lib.filter (f: !(builtins.elem f testsTree)) declaredTests;

  partitionsCover =
    missingTests == [ ]
    && extraTests == [ ]
    && lib.length declaredTests == lib.length (lib.unique declaredTests);

  suiteFor =
    files:
    "COUNCIL_STRICT_SKIPS=1 python -m pytest -q -p no:cacheprovider "
    + "--basetemp=$TMPDIR/pytest-base ${lib.concatStringsSep " " files}";

  testCheckList =
    assert lib.assertMsg partitionsCover
      "test partitions must name every test file exactly once (missing: ${toString missingTests}; unknown: ${toString extraTests})";
    lib.imap0 (
      i: files: mkCheck "council-tests-${toString (i + 1)}" testScope (suiteFor files)
    ) testPartitions;

  # `checks.tests` keeps meaning "the whole suite passed": the aggregate has no tests of
  # its own, it exists so one name still names all of them.
  testsAggregate = pkgs.runCommand "council-tests" {
    nativeBuildInputs = testCheckList;
  } "touch $out";
in
{
  checks = {
    # `COUNCIL_STRICT_SKIPS=1` makes a skipped test fail this check: the gate asks for
    # proof, and a skip proves nothing. A developer running pytest by hand still gets the
    # platform guards. One derivation per partition, built in parallel.
    tests = testsAggregate;

    types = mkCheck "council-types" codeScope "mypy src";

    # The editor's language server over the same source. mypy owns the package contract;
    # pyright catches Optional access in tools too.
    pyright = mkCheck "council-pyright" (codeScope ++ [ "tools" ]) "pyright";

    # F: a name that is imported and never used. E9: code that cannot run.
    lint = mkCheck "council-lint" (codeScope ++ [ "tools" ]) "ruff check --select F,E9 src tools tests";

    # The registry, executed: every sentence in claims.toml is a command that must exit
    # 0, so the documentation cannot outrun the code. Invoked through bash because the
    # sandbox has no /usr/bin/env.
    claims = mkCheck "council-claims" (
      testScope ++ [ "bin" ]
    ) "bash ./bin/council-verify && bash ./bin/council-verify --check docs/CLAIMS.md";

    # The optional adapters are importable and expose their command help under the same
    # test interpreter as the core suite.
    server-mcp =
      mkCheck "council-server-mcp" codeScope
        "PYTHONPATH=src python -m council_mcp --help > /dev/null";
    server-acp =
      mkCheck "council-server-acp" codeScope
        "PYTHONPATH=src python -m council_acp --help > /dev/null";

    # The suite, broken on purpose eighteen ways. It must notice each one.
    # `--no-baseline` is justified by the dependency below: the partition checks already
    # ran this suite on this tree, so the campaign does not re-prove it. Nix refuses to
    # build this check when one of them fails -- the same guarantee in a stronger place,
    # and 27s cheaper.
    mutations =
      (mkCheck "council-mutations" (
        testScope ++ [ "tools" ]
      ) "python tools/mutation_check.py --no-cache --no-baseline").overrideAttrs
        (old: {
          nativeBuildInputs = old.nativeBuildInputs ++ testCheckList;
        });

    # v1.9.0's pinned verdicts beside this rule, on the same fixtures.
    differential = mkCheck "council-differential" testScope "python tools/differential.py";

    # The flake and the scripts, held to what the formatter cannot check. `--static`
    # inside mkCheck: the sandbox has no network, so the rules that need the flake's
    # inputs are the half a contributor runs with `nix run .#nix-lint`.
    nix-lint = council.mkNixCheck { inherit pkgs root; };

    # The version, the changelog and every prose claim agree, and the changelog is
    # ordered. Maintainer tool: it is not a shipped verb.
    release = mkCheck "council-release" releaseScope "python tools/release.py check";

    # The wheel is built and installed into a fresh prefix, then run.
    wheel = mkCheck "council-wheel" (codeScope ++ [ "README.md" ]) ''
      python -m pip wheel --no-deps --no-build-isolation --wheel-dir dist .
      python -m pip install --no-index --target dist/site dist/*.whl
      PYTHONPATH=dist/site python -m council --help > /dev/null
      PYTHONPATH=dist/site python -c "import council, pathlib; assert council.__version__ == '${version}'; assert (pathlib.Path(council.__file__).parent / 'py.typed').is_file()"
    '';
  };
}
