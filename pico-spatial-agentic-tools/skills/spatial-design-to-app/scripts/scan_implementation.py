#!/usr/bin/env python3
"""Check application source and manifest invariants for every design source.

Run with --target <project> --generation-mode <new_project|existing_module>.
The result is written to.scratch/implementation_scan_result.json. Checks cover
container/entry legality, supported components and Button semantics. Exact design
values belong to the supplied design and the matching restoration review; this
scanner does not impose component-count, padding or typography defaults.
"""

from __future__ import annotations


import argparse


import json


import re


import subprocess


from collections.abc import Iterator


from pathlib import Path


from typing import Any


WINDOW_CONTAINERS = {"ON_PLAIN", "IN_VOLUME"}


STAGE_CONTAINERS = {"STAGE_MIXED", "STAGE_PROGRESSIVE", "STAGE_FULL"}


STAGE_MANIFEST_EXPECTATIONS = {
    "STAGE_MIXED": {
        "pico.spatial.stage.style": "1",
        "pico.spatial.stage.immersion": "0",
        "pico.spatial.stage.immersion_min": "0",
        "pico.spatial.stage.immersion_max": "0",
    },
    "STAGE_FULL": {
        "pico.spatial.stage.style": "3",
        "pico.spatial.stage.immersion": "100",
        "pico.spatial.stage.immersion_min": "100",
        "pico.spatial.stage.immersion_max": "100",
    },
}


DEFAULT_WINDOW_ROOT_PATTERN = r"\bDefaultWindowContainer\s*(?:\(|\{)"


DEFAULT_STAGE_ROOT_PATTERN = r"\bDefaultStage\s*(?:\(|\{)"


SECONDARY_WINDOW_PATTERN = r"\bWindowContainer\s*\("


SECONDARY_STAGE_PATTERN = r"\bStage\s*\("


STAGE_ONLY_API_PATTERNS = (
    r"\bWorldTrackingManager\b",  # com.pico.spatial.sense.world.WorldTrackingManager
    r"\bPlaneTrackingManager\b",  # com.pico.spatial.sense.plane.PlaneTrackingManager
    r"\bMeshTrackingManager\b",  # com.pico.spatial.sense.mesh.MeshTrackingManager
    r"\bWorldAnchor\b",  # com.pico.spatial.sense.world.WorldAnchor
    r"\bPlaneAnchor\b",  # com.pico.spatial.sense.plane.PlaneAnchor
    r"\bMeshAnchor\b",  # com.pico.spatial.sense.mesh.MeshAnchor
    r"\bWorldTrackingResult\b",  # sealed result type
    r"\bAnchorEntity\b",  # com.pico.spatial.core.ecs.AnchorEntity
    r"\bAnchorComponent\b",  # com.pico.spatial.core.ecs.AnchorComponent
    r"\bAnchorTarget\b",  # com.pico.spatial.core.ecs.anchor.AnchorTarget
    r"\b@RequiredFullSpace\b",  # com.pico.spatial.core.annotation.RequiredFullSpace
    r"\bscene\.rayCast\b",  # raycast on scene instance (Stage-only)
    r"\bscene\.convexCast\b",  # convex cast on scene instance
    r"\bcom\.pico\.spatial\.sense\.",  # any sensepack import is Stage-only
)


ENTRY_TOKENS = (
    "mainApp",
    "launch(::mainApp)",
    "SpatialLaunchActivity",
)


ALLOWED_SPATIAL_PACKAGE_PREFIXES = (
    "com.pico.spatial.ui.design",
    "com.pico.spatial.ui.foundation",
    "com.pico.spatial.ui.platform",
    "com.pico.spatial.foundation",
    "com.pico.spatial.scene",
    "com.pico.spatial.physics",
    "com.pico.spatial.input",
    "com.pico.spatial.entity",
    "com.pico.spatial.runtime",
)


def container_kind(container: str | None) -> str | None:
    if container in WINDOW_CONTAINERS:
        return "window"
    if container in STAGE_CONTAINERS:
        return "stage"
    return None


WINDOW_STYLE_TO_CONTAINER = {
    "1": "ON_PLAIN",
    "2": "IN_VOLUME",
}


