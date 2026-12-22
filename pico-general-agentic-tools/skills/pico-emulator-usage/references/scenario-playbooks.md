## Scenario Playbooks

### Scenario 1: "I do not know whether the machine is ready"

Use:

```bash
pico-cli emulator doctor --format json
pico-cli emulator list --managed-only --format json
pico-cli device list --format json
```

Then:

- explain which prerequisite is missing
- recommend `emulator setup` only if the environment is not ready

### Scenario 2: "Create and launch a fresh emulator"

Use:

```bash
pico-cli emulator create --avd <name> -y
pico-cli emulator start --avd <name> --format json -y
pico-cli emulator status --format json
pico-cli device list --format json
```

On macOS, run the `emulator start` step through the compliant host execution
channel defined in Core Rule 1. Keep the remaining status and device checks in
the current session.

### Scenario 3: "Install and run an app for validation"

Use one fixed deployment order for every build so a failed step cannot masquerade as a successful
launch:

1. Gate on `pico-cli emulator status --format json` and bind `DEVICE_ID`.
2. If the package is already installed, stop its previous instance with
   `pico-cli app stop <package> --device "$DEVICE_ID"`. A first install has nothing to stop, and
   `app stop` reports `Package not installed` rather than succeeding silently.
3. Install the build. On a replacement build, add `--replace`. **If install fails, stop here and do
   not launch.**
4. When builds can differ, compare the intended `versionCode` with
   `pico-cli app info <package> --device "$DEVICE_ID" --format json`.
5. Clear or mark the device log before launch (`pico-cli adb logcat -c` when the passthrough
   supports it; otherwise record the start timestamp and filter by time).
6. Launch the package and wait for the first rendered frame. A launch acknowledgement alone cannot
   tell you which frame is on screen; use the app's scene-ready signal or a screenshot check
   instead of a fixed sleep.
7. Reset the camera with `pico-cli capture camera reset --device "$DEVICE_ID"` before capturing
   evidence that depends on the default viewpoint.

```bash
DEVICE_ID=<selected-device-id>
pico-cli app stop <package> --device "$DEVICE_ID"   # only when the package is already installed
pico-cli app install <apk> --replace --device "$DEVICE_ID"
pico-cli app info <package> --device "$DEVICE_ID" --format json
pico-cli app launch <package> [--activity <activity>] --device "$DEVICE_ID"
pico-cli app logcat --package <package> --lines 200 --level E --device "$DEVICE_ID"
```

After `INSTALL_FAILED_VERSION_DOWNGRADE`, a subsequent launch can still start the old APK. That is
why the install result, not the launch result, gates this sequence. If the builds have different
version codes, check the installed code before collecting evidence.

If the user wants visible evidence, hand off to `pico-cli-screenshot` with the selected
device ID and requested output path. That Skill owns target classification, capture mode,
and readable PNG validation. Use `capture-camera` when the request requires camera movement
or continuous recording; preserve the same device ID and let that Skill verify the evidence.

For a running app, `--package` scopes logs to its current PID. Bare `app logcat` is device-wide. For cross-process Spatial Runtime diagnosis, collect device-wide logs separately and correlate them with the app, PID and reproduction time.

### Scenario 4: "Collect crash/debug evidence"

Use:

```bash
DEVICE_ID=<selected-device-id>
pico-cli app watch-crash <package> --start --device "$DEVICE_ID"
# Device-wide evidence remains available after the app process has exited.
pico-cli app logcat --lines 300 --level E --device "$DEVICE_ID"
pico-cli emulator dump-logs --out <dir>
```

If visual evidence is required, hand off to `pico-cli-screenshot` with the
selected device context.

### Scenario 6: "Clean up what the CLI created"

First inspect the managed resources without deleting anything:

```bash
pico-cli emulator list --managed-only --format json
pico-cli emulator status --format json
pico-cli emulator delete-image --format json
```

Present the exact CLI-created AVDs, downloaded bundles, and caches proposed for deletion, then ask
the user to confirm that concrete scope. A broad request such as "clean up the emulator" is intent
to inspect and propose cleanup, not authorization to bypass this confirmation. The confirmation-required
result from the read-only `delete-image` preview is expected; retain its `data.targets` and
`data.planToken` as the bundle/cache scope. Pass that exact token when applying; if the CLI rejects
a stale plan, preview and confirm the changed scope again rather than dropping the token.
On Windows, the plan and confirmation must also disclose that bundle cleanup can run
`adb kill-server`, disconnecting every client of the machine-wide shared ADB server until it reconnects.

