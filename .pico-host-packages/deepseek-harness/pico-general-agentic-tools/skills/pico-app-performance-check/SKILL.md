---
name: pico-app-performance-check
description: Evaluate average FPS on real PICO headsets with non-blocking XR and Spatial warnings. Use for application FPS checks, advisory performance gates, or automatic development completion checks after a substantial iteration or runtime-affecting feature. Resolves application package and form from selected projects, Manifests, APKs or fresh PxrMetric logs for the running app. NOT for standalone form identification, emulator measurement, root-cause diagnosis or code repair; use knowledge-query for platform knowledge and pico-cli for command discovery.
license: 'Apache-2.0'
---

# PICO Application Performance Check

Use the bundled Node runner for device eligibility, input resolution, capture, cleanup and FPS
evaluation. All outcomes are advisory: preserve Build/Test/Workflow and delivery results.

## When to Use

- Check XR or Spatial average FPS for an authorized current-project or running-app scenario.
- Re-evaluate a recorded scenario with its runner session context.
- Complete the performance advisory after a substantial iteration or runtime-affecting feature.

## When NOT to Use

- Standalone form identification or platform knowledge: use `knowledge-query`.
- Emulator performance or device operations: use `pico-emulator-usage`.
- Device classification alone: use `pico-cli-device-target`.
- Environment readiness/repair: use `pico-env-doctor`.
- CLI syntax or diagnostic command discovery: use `pico-cli`.
- Application operation alone: use `pico-app-interaction`.
- Root-cause diagnosis or repair: use `pico-cli` for command discovery and the project's owning procedure.

## Development Completion Trigger

Invoke once after functional verification of a substantial iteration or feature changing scenes,
UI, interactions, assets, rendering or recurring CPU/GPU work, before delivery. Cover changed paths
and a representative main flow; reuse evidence for the same build/scenarios. Edits without runtime
impact do not trigger capture. Wait for the final application writer and competing device operations;
do not launch another development Run or invoke the check in every role.

## Workflow

### 1. Resolve inputs and participation

Reuse the caller's device, actual package/build, form, scenario and justified timing.
Pass `--project` for the selected project; prefer merged `--manifest` or built `--apk` for variants.
Use `--foreground` for an explicitly requested current running app: unknown form comes from fresh
`PxrMetric.Pkg`, then installed APK declarations if needed. `--runtime-form` requires Runtime
observation even when form is known. Both flags check matching running-app identity, valid PID and
foreground focus before and after resolution; an exit, restart or lost/unavailable state skips.

`Pkg=com.pico.spatial.runtime` establishes Spatial; `Pkg=<actual-app-package>` establishes XR.
Other, mixed or malformed attribution is `ANOMALY` and skips capture; missing fresh logs leave form
unknown. `pvr.app.type=vr` declares XR; its absence does not declare Spatial. Do not infer form from
device, Activity names or FPS, or silently switch targets. The runner retains input provenance and
rejects contradictory bindings.

Prefer Release for performance checks. When the task includes source and an authorized build flow,
attempt Release first through the project's existing procedure, then install/launch that artifact
before sampling. If Release is unavailable or its build/install fails, continue with an available
Debug app and record the actual reason. Honor explicitly requested Debug or current-app/as-is checks;
source access, rebuilding and Release are not prerequisites for those checks.
Pass `--build-type release|debug|unknown` for the actual tested app and `--build-note` for evidence or
the fallback/selection reason. A built local APK alone does not establish the installed build; do not
infer build type from filenames, application form or FPS. Leave it unknown without binding evidence.

For "check my running app; I will operate it", use `start --foreground` immediately after checks.
Derive scenario as user operation of the current app and timing as start now, stop on done/stop.
Honor user-requested waits and supplied operations/boundaries. An action list, completion screen,
duration and repeated readiness are not prerequisites. Ask once only for genuinely unresolved inputs
or actual manual preparation. After `Collection: SUCCESS` and
confirmed active capture, say briefly in the user's language:
"Sampling started. Operate the app; tell me when you're done or want to stop."

Unattended/automatic checks use Agent automation without questions. Pass available inputs to the
runner; unresolved essentials produce one `SKIPPED` summary and zero exit. A manual-only or
unsupported scene is unresolved: skip instead of requesting human help or substituting a scene.
CLI usability is caller-established; do not install dependencies or run environment preflight.

