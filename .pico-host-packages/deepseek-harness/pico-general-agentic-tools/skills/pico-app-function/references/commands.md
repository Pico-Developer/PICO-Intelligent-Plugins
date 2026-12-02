# App Function Command Reference

All commands accept `-d, --device <id>` and `--format <plain|json>`. Prefer `--format json` when
the result is parsed, compared, or reported. With multiple online devices, writes require an
explicit `--device` or configured target.

## Commands

| Command                                             | Options                        | JSON fields                                                                                                                |
| --------------------------------------------------- | ------------------------------ | -------------------------------------------------------------------------------------------------------------------------- |
| `app-function list [package]`                       | optional package filter        | raw `list-app-functions` payload keyed by package                                                                          |
| `app-function system status`                        | —                              | `deviceId`, `targetKind`, `romVersion`, `route`, `battery`, `display`, `recommendation`, plus `results[]` or `adbSettings` |
| `app-function system battery`                       | —                              | `battery`, `recommendation`                                                                                                |
| `app-function system screen-timeout <on\|off>`      | —                              | `route`, `status`, `results[]`                                                                                             |
| `app-function system no-disturb <on\|off>`          | `--mode <int>`                 | `route`, `status`, `mode`, `results[]`                                                                                     |
| `app-function system power-saving <on\|off>`        | —                              | `route`, `status`, `results[]`                                                                                             |
| `app-function system auto-update <on\|off>`         | —                              | `route`, `status`, `results[]`                                                                                             |
| `app-function system screen-on-recording <on\|off>` | —                              | `route`, `status`, `results[]`                                                                                             |
| `app-function screenshot`                           | `--out`, `--replace`           | `route`, `outPath`, optional `warnings`                                                                                    |
| `app-function record`                               | `--time`, `--out`, `--replace` | recording result (`outPath`, `requestedDurationSec`, `actualDurationSec`, `recordingSource`, frame metrics)                |
| `app-function view recenter`                        | —                              | `route`, `results[]`                                                                                                       |
| `app-function clipboard copy <text>`                | —                              | `route`, `text`, `results[]`                                                                                               |
| `app-function clipboard query`                      | —                              | `route`, `text`, `results[]`                                                                                               |
| `app-function clipboard paste`                      | —                              | `route`, `results[]`                                                                                                       |
| `app-function input text <text>`                    | —                              | `route`, `text`, `results[]`                                                                                               |

Each entry in `results[]` carries `functionId`, `packageName`, `accepted`, `code`, `message`, and
`extra`.

`pico-cli capture` is the default entry and selects the App Function or ADB route internally.
`pico-cli app-function screenshot` / `app-function record` are the explicit App Function atomic
commands; they call the system function on a real device and never fall back to ADB.
App Function is currently not supported on the emulator:

| Command                                                    | Real device                                                | Emulator                 |
| ---------------------------------------------------------- | ---------------------------------------------------------- | ------------------------ |
| `pico-cli capture screenshot --out shot.jpeg`              | App Function JPEG; default output is `.jpeg`               | standard `screencap` PNG |
| `pico-cli capture screenshot --out shot.png`               | spatial `screencap --spatial` PNG                          | standard `screencap` PNG |
| `pico-cli capture record -t <seconds> --out recording.mp4` | App Function start/stop first; `adb screenrecord` fallback | standard `screenrecord`  |
| `pico-cli app-function screenshot --out shot.jpeg`         | system screenshot App Function                             | Unsupported              |
| `pico-cli app-function record -t <seconds> --out rec.mp4`  | system screen-recording App Function                       | Unsupported              |

## Function IDs Behind Each Command

Package `com.pico.assistant`, unless noted otherwise.

