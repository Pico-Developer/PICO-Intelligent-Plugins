#!/usr/bin/env python3
"""Static pre-pass for PICO Spatial SDK (Android/Kotlin) code review.

Finds *candidates* for the seven focus areas in references/focus-areas.md (F1–F7). Regex based, stdlib only, no build.
Comments and string contents are masked before matching. Every result must be confirmed by a
reviewer (location, failure scenario, evidence) before it is reported as a finding.

Usage:
    check_spatial_code.py --project <android-project-root> [--files f1.kt f2.kt ...] [--json]

Output (JSON): [{focus, rule, severity, confidence, file, line, message}]
Rule ids are stable script ids for fixtures and suppressions; `focus` is what the report uses.
severity: blocker|major|minor|info   confidence: likely|candidate
Exit code: 0 always (the orchestrator decides gates), 2 on invalid invocation.

Known limits: no type resolution or call graph; lifecycle pairing is per file; thread context is
inferred from enclosing blocks (withContext(Dispatchers.IO/Default), Thread{}, executors).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

SEV = ["blocker", "major", "minor", "info"]

# Script rule id -> (focus area in references/focus-areas.md, knowledge-base query that confirms the
# SDK fact behind it, or "" for general Kotlin/Android). Ids are opaque, stable keys for fixtures and
# suppressions; reports use the focus area. Every emitted id must be listed here (tested).
RULES = {
    "A11Y-01": ("F7", "InteractableComponent AccessibilityComponent actions"),
    "ECS-01": ("F1", "SpatialView entity ownership destroy"),
    "ECS-06": ("F1", "registerSystem unregisterSystem"),
    "ECS-10": ("F1", "scene.subscribe Cancellable cancel"),
    "GEN-CO-1": ("F1", ""),
    "GEN-CO-2": ("F1", ""),
    "GEN-UI-7": ("F1", ""),
    "CON-07": ("F1", "closeStage when window destroyed"),
    "CON-08": ("F1", "openWindowContainer tag"),
    "THR-01": ("F2", "Entity thread annotation MainThread"),
    "THR-03": ("F2", ""),
    "THR-04": ("F2", "mesh vertex upload thread"),
    "THR-05": ("F2", ""),
    "PERF-02": ("F2", ""),
    "RES-01": ("F2", "loadSuspend model bundle loading thread"),
    "ARC-01": ("F3", ""),
    "ARC-02": ("F3", "Entity lifetime container"),
    "GEN-MNT-4": ("F3", ""),
    "HC-01": ("F4", ""),
    "HC-02": ("F4", "SpatialUI theme color tokens"),
    "HC-04": ("F4", ""),
    "ECS-12": ("F4", "Entity setName allowed characters"),
    "CON-05": ("F5", "openStage result NotAllowed Error"),
    "GEN-ERR-1": ("F5", ""),
    "GEN-KT-1": ("F5", ""),
    "GEN-KT-2": ("F5", ""),
    "ERR-02": ("F5", ""),
    "INT-01": ("F5", "InteractableComponent CollisionComponent input"),
    "INT-02": ("F5", "detectSpatial gesture pointerInput"),
    "TST-01": ("F6", ""),
    "HC-03": ("F7", ""),
    "SEC-01": ("F7", "experimental API release store"),
    "SEC-03": ("F7", "RequiredFullSpace tracking provider"),
    "SEC-04": ("F7", ""),
    "CON-02": ("F7", "container activity setSpatialContent"),
    "CON-03": ("F7", "default container id manifest"),
    "CON-04": ("F7", "launchMode container activity"),
    "RES-09": ("F7", "noCompress asset loading"),
    "BLD-04": ("F7", ""),
}


def focus_of(rule: str) -> str:
    return RULES[rule][0]  # KeyError on an unmapped id is intended: the test suite catches it


def mask(src: str, preserve_strings: bool = False) -> str:
    """Mask comments and optionally strings/chars, preserving offsets and line breaks.

    Kotlin nested block comments are supported. Interpolation code is intentionally not parsed.
    """
    out = list(src)
    i, n = 0, len(src)
    while i < n:
        start = i
        comment = False
        if src.startswith("//", i):
            end = src.find("\n", i)
            i = n if end < 0 else end
            comment = True
        elif src.startswith("/*", i):
            depth = 1
            i += 2
            while i < n and depth:
                if src.startswith("/*", i):
                    depth += 1
                    i += 2
                elif src.startswith("*/", i):
                    depth -= 1
                    i += 2
                else:
                    i += 1
            comment = True
        elif src.startswith('"""', i):
            end = src.find('"""', i + 3)
            i = n if end < 0 else end + 3
        elif src[i] in ('"', "'"):
            quote = src[i]
            i += 1
            while i < n:
                if src[i] == "\\":
                    i = min(i + 2, n)
                elif src[i] == quote:
                    i += 1
                    break
                elif src[i] == "\n":
                    break
                else:
                    i += 1
        else:
            i += 1
            continue
        if comment or not preserve_strings:
            for j in range(start, i):
                if src[j] not in "\r\n":
                    out[j] = " "
    return "".join(out)


