"""A code edit names the change that carries it.

The gate guards the exit from `openspec/changes/`; this guards the entrance. It reads a
git range and answers one question: does every commit that touched behaviour come with
either a change directory in the same range, or a `Skip-Spec:` reason of its own?

The unit is the push, because that is what lands. A change directory covers the whole
range -- one record for the work -- but a trailer covers only the commit that carries it,
so a single `Skip-Spec:` can never excuse a bundle.

Exit codes: 0 the rule holds, 1 it does not (the commits are named), 3 the range could not
be resolved -- fail closed, because a range nobody could read is not a pass.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

#: A path is behaviour if changing it can change what the tool does or what the gate proves.
BEHAVIOUR = (
    "src/",
    "tools/",
    "bin/",
    "tests/",
    "flake.nix",
    "pyproject.toml",
    "pyrightconfig.json",
    ".github/workflows/",
)

CHANGES = "openspec/changes/"
ARCHIVE = "openspec/changes/archive/"

#: `Skip-Spec: <reason>` -- a reason is required, an empty trailer is not an exception.
TRAILER = re.compile(r"^Skip-Spec:[ \t]*(?P<reason>.*)$", re.M)

ZERO = re.compile(r"^0+$")


@dataclass(frozen=True, slots=True)
class Commit:
    sha: str
    subject: str
    message: str
    files: tuple[str, ...]

    @property
    def touches_behaviour(self) -> bool:
        return any(path.startswith(BEHAVIOUR) for path in self.files)

    @property
    def skip_reason(self) -> str | None:
        match = TRAILER.search(self.message)
        if match is None:
            return None
        reason = match.group("reason").strip()
        return reason or None


def git(repo: Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(repo), *args],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or f"git {' '.join(args)} failed")
    return proc.stdout


def resolve(repo: Path, base: str, head: str) -> tuple[str, str]:
    """The range to judge, or a named failure. Never a silent pass."""
    if not ZERO.match(base):
        exists = subprocess.run(["git", "-C", str(repo), "cat-file", "-e", f"{base}^{{commit}}"],
                                capture_output=True).returncode == 0
        if exists:
            return base, head
    # A first push has an all-zero `before`, and a force push can name a commit that no
    # longer exists. In both cases the honest range is what the branch adds.
    for candidate in ("origin/HEAD", "origin/v2", "origin/main", "v2", "main"):
        proc = subprocess.run(["git", "-C", str(repo), "merge-base", head, candidate],
                              capture_output=True, text=True)
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip(), head
    raise RuntimeError(
        f"cannot resolve a base for {head}: `{base}` is not a commit here and no default "
        "branch is reachable -- fetch deeper (fetch-depth: 0)")


def commits(repo: Path, base: str, head: str) -> list[Commit]:
    shas = git(repo, "log", "--no-merges", "--format=%H%x00%s%x00%B%x00%x01",
               f"{base}..{head}").split("\x01")
    found: list[Commit] = []
    for chunk in shas:
        fields = chunk.strip("\n").split("\x00")
        if len(fields) < 3:
            continue
        sha, subject, message = fields[0], fields[1], "\x00".join(fields[2:])
        names = git(repo, "show", "--name-only", "--pretty=format:", sha)
        found.append(Commit(sha=sha, subject=subject, message=message,
                            files=tuple(n for n in names.splitlines() if n.strip())))
    return found


def change_directories(history: list[Commit]) -> list[str]:
    """Change names carried by this range, live or archived.

    `archive/` counts, and must: the repository's own rule is that the last task and the
    archive happen in one commit, so the push that closes a change carries it *only* under
    `archive/`. Ignoring that prefix would refuse the very workflow it exists to protect.
    """
    seen: list[str] = []
    for commit in history:
        for path in commit.files:
            if path.startswith(ARCHIVE):
                name = path[len(ARCHIVE):].split("/", 1)[0]
            elif path.startswith(CHANGES):
                name = path[len(CHANGES):].split("/", 1)[0]
            else:
                continue
            if name and name not in seen:
                seen.append(name)
    return seen


def judge(history: list[Commit]) -> tuple[list[Commit], list[str]]:
    """(uncovered commits, change directories) -- empty first list means the rule holds."""
    behaviour = [c for c in history if c.touches_behaviour]
    changes = change_directories(history)
    if not behaviour or changes:
        return [], changes
    return [c for c in behaviour if c.skip_reason is None], changes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="spec_entry",
                                     description="A code edit names the change that carries it.")
    parser.add_argument("--range", required=True, metavar="BASE..HEAD")
    parser.add_argument("--repo", type=Path, default=Path("."))
    args = parser.parse_args(argv)

    if ".." not in args.range:
        print(f"spec-entry: --range takes BASE..HEAD, not {args.range!r}", file=sys.stderr)
        return 3
    base, _, head = args.range.partition("..")

    try:
        base, head = resolve(args.repo, base or "HEAD", head or "HEAD")
        history = commits(args.repo, base, head)
    except RuntimeError as exc:
        print(f"spec-entry: {exc}", file=sys.stderr)
        return 3

    uncovered, changes = judge(history)
    touched = [c for c in history if c.touches_behaviour]
    print(f"spec-entry: {len(history)} commit(s) in {base[:12]}..{head[:12]}; "
          f"{len(touched)} touch behaviour")

    if not history:
        print("spec-entry: ok -- nothing to judge")
        return 0
    if changes:
        print(f"spec-entry: ok -- covered by change(s): {', '.join(changes)}")
        return 0
    if not touched:
        print("spec-entry: ok -- no behaviour touched")
        return 0
    if not uncovered:
        for commit in touched:
            print(f"  excused  {commit.sha[:9]}  {commit.subject}  ({commit.skip_reason})")
        print("spec-entry: ok -- every behaviour commit names a reason")
        return 0

    print("spec-entry: FAILED -- these commits touch behaviour with no change directory "
          "and no `Skip-Spec: <reason>`:", file=sys.stderr)
    for commit in uncovered:
        print(f"  {commit.sha[:9]}  {commit.subject}", file=sys.stderr)
    print("\nAdd `openspec/changes/<name>/` to this range, or put a reason in the commit:\n"
          "  Skip-Spec: <why this needs no decision record>", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
