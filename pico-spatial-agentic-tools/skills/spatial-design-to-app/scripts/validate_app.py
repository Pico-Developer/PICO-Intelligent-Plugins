#!/usr/bin/env python3
"""Validate application source and optionally the build and runtime."""

from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
from uuid import uuid4
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
SKILLS = SCRIPTS.parent.parent


def write_json(path: Path, value):
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def summary(path: Path, status: str, **extra):
    write_json(
        path,
        {
            "passed": status == "passed",
            "operational": status == "passed" and extra.get("scope") == "runtime",
            "clean": status == "passed",
            "stale": status == "running",
            "status": status,
            "warnings": [],
            "skips": [],
            **extra,
        },
    )


def style_source_roots(target: Path, configured=None):
    """Keep style rules inside production source trees, never the plugin tree."""
    candidates = (
        [target / root for root in configured]
        if configured
        else [
            target / module / "src/main" / language
            for module in (".", "app")
            for language in ("java", "kotlin")
        ]
    )
    if configured and any(not path.is_dir() for path in candidates):
        raise ValueError("Every --source-root must name an existing production source directory.")
    roots = list(dict.fromkeys(path.resolve() for path in candidates if path.is_dir()))
    if not roots:
        raise ValueError(
            "Cannot resolve production sources; pass --source-root for each source directory."
        )
    return roots