def block_end(lines: list[str], start: int, col: int = 0) -> int:
    """Line index closing the first brace block opened at/after (start, col)."""
    depth, opened = 0, False
    for i in range(start, len(lines)):
        for ch in lines[i][col:] if i == start else lines[i]:
            if ch == "{":
                depth += 1
                opened = True
            elif ch == "}":
                depth -= 1
                if opened and depth == 0:
                    return i
    return len(lines) - 1


class Ctx:
    def __init__(self, rel: str, raw: str):
        self.rel, self.raw = rel, raw
        self.code = mask(raw)
        self.lines = self.code.splitlines()
        self.raw_lines = raw.splitlines()
        self.out: list[dict] = []

    def add(self, rule, sev, conf, line, msg):
        self.out.append(
            {
                "rule": rule,
                "severity": sev,
                "confidence": conf,
                "file": self.rel,
                "line": line + 1,
                "message": msg,
            }
        )

    def blocks(self, opener: re.Pattern):
        for i, line_text in enumerate(self.lines):
            m = opener.search(line_text)
            if m:
                yield i, block_end(self.lines, i, m.start())


OFF_MAIN = re.compile(
    r"withContext\s*\(\s*Dispatchers\.(IO|Default)|launch\s*\(\s*Dispatchers\.(IO|Default)|"
    r"\bThread\s*\{|\bthread\s*\{|Executors\.|\.submit\s*\{|\bexecute\s*\{|onProvideData\s*\("
)
ECS_CALL = re.compile(
    r"\bEntity\s*\(\s*\)|\.components\s*(\.|\[)|\.addChild\s*\(|\.addEntity\s*\(|\.destroy\s*\(\s*\)|"
    r"\.setName\s*\(|setAccessibilityActions\s*\(|\.playAnimation\s*\(|\.playAudio\s*\("
)
SYNC_LOAD = re.compile(
    r"\b(Entity|AssetBundle)\.load\s*\(|\.loadModel\s*\(|GaussianSplattingResource\.loadFromMemory\s*\("
)
HOT_FN = re.compile(r"override\s+fun\s+update\s*\(\s*\w+\s*:\s*SceneUpdateContext")
ALLOC = re.compile(
    r"\b(floatArrayOf|intArrayOf|arrayOf|listOf|mutableListOf|ArrayList\s*\(|HashMap\s*\(|"
    r"\.map\s*\{|\.filter\s*\{|\.toList\s*\(|Vector3\s*\(|String\.format|\.format\s*\()"
)


