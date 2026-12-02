# Local automated pre-pass

Resolve `<skill-dir>` through the loaded Skill. Python 3.11+ and the standard library suffice.
Use setup-provided uv with a managed interpreter when system Python is absent, including
Windows Store aliases. Load `pico-env-doctor` and follow its Python script readiness section to resolve
uv and retain installation/network restrictions. An existing verified Python 3.11+ may use `python3 -I` or `py -3.11 -I`
with the same script arguments. This pre-pass does not need a project virtual environment.

```bash
uv run --no-project --managed-python --python 3.11 python -I <skill-dir>/scripts/run_review.py --project <root> --diff-base origin/main
uv run --no-project --managed-python --python 3.11 python -I <skill-dir>/scripts/run_review.py --project <root> --latest-commit
uv run --no-project --managed-python --python 3.11 python -I <skill-dir>/scripts/run_review.py --project <root> --files app/src/main/java/example/App.kt
```

Use one of latest-commit, diff-base or files; an explicit empty file list stays empty. Diff-base compares
committed revisions, not the working tree. SDK/placement/style tools operate on project context;
the report labels their scope separately from the scanner's changed-file scope. Only report a
change-review finding when it is causally in scope.

`--latest-commit` resolves HEAD and all parents, then selects the first parent as the baseline for
a merge. The report's `revision` records the commit, parent list, baseline and comparison kind.
A root commit uses an empty-tree comparison. Normal commits and merges exclude uncommitted
changes. Both the scanner and project-context tools read the selected directory’s committed regular files from Git. Symlinks and submodule contents are excluded. A missing first parent requires fetching more history. This mode avoids the files omitted by default combined `git show` output; inspect the
reported baseline-to-commit diff and affected callers before giving a verdict.

## Tool boundaries

| Tool                                                        | Owner and meaning                                                                                             |
| ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| [`check_spatial_code.py`](../scripts/check_spatial_code.py) | F1–F7 heuristic candidates with stable rule ID, focus and lookup prompt; no type/call-graph resolution        |
| [`pixel_diff.py`](../scripts/pixel_diff.py)                 | Pixel parity candidates; missing images fail the comparison; screenshots do not prove interaction equivalence |
| experimental API checker                                    | `spatial-sdk-guideline`; inspect output and applicable version before deciding release impact                 |
| placement source checker                                    | `spatial-sdk-scene-builder`; source candidates, not runtime geometry/comfort proof                            |
| design verifier                                             | `spatial-design-to-app`; use the accepted design's explicit colour policy                                     |
| runtime/a11y/performance                                    | Hand off to the existing capability owner; the runner does not invoke CLI/device/knowledge tools              |

The helper resolves sibling scripts or an explicit `--skills-root`, not guessed Host caches.
Design checks require `--design-color` or `--no-design-colors`; `--design-spec` alone is insufficient.
Do not select "no design colours" just to silence a skipped check. Windows requires an explicit
compatible `--bash`; the runner does not silently switch to WSL or rewrite a script.

Source inspection does not edit the app. `--out <dir>` explicitly writes the report there; tests,
builds and domain tools that generate artifacts require their owning workflow and authorized scope.
The local scanner does not follow source symlinks outside the chosen project.

## Completion and triage

- `completed` records a tool invocation, not application acceptance.
- Missing tools are `skipped`; failures or invalid output are `not_checked`.
- Exit 2 means incomplete execution/invalid input. Exit 0 means candidate report produced.
- `knowledge.status=not_checked` is not an outage diagnosis; record real lookups manually.
- Every scanner result is a candidate. Inspect ownership, reachability, comments/string contexts,
  conditional compilation and the applicable SDK line before promotion.
- File size, a scene type in a ViewModel, a literal colour or an approximate number cannot establish
  a defect. Check intent and actual lifetime; do not rewrite all occurrences mechanically.
- Assets with no literal reference may be dynamically loaded. Verify packaging and consumers
  before removal. Absence of JVM test files does not exclude Java, instrumentation or other tests.
- No fixture suite establishes statistical precision/recall on arbitrary projects. A clean scan
  says nothing about cross-file races, resource transfer, privacy, rendering or measured performance.

Reports include lookup prompts, not copied API verdicts or credential values. A maintenance test
belongs in the repository's tests tree, never in the distributed Skill payload.