def validate(
    target: Path,
    generation_mode: str,
    run=subprocess.run,
    source_roots=None,
    scope: str = "source",
    design_colors=None,
    reviewed_preview: bool = False,
    no_design_colors: bool = False,
    display_p3: bool = False,
):
    scratch = target / ".scratch"
    scratch.mkdir(exist_ok=True)
    receipt = scratch / "verification_summary.json"
    context = {"scope": scope}
    summary(receipt, "running", **context)
    warnings = []
    checks = []
    exit_code = 1

    def stage(name, command):
        nonlocal exit_code
        log = scratch / f"{name}.log"
        print(f"[app-validate] {name}", flush=True)
        with log.open("w", encoding="utf-8") as output:
            result = run(
                [str(v) for v in command],
                stdout=output,
                stderr=subprocess.STDOUT,
                check=False,
            )
        text = log.read_text(encoding="utf-8", errors="replace")
        checks.append({"name": name, "passed": result.returncode == 0, "log": str(log)})
        if name == "implementation" and result.returncode == 0:
            report = json.loads((scratch / "implementation_scan_result.json").read_text())
            findings = report.get("warnings_or_explicit_none", [])
            if isinstance(findings, list):
                warnings.extend(f"[implementation] {finding}" for finding in findings)
        elif name == "architecture" and result.returncode == 0:
            report = json.loads((scratch / "architecture_check_result.json").read_text())
            warnings.extend(
                f"[architecture:{finding['rule']}] {finding['message']}"
                for finding in report.get("findings", [])
                if finding.get("severity") == "warning"
            )
        if name == "design_style":

            def count(kind):
                match = re.search(rf"{kind}:\s+(\d+)", text)
                return int(match.group(1)) if match else 0

            write_json(
                scratch / "design_style_result.json",
                {
                    "passed": result.returncode == 0,
                    "skipped": False,
                    "log": str(log),
                    "summary": {
                        "errors": count("errors"),
                        "warnings": count("warnings"),
                    },
                    "failures": [line for line in text.splitlines() if line.startswith("[error]")],
                },
            )
            warnings.extend(line for line in text.splitlines() if line.startswith("[warning]"))
        if result.returncode:
            exit_code = result.returncode if result.returncode > 0 else 128 - result.returncode
            print("\n".join(text.splitlines()[-80:]), file=sys.stderr)
            raise RuntimeError(f"{name} failed; see {log}")

    try:
        if scope not in {"source", "build", "runtime"}:
            raise ValueError(f"Unknown check scope: {scope}")
        if reviewed_preview:
            if scope != "runtime":
                raise ValueError("--reviewed-preview requires --checks runtime")
            if not (scratch / "preview-regions.json").is_file():
                raise ValueError("Missing reviewed Preview region index")
            stage(
                "verification_begin",
                ["node", str(SCRIPTS / "verification-summary.mjs"), "begin", str(target)],
            )
        if no_design_colors and design_colors:
            raise ValueError("--no-design-colors conflicts with custom colors")
        if display_p3 and not design_colors:
            raise ValueError("--display-p3 requires --design-color")
        if not design_colors and not no_design_colors:
            raise ValueError("Pass --design-color or explicitly assert --no-design-colors")
        python = sys.executable
        stage(
            "implementation",
            [
                python,
                SCRIPTS / "scan_implementation.py",
                "--target",
                target,
                "--generation-mode",
                generation_mode,
            ],
        )
        stage(
            "experimental_api",
            [
                python,
                SKILLS / "spatial-sdk-guideline/scripts/check_experimental_api_opt_in.py",
                "--target",
                target,
            ],
        )
        stage(
            "architecture",
            [python, SCRIPTS / "check_architecture.py", "--target", target],
        )
        colors = {}
        for entry in design_colors or []:
            name, separator, color = entry.partition("=")
            if (
                not separator
                or not name
                or not re.fullmatch(r"#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?", color)
            ):
                raise ValueError("--design-color expects name=#RRGGBB or name=#RRGGBBAA")
            if name in colors and colors[name].lower() != color.lower():
                raise ValueError(f"Conflicting --design-color values for {name}")
            colors[name] = color
        color_args = (
            [arg for name, color in colors.items() for arg in ("--design-color", f"{name}={color}")]
            if colors
            else ["--no-design-colors"]
        )
        stage(
            "design_style",
            [
                "bash",
                SCRIPTS / "verify-design-style.sh",
                *style_source_roots(target, source_roots),
                *color_args,
                *(["--display-p3"] if display_p3 else []),
            ],
        )
        run_id = uuid4().hex
        if scope in {"build", "runtime"}:
            stage(
                "gradle_validation",
                [python, SCRIPTS / "gradle_verification.py", "verify", target, "--run-id", run_id],
            )
        if scope == "runtime":
            stage(
                "runtime_launch",
                [
                    "bash",
                    SCRIPTS / "runtime_launch_check.sh",
                    target,
                    "--build-result",
                    scratch / "gradle_validation_result.json",
                    "--run-id",
                    run_id,
                ],
            )
        summary(
            receipt,
            "passed",
            **context,
            warnings=warnings,
            checks=checks,
        )
        if reviewed_preview:
            stage(
                "verification_complete",
                ["node", str(SCRIPTS / "verification-summary.mjs"), "complete", str(target)],
            )
        return 0
    except (OSError, ValueError, RuntimeError, KeyboardInterrupt) as error:
        if isinstance(error, KeyboardInterrupt):
            exit_code = getattr(error, "exit_code", 130)
        status = "cancelled" if exit_code in (130, 143) else "failed"
        reason = str(error) or "Validation interrupted"
        summary(
            receipt,
            status,
            **context,
            warnings=warnings,
            checks=checks,
            failure=reason,
            exit_code=exit_code,
        )
        print(f"[app-validate] {reason}", file=sys.stderr)
        return exit_code


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    # Invalidate any earlier clean receipt even when later argument parsing fails.
    if argv and Path(argv[0]).is_dir():
        scratch = Path(argv[0]) / ".scratch"
        scratch.mkdir(exist_ok=True)
        summary(
            scratch / "verification_summary.json",
            "failed",
            failure="Validation has not completed",
        )
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    parser.add_argument(
        "--generation-mode", required=True, choices=("new_project", "existing_module")
    )
    parser.add_argument(
        "--source-root",
        action="append",
        type=Path,
        help="Production source directory, relative to target or absolute; repeat for multiple modules/custom source sets. Defaults to src/main/{java,kotlin} under target and target/app.",
    )
    colors = parser.add_mutually_exclusive_group()
    colors.add_argument(
        "--no-design-colors",
        action="store_true",
        help="Assert the task has no custom design colors.",
    )
    colors.add_argument(
        "--design-color",
        action="append",
        help="Custom color name=#RRGGBB or name=#RRGGBBAA; repeat for source-based design colors.",
    )
    parser.add_argument(
        "--display-p3", action="store_true", help="Treat the declared design colors as Display-P3."
    )
    parser.add_argument(
        "--reviewed-preview",
        action="store_true",
        help="Bind the runtime check receipt to .scratch/preview-regions.json.",
    )
    parser.add_argument(
        "--checks",
        choices=("source", "build", "runtime"),
        default="source",
        help="source checks; build includes source/build/tests; runtime adds install/launch.",
    )
    args = parser.parse_args(argv)
    if not args.target.is_dir():
        parser.error("target must be an existing project directory")
    return validate(
        args.target.resolve(),
        args.generation_mode,
        source_roots=args.source_root,
        scope=args.checks,
        design_colors=args.design_color,
        reviewed_preview=args.reviewed_preview,
        no_design_colors=args.no_design_colors,
        display_p3=args.display_p3,
    )


if __name__ == "__main__":

    def terminate(signum, _frame):
        error = KeyboardInterrupt("Validation terminated")
        error.exit_code = 128 + signum
        raise error

    signal.signal(signal.SIGTERM, terminate)
    raise SystemExit(main())
