---
name: spatial-quality-review
description: >-
  Reviews code, the latest commit, diffs and PRs in PICO Spatial apps for correctness,
  code quality and delivery readiness before merging. Audits lifecycle, concurrency,
  ownership, hard-coding, error handling, testability and release safety; supports
  behaviour-preserving refactoring with parity evidence. Use for code review, review
  my latest commit, pre-merge checks or project quality audits when the current project
  is a PICO Spatial app, including requests that do not repeat the platform name.
  NOT for feature implementation (spatial-app-dev-workflow), measured performance
  (spatial-app-performance-workflow), focused UI style (spatial-design-to-app),
  accessibility (spatial-accessibility), SDK migration (spatial-sdk-update),
  SDK fact lookup (knowledge-query), or publication (release-to-vibelab).
license: 'Apache-2.0'
compatibility: Python 3.11+ or setup-provided uv with managed Python for bundled local scripts; runtime checks use existing PICO capability owners.
---

# Spatial Quality Review

For bundled Python scripts, load `pico-env-doctor` and follow its Python script readiness
section before the first invocation. Use verified system or managed uv Python, preserving this
Skill's installation/network policy, pinned dependencies and any prepared interpreter.

Own the review method, not a copy of the SDK knowledge base. Follow a concrete failure from its
input through state, ownership and lifecycle. Look up the platform facts it depends on. A list of
regex hits, a green build, or an unverified historical workaround is not a quality verdict.

## When to Use

- Code review of the latest commit, app diff/PR or a requested revision, including
  existing-code regressions newly reached by the change. In a PICO Spatial app, a generic
  "review my latest commit" or "code review before merge" request selects this specialist.
- Audit a Spatial app's maintainability, lifecycle safety or requested delivery readiness.
- Refactor an app while preserving behaviour, automation and accessibility surfaces.

## When NOT to Use

- New features or application delivery → `spatial-app-dev-workflow`.
- Measured FPS, jank or CPU/GPU diagnosis → `spatial-app-performance-workflow`.
- Focused UI design/style or accessibility → `spatial-design-to-app` or `spatial-accessibility`.
- SDK fact lookup without a code review → `knowledge-query`.
- SDK migration, visual implementation or publication → `spatial-sdk-update`,
  `spatial-design-to-app` or `release-to-vibelab`.

## Publication handoff

When the user explicitly requests VibeLab publication, hand it off to `release-to-vibelab`
from the user-level PICO General Agentic Tools plugin (`pico-general-agentic-tools`). Verify
that the Skill is discoverable in the current Host before handing off. If it is unavailable,
report the publication handoff as blocked and keep the review verdict and evidence. Direct
the user to `pico-cli setup` for their Host, then resume the handoff once the Host discovers
the Skill. A request for review or delivery readiness alone ends with the review result.

## Application composition boundary

This is a Spatial application specialist. It composes domain/device Skills; it is not a new CLI
primitive or Workflow package. Standalone source review does not start a managed Run or require
a device. In an existing development Run, return evidence to its caller through the installed
Builder/Critic contract; that caller owns retries, role transitions and the gate schema.
Runtime work uses `pico-env-doctor` and the applicable `pico-emulator-usage`, `pico-cli-screenshot`,
`spatial-accessibility` or performance owner. Preserve authorization and the user's chosen scope.

## Review directions

Load [focus areas](references/focus-areas.md) when selecting risks. These are questions, not a
mandatory API checklist or a requirement to restructure every application the same way.

| Area                             | Main question                                                                             |
| -------------------------------- | ----------------------------------------------------------------------------------------- |
| F1 Resources and lifecycle       | Who owns each acquisition, and what happens on close, failure and reopen?                 |
| F2 Threads and recomposition     | Where does work execute, and can cancellation, races or stale captures break it?          |
| F3 State and layering            | Who owns state; do dependency directions and lifetimes stay coherent?                     |
| F4 Hard-coding and configuration | Which literals encode hidden units, device assumptions or values that must vary together? |
| F5 Errors and observability      | Do failures reach a useful recovery path without leaking private data?                    |
| F6 Testability                   | Can important behaviour and failure states be reproduced and checked?                     |
| F7 Platform and release safety   | Do the built artifact, permissions and exposed entry points meet applicable contracts?    |

Start with the change's impact, not a fixed order. Security exposure can outrank every other area.
A 2D-only app still needs lifecycle, coroutine, thread and Compose review; only absent mechanisms
are inapplicable. Project conventions govern architecture preferences, not permission to ignore
an evidenced correctness/security failure. Named constants and particular layer names are means,
not quality guarantees.