def check_kotlin(c: Ctx) -> None:
    code_lines, code = c.lines, c.code

    # THR-01 / RES-02: ECS calls inside off-main blocks
    for s, e in c.blocks(OFF_MAIN):
        for j in range(s, e + 1):
            if ECS_CALL.search(code_lines[j]) and not re.search(
                r"withContext\s*\(\s*Dispatchers\.Main", "\n".join(code_lines[s : j + 1])
            ):
                c.add(
                    "THR-01",
                    "blocker",
                    "candidate",
                    j,
                    "Scene-like call inside a worker-context pattern: look up its required context and trace the actual caller before proposing dispatch changes.",
                )
                break

    # THR-03: blocking constructs
    for i, line_text in enumerate(code_lines):
        if re.search(r"\brunBlocking\s*[\({]", line_text):
            c.add(
                "THR-03",
                "major",
                "candidate",
                i,
                "runBlocking blocks its caller: establish calling context, reachability and cost before assigning impact.",
            )
        if re.search(r"\bGlobalScope\.", line_text):
            c.add(
                "GEN-CO-1",
                "minor",
                "likely",
                i,
                "GlobalScope coroutine has no owner and outlives the container. Prefer a lifecycle-bound scope.",
            )
        if re.search(r"\bCoroutineScope\s*\(\s*Dispatchers\.", line_text):
            c.add(
                "GEN-CO-2",
                "minor",
                "candidate",
                i,
                "Ad-hoc CoroutineScope: confirm an owner cancels it on dispose.",
            )
    for s, e in c.blocks(HOT_FN):
        for j in range(s + 1, e):
            if re.search(
                r"Thread\.sleep\s*\(|\brunBlocking\b|\bFile\s*\(|readText\s*\(", code_lines[j]
            ) or SYNC_LOAD.search(code_lines[j]):
                c.add(
                    "THR-03",
                    "blocker",
                    "likely",
                    j,
                    "Potential blocking operation in update: inspect the path and measure frame impact; constructing a File alone does not perform I/O.",
                )
            m = ALLOC.search(code_lines[j])
            if m and not re.search(r"\bLog\.|\bL\.|log\(", code_lines[j]):
                c.add(
                    "PERF-02",
                    "minor",
                    "candidate",
                    j,
                    f"Allocation `{m.group(1)}` in System.update: GC risk. Candidate only; prove with a trace.",
                )

    # RES-01: synchronous loads outside an IO block
    io_ranges = [(s, e) for s, e in c.blocks(re.compile(r"withContext\s*\(\s*Dispatchers\.IO"))]
    for i, line_text in enumerate(code_lines):
        if (
            SYNC_LOAD.search(line_text)
            and not re.search(r"Suspend\s*\(", line_text)
            and not any(s <= i <= e for s, e in io_ranges)
        ):
            c.add(
                "RES-01",
                "major",
                "candidate",
                i,
                "Synchronous-looking load outside an explicit IO block: verify caller, loading contract and measured latency before proposing a suspend or worker path.",
            )

    # ECS-12: hyphen in setName literal (use raw text for string content)
    for i, line_text in enumerate(c.raw_lines):
        if re.search(r'\.setName\s*\(\s*"[^"$]*-[^"]*"\s*\)', line_text) or re.search(
            r'setName\s*\(\s*"[^"]*\$\{[^}]*\}[^"]*-', line_text
        ):
            c.add(
                "ECS-12",
                "minor",
                "candidate",
                i,
                "Hyphen in a name literal: identify the receiver and query the naming contract for the selected SDK; do not rename without evidence of a constraint.",
            )

    # ECS-06: registerSystem without unregisterSystem
    for m in re.finditer(r"registerSystem\s*<\s*(\w+)\s*>", code):
        if not re.search(r"unregisterSystem\s*<\s*" + m.group(1) + r"\s*>", code):
            c.add(
                "ECS-06",
                "major",
                "candidate",
                code[: m.start()].count("\n"),
                f"registerSystem<{m.group(1)}> without a matching unregisterSystem visible here: inspect cross-file/SDK cleanup and actual ownership.",
            )

    # ECS-10: subscribe result discarded
    for i, line_text in enumerate(code_lines):
        if re.search(r"^\s*[\w.\]\)]*\.subscribe\s*[<(]", line_text) and not re.search(
            r"(=|return|\+=|add\(|\.also|\.let)", line_text.split(".subscribe")[0]
        ):
            c.add(
                "ECS-10",
                "major",
                "candidate",
                i,
                "Subscription result is not visibly retained: inspect its type, owner and cancellation path, including automatic cleanup.",
            )

    # ECS-01: SpatialView adding entities without any destroy in this file
    sv = re.search(r"\bSpatialView\s*\(", code)
    if (
        sv
        and re.search(r"\bEntity\s*\(|\.load(Suspend)?\s*\(|loadModel|\.addEntity\s*\(", code)
        and not re.search(r"\.destroy\s*\(", code)
    ):
        c.add(
            "ECS-01",
            "major",
            "candidate",
            code[: sv.start()].count("\n"),
            "SpatialView adds entities without an explicit destroy visible here: query ownership/cleanup and inspect helpers before claiming a leak.",
        )

    # INT-01: Interactable without Collision (file level), hover prerequisites
    if (
        "InteractableComponent(" in code
        and "CollisionComponent(" not in code
        and "SpatialModelView" not in code
    ):
        i = code[: code.index("InteractableComponent(")].count("\n")
        c.add(
            "INT-01",
            "major",
            "candidate",
            i,
            "InteractableComponent appears without CollisionComponent here: verify the input contract and cross-file component construction.",
        )
    if "HoverEffectComponent(" in code and "InteractableComponent(" not in code:
        i = code[: code.index("HoverEffectComponent(")].count("\n")
        c.add(
            "INT-01",
            "minor",
            "candidate",
            i,
            "Hover component has no nearby interaction component: query prerequisites and check the actual hierarchy.",
        )

    # INT-02: multiple detectSpatial* in one pointerInput
    for s, e in c.blocks(re.compile(r"pointerInput\s*\(")):
        hits = [j for j in range(s, e + 1) if re.search(r"\bdetectSpatial\w+\s*\(", code_lines[j])]
        if len(hits) > 1:
            c.add(
                "INT-02",
                "major",
                "likely",
                hits[1],
                "Multiple gesture recognizers share a pointerInput block: inspect suspension/completion and concurrency before deciding whether later recognizers are reachable.",
            )

    # CON-05: openStage result not bound or branched on
    for i, line_text in enumerate(code_lines):
        if (
            re.search(r"\bopenStage\s*\(", line_text)
            and not re.search(r"^\s*import\b", line_text)
            and not re.search(
                r"(\bval\b|\bvar\b|=|\bwhen\b|\breturn\b)[^\n]*\bopenStage\s*\(",
                line_text.replace("==", ""),
            )
        ):
            c.add(
                "CON-05",
                "minor",
                "likely",
                i,
                "openStage result has no binding/branch visible here: verify failure modes and the user recovery path.",
            )
        elif re.search(r"\bopenStage\s*\(", line_text) and re.search(
            r"Log\.\w\s*\(|\blog\s*\(", line_text
        ):
            c.add(
                "CON-05",
                "minor",
                "likely",
                i,
                "openStage result appears only in a log: verify whether callers also surface failure and restore UI state.",
            )
        if re.search(r"openWindowContainer\s*\(\s*[^,)]+\)", line_text):
            c.add(
                "CON-08",
                "minor",
                "candidate",
                i,
                "Window open call has no explicit tag visible here: query reuse semantics and check repeated-call behaviour.",
            )

    # SEC-03: Full-Space-only providers started outside a Stage/immersive path.
    # A helper (e.g. `start()`) is fine when every caller in this file is itself a Stage path.
    stage_name = re.compile(r"stage|immersive|fullspace", re.I)

    def enclosing_fn(k: int) -> str:
        return next(
            (
                m.group(1)
                for q in range(k, -1, -1)
                if (m := re.search(r"\bfun\s+(\w+)", code_lines[q]))
            ),
            "",
        )

    def stage_only(fn: str, depth: int = 0) -> bool:
        if not fn or depth > 3:
            return False
        if stage_name.search(fn):
            return True
        callers = [
            k
            for k, line_text in enumerate(code_lines)
            if re.search(r"(?<![\w.])" + re.escape(fn) + r"\s*\(", line_text)
            and not re.search(r"\bfun\s+" + re.escape(fn) + r"\b", line_text)
        ]
        return bool(callers) and all(stage_only(enclosing_fn(k), depth + 1) for k in callers)

    for i, line_text in enumerate(code_lines):
        if re.search(r"\.start\s*\(\s*\)", line_text) and re.search(
            r"(HMDTrackingProvider|HandTrackingProvider|BodyTrackingProvider|EyeTrackingProvider|DataProvider|WorldTrackingManager)",
            code,
        ):
            fn = enclosing_fn(i)
            window = "\n".join(code_lines[max(0, i - 3) : i + 1])
            if re.search(r"Provider|hmd|tracking", window, re.I) and not stage_only(fn):
                c.add(
                    "SEC-03",
                    "minor",
                    "candidate",
                    i,
                    f"Tracking provider started in '{fn}', whose name/call sites do not identify a Stage path. Query this provider's space/lifetime requirements; names are only a heuristic.",
                )

    # CON-07: a file that opens a Stage and has dispose handling should close it on dispose
    if (
        re.search(r"\bopenStage\s*\(", code)
        and "onDispose" in code
        and not re.search(r"onDispose\s*\{[\s\S]{0,1200}?closeStage", code)
    ):
        i = code[: re.search(r"\bopenStage\s*\(", code).start()].count("\n")
        c.add(
            "CON-07",
            "minor",
            "candidate",
            i,
            "openStage here, but no closeStage in an onDispose: the Stage can outlive the window that opened it.",
        )

    # GEN-UI-7: SDK objects held in a plain local `var` inside a @Composable (lost on recomposition)
    for s0, e0 in c.blocks(re.compile(r"@Composable")):
        for j in range(s0, e0 + 1):
            if re.match(
                r"^\s+var\s+\w+\s*:\s*\w*(Entity|Scene|Resource|Provider|Player)\w*\?\s*=\s*null",
                code_lines[j],
            ):
                c.add(
                    "GEN-UI-7",
                    "minor",
                    "likely",
                    j,
                    "SDK object in a plain local var inside a composable: recomposition resets it, so dispose code may miss what it created. Hold it in remember { }.",
                )

    if "InteractableComponent" in code and "AccessibilityComponent" not in code:
        c.add(
            "A11Y-01",
            "major",
            "candidate",
            0,
            "Interactive target without an accessibility component visible in this file; follow the accessibility owner to check cross-file authorship and the applicable contract.",
        )

    # CON-02: setContent/setContentView in activities of a spatial app
    for i, line_text in enumerate(code_lines):
        if re.search(r"\bsetContentView\s*\(|^\s*setContent\s*\{", line_text):
            c.add(
                "CON-02",
                "minor",
                "candidate",
                i,
                "setContent/setContentView call: identify the activity's role and check its entry/container contract; phone-only paths may be intentional.",
            )

    # GEN-KT-1: !! on nullable SDK results
    for i, line_text in enumerate(code_lines):
        if re.search(
            r"(\.entity|\.scene|latestData|attachments\.entity\([^)]*\)|\.parent)\s*!!", line_text
        ):
            c.add(
                "GEN-KT-1",
                "minor",
                "candidate",
                i,
                "`!!` on an SDK-nullable value: crashes when the entity/scene/data is not ready.",
            )

    # GEN-ERR-1: swallowed / broad catches
    for i, line_text in enumerate(code_lines):
        if re.search(r"catch\s*\(\s*\w+\s*:\s*\w+\s*\)\s*\{\s*\}", line_text):
            c.add(
                "GEN-ERR-1",
                "minor",
                "likely",
                i,
                "Empty catch: the failure becomes invisible. Log once or handle.",
            )
        elif re.search(r"catch\s*\(\s*\w+\s*:\s*Throwable\s*\)", line_text):
            c.add(
                "GEN-ERR-1",
                "minor",
                "candidate",
                i,
                "catch Throwable also swallows Errors (OOM, linkage). Catch the SDK exception type.",
            )

    # GEN-UI-6 / THR-05: StateFlow read-modify-write
    for i, line_text in enumerate(code_lines):
        if re.search(r"(\w+)\.value\s*=\s*\1\.value\.copy\s*\(", line_text):
            c.add(
                "THR-05",
                "minor",
                "likely",
                i,
                "StateFlow read-modify-write loses updates when two threads write. Use update { it.copy(...) }.",
            )

    # SEC-04: exported receiver without debug gate; parsing that throws inside onReceive
    for i, line_text in enumerate(code_lines):
        if "RECEIVER_EXPORTED" in line_text and "BuildConfig.DEBUG" not in code:
            call = "\n".join(c.raw_lines[max(0, i - 2) : i + 3])
            if not re.search(r"permission|Manifest\.permission|\.permission\.", call, re.I):
                c.add(
                    "SEC-04",
                    "major",
                    "likely",
                    i,
                    "Exported receiver has no obvious local debug/permission guard: inspect sender validation, protected broadcasts and the release artifact before claiming public access.",
                )
    for s, e in c.blocks(re.compile(r"fun\s+onReceive\s*\(")):
        for j in range(s, e + 1):
            if re.search(
                r"\.(toInt|toFloat|toDouble)\s*\(\s*\)|\bvalueOf\s*\(|\[\s*\d+\s*\]", code_lines[j]
            ) and not any(
                re.search(r"\btry\b", code_lines[k]) for k in range(max(s, j - 15), j + 1)
            ):
                c.add(
                    "ERR-02",
                    "major",
                    "candidate",
                    j,
                    "Potentially throwing parser/index in onReceive: trace input validation and recovery on malformed commands.",
                )
                break

    # GEN-KT-2: property declared after init but used during construction (class scoped)
    for i, line_text in enumerate(code_lines):
        if re.match(r"^\s{4}init\s*\{", line_text):
            cls = next(
                (
                    k
                    for k in range(i, -1, -1)
                    if re.match(
                        r"^(?:(?:private|internal|open|abstract|data)\s+)*(?:class|object)\s",
                        code_lines[k],
                    )
                ),
                0,
            )
            cls_end, end = block_end(code_lines, cls), block_end(code_lines, i)
            body = "\n".join(code_lines[i : end + 1])
            called = set(re.findall(r"\b([a-z]\w*)\s*\(", body))
            scope = (
                body
                + "\n"
                + "\n".join(
                    "\n".join(code_lines[j : block_end(code_lines, j) + 1])
                    for j in range(cls, cls_end + 1)
                    if (
                        m := re.match(
                            r"^\s{4}(?:private\s+|internal\s+)?fun\s+(\w+)\s*\(", code_lines[j]
                        )
                    )
                    and m.group(1) in called
                )
            )
            for j in range(end + 1, cls_end):
                pm = re.match(
                    r"^\s{4}(?:private\s+|internal\s+)?(?:val|var)\s+(\w+)\s*(?::[^=]+)?=",
                    code_lines[j],
                )
                if pm and re.search(r"\b" + re.escape(pm.group(1)) + r"\b", scope):
                    c.add(
                        "GEN-KT-2",
                        "major",
                        "candidate",
                        j,
                        f"'{pm.group(1)}' is declared after the init block (line {i + 1}) but used during construction: it is still null/0 there.",
                    )

    # Hot-path upload guard (only when the app runs its own threads)
    if re.search(r"Executors\.|\bThread\s*\{", code):
        for i, line_text in enumerate(code_lines):
            if "updateRawMeshVertexBuffer" in line_text and not re.search(
                r"check\(|FrameThread|assert|require|Looper",
                "\n".join(code_lines[max(0, i - 6) : i + 1]),
            ):
                c.add(
                    "THR-04",
                    "minor",
                    "candidate",
                    i,
                    "Vertex upload coexists with thread creation: trace the caller and look up the required upload context; absence of a nearby guard is not a defect.",
                )


