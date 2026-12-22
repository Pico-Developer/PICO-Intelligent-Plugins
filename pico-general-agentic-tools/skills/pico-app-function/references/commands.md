# App Function Command Reference

Physical recording supports PICO Space Pro only. Ordinary emulator recording uses ADB.

All commands accept `-d, --device <id>` and `--format <plain|json>`. Prefer `--format json` when
the result is parsed, compared, or reported.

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
commands; they call the system function on any target and never fall back to ADB. The App Function
registry never wraps ADB `screencap` or `screenrecord`:

| Command                                                               | Real device                                              | Emulator                                              |
| --------------------------------------------------------------------- | -------------------------------------------------------- | ----------------------------------------------------- |
| `pico-cli capture screenshot --out <path>`                            | App Function native JPEG; `.jpeg`/omit `--out`           | standard `screencap` native PNG; `.png`/omit          |
| `pico-cli capture screenshot --spatial --size 1920x1080 --out <path>` | spatial `screencap --spatial` native PNG; `.png`/omit    | spatial `screencap --spatial` native PNG; `.png`/omit |
| `pico-cli capture record -t <seconds> --out <path>`                   | App Function start/stop                                  | standard `screenrecord`                               |
| `pico-cli app-function screenshot --out <path>`                       | system screenshot App Function native JPEG; `.jpeg`/omit | system screenshot App Function (or code 1003)         |
| `pico-cli app-function record -t <seconds> --out <path>`              | system screen-recording App Function                     | system screen-recording App Function (or code 1003)   |

Capture never converts or renames image formats. The target, not the output suffix, selects the
route, and the output path must match the native product: real-device current-view capture uses
`.jpeg`/`.jpg` or omits `--out`; emulator and explicit spatial capture use `.png` or omit `--out`.
A mismatched path is rejected before capture and never routed to another transport. An eligible
App Function screenshot call failure falls back only to the spatial ADB PNG; an artifact-stage
failure is reported with the retained `devicePath`, and recording failures are not switched to ADB.
If another format is needed, the user or calling Agent decides whether to convert the native
artifact outside pico-cli.

The recording App Function does not declare a duration parameter or readiness query. The CLI waits
for the ROM's fresh hidden active MP4 before starting the requested-duration clock, then sends stop.
It does not count time from asynchronous start acceptance.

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

Use the no-delay wake form; `cmd power wakeup 0` can fail on root ADB with
`Calling uid 0 is not an android package`. Verify the result with `dumpsys power`
(`mWakefulness`) and `dumpsys display` (`mDisplayState`).

`system screen-timeout off` behavior depends on the registered function:

- `timeout_level`: writes -1 and wakes an asleep headset; an already-on headset is left alone.
  Re-run it after any screen-on because it does not cancel a queued ROM auto-off task.
- `status` only: disables future auto screen-off but cannot wake an already-off display. Use the
  ADB wake passthrough instead, and treat the effective timeout as unverified.

`capture` wakes a real device before capture and fails with `DISPLAY_WAKE_TIMEOUT` if the display
does not turn on; `DISPLAY_WAKE_STATE_UNKNOWN` means `dumpsys power` did not report `mWakefulness`
and no wake was sent. Restore the saved per-serial timeout level after the run, not the default 60.

## Battery Recommendation

`system status` and `system battery` read `dumpsys battery` and return:

- `battery.level`, `battery.charging`, `battery.ac`, `battery.usb`, `battery.wireless`
- `recommendation.action`: `enable-power-saving` when unplugged and below 20%,
  `disable-power-saving` when charging, otherwise `none`
- `recommendation.performanceImpact` for the low-battery case:
  power saving reduces CPU/GPU headroom and can lower rendering and recording frame rate.

The recommendation is advisory. The Agent applies it with
`app-function system power-saving on/off`, so the user keeps control and sees the warning.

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