## Modes

| Mode            | Scope and result                                                                              |
| --------------- | --------------------------------------------------------------------------------------------- |
| Change review   | Changed behaviour plus affected callers/owners; verdict and findings, unrelated debt separate |
| Project audit   | Risk-based coverage; F1–F7 evidence profile, top findings and fix order                       |
| Delivery review | PASS / REWORK / NOT_VERIFIED evidence mapped into the caller's existing contract              |
| Refactor        | Before/after evidence; structural changes separate from intentional behaviour changes         |

## Workflow

1. Load [review method](references/review-method.md). Establish the revision, requested scope,
   SDK BOM, knowledge line, application features and relevant lifecycle/thread ownership.
   For "latest commit", read `git rev-list --parents -n 1 HEAD`. A normal commit compares
   `HEAD^1` with `HEAD`; a merge defaults to the first-parent comparison `git diff HEAD^1 HEAD --`.
   Report the selected parent and baseline; review each parent separately if the request requires it.
   For an initial commit, use `git diff-tree --root -r HEAD`. Default merge `git show HEAD` can omit
   changes, and unstaged changes do not establish the requested revision's scope.
2. Load [automation](references/automation.md) for a local pre-pass. Resolve `<skill-dir>` from
   the loaded Skill, not the app working directory:
   `uv run --no-project --managed-python --python 3.11 python -I <skill-dir>/scripts/run_review.py --project <root> [--latest-commit | --diff-base <ref> | --files ...]`.
   Use `--latest-commit` for that request; its report records the commit, parents and chosen baseline.
   The helper only produces candidates and tool completion records. Inspect callers and lifecycle
   owners beyond changed hunks; a scoped finding is not necessarily on an added line.
3. Read the relevant F1–F7 questions against the actual code. Expand into adjacent owners when
   evidence warrants it; do not exhaustively scan every API or assume a clean script means clean code.
4. Load [knowledge lookup](references/knowledge-lookup.md) for platform-dependent questions.
   Query the symbol plus the disputed behaviour for the project's version. Record missing or
   conflicting evidence; never turn a lookup failure into an SDK fact.
5. Confirm location, source, reachable failure, evidence level and smallest fix. Group by cause.
   Separate correctness findings, coverage gaps and optional maintainability proposals.
6. For an audit, use the evidence profile in the review method; unknown is not a score of zero or
   two. For a refactor, load [parity protocol](references/refactor-parity.md) before editing.
7. Report the verdict with coverage and unverified requirements. Use
   [review examples](examples/review-report-example.md) or
   [refactor example](examples/refactor-parity-example.md) only as report shapes, not factual precedents.

## Verification

- Each finding cites scope/revision, location, source or complete code reasoning, failure and fix.
- SDK-dependent conclusions have version-matched evidence; unresolved facts stay candidates.
- Mandatory acceptance evidence that is missing yields NOT_VERIFIED, not approval or a defect claim.
- Unrelated old debt does not block a change; old code newly exposed/worsened by this change can.
- Scripts are recorded as completed, skipped or not checked. Exit zero means report produced.
- Runtime/performance/release/parity claims cite actual artifacts; no device claim from static shape.
- No credential value, private user payload or unnecessary identifying data is reproduced in reports.

## Shortcuts to Resist

| Shortcut                                        | Why resist                                                                                |
| ----------------------------------------------- | ----------------------------------------------------------------------------------------- |
| Every literal is a defect                       | Meaning, allowed variation and units decide; a named magic value can still be wrong.      |
| A ViewModel must never reference a scene object | Inspect actual ownership/lifetime first; a type name alone cannot prove a leak.           |
| The old sample or trap table says so            | Verify version, applicable contract and observed path; samples are not blanket authority. |
| Pure 2D means no thread/lifecycle issues        | UI effects, callbacks, audio and coroutines still have owners and execution contexts.     |
| All scripts passed, therefore approve           | Heuristics cannot establish cross-file ownership, rendering, runtime safety or usability. |

## Error Recovery

Missing domain scripts are skipped with a reason. Failed/invalid tool output is not checked;
retain its diagnostic without converting it into an app finding. An unavailable knowledge source
limits only conclusions that depend on it; continue source-based review and use verified installed
references or matching SDK source where available. Missing runtime evidence stays explicit.
