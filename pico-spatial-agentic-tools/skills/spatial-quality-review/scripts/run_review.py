#!/usr/bin/env python3
"""Read-only local review pre-pass. Python 3.11+, standard library only.

Exit 0: candidate report produced (NOT approval); 2: invalid input or incomplete tool execution.
Runtime/accessibility evidence is delegated to the owning Skills, never launched here.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_spatial_code as chk


def run(cmd, cwd, timeout=300):
    try:
        p = subprocess.run(
            cmd, cwd=cwd, capture_output=True, encoding="utf-8", errors="replace", timeout=timeout
        )
        return p.returncode, p.stdout, p.stderr
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 99, "", str(exc)


def scope_files(project, base, files):
    if files is not None:
        paths = [Path(f) if Path(f).is_absolute() else project / f for f in files]
    elif base:
        code, out, error = run(
            ["git", "diff", "--name-only", "-z", f"{base}...HEAD", "--"], project
        )
        if code:
            raise ValueError(f"git diff failed: {error.strip()}")
        paths = [project / f for f in out.split("\0") if f]
    else:
        return None
    result = [p.resolve() for p in paths]
    if any(not p.is_relative_to(project) for p in result):
        raise ValueError("scope files must stay inside the selected project")
    return result


def latest_commit_scope(project):
    code, out, error = run(["git", "rev-parse", "--verify", "HEAD^{commit}"], project)
    if code:
        raise ValueError(f"cannot resolve latest commit: {error.strip()}")
    commit = out.strip()
    code, out, error = run(["git", "cat-file", "-p", commit], project)
    if code:
        raise ValueError(f"cannot read latest commit: {error.strip()}")
    parents = [
        line[7:] for line in out.split("\n\n", 1)[0].splitlines() if line.startswith("parent ")
    ]
    baseline = parents[0] if parents else None
    if baseline:
        diff = ["git", "diff", baseline, commit]
    else:
        diff = ["git", "diff-tree", "--root", "--no-commit-id", "-r", commit]
    try:
        changed = subprocess.check_output(
            [*diff, "--relative", "--name-only", "-z", "--", "."], cwd=project
        )
    except subprocess.CalledProcessError as exc:
        raise ValueError(
            "latest commit diff failed (fetch the first parent if history is shallow)"
        ) from exc
    scope = [Path(os.fsdecode(name)) for name in changed.split(b"\0") if name]
    return scope, {
        "commit": commit,
        "parents": parents,
        "baseline": baseline,
        "comparison": "first-parent" if len(parents) > 1 else "parent" if parents else "root",
    }


def snapshot_project(project, commit, destination):
    # ls-tree is relative to cwd. Read regular files as stored, without checkout filters
    # or archive attributes that could omit or rewrite evidence.
    entries = subprocess.check_output(["git", "ls-tree", "-rz", commit, "--", "."], cwd=project)
    with subprocess.Popen(
        ["git", "cat-file", "--batch"], cwd=project, stdin=subprocess.PIPE, stdout=subprocess.PIPE
    ) as blobs:
        try:
            for entry in entries.split(b"\0"):
                if not entry:
                    continue
                meta, name = entry.split(b"\t", 1)
                mode, _, oid = meta.split()
                if mode not in (b"100644", b"100755"):
                    continue
                path = destination / os.fsdecode(name)
                if not path.resolve().is_relative_to(destination):
                    raise ValueError("commit path escapes the selected project")
                path.parent.mkdir(parents=True, exist_ok=True)
                blobs.stdin.write(oid + b"\n")
                blobs.stdin.flush()
                header = blobs.stdout.readline().split()
                if len(header) != 3 or header[:2] != [oid, b"blob"]:
                    raise ValueError(f"cannot read committed file: {path.relative_to(destination)}")
                remaining = int(header[2])
                with path.open("xb") as output:
                    while remaining:
                        chunk = blobs.stdout.read(min(remaining, 1024 * 1024))
                        if not chunk:
                            raise ValueError("truncated Git blob")
                        output.write(chunk)
                        remaining -= len(chunk)
                if blobs.stdout.read(1) != b"\n":
                    raise ValueError("incomplete Git blob response")
        finally:
            blobs.stdin.close()
            blobs.stdout.close()
        if blobs.wait():
            raise ValueError("git cat-file failed while reading committed files")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project", type=Path, required=True)
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--diff-base")
    group.add_argument("--files", nargs="*")
    group.add_argument("--latest-commit", action="store_true")
    ap.add_argument("--skills-root", type=Path)
    colors = ap.add_mutually_exclusive_group()
    colors.add_argument("--design-color", action="append", default=[])
    colors.add_argument("--no-design-colors", action="store_true")
    ap.add_argument("--design-spec", type=Path)
    ap.add_argument("--bash", help="Explicit compatible Bash; required for style checks on Windows")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    project = args.project.resolve()
    if not project.is_dir():
        ap.error("project directory does not exist")
    if args.design_spec and not args.design_spec.is_file():
        ap.error("design spec does not exist")
    try:
        if args.latest_commit:
            paths, revision = latest_commit_scope(project)
            with tempfile.TemporaryDirectory() as directory:
                snapshot = Path(directory).resolve()
                snapshot_project(project, revision["commit"], snapshot)
                return review(args, snapshot, [snapshot / p for p in paths], revision)
        return review(args, project, scope_files(project, args.diff_base, args.files), None)
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        ap.error(str(exc))


def review(args, project, scope, revision):
    # Only a caller-selected catalog or co-distributed sibling Skills; no guessed Host cache.
    skills = args.skills_root.resolve() if args.skills_root else HERE.parent.parent
    findings = chk.check_project(project, scope)
    for finding in findings:
        finding["tool"] = "check_spatial_code"
    tools = [
        {
            "tool": "check_spatial_code",
            "status": "completed",
            "detail": f"{len(findings)} candidates",
        }
    ]

    def invoke(name, cmd, valid_codes=(0, 1)):
        code, stdout, stderr = run(cmd, project)
        record = {
            "tool": name,
            "status": "completed" if code in valid_codes else "not_checked",
            "exit_code": code,
            "scope": "whole project context; triage against requested review scope",
            "stdout": stdout,
            "stderr": stderr,
        }
        tools.append(record)
        return record

    def skipped(name, detail):
        tools.append({"tool": name, "status": "skipped", "detail": detail})

    gate = skills / "spatial-sdk-guideline/scripts/check_experimental_api_opt_in.py"
    if gate.is_file():
        invoke("experimental-api", [sys.executable, "-I", str(gate), "--target", str(project)])
    else:
        skipped("experimental-api", "owner script is not installed")

    gate = skills / "spatial-sdk-scene-builder/scripts/check-placement-source.py"
    if gate.is_file():
        record = invoke(
            "placement", [sys.executable, "-I", str(gate), "--source-root", str(project)]
        )
        if record["status"] == "completed":
            try:
                data = json.loads(record["stdout"])
                if not isinstance(data, dict) or not isinstance(data.get("violations"), list):
                    raise ValueError("unexpected placement result")
                record["result"] = data
            except ValueError:
                record["status"] = "not_checked"
                record["detail"] = "invalid owner output; inspect stdout/stderr"
    else:
        skipped("placement", "owner script is not installed")

    uses_ui = any(
        "com.pico.spatial.ui.design" in p.read_text(encoding="utf-8", errors="replace")
        for p in chk.walk(project)
        if p.suffix == ".kt"
    )
    gate = skills / "spatial-design-to-app/scripts/verify-design-style.sh"
    bash = args.bash or (shutil.which("bash") if os.name != "nt" else None)
    if not uses_ui:
        skipped("design-style", "no SpatialUI design imports; review the app's own design system")
    elif not gate.is_file() or not bash:
        skipped(
            "design-style", "owner script or compatible Bash unavailable; Windows requires --bash"
        )
    elif not (args.design_color or args.no_design_colors):
        skipped(
            "design-style",
            "explicit --design-color or --no-design-colors required; --design-spec alone is insufficient",
        )
    else:
        # Run the original script to preserve its resource-relative paths. No temporary copy or WSL discovery.
        cmd = [bash, str(gate)]
        for color in args.design_color:
            cmd += ["--design-color", color]
        if args.no_design_colors:
            cmd.append("--no-design-colors")
        if args.design_spec:
            cmd += ["--design-spec", str(args.design_spec.resolve())]
        cmd += [str(project)]
        invoke("design-style", cmd)

    incomplete = any(t["status"] == "not_checked" for t in tools)
    report = {
        "project": str(args.project.resolve()),
        "scope": "whole project" if scope is None else [str(p.relative_to(project)) for p in scope],
        "revision": revision,
        "candidate_only": True,
        "tools": tools,
        "knowledge": {
            "status": "not_checked",
            "detail": "Local pre-pass does not query knowledge services; record versioned lookups in the review.",
        },
        "candidates": findings,
        "verification": "NOT_VERIFIED",
        "incomplete_execution": incomplete,
    }
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        (args.out / "review-candidates.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if incomplete else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
