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
allowed-tools: 'Bash(pico-cli app-function *) Bash(pico-cli capture *) Bash(pico-cli device *) Bash(pico-cli emulator *) Bash(pico-cli adb shell *)'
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
  The CLI uses App Function on a real device; an eligible screenshot call failure falls back only
  to the spatial ADB PNG, while artifact and recording failures are reported without an ADB fallback.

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
  `pico-cli capture screenshot` / `pico-cli capture record`, which use App Function. An eligible
  App Function screenshot call failure falls back only to the spatial ADB PNG (`route=spatial-adb`);
  artifact-stage failures and recording failures do not switch routes.
- Emulator: screenshots and recordings are invoked through the same `pico-cli capture` commands,
  which use standard ADB (`screencap -p`, `screenrecord`) and do not probe App Function.
  `com.pico.assistant` is not registered on the emulator, so every App Function system control,
  including screen timeout, reports unsupported.
- `capture` is the default agent entry for every target and owns the device preference: real device
  → App Function, emulator → ADB. For an explicit App Function screenshot or recording, use
  `pico-cli app-function screenshot` / `pico-cli app-function record`; they call the system function
  on any target and never fall back to ADB. The App Function registry is identical on both targets
  and never wraps ADB `screencap` or `screenrecord`; do not call `app-function` to take screenshots
  or recordings unless you want that explicit atomic path.
- `view recenter`, `clipboard`, `no-disturb`, `power-saving`, and `auto-update` have no ADB
  equivalent; on an emulator they report unsupported instead of silently doing nothing.
- Emulator text injection uses ADB `input text`. A non-Latin IME can consume spaces or rewrite
  letters; switch to a Latin/ASCII IME and confirm the field with a screenshot.

## Command Map

| Intent                  | Command                                                                  | What it actually does                                                                                     |
| ----------------------- | ------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------- |
| Discover functions      | `pico-cli app-function list [package] --format json`                     | Lists the ROM-registered functions                                                                        |
| Read device state       | `pico-cli app-function system status --format json`                      | ROM, display, battery, charging, and power recommendation                                                 |
| Read battery only       | `pico-cli app-function system battery --format json`                     | Battery level, charging, and low-battery recommendation                                                   |
| Disable auto screen-off | `pico-cli app-function system screen-timeout off`                        | Sets -1 and wakes an asleep headset; an already-on headset is left untouched. Repeat after any screen-on. |
| Restore auto screen-off | `pico-cli app-function system screen-timeout on --timeout-level <saved>` | Restores the saved per-serial level; the default 60 is not a substitute.                                  |
| Suppress notifications  | `pico-cli app-function system no-disturb on [--mode N]`                  | Opens Do Not Disturb; `--mode` is ROM-specific (default 0)                                                |
| Restore notifications   | `pico-cli app-function system no-disturb off`                            | Closes Do Not Disturb                                                                                     |
| Enable low-battery mode | `pico-cli app-function system power-saving on`                           | Enables system power saving; performance and recording frame rate may drop                                |
| Remove low-battery mode | `pico-cli app-function system power-saving off`                          | Disables system power saving                                                                              |
| Stop OTA interference   | `pico-cli app-function system auto-update off`                           | Disables system auto-update during a long run                                                             |
| Restore OTA             | `pico-cli app-function system auto-update on`                            | Re-enables system auto-update                                                                             |
| Hold screen for capture | `pico-cli app-function system screen-on-recording on`                    | Enables the ROM "screen-on while recording" toggle; set it explicitly when needed                         |
| Release screen hold     | `pico-cli app-function system screen-on-recording off`                   | Restores the ROM toggle to its previous off state                                                         |
| Recenter the view       | `pico-cli app-function view recenter`                                    | Calls `reposition_view`                                                                                   |
| Copy text               | `pico-cli app-function clipboard copy "<text>"`                          | Writes the system clipboard                                                                               |
| Read clipboard          | `pico-cli app-function clipboard query`                                  | Reads the system clipboard                                                                                |
| Paste clipboard         | `pico-cli app-function clipboard paste`                                  | Pastes into the focused field                                                                             |
| Type text               | `pico-cli app-function input text "<text>"`                              | Copies and pastes through the system clipboard                                                            |
| Screenshot (user view)  | `pico-cli capture screenshot`                                            | Real device: native App Function JPEG; emulator: native ADB PNG                                           |
| Recording               | `pico-cli capture record -t <seconds> --out <path>`                      | Real device: wait for ROM active MP4, then time and stop; emulator: timed ADB screenrecord                |