STAGE_STYLE_TO_CONTAINER = {
    "1": "STAGE_MIXED",
    "2": "STAGE_PROGRESSIVE",
    "3": "STAGE_FULL",
}


def parse_manifest_meta(manifests: list[tuple[Path, str]]) -> dict[str, set[str]]:
    meta: dict[str, set[str]] = {}
    for _, text in manifests:
        for name, value in re.findall(
            r'android:name="([^"]+)"[\s\S]{0,200}?android:value="([^"]+)"',
            text,
        ):
            meta.setdefault(name, set()).add(value)
    return meta


def infer_container(
    manifests: list[tuple[Path, str]],
    kotlin_sources: list[tuple[Path, str]],
) -> tuple[str | None, list[str]]:
    """Infer the declared container from manifest meta-data.

    Falls back to the code root kind when the manifest only says *which* family
    the app is in without pinning a style value.
    """
    evidence: list[str] = []
    meta = parse_manifest_meta(manifests)

    stage_styles = meta.get("pico.spatial.stage.style", set())
    for value in sorted(stage_styles):
        if value in STAGE_STYLE_TO_CONTAINER:
            container = STAGE_STYLE_TO_CONTAINER[value]
            evidence.append(f"manifest pico.spatial.stage.style={value} -> {container}")
            return container, evidence

    window_styles = meta.get("pico.spatial.windowcontainer.style", set())
    for value in sorted(window_styles):
        if value in WINDOW_STYLE_TO_CONTAINER:
            container = WINDOW_STYLE_TO_CONTAINER[value]
            evidence.append(f"manifest pico.spatial.windowcontainer.style={value} -> {container}")
            return container, evidence

    # No explicit style value: fall back to the family declared in the manifest,
    # then to the root actually invoked in code.
    if "pico.spatial.stage.id" in meta:
        evidence.append("manifest declares pico.spatial.stage.id without style -> STAGE_MIXED")
        return "STAGE_MIXED", evidence
    if "pico.spatial.windowcontainer.id" in meta:
        evidence.append(
            "manifest declares pico.spatial.windowcontainer.id without style -> ON_PLAIN"
        )
        return "ON_PLAIN", evidence

    detected, root_evidence = detect_root_kind(kotlin_sources)
    evidence.extend(root_evidence)
    if detected == "stage":
        evidence.append("no manifest meta; code root DefaultStage -> STAGE_MIXED")
        return "STAGE_MIXED", evidence
    if detected == "window":
        evidence.append("no manifest meta; code root DefaultWindowContainer -> ON_PLAIN")
        return "ON_PLAIN", evidence
    return None, evidence


def collect_kotlin_files(target: Path) -> list[Path]:
    candidates: list[Path] = []
    for sub in ("src/main", "app/src/main", "src"):
        base = target / sub
        if base.exists():
            candidates.extend(base.rglob("*.kt"))
    if not candidates:
        candidates.extend(target.rglob("*.kt"))
    # de-dupe while preserving order
    seen: set[Path] = set()
    out: list[Path] = []
    for path in candidates:
        if path in seen:
            continue
        seen.add(path)
        out.append(path)
    return out


def collect_manifests(target: Path) -> list[Path]:
    out: list[Path] = []
    for sub in ("src/main/AndroidManifest.xml", "app/src/main/AndroidManifest.xml"):
        path = target / sub
        if path.exists():
            out.append(path)
    if not out:
        out.extend(target.rglob("AndroidManifest.xml"))
    return out


