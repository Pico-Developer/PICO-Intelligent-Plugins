# Emulator Health Check and Recovery

Use this reference before blaming the app for a kill, black frame, or degraded capture, and when
several agents share one emulator.

## Window mode

At this stage, emulator startup with `-qt-hide-window` is discouraged. This is headless mode and
hides the emulator window. If either the Agent or the user uses this option, tell the user that
the emulator is running in headless mode.

## When to inspect

- Before each block of device operations.
- Every 10–15 minutes during a long task (recording, repeated captures, multi-step validation).
- Immediately when the app is killed, the screen goes black, or a capture degrades without a clear
  app error.

## Read three values

```bash
pico-cli shell --device "$DEVICE_ID" -- dumpsys meminfo com.pico.spatial.runtime
pico-cli shell --device "$DEVICE_ID" -- cat /proc/meminfo
pico-cli shell --device "$DEVICE_ID" -- cat /proc/uptime
```

Record the AVD, serial, bundle version, timestamp, and whether the display was awake. Read
`TOTAL PSS`, `MemAvailable`, `SwapFree`, and uptime.

## Decide from the trend

Take a baseline shortly after boot, then compare readings at comparable points. Do not restart from
one high sample.

Restart when any of these holds across consecutive samples:

- runtime PSS above 2.5 GB;
- `MemAvailable` below 1 GB;
- uptime above 1 hour and memory still rising.

`TOTAL PSS` and `MemAvailable` are reported in kB, so 2.5 GB is about 2,621,440 kB. These
thresholds assume a guest with about 6 GB RAM and 4.5 GB swap; scale them to the current AVD.
A matching low-memory kill (`LowMemory`, `lmkd`, or an app suicide line) confirms an environment
problem rather than an app defect.

## Recover

Only the instance owner performs recovery.

1. Save the readings, device-wide logs, current step, and already captured artifacts.
2. Stop the emulator instance, then start the same named AVD and bundle version. A guest `reboot` is
   not equivalent: it restarts Android inside the same emulator process, so memory leaked by the
   emulator itself survives it. If growth returns after a guest reboot, or the host emulator
   process keeps growing, restart the emulator instance.
3. Wait for `sys.boot_completed=1` and for the launcher to be visible; judge readiness by state,
   not by elapsed time.
4. Re-resolve the serial and PID, relaunch the intended package, restore the camera pose and any
   debug toggles, then repeat the interrupted step and compare it with the saved evidence.
5. If the step still fails with healthy readings, continue app and runtime diagnosis.

Do not delete AVDs, reinstall the bundle, or kill unrelated recorders as a recovery shortcut.

## Attribution order

1. Health readings (`PSS`, `MemAvailable`, uptime).
2. Device-wide log for a low-memory kill.
3. Foreground and first-frame state.
4. Artifact validity (PNG decodes and is not black or partial; video has frames).
5. App or runtime code.

A black, partial, or launcher-only capture can also be a foreground or first-frame issue. Preserve
the logs before attributing it to memory pressure.

## Idle behavior

The emulator consumes significant CPU/GPU while it stays open. Do not leave it running for the
whole Agent session by default.

After an AI build task, stop its emulator by default unless the user asks to keep it running.

- When the user or workflow has finished with the emulator (for example, debugging, capture, or a
  demo is complete), check `pico-cli emulator status --format json`. If nothing else needs it,
  stop it with `pico-cli emulator stop --avd <name>` or
  `pico-cli emulator stop --adb-device <id>`.
- Before switching to a long task that will not use the emulator, stop it and start it again with
  `pico-cli emulator start` when needed. Stopping discards the running app session, so do it only
  when the user is done or has agreed to restart later.
- Verify the target first; do not stop an emulator that another user or workflow is using.
- On macOS, App Nap is disabled at emulator startup because there is no reliable external wake
  that keeps the window minimized. Do not assume a minimized emulator will nap. Stop it explicitly
  when it is not needed.
- `emulator status --format json` reports `data.power` (App Nap preference, kernel suppression,
  and PID source) for diagnostics.

Stop the emulator instance when the task no longer needs it. Do not put the guest to sleep: on
6.2.1, `KEYCODE_SLEEP` set `mWakefulness=Asleep` and `KEYCODE_WAKEUP`, `KEYCODE_POWER`,
`KEYCODE_HOME`, and `wm dismiss-keyguard` all failed to restore it. A sleeping guest is a stuck
instance, not a cheap idle state.

If the display is already off, wake it with the emulator or app wake control, then require
`mWakefulness=Awake` in `dumpsys power` and an on screen state before capturing evidence.

## Several agents on one emulator

- The agent that starts an instance owns its stop; do not leave lifecycle to whichever agent
  finishes last.
- The orchestrator names exactly one recovery owner. Sub-agents report readings and request
  recovery; they must not restart the instance themselves.
- Hold one reservation or lock across the whole install → launch → first-frame → screenshot (or
  recording) sequence so another agent cannot interrupt it.
- After a restart, publish the new serial to every client so each can reconnect its own session.
