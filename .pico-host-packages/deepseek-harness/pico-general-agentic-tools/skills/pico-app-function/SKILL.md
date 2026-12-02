---
name: pico-app-function
description: >-
  Operate atomic PICO App Functions over ADB with `pico-cli app-function`: list registered
  functions, read ROM/display/battery state, control screen timeout, Do Not Disturb, power saving,
  auto-update, recenter the view, and use the system clipboard. Wake and sleep a real headset
  through the `pico-cli adb` passthrough because the ROM exposes no App Function for them.
  Use when a task needs system-level device state or a reliable real-device capture setup. NOT for
  in-app UI actions or business goals (use `pico-app-interaction`), camera movement or orbits (use
  `capture-camera`), emulator lifecycle or APK operations (use `pico-emulator-usage`), or
  environment readiness (use `pico-env-doctor`).
license: 'Apache-2.0'
allowed-tools: 'Bash(pico-cli app-function *) Bash(pico-cli capture *) Bash(pico-cli device *) Bash(pico-cli emulator *) Bash(pico-cli adb shell *) Bash(pico-cli files pull *)'
---

# PICO App Function

`app-function` is the pico-cli surface over the ROM App Function ADB bridge. Each subcommand wraps
one atomic App Function (or the verified ADB power command where the ROM exposes no App Function).
It does not operate application UI.

## When to Use

- Discover which App Functions the current ROM actually registered.
- Read ROM, display, battery, and charging state before a real-device run.
- Keep a real headset awake during debugging, then put it to sleep when the user is done.
- Suppress notifications, disable auto-update, or change power saving during a long run.
- Read or write the system clipboard, or type into the focused field.
- Capture a real-device screenshot or recording through the existing `pico-cli capture` command.
  The CLI prefers App Function on a real device and falls back to ADB capture.

## When NOT to Use

- Tapping, scrolling, or completing a business goal inside an app — use `pico-app-interaction`.
- Camera poses, orbits, or continuous camera recording — use `capture-camera`.
- Emulator start/stop, APK install/launch, logcat, or file transfer — use `pico-emulator-usage`.
- Environment readiness, plugin repair, or CLI update advice — use `pico-env-doctor`.
- Raw capability experiments on `adb shell cmd app_function` — this Skill owns that surface.

## Target Routing

Resolve the target once and keep it for the whole task. Load
[`references/target-routing.md`](references/target-routing.md) for the detection rule and the
per-target matrix.

- Real device: system controls use App Function. Screenshot and recording are invoked through
  `pico-cli capture screenshot` / `pico-cli capture record`; the CLI tries App Function first.
  If App Function fails, screenshot falls back to `screencap --spatial` and recording falls back to
  `adb screenrecord`. The result reports `route` and `fallback`.
- Emulator: screenshots and recordings are invoked through the same `pico-cli capture` commands,
  which use standard ADB (`screencap -p`, `screenrecord`) and do not probe App Function.
  App Function is currently not supported on the emulator.
- `capture` is the default agent entry for every target and owns the device preference: real device
  → App Function, emulator → ADB. For an explicit App Function screenshot or recording, use
  `pico-cli app-function screenshot` / `pico-cli app-function record`; they call the system function
  on a real device and never fall back to ADB. Do not call `app-function` to take screenshots
  or recordings unless you want that explicit atomic path.
- `view recenter`, `clipboard`, `no-disturb`, `power-saving`, and `auto-update` have no ADB
  equivalent; on an emulator they report unsupported instead of silently doing nothing.
- Emulator `app-function input text` is also unsupported; use a published app semantic action
  through `pico-app-interaction` when available.

## Command Map

