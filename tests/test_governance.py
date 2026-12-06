"""The communication and dependency rules are repository artifacts, not prose."""

from __future__ import annotations

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")



def read_flake() -> str:
    """The flake's definition, wherever it is split.

    The outputs live in `nix/*.nix` so that a later framework is an addition to
    `imports` rather than a rewrite of `flake.nix`. A test that greps `flake.nix`
    alone would still pass after the split — it would find nothing and assert on
    nothing — so these tests read the concatenation.
    """
    parts = [read("flake.nix")]
    parts += [read(str(p.relative_to(ROOT))) for p in sorted((ROOT / "nix").glob("*.nix"))]
    return "\n".join(parts)
def test_dependabot_checks_actions_and_python_weekly() -> None:
    text = read(".github/dependabot.yml")
    assert 'package-ecosystem: "github-actions"' in text
    assert 'package-ecosystem: "pip"' in text
    assert text.count('interval: "weekly"') == 2


def test_the_nix_dependency_workflow_is_weekly_and_opens_a_pr() -> None:
    text = read(".github/workflows/dependencies.yml")
    assert 'cron: "0 6 * * 1"' in text
    assert "nix flake update" in text
    assert "gh pr create" in text
    assert "auto_merge" not in text.lower()
    assert "gh pr merge" not in text.lower()


def test_agents_makes_the_openspec_change_the_brief() -> None:
    text = read("AGENTS.md")
    assert "openspec/changes/" in text
    assert "subagent" in text.lower()
    assert "chat is a short pointer" in text.lower()


def test_the_review_action_defaults_to_auto_sampling() -> None:
    text = read(".github/actions/council/action.yml")
    samples = text.split("  samples:", 1)[1].split("  context-depth:", 1)[0]
    assert 'default: ""' in samples
    assert 'if [ -n "$SAMPLES" ]; then args+=(--samples "$SAMPLES"); fi' in text
    assert '--samples "${{ inputs.samples }}"' not in text


def test_the_review_action_exposes_strict_proofs() -> None:
    text = read(".github/actions/council/action.yml")
    assert "require-executed-proofs:" in text
    assert "REQUIRE_EXECUTED: ${{ inputs.require-executed-proofs }}" in text
    assert ('if [ "$REQUIRE_EXECUTED" = "true" ]; then '
            'args+=(--require-executed-proofs); fi') in text


def test_the_review_workflow_defaults_to_auto_sampling() -> None:
    text = read(".github/workflows/council.yml")
    samples = text.split("      samples:", 1)[1].split("      time-budget:", 1)[0]
    assert 'default: ""' in samples


def test_the_gate_runs_x86_64_and_documents_how_to_add_arm() -> None:
    """One gated system, with the arm leg named and one entry away.

    The declaration and the gate must agree: arm64 is closed, so the flake names one
    system, and the way back is the runner entry `gate.yml` still documents.
    """
    gate = read(".github/workflows/gate.yml")
    assert "- os: ubuntu-24.04" in gate
    assert "system: x86_64-linux" in gate
    assert "ubuntu-24.04-arm" in gate
    assert "matrix:" in gate
    flake = read_flake()
    assert '"x86_64-linux"' in flake
    assert '"aarch64-linux"' not in flake


def test_the_campaign_is_sharded_without_changing_what_it_proves() -> None:
    """CI splits the campaign across jobs; the union must still be the registry.

    The shard count is written twice: once as the matrix, once in `--shard I/N`.
    If they disagree, the gate silently scores a fraction of the mutants and still
    reports green -- which is the failure mode this whole file exists to prevent.
    """
    gate = read(".github/workflows/gate.yml")
    match = re.search(r"shard: \[([^\]]*)\]", gate)
    assert match is not None, "the shard matrix disappeared"
    count = len([x for x in match.group(1).split(",") if x.strip()])
    assert count > 1, "one shard is not a shard"
    assert f"--shard ${{{{ matrix.shard }}}}/{count}" in gate

    # The single gate must not also run the campaign, or every shard is duplicated.
    assert "nix run .#gate-ci" in gate
    flake = read_flake()
    # The campaign is excluded from the CI gate by removing it from the check set.
    # The identifier moved when the outputs became modules: `checks` in the old
    # single expression, `config.checks` inside perSystem.
    assert re.search(r"removeAttrs\s+(config\.)?checks", flake), "the campaign is not sharded out of the CI gate"
    assert '"mutations"' in flake


def test_the_gate_pays_for_the_cheap_checks_before_the_expensive_one() -> None:
    """A ruff finding must not wait behind a 72-mutant campaign.

    The order is the guarantee: a failing fast step stops the job, so the full
    check below it never runs. `nix run .#gate-fast` is one command for the list in
    `flake.nix`, so there is no second copy of it to drift.
    """
    gate = read(".github/workflows/gate.yml")
    assert "nix run .#gate-fast" in gate
    assert "nix run .#gate-ci" in gate
    assert gate.count("needs: fast") == 2, "both expensive jobs must wait for the cheap tier"

    # A matrix cannot be shared between jobs, so it is written twice; a drift here
    # would gate one system in the cheap tier and another in the expensive one.
    matrices = re.findall(r"include:\n((?:\s+- os: .*\n\s+system: .*\n)+)", gate)
    assert len(matrices) == 2, f"expected two matrices, found {len(matrices)}"
    assert matrices[0] == matrices[1], "the two matrices disagree"

    flake = read_flake()
    match = re.search(r"fastChecks\s*=\s*\[([^\]]*)\]", flake)
    assert match is not None, "fastChecks disappeared from the flake's definition"
    assert re.findall(r'"([^"]+)"', match.group(1)), "fastChecks is empty"


def test_the_review_action_exposes_the_single_sample_opt_in() -> None:
    text = read(".github/actions/council/action.yml")
    assert "allow-single-sample:" in text
    assert "ALLOW_SINGLE_SAMPLE" in text
    assert 'if [ "$ALLOW_SINGLE_SAMPLE" = "true" ] && [ "$SAMPLES" = "1" ]; then' in text



def test_the_review_action_manifest_is_valid_yaml() -> None:
    data = yaml.safe_load(read(".github/actions/council/action.yml"))
    assert isinstance(data, dict)
    assert data["runs"]["using"] == "composite"
    assert data["inputs"]["samples"]["default"] == ""


def test_the_review_action_passes_inputs_as_data() -> None:
    data = yaml.safe_load(read(".github/actions/council/action.yml"))
    for index, step in enumerate(data["runs"]["steps"]):
        script = step.get("run", "")
        assert "${{ inputs." not in script, f"step {index} interpolates an input into Bash"


def test_the_review_action_exposes_the_rule_change_opt_in() -> None:
    text = read(".github/actions/council/action.yml")
    assert "allow-rules-change:" in text
    assert "ALLOW_RULES_CHANGE" in text
    assert 'args+=(--allow-rules-change)' in text