SECRET = re.compile(
    r'(?i)\b(api_?key|secret|password|access_?token|auth_?token|client_?secret)\w*\s*(?::\s*String\??\s*)?=\s*"[^"\s]{8,}"'
)
UI_TEXT = re.compile(r'\bText\s*\(\s*(?:text\s*=\s*)?"(?P<text>(?:\\.|[^"\\])*)"')
UI_COLOR = re.compile(r"\bColor\s*\(\s*0x[0-9A-Fa-f]{6,8}")


def check_hardcode_layering(c: Ctx) -> None:
    """F4 hard-coding and F3 layering candidates (raw lines are needed for string literals)."""
    composable_ranges = list(c.blocks(re.compile(r"@Composable\b")))
    for i, raw in enumerate(mask(c.raw, preserve_strings=True).splitlines()):
        code = c.lines[i] if i < len(c.lines) else ""
        if code.strip() == "":
            continue
        if (m := SECRET.search(raw)) and code[m.start() : m.start() + 1].strip():
            c.add(
                "HC-03",
                "blocker",
                "likely",
                i,
                "Credential-like literal: verify whether it is a real secret and included in the artifact. Do not copy its value into reports. Real client secrets cannot be hidden in BuildConfig or APK config; remove the trust dependency and rotate exposed secrets.",
            )
        if (
            any(a <= i <= b for a, b in composable_ranges)
            and (m := UI_TEXT.search(raw))
            and any(char.isalpha() for char in re.sub(r"\\.", "", m.group("text")))
            and code[m.start() : m.start() + 1].strip()
        ):
            c.add(
                "HC-01",
                "minor",
                "candidate",
                i,
                "User-visible text literal: put it in string resources (translation, accessibility, one place to change).",
            )
        if any(a <= i <= b for a, b in composable_ranges) and UI_COLOR.search(code):
            c.add(
                "HC-02",
                "minor",
                "candidate",
                i,
                "Colour literal in a composable: UI colours come from the theme or design tokens. Scene/vertex colours are content and are fine elsewhere.",
            )
    imports = c.code
    ui = re.search(r"^import\s+androidx\.compose\.", imports, re.M) is not None
    scene = (
        re.search(
            r"^import\s+com\.pico\.spatial\.(core\.ecs|core\.math|core\.scene|ecs)\.", imports, re.M
        )
        is not None
    )
    if ui and scene and len(c.lines) > 400:
        c.add(
            "ARC-01",
            "minor",
            "candidate",
            0,
            f"{len(c.lines)} lines mixing Compose UI and scene/ECS code: one file, several jobs. Confirm whether container, scene building, input and rules can be separated.",
        )
    for m in re.finditer(r"class\s+\w+[^{]*:\s*[^{]*\bViewModel\s*\(", c.code):
        body_end = block_end(c.lines, c.code[: m.start()].count("\n"))
        body = "\n".join(c.lines[c.code[: m.start()].count("\n") : body_end + 1])
        if re.search(
            r"(val|var)\s+\w+\s*:\s*(Entity|MeshResource|MaterialResource|TextureResource)\b", body
        ):
            c.add(
                "ARC-02",
                "major",
                "candidate",
                c.code[: m.start()].count("\n"),
                "ViewModel references a scene object: compare actual ViewModel/container lifetimes and cleanup or ownership transfer. A type reference alone does not establish a leak or require an architecture rewrite.",
            )