| Intent                  | Command                                                    | What it actually does                                                                                              |
| ----------------------- | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Discover functions      | `pico-cli app-function list [package] --format json`       | Lists the ROM-registered functions                                                                                 |
| Read device state       | `pico-cli app-function system status --format json`        | ROM, display, battery, charging, and power recommendation                                                          |
| Read battery only       | `pico-cli app-function system battery --format json`       | Battery level, charging, and low-battery recommendation                                                            |
| Disable auto screen-off | `pico-cli app-function system screen-timeout off`          | Keeps the display awake; it does **not** wake an already-off display                                               |
| Restore auto screen-off | `pico-cli app-function system screen-timeout on`           | Re-enables the normal screen timeout                                                                               |
| Suppress notifications  | `pico-cli app-function system no-disturb on [--mode N]`    | Opens Do Not Disturb; `--mode` is ROM-specific (default 0)                                                         |
| Restore notifications   | `pico-cli app-function system no-disturb off`              | Closes Do Not Disturb                                                                                              |
| Enable low-battery mode | `pico-cli app-function system power-saving on`             | Enables system power saving; performance and recording frame rate may drop                                         |
| Remove low-battery mode | `pico-cli app-function system power-saving off`            | Disables system power saving                                                                                       |
| Stop OTA interference   | `pico-cli app-function system auto-update off`             | Disables system auto-update during a long run                                                                      |
| Restore OTA             | `pico-cli app-function system auto-update on`              | Re-enables system auto-update                                                                                      |
| Hold screen for capture | `pico-cli app-function system screen-on-recording on`      | Enables the ROM "screen-on while recording" toggle; `capture record` does this and restores it                     |
| Release screen hold     | `pico-cli app-function system screen-on-recording off`     | Restores the ROM toggle to its previous off state                                                                  |
| Recenter the view       | `pico-cli app-function view recenter`                      | Calls `reposition_view`                                                                                            |
| Copy text               | `pico-cli app-function clipboard copy "<text>"`            | Writes the system clipboard                                                                                        |
| Read clipboard          | `pico-cli app-function clipboard query`                    | Reads the system clipboard                                                                                         |
| Paste clipboard         | `pico-cli app-function clipboard paste`                    | Pastes into the focused field                                                                                      |
| Type text               | `pico-cli app-function input text "<text>"`                | Copies and pastes through the system clipboard                                                                     |
| Screenshot (user view)  | `pico-cli capture screenshot --out shot.jpeg`              | Default capture entry; real device: App Function JPEG, explicit `.png` spatial PNG; emulator: ADB PNG              |
| Recording               | `pico-cli capture record -t <seconds> --out recording.mp4` | Default capture entry; real device: App Function start/stop with screenrecord fallback; emulator: ADB screenrecord |

When multiple devices are online, writes require `--device <device-id>` or a configured explicit
target; managed emulator state is not a write target selection. Full options and the
function-id table live in [`references/commands.md`](references/commands.md).

## Real-Device Debugging Flow

Use this flow only for a real headset. A headset left on a desk can report that it is not being
worn and turn its display off after the normal short timeout, which interrupts continuous
debugging.

### Real-Device Session Workflow

Follow this exact order for any real-device test, debug, screenshot, or recording session:

