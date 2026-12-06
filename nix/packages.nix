{
  config,
  pkgs,
  council,
  ...
}:
# What this repository publishes as artifacts.
let
  inherit (council)
    version
    app
    pythonEnv
    serverApp
    ;
in
{
  packages = {
    # `passthru.tests` links the artifact to what proves it, so a consumer can run
    # `nix build .#default.passthru.tests` (or `nix flake check`) rather than trusting an
    # untested build. It is not `doCheck`: the suite cannot run in the package build,
    # because the build's own artifacts and Nix's `HOME=/homeless-shelter` each break a
    # test that the copied-tree check passes. `passthru` is excluded from the derivation,
    # so this does not change the output path.
    default = (app pkgs).overrideAttrs (prev: {
      passthru = (prev.passthru or { }) // {
        tests = config.checks;
      };
    });

    # The full checker: the rules `--static` inside mkCheck leaves out, because a build
    # sandbox has neither the network nor a daemon.
    nix-lint = council.nixBestPracticesCheck pkgs.stdenv.hostPlatform.system;

    # The builder is nix; the user gets a wheel with no dependencies.
    wheel = pkgs.runCommandLocal "council-wheel" { nativeBuildInputs = [ (pythonEnv pkgs) ]; } ''
      cp -r ${council.src} src
      chmod -R u+w src
      cd src
      python -m pip wheel --no-deps --no-build-isolation --wheel-dir dist .
      mkdir -p $out
      cp dist/*.whl $out/
    '';

    # The tool, not the reviewer: mount a hermes binary and a repository.
    image = pkgs.dockerTools.buildLayeredImage {
      name = "council";
      tag = version;
      contents = with pkgs; [
        bash
        coreutils
        git
        cacert
        bubblewrap
        (app pkgs)
      ];
      config = {
        Entrypoint = [ "/bin/council" ];
        Env = [
          "PATH=/bin"
          "HOME=/tmp"
          "GIT_SSL_CAINFO=/etc/ssl/certs/ca-bundle.crt"
        ];
        WorkingDir = "/repo";
      };
    };

    # Protocol-specific server closures. The core `council` package above remains free of
    # both SDKs.
    council-mcp = serverApp pkgs (with pkgs.python3Packages; [ mcp ]) "council-mcp";
    council-acp = serverApp pkgs (with pkgs.python3Packages; [ agent-client-protocol ]) "council-acp";
    council-server =
      (serverApp pkgs (with pkgs.python3Packages; [
        mcp
        agent-client-protocol
      ]) "council-mcp council-acp").overrideAttrs
        (prev: {
          passthru = (prev.passthru or { }) // {
            tests = config.checks;
          };
        });
  };
}