MATH_LIT = re.compile(r"(?<![\w.])(\d+\.\d+)(?:[fF])?\b(?![\w.])")
MATH_CONST = {
    "PI": "3.14159265358979323846",
    "2*PI": "6.28318530717958647692",
    "PI/2": "1.57079632679489661923",
}


def repeated_literals(kts: list[Path], project: Path) -> list[dict]:
    """Candidate only for decimal truncation distinct from rounding at the written precision.

    Even a matching value may be an unrelated measurement or intentional approximation.
    """
    from decimal import Decimal, ROUND_DOWN, ROUND_HALF_EVEN

    out = []
    for p in kts:
        for i, line in enumerate(
            mask(p.read_text(encoding="utf-8", errors="replace")).splitlines()
        ):
            for match in MATH_LIT.finditer(line):
                digits = len(match.group(1).split(".")[1])
                if not 2 <= digits <= 10:
                    continue
                value = Decimal(match.group(1))
                unit = Decimal(1).scaleb(-digits)
                for name, literal in MATH_CONST.items():
                    constant = Decimal(literal)
                    trunc = constant.quantize(unit, rounding=ROUND_DOWN)
                    rounded = constant.quantize(unit, rounding=ROUND_HALF_EVEN)
                    if value == trunc and trunc != rounded:
                        out.append(
                            {
                                "rule": "HC-04",
                                "severity": "minor",
                                "confidence": "candidate",
                                "file": p.relative_to(project).as_posix(),
                                "line": i + 1,
                                "message": f"Literal resembles truncated {name}. Verify its mathematical role and required precision before using a named constant.",
                            }
                        )
    return out


