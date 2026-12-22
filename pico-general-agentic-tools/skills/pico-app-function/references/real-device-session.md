# Real-Device Session Flow

Use this flow for a real PICO headset. The App Function call is the source of truth; preflight
steps are best-effort and must not block it except for device, input, or ownership errors.

## Constants

```text
NEVER_SLEEP = -1
```

`-1` means the display never auto-sleeps. `10/30/60/300` are finite auto-off values and are never
used as the operating constant. A ROM may also expose `65535` as its never-sleep sentinel; treat it
as never-sleep when it is read back, but do not send it to a setter that only accepts `-1`.

## Flow

1. Resolve the target device (`pico-cli device list --format json` or an explicit `--device`).
   Do not infer the screen policy from ADB connectivity alone.
2. Read the current PICO policy with `pico-cli app-function system status --format json`
   (`screenOff.picoPolicy`) and keep `levelSeconds` exactly as returned.
3. If the device is already never-sleep (`-1` or `65535`), keep it and continue. Otherwise save the
   finite original before changing it.
4. For a recording session, do not call `screen-timeout off` first: `capture record` sets
   never-sleep and returns the original in `screenTimeout.originalLevelSeconds`. For a
   screenshot-only session, set never-sleep after saving:
   - If `set_screen_timeout` declares `timeout_level`, set `-1`.
   - If it only declares `status`, send `status=off`.
   - If the setter fails or exposes neither parameter, continue to the App Function call and report
     the policy setup failure as a warning. Do not reject the recording because of it.
5. Wake the display. A wake failure is not silently ignored: return the failure to the Agent with
   `DISPLAY_WAKE_TIMEOUT` or `DISPLAY_WAKE_STATE_UNKNOWN` plus the raw wakefulness/display state.
   The Agent decides whether to retry the wake, ask the user to wake the headset, or stop.
6. Execute the App Function screenshot/recording. Return its real result:
   - Screenshot: an eligible App Function call failure falls back only to the spatial ADB PNG
     (`route=spatial-adb`). Artifact-stage failures retain `devicePath` and do not switch routes.
   - Recording: success returns the MP4; failure returns the ROM error. A real device never falls
     back to `adb screenrecord`.
7. Do not restore the finite timeout inside the capture/record command. `capture record` returns a
   `screenTimeout` object with `originalLevelSeconds`, `originalRawValue`, `appliedLevelSeconds`,
   `restoreSupported`, and, when possible, `restoreCommand`.
8. After debugging is finished, restore the original finite policy:
   `pico-cli app-function system screen-timeout on --timeout-level <originalLevelSeconds>`.
   If the original was never-sleep, leave it. If the ROM only exposes `status`, `screen-timeout on`
   opens the display settings page but does not set a duration: use `pico-app-interaction` to pick
   the saved level in that page, then verify
   `pico-cli adb shell getprop persist.psensor.screenoff.delay --device <id>` equals the saved
   seconds. If UI interaction is unavailable, report the limitation and ask the user to restore
   auto screen-off in Settings instead of claiming the value was restored.