### 2. Invoke the runner

Resolve the script through the actual loaded Skill directory; use Node 20+.
When selecting flags or a command recipe, load [usage examples](references/usage-examples.md).
Complete syntax comes from:

```bash
node "<skill-directory>/scripts/performance-check.mjs" --help
```

- `run`: supply exactly one boundary, scenario-specific `--duration` or authorized argv after `--`.
  The runner stops on completion, failure, timeout or catchable cancellation.
- `start`: capture while a human or Agent operates outside the runner; accepts neither duration
  nor timeout. The caller owns `stop` on completion, interruption and any supplied deadline.
- `stop --session <file>`: stop and evaluate the same session using its persisted CLI/port/identity.
  Add `--incomplete <reason>` for failed operations or truncated coverage.
- `evaluate --session <file>`: recompute the finalized original report without recollection.

Default artifacts go under `<project-or-cwd>/performance-check/<branch>-YYYYMMDD-HHmmss/`.
Use the selected `--project` or current directory, local time and a filename-safe branch name;
missing Git/branch metadata uses `no-branch`. Same-second collisions append `-2`, `-3`, etc.
An explicit `--output` selects the exact new directory. Stop/evaluate reuse the saved artifact paths.

Participation is independent of the command. The caller owns preparation and application operations
through existing app commands or `pico-app-interaction`. For automation, preparation, operations,
completion evidence and cleanup happen without a user exchange. Load
[scenario execution](references/scenario-execution.md) for automation, preparation blockers,
interruption or cross-Agent/session recovery.

The runner directly validates real PICO hardware; emulator, unknown or ambiguous targets skip.
Its fresh PxrMetric probe does not clear logs and owns stream cleanup; the five-second default probe
deadline is separate from FPS sampling. APK readers must already be installed. Do not invent a
default sampling duration. Preserve an uncertain start for recovery through `pico-cli`; do not start
again. Retry a failed `stop` against the same session until cleanup is confirmed or report it unresolved.

### 3. Return the result and continue

Display the runner-generated `summary.md` directly after evaluation; its
[Status/Summary template](assets/performance-summary-template.md) is filled by the runner.
For `start`, FPS is pending: give the confirmed-start cue or actual failure/skip reason.
Keep collection success/failure, operation coverage and FPS status distinct; keep raw JSON/envelopes
out of the UI. Hand off summary and original finalized `live.json` paths, limitations and `session.json`.
The session combines context, cleanup identity and machine results; do not create duplicate result
JSON. Automation reads `state`, `collection` and `result.status`; zero exit alone is not success.

XR captures with `--package none` and evaluates Runtime only; retain the actual application identity.
Spatial captures its actual package and evaluates App/Runtime independently. Expected mean FPS is
72–90 for XR and 85–90 for Spatial. A required mean below 60 is `CRITICAL` with an immediate diagnosis
recommendation; at least 60 but below the lower bound is `WARN`. Supported warnings survive partial
coverage; missing evidence never creates false `OK`. Comparisons use unrounded fresh means.
This absolute-FPS advisory does not establish regression against a prior build.

For `WARN` or `CRITICAL`, recommend `spatial-app-performance-workflow` when it applies to the target
project and is available through the project's installed Skills or actual Host catalog. Carry the
package, device, build, scenario/window, FPS findings and report/session paths into that procedure;
the FPS report identifies the warning, and root-cause analysis may require additional Trace capture.
Otherwise retain the project's owning diagnosis procedure. A warning alone does not authorize a
Workflow Run; continue analysis only under the caller's existing authorization.

Never auto-repair code, force a development retry or replace the caller's outcome with FPS status.
Separately authorized diagnosis/optimization belongs to the project's owning procedure.

## Verification

- `session.json` records resolved sources, eligibility and attribution evidence or skip reasons.
- Terminal capture has confirmed cleanup; active `start` has an explicit session and cleanup owner.
- The final summary cites measured coverage and limitations; original delivery continues for
  every advisory status and collection failure.
- The session and summary retain the actual build type; Debug results disclose their limitation
  and fallback/selection reason, while unknown builds are never presented as Release.
- FPS warnings include the conditional analysis entry and evidence handoff without starting a Workflow.