def check_manifest(path: Path, rel: str, project: Path) -> list[dict]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    out = []

    def add(rule, sev, conf, line, msg):
        out.append(
            {
                "rule": rule,
                "severity": sev,
                "confidence": conf,
                "file": rel,
                "line": line,
                "message": msg,
            }
        )

    lines = raw.splitlines()
    for i, line_text in enumerate(lines):
        if "pico.spatial.use_experimental_api" in line_text and "/debug/" not in rel:
            add(
                "SEC-01",
                "major",
                "likely",
                i + 1,
                "Experimental-API flag outside the debug manifest: inspect merged variants and the current opt-in/release policy through the owning checker.",
            )
        if re.search(r"android:launchMode\s*=", line_text):
            add(
                "CON-04",
                "minor",
                "candidate",
                i + 1,
                "Activity declares launchMode: identify whether it is a Spatial target and check the matching container contract.",
            )
    if "/release/" not in rel and "/debug/" not in rel:
        src = "\n".join(
            p.read_text(encoding="utf-8", errors="replace")
            for p in walk(project)
            if p.suffix == ".kt"
        )
        has_default = re.search(r"\bDefault(WindowContainer|Stage)\s*[({]", mask(src)) is not None
        for act in re.finditer(r"<activity\b.*?(?:</activity>|/>)", raw, re.S):
            block = act.group(0)
            launcher = "android.intent.category.LAUNCHER" in block
            for m in re.finditer(
                r'pico\.spatial\.(windowcontainer|stage)\.id"\s*android:value="([^"]+)"', block
            ):
                kind, cid = m.group(1), m.group(2)
                if launcher and has_default:
                    continue  # DefaultWindowContainer/DefaultStage binds to the launcher activity without a DSL id
                if cid not in src:
                    add(
                        "CON-03",
                        "major",
                        "candidate",
                        raw[: act.start() + m.start()].count("\n") + 1,
                        f"Manifest {kind} id '{cid}' has no literal declaration visible here; verify generated or indirect declarations and the actual launch contract.",
                    )
    return out


