"""The entry rule, proven on synthetic ranges -- including that it can fail.

Every test builds a real git repository in a temporary directory: the classifier shells out
to git, so a mock would test the mock. The negative control is `test_the_change_directory_
flips_the_verdict`: one history, two verdicts, differing only by the change directory.
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load():
    spec = importlib.util.spec_from_file_location("spec_entry", ROOT / "tools" / "spec_entry.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def new_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    run(repo, "init", "-q", "-b", "trunk")
    run(repo, "config", "user.email", "t@example.invalid")
    run(repo, "config", "user.name", "t")
    write(repo, "README.md", "base\n")
    run(repo, "add", "-A")
    run(repo, "commit", "-qm", "base")
    return repo


def run(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True).stdout


def write(repo: Path, path: str, body: str) -> None:
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(body, encoding="utf-8")


def commit(repo: Path, path: str, body: str, message: str) -> str:
    write(repo, path, body)
    run(repo, "add", "-A")
    run(repo, "commit", "-qm", message)
    return run(repo, "rev-parse", "HEAD").strip()


def range_from(repo: Path) -> str:
    base = run(repo, "rev-list", "--max-parents=0", "HEAD").strip().splitlines()[0]
    return f"{base}..HEAD"


def verdict(module, repo: Path, capsys) -> tuple[int, str, str]:
    code = module.main(["--range", range_from(repo), "--repo", str(repo)])
    out, err = capsys.readouterr()
    return code, out, err


def test_a_change_directory_covers_the_range(tmp_path, capsys) -> None:
    module = load()
    repo = new_repo(tmp_path)
    commit(repo, "src/council/x.py", "x = 1\n", "feat: x")
    commit(repo, "openspec/changes/2026-01-01-x/proposal.md", "# Proposal\n", "docs: change")
    code, out, _ = verdict(module, repo, capsys)
    assert code == 0
    assert "covered by change(s): 2026-01-01-x" in out


def test_a_code_edit_with_nothing_else_fails_and_names_the_commit(tmp_path, capsys) -> None:
    module = load()
    repo = new_repo(tmp_path)
    sha = commit(repo, "src/council/x.py", "x = 1\n", "feat: x")
    code, _, err = verdict(module, repo, capsys)
    assert code == 1
    assert sha[:9] in err


def test_a_documentation_only_range_passes(tmp_path, capsys) -> None:
    module = load()
    repo = new_repo(tmp_path)
    commit(repo, "docs/note.md", "words\n", "docs: note")
    code, out, _ = verdict(module, repo, capsys)
    assert code == 0
    assert "no behaviour touched" in out


def test_a_trailer_with_a_reason_excuses_its_commit(tmp_path, capsys) -> None:
    module = load()
    repo = new_repo(tmp_path)
    commit(repo, "src/council/x.py", "x = 1\n", "refactor: rename\n\nSkip-Spec: a local rename")
    code, out, _ = verdict(module, repo, capsys)
    assert code == 0
    assert "names a reason" in out


def test_an_empty_trailer_is_not_an_excuse(tmp_path, capsys) -> None:
    module = load()
    repo = new_repo(tmp_path)
    commit(repo, "src/council/x.py", "x = 1\n", "feat: x\n\nSkip-Spec:   ")
    code, _, err = verdict(module, repo, capsys)
    assert code == 1
    assert "no `Skip-Spec: <reason>`" in err


def test_one_trailer_does_not_excuse_a_bundle(tmp_path, capsys) -> None:
    """The hole this exists to close: a range where only one commit carries a reason."""
    module = load()
    repo = new_repo(tmp_path)
    commit(repo, "src/council/a.py", "a = 1\n", "feat: a\n\nSkip-Spec: renamed a local")
    sha = commit(repo, "src/council/b.py", "b = 1\n", "feat: b")
    code, _, err = verdict(module, repo, capsys)
    assert code == 1
    assert sha[:9] in err


def test_the_change_directory_flips_the_verdict(tmp_path, capsys) -> None:
    """Negative control: the same history, one difference, the opposite answer."""
    module = load()
    repo = new_repo(tmp_path)
    commit(repo, "src/council/x.py", "x = 1\n", "feat: x")
    before, _, _ = verdict(module, repo, capsys)
    commit(repo, "openspec/changes/2026-01-01-x/tasks.md", "# Tasks\n", "docs: change")
    after, _, _ = verdict(module, repo, capsys)
    assert (before, after) == (1, 0)


def test_an_unresolvable_range_fails_closed(tmp_path, capsys) -> None:
    module = load()
    repo = new_repo(tmp_path)
    commit(repo, "src/council/x.py", "x = 1\n", "feat: x")
    code = module.main(["--range", "0" * 40 + "..HEAD", "--repo", str(repo)])
    _, err = capsys.readouterr()
    assert code == 3
    assert "cannot resolve a base" in err


def test_a_test_only_edit_is_behaviour(tmp_path, capsys) -> None:
    """Weakening a test changes what the gate proves; it is not a documentation edit."""
    module = load()
    repo = new_repo(tmp_path)
    commit(repo, "tests/test_x.py", "def test_x(): pass\n", "test: weaken x")
    code, _, err = verdict(module, repo, capsys)
    assert code == 1
    assert "no `Skip-Spec: <reason>`" in err


def test_the_archiving_push_counts_as_covered(tmp_path, capsys) -> None:
    """The last task and the archive land in one commit; that commit must pass.

    Otherwise the rule refuses the workflow the repository mandates, and the only way
    through is a `Skip-Spec:` trailer -- for the one commit that plainly has a record.
    """
    module = load()
    repo = new_repo(tmp_path)
    commit(repo, "src/council/x.py", "x = 1\n", "feat: x")
    commit(repo, "openspec/changes/archive/2026-01-01-x/design.md", "# Design\n", "chore: archive")
    code, out, _ = verdict(module, repo, capsys)
    assert code == 0
    assert "covered by change(s): 2026-01-01-x" in out

def install_wrapper(repo: Path) -> Path:
    """Lay the wrapper and its tool into a throwaway repository, as a checkout has them."""
    (repo / "bin").mkdir(exist_ok=True)
    (repo / "tools").mkdir(exist_ok=True)
    for source, target in ((ROOT / "bin" / "spec-entry", repo / "bin" / "spec-entry"),
                           (ROOT / "tools" / "spec_entry.py", repo / "tools" / "spec_entry.py")):
        target.write_bytes(source.read_bytes())
    wrapper = repo / "bin" / "spec-entry"
    wrapper.chmod(0o755)
    return wrapper


def environment(base: str | None) -> dict[str, str]:
    """The real environment: the wrapper resolves `python3` from PATH, and NixOS has no
    `/usr/bin/python3` to fall back on."""
    env = dict(os.environ)
    env.pop("SPEC_ENTRY_BASE", None)
    if base is not None:
        env["SPEC_ENTRY_BASE"] = base
    return env


def test_the_wrapper_judges_the_range_it_is_given(tmp_path) -> None:
    repo = new_repo(tmp_path)
    base = run(repo, "rev-parse", "HEAD").strip()
    commit(repo, "src/council/x.py", "x = 1\n", "feat: x")
    wrapper = install_wrapper(repo)

    before = subprocess.run([str(wrapper)], cwd=repo, capture_output=True, text=True,
                            env=environment(base))
    assert before.returncode == 1, before.stderr
    assert "no `Skip-Spec: <reason>`" in before.stderr

    commit(repo, "openspec/changes/2026-01-01-x/proposal.md", "# Proposal\n", "docs: change")
    after = subprocess.run([str(wrapper)], cwd=repo, capture_output=True, text=True,
                           env=environment(base))
    assert after.returncode == 0, after.stderr
    assert "covered by change(s): 2026-01-01-x" in after.stdout


def test_the_wrapper_fails_closed_without_a_base(tmp_path) -> None:
    repo = new_repo(tmp_path)
    commit(repo, "src/council/x.py", "x = 1\n", "feat: x")
    wrapper = install_wrapper(repo)
    proc = subprocess.run([str(wrapper)], cwd=repo, capture_output=True, text=True,
                          env=environment(None))
    assert proc.returncode == 3
    assert "no base branch found" in proc.stderr


def test_the_wrapper_script_is_behaviour(tmp_path, capsys) -> None:
    """`bin/spec-entry` can exit 0 when it should exit 3; that is behaviour, not tooling."""
    module = load()
    repo = new_repo(tmp_path)
    commit(repo, "bin/spec-entry", "#!/bin/sh\n", "fix: wrapper")
    code, _, err = verdict(module, repo, capsys)
    assert code == 1
    assert "no `Skip-Spec: <reason>`" in err