For a running AVD, first request confirmation for the exact stop target, run the stop, and verify it
is stopped. Then request a separate confirmation for deletion; do not combine both effects into one
advance confirmation:

```bash
pico-cli emulator stop --adb-device <id>
pico-cli emulator delete --avd <name> -y
```

Only include downloaded emulator bundles when the confirmed scope explicitly names them:

```bash
pico-cli emulator delete-image -y --plan-token <confirmed-preview-planToken>
```

### Scenario 7: "The app starts failing after a long emulator session"

Load [health-and-recovery.md](health-and-recovery.md) before this playbook. It owns the sampling
cadence, thresholds, attribution order, idle behavior and multi-agent ownership.

**Measure the guest before restarting.** Record a baseline after boot and repeat the readings at
comparable points between test runs (for example, every 10–15 minutes). Record the AVD, serial,
emulator version, time and whether the display was awake. Run these on the selected emulator:

```bash
pico-cli shell --device "$DEVICE_ID" -- dumpsys meminfo com.pico.spatial.runtime
pico-cli shell --device "$DEVICE_ID" -- cat /proc/meminfo
pico-cli shell --device "$DEVICE_ID" -- cat /proc/uptime
pico-cli app logcat --lines 300 --device "$DEVICE_ID"
```

Record the Spatial Runtime's `TOTAL PSS` and its process swap field (`TOTAL SWAP` or
`TOTAL SWAP PSS`) separately. Some Android builds already include proportional swap in
total PSS; adding the counters can count swapped pages twice. Compare both trends with guest
`MemAvailable` and `SwapFree`.
If the app is still running, repeat `dumpsys meminfo` for its package to distinguish app growth
from runtime growth. Host QEMU memory is a separate measurement.

On one 6.2.1 guest with about 6 GB RAM and 4.5 GB swap, runtime PSS rose from about 0.5 GB
in the first minute to 0.9 GB at idle. After roughly two hours with the display awake it reached
4–5 GB, even with no third-party app running. Most growth appeared under
`Unknown`; available guest memory fell below 400 MB and swap was exhausted. Use the current
AVD's baseline and RAM size when interpreting a new run.

`pico-cli emulator status` checks process and ADB availability for the selected AVD.
A guest under memory pressure can remain online throughout, so keep sampling during long runs.

**Decide whether to restart.** Rising PSS alone warrants another sample. Apply the thresholds and
recovery steps in [health-and-recovery.md](health-and-recovery.md). A matching low-memory kill in
device logs confirms an environment problem. Correlate app exits or lost audio with timestamps and
the affected process.
A black, partial or launcher-only capture can also be a foreground or first-frame issue; check
what is visible and preserve the logs before attributing it to memory pressure.

**Resume on the same AVD.**

1. Save the readings, logs and interrupted step. Record which observations coincided with
   memory pressure. Coordinate the restart with the instance owner as described in Scenario 8.
2. Record the AVD name and bundle version. Stop that target with
   `pico-cli emulator stop --adb-device "$DEVICE_ID" --format json`. After it stops, start the
   same named AVD using Scenario 2 and the original bundle version if one was selected.
3. Match the start result's AVD and ADB serial to `pico-cli device list --format json` and bind
   the returned serial to `DEVICE_ID`. Wait for boot completion on that target
   (`pico-cli shell --device "$DEVICE_ID" -- getprop sys.boot_completed` returns `1`).
   Once the runtime is up, compare its PSS, available memory and uptime with the fresh baseline.
4. Relaunch the intended package, resolve its current PID and restore only the state the interrupted
   step needs (such as the camera pose, debug toggle or inspector session). Start a new recording
   if the old one was interrupted. Repeat the same step and compare the result with the saved
   evidence. If it still fails with healthy readings, continue app and runtime diagnosis.

Do not suspend the display to save resources on an idle emulator; stop the instance instead. If the
display is already off, wake it through the emulator or app wake control, confirm the intended app
is visible, and only then collect more evidence.

### Scenario 8: "Several agents share one emulator"

Load [health-and-recovery.md](health-and-recovery.md) for the full ownership and recovery rules.

Agree on the AVD, its serial and who may stop or restart it. The agent that starts an instance owns
its stop, and the orchestrator names one recovery owner; other clients report readings and request
recovery instead of restarting. Hold one reservation across the whole install, launch, first-frame
and capture sequence, release it after restoring changed settings, and publish the new serial to
every client after a restart.