| Command             | Function                                                                                        |
| ------------------- | ----------------------------------------------------------------------------------------------- |
| screen-timeout      | `SystemControlSetScreenTimeoutImpl#set_screen_timeout` (`status: on\|off`)                      |
| no-disturb on       | `SystemControlOpenNoDisturbModeImpl#open_no_disturb_mode` (`mode: int`)                         |
| no-disturb off      | `SystemControlCloseNoDisturbModeImpl#close_no_disturb_mode`                                     |
| power-saving        | `SystemControlTogglePowerSavingModeImpl#toggle_power_saving_mode` (`status: on\|off`)           |
| auto-update         | `SystemControlToggleAutoUpdateImpl#toggle_auto_update` (`status: on\|off`)                      |
| screen-on-recording | `SystemControlToggleScreenOnRecordingImpl#toggle_screen_on_recording` (`status: on\|off`)       |
| status              | `com.picovr.updatesystem...SystemUpdateAppFunctions#query_current_system_version`               |
| status              | `SystemControlQuerySystemToggleStatusImpl#query_system_toggle_status`                           |
| view recenter       | `SystemControlRepositionViewImpl#reposition_view`                                               |
| clipboard copy      | `SystemControlCopyTextToClipboardImpl#copy_text_to_clipboard`                                   |
| clipboard query     | `SystemControlQueryClipboardTextImpl#query_clipboard_text`                                      |
| clipboard paste     | `SystemControlPasteTextFromClipboardImpl#paste_text_from_clipboard`                             |
| input text          | clipboard copy then clipboard paste                                                             |
| capture screenshot  | `SystemControlScreenshotImpl#screenshot`                                                        |
| capture record      | `SystemControlStartScreenRecordingImpl#start_screen_recording` then `...#stop_screen_recording` |

Function ids are version-specific. Confirm with `app-function list <package> --format json` before
relying on one that is not listed here.

## Display And Power

Wake and sleep are **not** App Function commands. No atomic wake/sleep function is registered, so
use the ADB passthrough (or the equivalent raw ADB command):

```bash
pico-cli adb shell cmd power wakeup --device <device-id>
pico-cli adb shell cmd power sleep --device <device-id>
```

Verify the result with `dumpsys power` (`mWakefulness`) and `dumpsys display` (`mDisplayState`).
`system screen-timeout off` only disables future auto screen-off; it cannot wake
an already-off display. `capture` wakes a real device before capture and fails with
`DISPLAY_WAKE_TIMEOUT` if the display does not turn on.

## Battery Recommendation

`system status` and `system battery` read `dumpsys battery` and return:

- `battery.level`, `battery.charging`, `battery.ac`, `battery.usb`, `battery.wireless`
- `recommendation.action`: `enable-power-saving` when unplugged and below 20%,
  `disable-power-saving` when charging, otherwise `none`
- `recommendation.performanceImpact` for the low-battery case:
  power saving reduces CPU/GPU headroom and can lower rendering and recording frame rate.

The recommendation is advisory. The Agent applies it with
`app-function system power-saving on/off`, so the user keeps control and sees the warning.

## Explicit Initialization of an Absent Policy

When `system status` reports `screenOff.picoPolicy.rawValue` as an empty string, recording
cannot save and restore that absent policy. It returns
`APP_FUNCTION_SCREEN_TIMEOUT_POLICY_UNAVAILABLE` before starting or changing the policy.

If the registered `set_screen_timeout` function declares `timeout_level`, the user may explicitly
choose 10, 30, 60, or 300 seconds and initialize it with:

```bash
pico-cli app-function system screen-timeout on --timeout-level <chosen-seconds> --device <id>
pico-cli app-function system status --device <id> --format json
```

Require readback of the selected PICO seconds before retrying recording. Retain that new value as
the session baseline. This is a deliberate configuration choice; Android timeout values do not
select it, and the command does not restore the original absent property. `on` without an explicit
level, `off`, a failed read, or an invalid non-empty property cannot initialize it. A status-only
ROM remains on its existing parameter protocol and does not use this initialization path.

## Return Codes

| Code            | Meaning                                     |
| --------------- | ------------------------------------------- |
| 0               | Success                                     |
| 1007            | Do Not Disturb closed / recording stopped   |
| 2000            | Screen timeout changed                      |
| 900001 / 900002 | Toggle ON / OFF                             |
| 1003            | Function not registered (emulator expected) |
| 400             | Invalid argument                            |
| 1001            | Business precondition failed                |

A call is successful only when `accepted: true`. The CLI applies the success plus allowed-code rule.

For original PICO screen-policy preservation and exact restoration, follow the
[Real-Device Session Workflow](../SKILL.md#real-device-session-workflow).