1. Check the display state with the ADB passthrough:
   `pico-cli adb shell dumpsys power --device <id>` (`mWakefulness`) or
   `pico-cli app-function system status --device <id> --format json` (`display.on`).
   Save `screenOff.picoPolicy.levelSeconds` and the device in the task handoff before any write.
   Known levels are -1/10/30/60/300; unknown permits no automatic task write.
   For a successfully read but absent policy, load
   [explicit initialization](references/commands.md#explicit-initialization-of-an-absent-policy).
   A user-selected finite level initializes a new policy and becomes the session baseline;
   do not infer that choice from Android Settings or claim to restore the absent value.
2. If the display is off, wake it: `pico-cli adb shell cmd power wakeup --device <id>`.
3. For a saved finite PICO policy, record the restore obligation and set always-on:
   `pico-cli app-function system screen-timeout off --device <id>`; verify policy -1.
   Preserve an original -1 without a toggle.
4. Run the session and capture with `pico-cli capture screenshot` / `pico-cli capture record`.
5. Restore a changed finite policy with
   `pico-cli app-function system screen-timeout on --timeout-level <saved-seconds> --device <id>`.
   Verify `screenOff.picoPolicy.levelSeconds` equals the saved value, including on failure/resume;
   retain pending recovery in the handoff until verified. Sleep when the user is done:
   `pico-cli adb shell cmd power sleep --device <id>`.

The App Function family never wraps ADB: wake/sleep are ADB passthrough commands, while always-on is
the system `set_screen_timeout` App Function.

Read `battery` and `recommendation` from status. When unplugged below 20%, power saving
reduces CPU/GPU headroom and can lower rendering and recording frame rate; apply the recommendation
with the user's awareness. For long runs, retain the normal `no-disturb` and `auto-update` controls
and restore only settings the task changed. PICO policy seconds differ from Android
`screenOff.settingMs`/`effectiveMs`; policy readback does not measure sensor-driven sleep timing.
Real-device recording automatically saves the original screen policy, disables auto screen-off
for the recording, and restores that exact policy afterwards.

## Capture Routing

- Real device: `capture` prefers the system App Function so the artifact is the VST-composited
  user view. App Function screenshots are JPEG: use `--out shot.jpeg`, or omit `--out` and the
  default path is `.jpeg`. An explicit `.png` path uses `screencap --spatial` so the file is a real
  PNG. If a default App Function screenshot fails, the CLI falls back to a `.png` spatial artifact
  and reports the new path. Recording falls back to `adb screenrecord`. A fallback is reported with
  its reason, not hidden.
- Spatial PNG on a real device: `pico-cli capture screenshot --out shot.png`.
- Recording: `pico-cli capture record -t <seconds> --out recording.mp4`.
- Emulator: `capture` uses standard ADB first and never probes App Function.
- Do not add a separate `app-function capture` path. The maintained capture command owns duration
  normalization, artifact publication, and fallback.

## Emulator Support

App Function is currently not supported on the emulator. Use `pico-cli capture` for ADB
screenshots/recordings and the emulator Skill for supported device operations.

## Reading Results

- Treat an App Function invocation as successful only when `accepted` is `true`. The CLI applies the
  `success` plus allowed-code rule; do not re-derive it from the message text.
- Report the artifact path returned by `capture` and confirm the file exists locally.
- Report `route` (`app-function`, `spatial-adb`, or `adb`) and any `fallback.reason`.
- If local artifact publication fails, retain and report `error.details.devicePath` for recovery.
- Wake and sleep are ADB passthrough commands (`pico-cli adb shell cmd power wakeup` /
  `pico-cli adb shell cmd power sleep`), not App Function commands. They are verified by reading
  `dumpsys power` and `dumpsys display`.

## Shortcuts to Resist

- Do not call `adb shell cmd app_function ...` directly; the CLI owns quoting, parameter types, and
  result judgement.
- Do not treat `screen-timeout off` as a wake command. Use `pico-cli adb shell cmd power wakeup`
  for an already-off display.
- Do not enable power saving silently. Tell the user about the performance/frame-rate impact.
- Do not leave Do Not Disturb, auto-update, or power saving changed after the run; restore them.
- Do not hardcode package or function ids from documentation; list them first, because registration
  varies by ROM.
- Do not judge success from `success: true` alone. Codes `1003`, `400`, `1001`, and `3` are failures
  even when the envelope looks healthy.
- Do not route in-app controls through this command family; published accessibility actions and
  Contracts belong to `pico-app-interaction`.

## Error Recovery

| Signal                                 | Meaning                                            | Next action                                                                                                  |
| -------------------------------------- | -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `code 1003` / "App function not found" | Package or function is not registered on this ROM  | Run `app-function list <package>` on a real device; App Function is currently not supported on the emulator. |
| `code 400` "invalid arg"               | Parameter value rejected by the system app         | Re-read the parameter contract; for Do Not Disturb try another `--mode`                                      |
| `code 1001`                            | Business precondition failed                       | Change the precondition; the call itself is valid                                                            |
| `DISPLAY_WAKE_TIMEOUT`                 | ADB `cmd power wakeup` did not turn the display on | Ask the user to put on and wake the headset; do not start capture                                            |
| `DISPLAY_SLEEP_TIMEOUT`                | ADB `cmd power sleep` did not turn the display off | Verify the user is not wearing it; retry once, then report                                                   |
| Capture `fallback`                     | App Function capture failed and the CLI used ADB   | Report the fallback reason and verify the local artifact                                                     |

## Verification

- [ ] The selected target is explicit, and `app-function list --format json` confirms every
      App Function used on a real device.
- [ ] Every App Function invocation reports `accepted: true`; a transport-success envelope alone
      is not counted.
- [ ] A real-device capture reports `route: "app-function"` or an explicit fallback, and names a
      fresh, non-empty local artifact that exists at the returned path.
- [ ] A real-device run verifies the display is on before rendered work and, when the user confirms
      the session is over, off after the ADB sleep passthrough.
- [ ] Do Not Disturb, auto-update, screen timeout, and power saving are restored to the intended
      state after the run.

## Related Skills

- `pico-cli` — command-family discovery and generic CLI usage.
- `pico-cli-device-target` — classify a target as emulator or real device.
- `pico-cli-screenshot` — screenshot mode selection and artifact validation.
- `capture-camera` — camera movement and continuous camera recording.
- `pico-app-interaction` — in-app actions and business goals.
- `pico-env-doctor` — environment diagnosis and authorized repair.
