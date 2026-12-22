# Target Routing and Failure Matrix

Physical recording supports PICO Space Pro only. Ordinary emulator recording uses ADB.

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

| Capability                   | Real device                                                     | Emulator                                                | Why                                                                                           |
| ---------------------------- | --------------------------------------------------------------- | ------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| `capture screenshot`         | App Function                                                    | ADB `screencap -p`                                      | Output suffix does not select the transport; explicit spatial/camera options remain supported |
| `capture record`             | App Function start/stop                                         | ADB `screenrecord --time-limit`                         | App Function produces the composed recording                                                  |
| `system status`              | App Function queries plus battery/display                       | ADB battery/display plus `settings get`                 | Toggle status is not queryable on the emulator                                                |
| `system battery`             | ADB `dumpsys battery` plus recommendation                       | ADB `dumpsys battery` plus recommendation               | Battery is an Android service fact                                                            |
| `system screen-timeout`      | App Function `set_screen_timeout` (`timeout_level` or `status`) | Unsupported (use `pico-cli adb shell svc power stayon`) | Emulator has no assistant app                                                                 |
| `system no-disturb`          | App Function open/close                                         | Unsupported                                             | No verified ADB equivalent                                                                    |
| `system power-saving`        | App Function toggle                                             | Unsupported                                             | No verified ADB equivalent                                                                    |
| `system auto-update`         | App Function toggle                                             | Unsupported                                             | No verified ADB equivalent                                                                    |
| `system screen-on-recording` | App Function toggle; set explicitly when needed                 | Unsupported                                             | Holds the display awake during a recording                                                    |
| `clipboard copy/query/paste` | App Function                                                    | Unsupported                                             | No verified ADB equivalent for query                                                          |
| `input text`                 | Clipboard copy + paste                                          | Unsupported (use `pico-cli adb shell input text`)       | Emulator clipboard has no shell command                                                       |
| `view recenter`              | App Function `reposition_view`                                  | Unsupported                                             | No ADB equivalent                                                                             |

Wake and sleep are **not** App Function commands: no atomic wake/sleep function is registered.
Use the ADB passthrough `pico-cli adb shell cmd power wakeup` / `cmd power sleep`. Use the
no-delay wake form; `cmd power wakeup 0` can fail on root ADB with
`Calling uid 0 is not an android package`.

`pico-cli capture` is the default entry for every target and owns the device preference. A real
device uses App Function and an emulator uses standard ADB; output suffixes do not alter this
choice or request conversion. An eligible App Function screenshot call failure falls back only to
the spatial ADB PNG; artifact-stage failures and recording failures do not switch routes. For an
explicit App Function capture, use `pico-cli app-function screenshot` /
`pico-cli app-function record`; they call the system function on any target and never fall back to
ADB.

Use these exact commands:

```bash
pico-cli capture screenshot --out <path>.jpeg  # real device
pico-cli capture screenshot --out <path>.png   # emulator
pico-cli app-function screenshot --out <path>.jpeg  # explicit App Function
pico-cli capture record -t <seconds> --out <path>
```

The target selects the screenshot route, not the suffix, and the output path must match the native
product: real device App Function JPEG uses `.jpeg`/`.jpg` or omits `--out`; emulator ADB PNG uses
`.png` or omits `--out`. A mismatched path is rejected before capture. An eligible App Function call
failure falls back only to the spatial ADB PNG; an artifact-stage failure is reported with the
retained `devicePath` and does not switch transports. Convert the saved artifact outside pico-cli
only if a different format is required.

For an emulator VibeLab 16:9 recording, do not use the combined `capture record` (ADB
screenrecord, square 2560x2558). Use the emulator Test Server session path:
`pico-cli capture record start --aspect 16:9 --no-cursor`, then `pico-cli capture record stop`.

## Real-Device Capture Contract

- Wake the display before capture with `pico-cli app-function system screen-timeout off` (writes
  -1 and wakes) or `pico-cli adb shell cmd power wakeup`. If the capture preflight cannot prove
  the display is on, do not start capture.
- A wake receipt means `mWakefulness=Awake`, not that the compositor has presented a frame. After
  any wake, observe the actual readiness signals (display on, requested scene in the foreground,
  valid probe screenshot) and capture evidence only once they agree. Never capture immediately
  after a wake, and do not use a fixed delay as the readiness gate.