Add `-d <device-id>` whenever more than one target may be connected. Full options and the
function-id table live in [`references/commands.md`](references/commands.md).

## Real-Device Debugging Flow

Use this flow only for a real headset. A headset left on a desk can report that it is not being
worn and turn its display off after the normal short timeout, which interrupts continuous
debugging.

### Real-Device Session Workflow

Follow this exact order for any real-device test, debug, screenshot, or recording session.
The complete flow is in [real-device-session.md](references/real-device-session.md).

1. Check the display state and save the original PICO policy per serial with
   `pico-cli app-function system status --format json` (`display.on`,
   `screenOff.picoPolicy.levelSeconds`); use `pico-cli adb shell dumpsys power` as a cross-check.
   Read `display`, `battery`, `recommendation`, and `screenOff`; do not infer screen state from ADB
   connectivity alone. Also read
   `pico-cli adb shell settings get global stay_on_while_plugged_in --device <id>`; a non-zero
   value keeps the screen awake while charging and masks the saved timeout during auto-off
   verification. Keep the saved `levelSeconds`, serial, and stay-on value for the final restore;
   never substitute the default 60.
2. Set always-on first: `pico-cli app-function system screen-timeout off --device <id>`.
   Save the original finite level before changing anything. For a recording session, do not call
   `screen-timeout off` first: `capture record` sets -1 best-effort and returns the original in
   `screenTimeout.originalLevelSeconds`. This command writes -1 and wakes an asleep headset; if it
   is already on, it does not send a redundant
   wake. Policy setup is best-effort: if the setter fails or the ROM only exposes `status`, continue
   instead of rejecting the capture. A wake
   failure is returned to the Agent as `DISPLAY_WAKE_TIMEOUT` or `DISPLAY_WAKE_STATE_UNKNOWN`; do
   not silently ignore it. If an older CLI/ROM does not wake, use the ADB passthrough
   `pico-cli adb shell cmd power wakeup --device <id>` and retry.
3. **After any wake, observe the real device readiness instead of sleeping a fixed time.** A
   successful wake receipt means `mWakefulness=Awake`, not that the compositor has presented a
   frame. Poll the device state until the signals agree: `dumpsys power` reports
   `mWakefulness=Awake`, `dumpsys display` reports an `ON` state, and the requested application
   or scene is the visible/resumed foreground content (`dumpsys activity activities`,
   `dumpsys window`). If the headset just booted or its boot state is unknown, also require
   `getprop sys.boot_completed` to return `1` and `getprop init.svc.bootanim` not to report
   `running`. For a screenshot, take a probe screenshot to a throwaway path and validate its
   decoded pixels; if it is mostly black, shows only a loading spinner/status icon, or is
   partially rendered, continue observing and retry the probe with a bounded budget (for example
   a short poll interval and a 30-second deadline); record the observed timeline. A VST or
   passthrough background with a loading spinner is not a ready target scene even when its pixel
   mean is high; require the requested application/window in the foreground and a stable probe.
   CLI success only means a readable image was saved; it is not scene or business validation.
   Only then capture evidence or start recording.
4. Run the session and capture with `pico-cli capture screenshot` / `pico-cli capture record`.
   Re-run `screen-timeout off` after any screen-on and before each capture: a queued ROM auto-off
   task may still fire, and the command is idempotent. Do not start a capture immediately after a
   wake; repeat the readiness observation and probe check.
