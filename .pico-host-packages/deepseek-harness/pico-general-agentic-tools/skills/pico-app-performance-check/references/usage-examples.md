# Usage Examples

Resolve `<skill-directory>` from the loaded Skill and replace placeholders with actual task inputs.
These are invocation recipes, not measurements.

## Input Selection

| Input                                       | Supply when                                                                           |
| ------------------------------------------- | ------------------------------------------------------------------------------------- |
| `--cli-ready`                               | Existing evidence establishes PICO CLI usability.                                     |
| `--device`, `--package`, `--form`           | Bind known values; an ambiguous target needs an explicit device.                      |
| `--project`, `--manifest`, `--apk`          | The task selects a project or build artifact.                                         |
| `--build-type`, `--build-note`              | Record tested build type and evidence or Release fallback/Debug selection reason.     |
| `--foreground`                              | The task concerns the current running foreground app.                                 |
| `--runtime-form`                            | Runtime observation must resolve or verify the app's form, including a supplied form. |
| `--scenario`, `--timing-basis`              | Describe task operations and their sampling boundary.                                 |
| `--duration` or `-- <executable> <args...>` | Choose exactly one boundary for `run`.                                                |
| `--session`                                 | Reuse the original session for `stop`/`evaluate`.                                     |
| `--incomplete`                              | Record interrupted/truncated operations when stopping.                                |

Use `--help` for optional CLI path, daemon port, output directory, probe deadline and APK-reader flags.
Omitting `--output` creates `performance-check/<branch>-YYYYMMDD-HHmmss/` under the selected
`--project` or cwd, for example `performance-check/feature-rendering-20261118-143025/`.
Time is local; branch separators and unsafe characters become `-`. Missing Git/branch metadata uses
`no-branch`; same-second collisions append `-2`, `-3`, etc. Explicit `--output` remains an exact
directory and must not already exist. Stop/evaluate keep the original session paths.

## Selected Current Project

```bash
node "<skill-directory>/scripts/performance-check.mjs" run \
  --cli-ready --project "<current-project-path>" --device "<serial>" \
  --scenario "Observe the already prepared current-project scene" \
  --timing-basis "<why this interval covers the prepared scene>" \
  --duration "<scenario-specific-seconds>"
```

For variants or unresolved modules, supply the selected merged `--manifest` or built `--apk`.
Supply a known `--form Spatial` if no supported project declaration establishes it.
Use the existing authorized build flow to attempt Release first; pass `--build-type release` only
after binding that artifact to the installed app. On Debug fallback, add
`--build-type debug --build-note "<actual Release build/install failure or unavailability reason>"`.
Without evidence of the tested build type, omit the flag or use `--build-type unknown`.

## Already Running Foreground App

```bash
node "<skill-directory>/scripts/performance-check.mjs" run \
  --cli-ready --foreground --device "<serial>" \
  --scenario "Observe the currently prepared foreground application scene" \
  --timing-basis "<why this interval covers that scene>" \
  --duration "<scenario-specific-seconds>"
```

Add `--package` to bind an expected app or `--form` to reuse known form.
Reuse the current app without requiring a rebuild. If it is known Debug, add
`--build-type debug --build-note "User requested the current installed Debug app"`.

## Observe or Verify the Running App's Runtime Form

```bash
node "<skill-directory>/scripts/performance-check.mjs" run \
  --cli-ready --runtime-form --package "<actual-app-package>" --device "<serial>" \
  --scenario "Observe the already prepared running application scene" \
  --timing-basis "<why this interval covers that scene>" \
  --duration "<scenario-specific-seconds>"
```

Add `--form XR` or `--form Spatial` when verifying an expected Runtime form.

## Prepared Scene with Known Form

```bash
node "<skill-directory>/scripts/performance-check.mjs" run \
  --cli-ready --package "<actual-package>" --form "<XR-or-Spatial>" --device "<serial>" \
  --scenario "Observe the already prepared main scene" \
  --timing-basis "<why this interval covers the scene behavior>" \
  --duration "<scenario-specific-seconds>" \
  --output "<new-artifact-directory>"
```

Choose `XR` or `Spatial`; always supply the actual application package.

## Existing Scenario Runner

```bash
node "<skill-directory>/scripts/performance-check.mjs" run \
  --cli-ready --package "<actual-package>" --form Spatial --device "<serial>" \
  --scenario "Perform the agreed page-switching acceptance operations" \
  --timing-basis "Start before the first operation; stop after the last completes" \
  --timeout "<existing-runner-safety-deadline-seconds>" \
  --output "<new-artifact-directory>" \
  -- node "<existing-scenario-script>" --device "<serial>"
```

Arguments after `--` are executable argv without shell parsing; output is saved to `scenario.log`.

## Human Participation

```bash
node "<skill-directory>/scripts/performance-check.mjs" start \
  --cli-ready --foreground \
  --scenario "User operates the current foreground application" \
  --timing-basis "Start before user operation; stop when the user reports done or stop"
```

Add existing device/package/form bindings. Stop with the returned session:

```bash
node "<skill-directory>/scripts/performance-check.mjs" stop \
  --session "<artifact-directory>/session.json"
```

Add `--incomplete "<reason>"` for interrupted operations.

If the `stop` process exits before cleanup, retry `stop` with the same session file.
The runner reclaims locks only after confirming that their local owner process has exited
or its process start identity has changed. An active or unverifiable owner remains protected.
Legacy empty or malformed locks need independent confirmation that no invocation is active
before removing the lock file and retrying; preserve the session and its capture ID.
`evaluate` may reclaim an abandoned lock but still requires a finalized report; it does not
stop the capture.

## Agent Operations Outside the Runner

Use the same `start`/`stop` recipe with the Agent's actual scenario and timing descriptions.

## Re-Evaluate

```bash
node "<skill-directory>/scripts/performance-check.mjs" evaluate \
  --session "<artifact-directory>/session.json"
```

Uses the original finalized report; no new capture starts.
