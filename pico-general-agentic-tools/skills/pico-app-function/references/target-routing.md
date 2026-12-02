# Target Routing and Failure Matrix

## Detection

`pico-cli app-function` resolves the target itself; do not pre-classify by device name.

```text
QEMU properties -> targetKind (independent of assistant capability discovery)
  -> QEMU property probe fails => device-id heuristic, with uncertainty
list-app-functions -> assistantAvailable and registered function count only
```

Read `targetKind` from `app-function system status --format json` and the `route` returned by each
operation. Registered assistant functions alone do not classify a target.

## Route Matrix

| Capability                   | Real device                                                         | Emulator                                                | Why                                                                           |
| ---------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------- | ----------------------------------------------------------------------------- |
| `capture screenshot`         | App Function JPEG for `.jpeg`/default; explicit `.png` uses spatial | ADB `screencap -p` first                                | Real device needs the VST-composited user view |
| `capture record`             | App Function start/stop first; `adb screenrecord` fallback          | ADB `screenrecord --time-limit` first                   | Same; App Function produces the composed recording                            |
| `system status`              | App Function queries plus battery/display                           | Unsupported                 | Toggle status is not queryable on the emulator                                |
| `system battery`             | ADB `dumpsys battery` plus recommendation                           | Unsupported                                             | Battery is an Android service fact                                            |
| `system screen-timeout`      | App Function `set_screen_timeout`                                   | Unsupported | App Function is currently not supported on the emulator.                                                 |
| `system no-disturb`          | App Function open/close                                             | Unsupported                                             | No verified ADB equivalent                                                    |
| `system power-saving`        | App Function toggle                                                 | Unsupported                                             | No verified ADB equivalent                                                    |
| `system auto-update`         | App Function toggle                                                 | Unsupported                                             | No verified ADB equivalent                                                    |
| `system screen-on-recording` | App Function toggle; `capture record` applies and restores it       | Unsupported                                             | Holds the display awake during a recording                                    |
| `clipboard copy/query/paste` | App Function                                                        | Unsupported                                             | No verified ADB equivalent for query                                          |
| `input text`                 | Clipboard copy + paste                                              | Unsupported       | Emulator clipboard has no shell command                                       |
| `view recenter`              | App Function `reposition_view`                                      | Unsupported                                             | No ADB equivalent                                                             |

Wake and sleep are **not** App Function commands: no atomic wake/sleep function is registered.
Use the ADB passthrough `pico-cli adb shell cmd power wakeup` / `cmd power sleep`.

`pico-cli capture` is the default entry for every target and owns the device preference: for a real
device it tries App Function first and reports any fallback; for an emulator it uses standard ADB
and deliberately skips the App Function probe. For an explicit App Function capture, use
`pico-cli app-function screenshot` / `pico-cli app-function record`; they call the system function
on a real device and never fall back to ADB. App Function is currently not supported on the emulator.

Use these exact commands:

```bash
pico-cli capture screenshot --out shot.png
pico-cli capture record -t <seconds> --out recording.mp4
```

## Real-Device Capture Contract

- Wake the display before capture with `pico-cli adb shell cmd power wakeup`. If that or the
  capture preflight cannot prove the display is on, do not start capture.
- Screenshot: App Function JPEG for `.jpeg` or default output; explicit `.png` uses `screencap
--spatial` at 1920×1080. A default App Function failure falls back to a `.png` artifact.
- Recording fallback: `adb screenrecord`, with duration and frame-rate validation.
- App Function recording uses start, wait, stop, then discovers the single new file in
  `DCIM/ScreenRecording`. Zero or multiple new files fail without deleting anything.
- A stop failure does not fall back to a second recorder; the first recorder may still be active.

## What Differs on the Emulator

- App Function is currently not supported on the emulator.
- Capture produces a raw framebuffer image, not the system's user-view composition.
- Recording is bounded by `screenrecord` limits and runs for the requested duration in one call.

## Failure Matrix

| Observed                           | Route        | Interpretation                                                   | Action                                                                                                                                                |
| ---------------------------------- | ------------ | ---------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| `code 1003` on a device            | App Function | Function missing from this ROM build                             | List the package and pick a supported capability                                                                                                      |
| `code 1003` on an emulator         | App Function | App Function is currently not supported on the emulator. | Use `pico-cli capture` for ADB capture |
| `code 400`, "invalid arg"          | App Function | System app rejected the value                                    | Do not retry the same value; for DND try another `--mode`                                                                                             |
| `code 1001`                        | App Function | Precondition failed                                              | Change the precondition                                                                                                                               |
| `DISPLAY_WAKE_TIMEOUT`             | ADB power    | The display did not turn on                                      | Ask the user to put on and wake the headset; do not capture                                                                                           |
| `DISPLAY_SLEEP_TIMEOUT`            | ADB power    | The display did not turn off                                     | Verify the user is not wearing it; retry once                                                                                                         |
| Capture fallback                   | Both         | App Function capture failed and ADB was used                     | Report `fallback.reason` and verify the artifact                                                                                                      |
| App Function recording stop failed | App Function | The recorder may still be active                                 | Do not start a second recorder; report the failure                                                                                                    |

## Reporting

- State the resolved `targetKind`, `route`, and any `fallback.reason`.
- State the artifact path and confirm the local file exists; on publication failure retain and report `error.details.devicePath`.
- State the display state before capture and after the ADB sleep passthrough.
- When a capability is unsupported on the emulator, say so directly instead of implying a silent
  success.

Follow the [Real-Device Session Workflow](../SKILL.md#real-device-session-workflow)
for original PICO screen-policy preservation and exact restoration.