5. If the screen went off during the session because an old task fired, wake it and run
   `screen-timeout off` again; do not assume one call is permanent. For a recording interrupted by
   the old task, follow [Recording Retry](#recording-retry).
6. If the battery is unplugged and below 20%, run
   `pico-cli app-function system power-saving on`. Tell the user that power saving reduces CPU/GPU
   headroom and can lower rendering and recording frame rate. When the headset is charging, run
   `pico-cli app-function system power-saving off`.
7. At the end, restore only what this run changed: `system no-disturb off`,
   `system auto-update on`, `system power-saving off` when charging, and the saved screen timeout.
   For the saved finite level, run
   `pico-cli app-function system screen-timeout on --timeout-level <saved-level> --device <id>`;
   if the saved level was `-1`, keep/restore `screen-timeout off`. Verify
   `screenOff.picoPolicy.levelSeconds` equals the saved value. Confirm with `system status` whether
   `screenOff.effectiveMs` returned to a finite value; if it is still `-1`, the target kept the
   never-off state and only the Settings UI or a reboot can clear it. When the ROM only exposes
   `status`, the exact finite original may be unrestorable; report that limitation instead of
   claiming the saved level was restored. If the user confirms the headset is no longer needed,
   sleep it through the ADB passthrough:
   `pico-cli adb shell cmd power sleep --device <id>`. Do not force sleep while the user is wearing
   or actively using it.

When the registered `set_screen_timeout` function exposes `timeout_level`, the CLI sends `-1`
for off; `on` defaults to 60 and accepts `--timeout-level 10/30/60/300`. Always pass the saved
original level when restoring; the default 60 is not a substitute for a 300-second or never-sleep
original. When it only exposes `status`, `screen-timeout on` opens the display settings page and
does not restore the effective timeout by itself: after the task, `system status` may still report
`effectiveMs: -1`. Restore the saved duration through that page: with `pico-app-interaction`, select
the saved level in the auto screen-off selector, then verify
`pico-cli adb shell getprop persist.psensor.screenoff.delay --device <id>` returns the saved seconds.
If UI interaction is unavailable, tell the user the exact original value and ask them to restore
auto screen-off in Settings.

### Debug-End Restore Verification

After restoring the saved timeout, a policy readback alone is not proof that auto-off works. If the
user confirms the headset is idle, sleep it once (`pico-cli adb shell cmd power sleep`), wake it
(`pico-cli adb shell cmd power wakeup`), and observe `mWakefulness` until it returns to `Asleep`.
A saved 10-second policy should sleep at about 10 seconds. If the display stays Awake with
`mStayOn=true` or `mUserActivityTimeoutOverrideFromWindowManager=-1`, a window or an interrupted
recorder is holding it on: close the keep-screen-on app (for example the Settings display page) or
force one sleep/wake cycle, then re-check. If it still does not sleep, report the raw power state
and reboot the headset before claiming the saved policy is restored. An interrupted recording can
also report `OPERATION_POST_COMPLETION_FAILED`; keep its artifact and verify this restore sequence
before calling the debug session finished.

### Recording Retry

If `capture record` fails with `RECORDING_DURATION_SHORT` (the recording ended early; this does not
prove the display slept):

1. Do not fall back to `adb shell screenrecord`. Keep the failed artifact path for diagnosis.
2. Read the display state and the `mWakefulness` timeline. If the display is Asleep, run
   `pico-cli app-function system screen-timeout off --device <id>` (writes -1 and wakes), observe
   readiness, then retry the recording once with a new `--out` path (or `--replace` when
   overwriting is explicitly allowed).
3. If the display stayed Awake, do not force sleep merely because the recording was short; that can
   interrupt a user wearing the headset. Diagnose whether a queued ROM auto-off task or a recorder
   start failure caused the shortfall. Only when the device is confirmed idle may you sleep once
   (`pico-cli adb shell cmd power sleep --device <id>`), wake it with `screen-timeout off`, observe
   readiness, and retry once.
4. Retry at most once. If it fails again, report `RECORDING_DURATION_SHORT`, the actual captured
   duration, the preserved artifact path, and the observed display timeline. Do not claim success.

## Capture Routing

- Real device: `capture` uses the system App Function so the artifact is the VST-composited
  user view. The ROM-created JPEG is pulled without conversion and requires a `.jpeg` or `.jpg`
  output. The path suffix does not select another transport. A failed App Function screenshot
  falls back only to the spatial ADB PNG (`route=spatial-adb`); plain ADB `screencap` and
  `screenrecord` are never used, and recording failures are returned directly. A base path without
  an extension receives the native extension; an explicit wrong extension is rejected.
- `--spatial --size <width>x<height>` is an explicit raw spatial capture and remains ADB. Use it
  only when the task explicitly requires raw spatial FOV or layer output; it is also the
  App Function screenshot failure fallback. If PNG is needed from a real-device current-view JPEG,
  let the user or calling Agent decide whether to convert it outside pico-cli.
- Recording: `pico-cli capture record -t <seconds> --out <path>`; the native MP4 is saved as-is.
- Emulator: `capture` uses standard ADB first and never probes App Function. This is intentional;
  the emulator image does not register `com.pico.assistant`.
- A current-view screenshot does not use gRPC. Real devices use App Function and emulators use ADB
  `screencap`. An explicit camera plan may use the camera worker to move before the same
  `capture screenshot` command saves its image.

## Emulator Support

Current stock emulator images do not register `com.pico.assistant` App Functions. `app-function
list` still returns functions from other installed packages, and `system status` reports
`assistantAvailable: false` and `assistantFunctionCount: 0`. Support is capability-based: the CLI
reads the registered function list instead of rejecting the emulator target kind, so an emulator
image that later ships `com.pico.assistant` works without a CLI change.

| Command                                                                                                      | Current stock emulator image                                                                                                                                                                                                                                                                                                                                           |
| ------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `app-function list`                                                                                          | Works; shows only packages installed in the image, without `com.pico.assistant`                                                                                                                                                                                                                                                                                        |
| `app-function system status` / `system battery`                                                              | Works through ADB probes; `route: "adb"`                                                                                                                                                                                                                                                                                                                               |
| `app-function screenshot` / `app-function record`                                                            | Stock images usually fail the capability preflight because the function list is empty or lacks `com.pico.assistant`; report that actual preflight error. `code 1003` is only possible after a real ROM call is made and rejects the function. If a future image registers them, the same command works; otherwise use `pico-cli capture screenshot` / `capture record` |
| `app-function system screen-timeout` / `no-disturb` / `power-saving` / `auto-update` / `screen-on-recording` | Not registered; fails with "requires the system assistant App Function". If a future image registers them, the same command works; otherwise use the ADB passthrough when applicable                                                                                                                                                                                   |
| `app-function view recenter`, `clipboard copy/query/paste`, `input text`                                     | Not registered; fails. If a future image registers them, the same command works; otherwise use `pico-cli adb shell input text` for text entry or skip the operation                                                                                                                                                                                                    |

An explicit `app-function screenshot` / `app-function record` on an image without the assistant is
expected to fail at the capability preflight and must not silently fall back to ADB. Report the
actual preflight error (for example an empty function list or missing `com.pico.assistant`); do not
claim the ROM returned `1003`, which requires a real call to the registered-function endpoint. Do
not report the preflight result as a CLI defect; switch to `capture` for the ADB route. On an image
that registers the assistant functions, the explicit commands work unchanged. For always-on on an image without the assistant, use
`pico-cli adb shell svc power stayon true` and restore with `svc power stayon false`; for a numeric
timeout use `pico-cli adb shell settings put system screen_off_timeout <ms>`.

## Reading Results

- Treat an App Function invocation as successful only when `accepted` is `true`. The CLI applies the
  `success` plus allowed-code rule; do not re-derive it from the message text.
- Report the artifact path returned by `capture` and confirm the file exists locally.
- `capture record` returns `screenTimeout` with the original policy, the applied never-sleep value,
  and `restoreCommand`; restore it after debugging, not inside the capture call.
- Report the screenshot `route` (`app-function`, `spatial-adb`, or `adb`) and open the top-level
  `outPath`. An eligible App Function call failure falls back only to `spatial-adb`;
  `fallback.requestedOutPath` is only the original request path and is not created. Artifact-stage
  failures report `error.details.devicePath` and do not switch routes.
- `system status` on an emulator returns `route: "adb"` with battery/display/settings, not toggle
  status.
- `screen-timeout off` writes -1 and can wake an asleep headset; explicit wake/sleep passthrough
  remains available (`pico-cli adb shell cmd power wakeup` / `pico-cli adb shell cmd power sleep`).
  Use the no-delay form; `cmd power wakeup 0` can fail on root ADB with
  `Calling uid 0 is not an android package`. Verify both with `dumpsys power` (`mWakefulness`) and
  `dumpsys display`.

## Shortcuts to Resist

- Do not call `adb shell cmd app_function ...` directly; the CLI owns quoting, parameter types, and
  result judgement.
- With the current CLI, `screen-timeout off` sets -1 and wakes an asleep headset; still verify
  `display.on`/`mWakefulness`. It does not cancel a queued ROM task, so re-run it after any
  screen-on.
- Never use plain ADB `screencap` or `screenrecord` on a real device. An eligible App Function
  screenshot call failure falls back only to the spatial ADB PNG; artifact-stage failures and
  recording failures are reported without an ADB fallback. An explicit `--spatial` request is a
  deliberate raw spatial capture, not the ordinary route.
- Do not capture immediately after a wake. Observe the real readiness signals (display on,
  foreground scene, valid probe), not a fixed delay, and confirm the desired application or scene
  is visible before recording evidence.
- Do not enable power saving silently. Tell the user about the performance/frame-rate impact.
- Do not leave Do Not Disturb, auto-update, or power saving changed after the run; restore them.
- Do not hardcode package or function ids from documentation; list them first, because registration
  varies by ROM.
- Do not judge success from `success: true` alone. Codes `1003`, `400`, `1001`, and `3` are failures
  even when the envelope looks healthy.
- Do not route in-app controls through this command family; published accessibility actions and
  Contracts belong to `pico-app-interaction`.

## Error Recovery

| Signal                                 | Meaning                                            | Next action                                                                                                                                 |
| -------------------------------------- | -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| `code 1003` / "App function not found" | Package or function is not registered on this ROM  | Run `app-function list <package>`; on an emulator expect `com.pico.assistant` to be absent                                                  |
| `code 400` "invalid arg"               | Parameter value rejected by the system app         | Re-read the parameter contract; for Do Not Disturb try another `--mode`                                                                     |
| `code 1001`                            | Business precondition failed                       | Change the precondition; the call itself is valid                                                                                           |
| `DISPLAY_WAKE_TIMEOUT`                 | ADB `cmd power wakeup` did not turn the display on | Re-read `dumpsys power`; if Asleep, run `screen-timeout off` (writes -1 and wakes), confirm `display.on`, retry; if still off, ask the user |
| `DISPLAY_WAKE_STATE_UNKNOWN`           | `dumpsys power` did not report `mWakefulness`      | Re-probe; do not send a wake based on an unknown state. Report the last raw state if it remains unknown                                     |
| `DISPLAY_SLEEP_TIMEOUT`                | ADB `cmd power sleep` did not turn the display off | Verify the user is not wearing it; retry once, then report                                                                                  |
| `RECORDING_DURATION_SHORT`             | Recording ended early; not proof the display slept | Keep the artifact; follow [Recording Retry](#recording-retry), then report if it fails again                                                |
| Screenshot artifact retained remotely  | Local pull/publication failed after device capture | Report `error.details.devicePath`; do not change routes                                                                                     |

## Verification

- [ ] The selected target is explicit, and `app-function list --format json` confirms every
      App Function used on a real device.
- [ ] Every App Function invocation reports `accepted: true`; a transport-success envelope alone
      is not counted.
- [ ] A successful real-device screenshot names its exact route and a fresh, non-empty local artifact;
      a failure does not switch routes and reports a retained `devicePath` when present.
- [ ] A real-device run verifies the display is on before rendered work and, when the user confirms
      the session is over, off after the ADB sleep passthrough.
- [ ] After any wake, the run observed real readiness (display on, requested frame visible via a
      valid probe) before capturing evidence; a fixed delay was not used as the gate.
- [ ] A real-device screenshot or recording never used ADB `screencap` or `screenrecord`;
      App Function failures were reported rather than routed to ADB.
- [ ] A `RECORDING_DURATION_SHORT` retry followed [Recording Retry](#recording-retry) at most once,
      and success is based on the measured duration, not the command envelope.
- [ ] Do Not Disturb, auto-update, power saving, and the saved per-serial screen timeout level are
      restored and read back after the run; the default 60 was not used as the original value.

## Related Skills

- `pico-cli` — command-family discovery and generic CLI usage.
- `pico-cli-device-target` — classify a target as emulator or real device.
- `pico-cli-screenshot` — screenshot mode selection and artifact validation.
- `capture-camera` — camera movement and continuous camera recording.
- `pico-app-interaction` — in-app actions and business goals.
- `pico-env-doctor` — environment diagnosis and authorized repair.