SKIP_DIRS = {"build", ".gradle", ".kotlin", ".idea", ".scratch", ".git", "node_modules", ".cxx"}


def walk(project: Path):
    """All files under project, pruning build output and caches."""
    import os

    for root, dirs, fs in os.walk(project):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in fs:
            path = Path(root) / f
            if path.resolve().is_relative_to(project.resolve()):
                yield path


def check_project(project: Path, files: list[Path] | None) -> list[dict]:
    project = project.resolve()
    findings: list[dict] = []
    all_files = list(walk(project))
    kts = [p for p in all_files if p.suffix == ".kt"]
    main = [p for p in kts if "/test/" not in p.as_posix() and "/androidTest/" not in p.as_posix()]
    project = project.resolve()
    scope = (
        {(p if p.is_absolute() else project / p).resolve() for p in files}
        if files is not None
        else None
    )
    if scope is not None and any(not p.is_relative_to(project) for p in scope):
        raise ValueError("scope files must stay inside the selected project")
    for p in main:
        if scope is not None and p.resolve() not in scope:
            continue
        c = Ctx(p.relative_to(project).as_posix(), p.read_text(encoding="utf-8", errors="replace"))
        check_kotlin(c)
        check_hardcode_layering(c)
        findings += c.out
    for m in [p for p in all_files if p.name == "AndroidManifest.xml"]:
        if scope is not None and m.resolve() not in scope:
            continue
        findings += check_manifest(m, m.relative_to(project).as_posix(), project)
    findings += repeated_literals(
        [p for p in main if scope is None or p.resolve() in scope], project
    )
    if scope is None:
        tests = [p for p in kts if "/test/" in p.as_posix()]
        if not [t for t in tests if "ExampleUnitTest" not in t.name]:
            main_kt = next((p for p in kts if "/src/main/" in p.as_posix()), None)
            test_dir = (
                (main_kt.as_posix().split("/src/main/")[0] + "/src/test") if main_kt else "src/test"
            )
            test_dir = os.path.relpath(test_dir, project) if os.path.isabs(test_dir) else test_dir
            findings.append(
                {
                    "rule": "TST-01",
                    "severity": "minor",
                    "confidence": "candidate",
                    "file": test_dir,
                    "line": 0,
                    "message": "No unit tests found. Check whether the app has logic that decides behaviour (parsers, rules, math, state transitions) worth locking with JVM tests; n/a if it has none.",
                }
            )
        for t in kts:
            if t.name in ("ExampleUnitTest.kt", "ExampleInstrumentedTest.kt"):
                findings.append(
                    {
                        "rule": "GEN-MNT-4",
                        "severity": "info",
                        "confidence": "likely",
                        "file": t.relative_to(project).as_posix(),
                        "line": 1,
                        "message": "Template placeholder test.",
                    }
                )
        gradle = "\n".join(
            p.read_text(encoding="utf-8", errors="replace")
            for p in all_files
            if p.name.endswith((".gradle", ".gradle.kts"))
        )
        for gp in [p for p in all_files if p.name.endswith((".gradle", ".gradle.kts"))]:
            for n, gl in enumerate(gp.read_text(encoding="utf-8", errors="replace").splitlines()):
                if re.search(r"^\s*implementation\s*\(.*ui[.-]tooling(?![.-]preview)", gl):
                    findings.append(
                        {
                            "rule": "BLD-04",
                            "severity": "minor",
                            "confidence": "likely",
                            "file": gp.relative_to(project).as_posix(),
                            "line": n + 1,
                            "message": "Compose ui-tooling on the implementation configuration ships tooling in release. Use debugImplementation.",
                        }
                    )
        assets = [
            p
            for p in all_files
            if p.suffix.lower() in (".usdz", ".glb", ".bundle", ".ply", ".spz", ".ktx")
        ]
        sources = "\n".join(
            p.read_text(encoding="utf-8", errors="replace")
            for p in all_files
            if p.suffix in (".kt", ".java", ".xml", ".json")
        )
        for a in assets:
            rel = a.relative_to(project).as_posix()
            if a.name not in sources and a.stem not in sources:
                findings.append(
                    {
                        "rule": "GEN-MNT-4",
                        "severity": "minor",
                        "confidence": "likely",
                        "file": rel,
                        "line": 0,
                        "message": "No literal asset reference found. Check dynamic loading and packaging before proposing removal.",
                    }
                )
            elif "noCompress" not in gradle:
                findings.append(
                    {
                        "rule": "RES-09",
                        "severity": "minor",
                        "confidence": "candidate",
                        "file": rel,
                        "line": 0,
                        "message": "Loaded binary 3D asset without androidResources.noCompress (confirm whether this SDK line requires it for the asset's loading path; lookup).",
                    }
                )
    for finding in findings:
        finding["focus"], finding["lookup"] = RULES[finding["rule"]]
        # Static shapes never establish the actual calling context or versioned SDK fact.
        finding["confidence"] = "candidate"
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--project", type=Path, required=True)
    ap.add_argument("--files", type=Path, nargs="*")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not a.project.is_dir():
        print("project not found", file=sys.stderr)
        return 2
    try:
        f = check_project(a.project, a.files)
    except (OSError, ValueError) as exc:
        print(f"source inspection incomplete: {exc}", file=sys.stderr)
        return 2
    for x in f:
        x["focus"], x["lookup"] = RULES[x["rule"]]
    f.sort(key=lambda x: (SEV.index(x["severity"]), x["rule"], x["file"], x["line"]))
    if a.json:
        print(json.dumps(f, ensure_ascii=False, indent=1))
    else:
        for x in f:
            print(
                f"[{x['severity']}/{x['confidence']}] {x['focus']} {x['rule']} {x['file']}:{x['line']} {x['message']}"
            )
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