def read_text_safe(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def strip_comments_and_imports(text: str) -> str:
    text = re.sub(
        r"/\*.*?\*/",
        lambda match: "\n" * match.group(0).count("\n"),
        text,
        flags=re.DOTALL,
    )
    text = re.sub(r"^[ \t]*//.*$", "", text, flags=re.MULTILINE)
    text = re.sub(r"^[ \t]*import[ \t]+.*$", "", text, flags=re.MULTILINE)
    return text


def detect_root_kind(kotlin_sources: list[tuple[Path, str]]) -> tuple[str | None, list[str]]:
    """Returns (root_kind, evidence_lines).

    Only the *default* container (`DefaultWindowContainer` / `DefaultStage`)
    determines the root kind. Secondary `WindowContainer(id=...)` /
    `Stage(id=...)` blocks are runtime-opened auxiliary containers and are NOT
    treated as roots — a `DefaultWindowContainer` app may legally declare
    `Stage(id=...)` entries (shared-space default + open immersive stage on
    demand). "mixed" is reported ONLY when both *default* roots coexist.
    """
    evidence: list[str] = []
    has_default_window = False
    has_default_stage = False
    for path, text in kotlin_sources:
        body = strip_comments_and_imports(text)
        if re.search(DEFAULT_WINDOW_ROOT_PATTERN, body):
            has_default_window = True
            evidence.append(f"{path.name}: default window root 'DefaultWindowContainer'")
        if re.search(DEFAULT_STAGE_ROOT_PATTERN, body):
            has_default_stage = True
            evidence.append(f"{path.name}: default stage root 'DefaultStage'")
        if re.search(SECONDARY_WINDOW_PATTERN, body):
            evidence.append(f"{path.name}: secondary WindowContainer(id=...) (not a root)")
        if re.search(SECONDARY_STAGE_PATTERN, body):
            evidence.append(f"{path.name}: secondary Stage(id=...) (not a root)")
    if has_default_window and has_default_stage:
        return "mixed", evidence
    if has_default_window:
        return "window", evidence
    if has_default_stage:
        return "stage", evidence
    return None, evidence


def check_root_match(
    container: str | None,
    kotlin_sources: list[tuple[Path, str]],
) -> dict[str, Any]:
    declared_kind = container_kind(container)
    detected, evidence = detect_root_kind(kotlin_sources)

    failures: list[str] = []
    if declared_kind is None:
        failures.append(
            "could not determine the app container from AndroidManifest meta-data "
            "(pico.spatial.windowcontainer.* / pico.spatial.stage.*) or from a "
            "DefaultWindowContainer / DefaultStage root in code"
        )
    elif detected is None:
        failures.append(
            "no DefaultWindowContainer / DefaultStage / WindowContainer / Stage root invocation found in code"
        )
    elif detected == "mixed":
        failures.append(
            "code declares BOTH a DefaultWindowContainer and a DefaultStage; "
            "only one default root is allowed (secondary WindowContainer(id=...) / "
            "Stage(id=...) are fine and do not count as roots)"
        )
    elif detected != declared_kind:
        failures.append(
            f"manifest declares {container} ({declared_kind}) but code root is {detected}"
        )
    return {
        "passed": not failures,
        "failures": failures,
        "evidence": evidence,
    }


def check_entry_wired(kotlin_sources: list[tuple[Path, str]]) -> dict[str, Any]:
    found: dict[str, list[str]] = {token: [] for token in ENTRY_TOKENS}
    for path, text in kotlin_sources:
        for token in ENTRY_TOKENS:
            if token in text:
                found[token].append(path.name)
    failures: list[str] = []
    if not found["mainApp"]:
        failures.append("no `mainApp` entry function found in any.kt file")
    return {
        "passed": not failures,
        "failures": failures,
        "evidence": {token: sorted(set(files)) for token, files in found.items() if files},
    }


def check_manifest_consistency(
    container: str | None,
    manifests: list[tuple[Path, str]],
) -> dict[str, Any]:
    if container == "STAGE_PROGRESSIVE":
        meta = parse_manifest_meta(manifests)
        failures = []
        if not meta.get("pico.spatial.stage.id"):
            failures.append("Stage flow is missing pico.spatial.stage.id")
        if meta.get("pico.spatial.stage.style") != {"2"}:
            failures.append("Progressive Stage requires pico.spatial.stage.style=2")
        values = []
        for suffix in ("immersion_min", "immersion", "immersion_max"):
            name = f"pico.spatial.stage.{suffix}"
            try:
                raw = meta[name]
                if len(raw) != 1:
                    raise ValueError("conflicting values")
                values.append(float(next(iter(raw))))
            except (KeyError, ValueError):
                failures.append(f"Progressive Stage requires one numeric {name} value")
        if len(values) == 3 and not (0 <= values[0] <= values[1] <= values[2] <= 100):
            failures.append("Progressive Stage requires 0 <= min <= immersion <= max <= 100")
        return {
            "passed": not failures,
            "failures": failures,
            "evidence": {
                "stage_manifest": {
                    name: sorted(value)
                    for name, value in meta.items()
                    if name.startswith("pico.spatial.stage.")
                }
            },
        }

    failures: list[str] = []
    evidence: dict[str, Any] = {}
    if not manifests:
        return {
            "passed": True,
            "failures": [],
            "evidence": {"note": "no AndroidManifest.xml found; skipped"},
        }
    has_windowcontainer_meta = False
    has_in_volume_style = False
    manifest_meta: dict[str, set[str]] = {}
    for path, text in manifests:
        if "pico.spatial.windowcontainer.id" in text:
            has_windowcontainer_meta = True
            evidence[path.name] = "declares pico.spatial.windowcontainer.id"
        if "pico.spatial.windowcontainer.style" in text and 'value="2"' in text:
            has_in_volume_style = True
        for meta_name, meta_value in re.findall(
            r'android:name="([^"]+)"\s+android:value="([^"]+)"',
            text,
        ):
            manifest_meta.setdefault(meta_name, set()).add(meta_value)
    declared_kind = container_kind(container)
    if declared_kind == "window":
        if not has_windowcontainer_meta:
            failures.append(
                "WindowContainer flow but manifest is missing pico.spatial.windowcontainer.id meta-data"
            )
        if container == "IN_VOLUME" and not has_in_volume_style:
            failures.append(
                "container=IN_VOLUME but manifest does not set pico.spatial.windowcontainer.style=2"
            )
    elif declared_kind == "stage":
        if "pico.spatial.stage.id" not in manifest_meta:
            failures.append("Stage flow but manifest is missing pico.spatial.stage.id meta-data")
        expected = STAGE_MANIFEST_EXPECTATIONS.get(str(container), {})
        for name, expected_value in expected.items():
            actual_values = manifest_meta.get(name, set())
            if expected_value not in actual_values:
                actual = ", ".join(sorted(actual_values)) if actual_values else "<missing>"
                failures.append(
                    f"container={container} expects {name}={expected_value}, got {actual}"
                )
        if expected:
            evidence["stage_manifest"] = {
                name: sorted(manifest_meta.get(name, set())) for name in expected.keys()
            }
    return {"passed": not failures, "failures": failures, "evidence": evidence}


def check_stage_api_legality(
    container: str | None,
    kotlin_sources: list[tuple[Path, str]],
) -> dict[str, Any]:
    declared_kind = container_kind(container)
    hits: list[str] = []
    compiled = [re.compile(p) for p in STAGE_ONLY_API_PATTERNS]
    for path, text in kotlin_sources:
        for pattern in compiled:
            for match in pattern.finditer(text):
                hits.append(f"{path.name}: {match.group(0)}")

    # A window-default app MAY legally declare a secondary `Stage(id=...)` block
    # and use Stage-only APIs inside it (shared-space default + open immersive
    # stage on demand). Detect any secondary stage so we don't hard-fail that
    # legitimate pattern; regex can't scope which block an API sits in, so we
    # degrade to a warning instead of a failure when a secondary stage exists.
    has_secondary_stage = any(
        re.search(SECONDARY_STAGE_PATTERN, strip_comments_and_imports(text))
        for _, text in kotlin_sources
    )

    failures: list[str] = []
    warnings: list[str] = []
    if hits and declared_kind == "window":
        if has_secondary_stage:
            warnings.append(
                "WindowContainer default root uses Stage-only API symbols; this is "
                "legal only if they live inside a secondary Stage(id=...) block — "
                "verify scope: " + ", ".join(sorted(set(hits)))
            )
        else:
            failures.append(
                "WindowContainer flow uses Stage-only API symbols with no secondary "
                "Stage(id=...) declared: " + ", ".join(sorted(set(hits)))
            )
    return {"passed": not failures, "failures": failures, "warnings": warnings, "evidence": hits}


_IMPORT_RE = re.compile(r"^\s*import\s+([\w.]+)", re.MULTILINE)


def check_whitelist_components(
    kotlin_sources: list[tuple[Path, str]],
) -> dict[str, Any]:
    suspicious: dict[str, list[str]] = {}
    for path, text in kotlin_sources:
        for match in _IMPORT_RE.finditer(text):
            symbol = match.group(1)
            if symbol.startswith("com.pico.spatial."):
                if not any(symbol.startswith(p) for p in ALLOWED_SPATIAL_PACKAGE_PREFIXES):
                    suspicious.setdefault(symbol, []).append(path.name)
    failures: list[str] = []
    # Suspicious imports are reported as warnings (no failure) — they only
    # become failures when they look clearly invented (no `.` after the prefix).
    for symbol in suspicious:
        if symbol.endswith("."):
            failures.append(f"malformed spatial import: {symbol}")
    return {
        "passed": not failures,
        "failures": failures,
        "warnings": [
            f"unrecognized spatial import (verify against whitelist): {sym}"
            for sym in sorted(suspicious)
        ],
    }


def _invocations(combined_body: str, names: set[str]) -> set[str]:
    """Which of `names` are actually invoked (`Name(`, `Name {`, `Name<`)."""
    found: set[str] = set()
    for name in names:
        if re.search(rf"\b{re.escape(name)}\s*[\(<{{]", combined_body):
            found.add(name)
    return found


def _matching_parenthesis(text: str, opening_index: int) -> int | None:
    depth = 0
    quote: str | None = None
    escaped = False
    for index in range(opening_index, len(text)):
        char = text[index]
        if quote:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == quote:
                quote = None
            continue
        if char in {'"', "'"}:
            quote = char
        elif char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
            if depth == 0:
                return index
    return None


def _button_calls(text: str) -> Iterator[tuple[int, str, int]]:
    for match in re.finditer(r"\bButton\s*\(", text):
        opening_index = text.find("(", match.start())
        closing_index = _matching_parenthesis(text, opening_index)
        if closing_index is None:
            continue
        lambda_index = closing_index + 1
        while lambda_index < len(text) and text[lambda_index].isspace():
            lambda_index += 1
        if lambda_index < len(text) and text[lambda_index] == "{":
            yield match.start(), text[opening_index + 1 : closing_index], lambda_index + 1


def check_button_container_semantics(
    kotlin_sources: list[tuple[Path, str]],
) -> dict[str, Any]:
    """Reject generated Button content containers; comments cannot suppress failures."""
    findings: dict[tuple[str, int], set[str]] = {}
    for path, text in kotlin_sources:
        body = strip_comments_and_imports(text)
        for start, arguments, content_start in _button_calls(body):
            line = body.count("\n", 0, start) + 1
            content_prefix = body[content_start : content_start + 120]
            reasons: set[str] = set()
            if re.match(r"\s*Column\s*[\(\{]", content_prefix):
                reasons.add("wraps a Column")
            if re.search(r"\benabled\s*=\s*false\b", arguments) and re.search(
                r"\bonClick\s*=\s*\{\s*\}", arguments
            ):
                reasons.add("is disabled with an empty onClick")
            if reasons:
                findings.setdefault((path.name, line), set()).update(reasons)

    failures = [
        f"{file}:{line} Button {' and '.join(sorted(reasons))}; Button is a concise "
        "command, not a card, selectable rich layout, metadata group, or read-only "
        "surface. Prefer ListItem, a custom layout with spatial hover plus "
        "clickable/selectable, or a plain read-only layout. Generated Button content "
        "is limited to a concise command label, optional icons, and loading state; "
        "focus, hover, click requirements, and comments do not grant an exemption."
        for (file, line), reasons in sorted(findings.items())
    ]
    return {
        "passed": not failures,
        "failures": failures,
        "warnings": [],
        "evidence": {
            "findings": [
                {"file": file, "line": line, "reasons": sorted(reasons)}
                for (file, line), reasons in sorted(findings.items())
            ],
        },
    }


def check_root_change_guard(target: Path, generation_mode: str) -> dict[str, Any]:
    """Guard against silently switching an existing module's root architecture.

    Compare the committed manifest with the current source instead of trusting
    a declared root-preservation flag.

    Only meaningful for `existing_module` runs inside a git work tree; anywhere
    else it reports skipped rather than inventing a verdict.
    """
    if generation_mode != "existing_module":
        return {
            "passed": True,
            "failures": [],
            "evidence": {"note": f"generation_mode={generation_mode}; guard not applicable"},
        }

    manifests = collect_manifests(target)
    if not manifests:
        return {
            "passed": True,
            "failures": [],
            "evidence": {"note": "no AndroidManifest.xml found; skipped"},
        }

    failures: list[str] = []
    warnings: list[str] = []
    evidence: dict[str, Any] = {}
    for manifest in manifests:
        try:
            completed = subprocess.run(
                ["git", "show", f"HEAD:./{manifest.relative_to(target).as_posix()}"],
                cwd=target,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                check=False,
            )
        except (OSError, ValueError):
            warnings.append(f"could not read git history for {manifest.name}; guard skipped")
            continue
        if completed.returncode != 0 or not completed.stdout.strip():
            warnings.append(f"{manifest.name} has no committed baseline; guard skipped")
            continue

        before, _ = infer_container([(manifest, completed.stdout)], [])
        after, _ = infer_container([(manifest, read_text_safe(manifest))], [])
        evidence[manifest.name] = {"before": before, "after": after}
        if before and after and container_kind(before) != container_kind(after):
            failures.append(
                f"{manifest.name}: root architecture changed from {before} to {after}. "
                "Switching a WindowContainer app to Stage (or back) changes the app architecture: "
                "confirm it against the task and update the manifest, entry "
                "chain, coordinates, and ornaments together — not as a build-time fix."
            )

    return {
        "passed": not failures,
        "failures": failures,
        "warnings": warnings,
        "evidence": evidence,
    }


def check_components(kotlin):
    """Check known Native calls against the maintained component catalog."""
    catalog = json.loads(
        (Path(__file__).resolve().parents[1] / "app-reference/catalog.json").read_text()
    )
    allowed = {
        name for family in catalog["families"].values() for name in family["nativeComponents"]
    }
    body = "\n".join(strip_comments_and_imports(text) for _, text in kotlin)
    used = _invocations(body, allowed)
    invented = _invocations(body, set(catalog["unavailableSdkComponents"]))
    failures = [
        f"unavailable SDK component {name}; use app-reference/catalog.json and its "
        "component material, or report a blocking Material issue without a placeholder"
        for name in sorted(invented)
    ]
    return {
        "passed": not failures,
        "failures": failures,
        "warnings": (
            []
            if used
            else [
                "No catalogued SpatialUI component call found; review actual source against "
                "the actual design and app-reference/components. Do not add components "
                "merely to satisfy a component count."
            ]
        ),
        "evidence": {"used_components": sorted(used)},
    }


def scan(target: Path, generation_mode: str = "new_project"):
    kotlin = [(p, read_text_safe(p)) for p in collect_kotlin_files(target)]
    manifests = [(p, read_text_safe(p)) for p in collect_manifests(target)]
    container, evidence = infer_container(manifests, kotlin)
    # Reuse source invariants. Visual parameter expectations belong to the
    # accepted design and its source review, not an older page-layout convention.
    checks = {
        "root_match": check_root_match(container, kotlin),
        "entry_wired": check_entry_wired(kotlin),
        "manifest_consistency": check_manifest_consistency(container, manifests),
        "stage_api_legality": check_stage_api_legality(container, kotlin),
        "whitelist_components": check_whitelist_components(kotlin),
        "catalog_components": check_components(kotlin),
        "button_container_semantics": check_button_container_semantics(kotlin),
        "root_change_guard": check_root_change_guard(target, generation_mode),
    }
    failures = [
        f"[{name}] {v}" for name, result in checks.items() for v in result.get("failures", [])
    ]
    warnings = [
        f"[{name}] {v}" for name, result in checks.items() for v in result.get("warnings", [])
    ]
    result = {
        "schema_version": 2,
        "passed": not failures,
        "container": container,
        "container_evidence": evidence,
        "checks": checks,
        "scanned": {"kotlin_files": len(kotlin), "manifest_files": len(manifests)},
        "failures_or_explicit_none": failures or "none",
        "warnings_or_explicit_none": warnings or "none",
    }
    scratch = target / ".scratch"
    scratch.mkdir(exist_ok=True)
    (scratch / "implementation_scan_result.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, type=Path)
    parser.add_argument(
        "--generation-mode", required=True, choices=("new_project", "existing_module")
    )
    args = parser.parse_args()
    result = scan(args.target.resolve(), args.generation_mode)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