- A real device never uses plain `adb shell screencap` or `adb shell screenrecord`. If the App
  Function screenshot fails, the only fallback is the spatial ADB capture (`--spatial` /
  `spatial-adb`); recording failures are reported without an ADB fallback.
- Screenshot: invoke App Function, discover the one file created in `DCIM/Screenshots`, and pull the
  native JPEG to a `.jpeg`/`.jpg` path or omit `--out`; a `.png` path is rejected before capture.
  An eligible App Function call failure falls back only to a spatial PNG; an artifact-stage failure
  is reported with the retained `devicePath`. Spatial capture remains explicit through
  `--spatial --size`; avoid that route unless raw spatial FOV or layer capture is required.
- Current-view screenshots never use gRPC. Real devices use App Function and emulators use ADB
  `screencap`; an explicit camera plan may use the camera worker before capture.
- Recording: invoke App Function start, wait for the fresh hidden active MP4, count the requested
  duration from that ROM readiness signal, then stop and pull the finalized file.
- App Function start acceptance is asynchronous and is not recording readiness. Zero or multiple
  new files fail without deleting anything.
- A stop failure does not fall back to a second recorder; the first recorder may still be active.

## What Differs on the Emulator

- Stock images can lack `com.pico.assistant`; query capabilities rather than inferring them from
  target kind.
- Capture produces a raw framebuffer image, not the system's user-view composition.
- `system status` returns `route: "adb"` plus `screenOffTimeout` and `stayOnWhilePluggedIn`; treat
  those as raw settings, not toggle state.
- Recording is bounded by `screenrecord` limits and runs for the requested duration in one call.
- `input text` runs through the active IME. Non-Latin IMEs can swallow spaces or convert letters;
  switch to a Latin/ASCII IME and verify the field with a screenshot.

## Failure Matrix

| Observed                              | Route        | Interpretation                                                                            | Action                                                                                                                                                                                                                              |
| ------------------------------------- | ------------ | ----------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `code 1003` on a device               | App Function | Function missing from this ROM build                                                      | List the package and pick a supported capability                                                                                                                                                                                    |
| `code 1003` on an emulator            | App Function | Only after a real ROM call; stock images usually fail earlier at the capability preflight | Report the actual preflight error (empty function list or missing `com.pico.assistant`); do not claim `1003` without a real rejected call. Use `pico-cli capture` for ADB capture; explicit App Function capture does not fall back |
| `code 400`, "invalid arg"             | App Function | System app rejected the value                                                             | Do not retry the same value; for DND try another `--mode`                                                                                                                                                                           |
| `code 1001`                           | App Function | Precondition failed                                                                       | Change the precondition                                                                                                                                                                                                             |
| `DISPLAY_WAKE_TIMEOUT`                | ADB power    | The display did not turn on                                                               | Ask the user to put on and wake the headset; do not capture                                                                                                                                                                         |
| `DISPLAY_WAKE_STATE_UNKNOWN`          | ADB power    | `dumpsys power` did not report `mWakefulness`                                             | Re-probe; do not wake from an unknown state. Report the raw state if it stays unknown                                                                                                                                               |
| `DISPLAY_SLEEP_TIMEOUT`               | ADB power    | The display did not turn off                                                              | Verify the user is not wearing it; retry once                                                                                                                                                                                       |
| Screenshot `error.details.devicePath` | App Function | Device capture exists but local publication failed                                        | Report the retained path; do not switch screenshot routes                                                                                                                                                                           |
| App Function recording stop failed    | App Function | The recorder may still be active                                                          | Do not start a second recorder; report the failure                                                                                                                                                                                  |
| `RECORDING_DURATION_SHORT`            | App Function | Recording ended early; not proof the display slept                                        | Keep the artifact; diagnose the display timeline. If Asleep, wake and retry once. If Awake, do not force sleep unless the device is confirmed idle; report the measured duration and preserved artifact                             |

## Reporting

- State the resolved `targetKind`, screenshot `route`, and the top-level `outPath` (the actual
  artifact). A successful spatial fallback is still a success; `fallback.requestedOutPath` is only
  the original requested path and is not created. Artifact-stage failures keep
  `error.details.devicePath` and do not switch routes.
- State the artifact path and confirm the local file exists.
- State the display state before capture and after the ADB sleep passthrough.
- When a capability is unsupported on the emulator, say so directly instead of implying a silent
  success.
