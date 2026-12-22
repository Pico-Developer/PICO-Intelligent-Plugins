---
name: pico-cli-screenshot
description: Captures and validates PICO screenshots with pico-cli, either at the current view or after an explicit camera move. Use for screenshots, 2D images, spatial FOVs, layer images, camera viewpoints, or visual evidence on an emulator or connected PICO device. NOT for movement without a screenshot, continuous recording, target classification, or emulator startup.
license: 'Apache-2.0'
---

# PICO CLI Screenshot

Capture a real screenshot through `pico-cli` and return inspectable evidence.
This skill owns screenshot mode selection and artifact validation, but target
classification belongs to `pico-cli-device-target`.

For an emulator target, hand the pre-operation status/start/readiness gate and post-operation
idle cleanup to `pico-emulator-usage`. Resume capture only with the ready device ID it returns.
Repeat that gate before every later screenshot because an earlier cleanup may have stopped the
emulator.

## When to Use

- Capturing a 2D screenshot from an emulator or connected PICO device
- Spatial FOV or layer capture for visual evidence
- Validating app UI appearance after a build or deployment

## When NOT to Use

- Camera movement without a screenshot, or continuous recording — use `capture-camera`
- Device target classification — use `pico-cli-device-target`
- Emulator startup or app installation — use `pico-emulator-usage`

## Required Target Gate

Before choosing a capture mode, load `pico-cli-device-target` and resolve:

```text
emulator | real-device
```

Keep the selected device ID from the caller and do not capture when the target
is missing, ambiguous, or cannot be classified.

## Capture

Use `pico-cli capture screenshot` for every screenshot. The target selects the transport; choose
an output path matching the native product or omit `--out`. A base path without an extension is
accepted and receives the native screenshot extension (`.jpeg` for App Function, `.png` for
ADB/spatial/camera-plan); an explicit wrong extension is rejected. Omit `--spatial` for the normal
current-view capture.

- Real device: the command uses the screenshot App Function and saves the ROM's native JPEG. Use
  a `.jpeg`/`.jpg` path or omit `--out`; a `.png` path is rejected before capture with a clear path
  error and does not route to ADB. An eligible App Function call failure falls back only to the
  spatial ADB PNG; an artifact-stage failure is reported with the retained `devicePath`. Use
  `--spatial` only for an explicit raw spatial capture.

  ```bash
  pico-cli capture screenshot --device <id> --out <path>.jpeg
  ```

- Emulator: the same command uses ADB `screencap` and saves the native PNG. Use a `.png` path or
  omit `--out`; a non-PNG path is rejected before capture.

  ```bash
  pico-cli capture screenshot --device <id> --out <path>.png
  ```

- emulator VibeLab 16:9 assets: switch the emulator to the high graphics level and restart before
  capturing. `pico-cli emulator config set quality high --avd <avd> --location <bundle> -y`
  (verify `pico-cli emulator config get quality` reports `high` and `adb shell wm size` reports
  `2560x2558`), then `pico-cli capture screenshot --device <id> --aspect 16:9 --out <path>.png`
  produces a native 2560x1440 PNG. Do not upscale a default-quality 2160x1215 capture for VibeLab.
  The quality level is persistent and is not restored by capture. `emulator config set quality`
  records the previous level in a restore marker before changing it; after capture run
  `pico-cli emulator config restore quality --avd <avd> --location <bundle> -y`, restart if
  required, and verify `emulator config get quality` and `adb shell wm size`. The restore command
  applies the recorded level, verifies readback, and removes the marker; `marker: none` means the
  emulator was left untouched. Do not overwrite the marker with a second `set quality` to undo it.

- explicit App Function on any target: use the atomic App Function command. It calls the system
  screenshot function on both a real device and an emulator and never falls back to ADB. It saves
  native JPEG, so use a `.jpeg`/`.jpg` path or omit `--out`:

  ```bash
  pico-cli app-function screenshot --device <id> --out <path>.jpeg
  ```

  If the target image does not register the screenshot function, report the ROM's
  function-not-found error instead of switching to ADB.

- Do not ask pico-cli to convert formats. Save the native artifact at a matching path and report
  its actual `format`/MIME; let the user or calling Agent convert it outside pico-cli if needed.
- Use explicit `--spatial --size <width>x<height>` only when the request specifically requires the
  raw spatial FOV or a spatial layer. It is a deliberate ADB spatial capture, not a fallback and
  not the ordinary real-device route. It saves native PNG, so use a `.png` path or omit `--out`:

  ```bash
  pico-cli capture screenshot --device <id> --spatial --size 1920x1080 --out <path>.png
  ```

- Add `--layer-id <id>` only when the request names a specific spatial layer.
- For a requested camera viewpoint, keep using `capture screenshot` with `--text`,
  `--intent-json`, or `--camera-orbit`. This path may use the camera worker to move first and then
  capture. A `--text`/`--intent-json` still is the spatial ADB PNG on both a real device and an
  emulator, so use a `.png` file path or omit `--out`; a non-PNG path is rejected before the camera
  plan runs. `--camera-orbit` is different: it treats `--out` as an output directory (for example
  `views`, not `views.png`) and writes `view-<index>.png` inside it; omit `--out` to use the
  session or default directory.
- Pass `--replace` only when overwriting an existing artifact is explicitly allowed.

The capture command is a screenshot operation only. Do not route recording requests here.
On a real device, an eligible App Function call failure falls back only to the spatial ADB PNG
(`route=spatial-adb`). Open the artifact at the top-level `outPath` (and `data.result.outPath`);
for a `.jpeg` request this is a derived `.png` path. `fallback.requestedOutPath` only records the
original requested path and is not created. Plain ADB `screencap` is never used. An artifact-stage
failure does not fall back; report `error.details.devicePath` when present so the retained remote
artifact can be pulled again.

## Transport Boundary

A current-view screenshot does not use gRPC, the Host Test Server, or the camera worker. A real
device uses App Function; an emulator uses ADB `screencap`. Camera movement remains supported when
the caller explicitly supplies a camera plan.

Check `data.result.route` in JSON output. On a real device, `app-function` is the normal user-view
JPEG. `spatial-adb` is the raw spatial FOV and can look binocular or distorted; it is valid for an
explicit `--spatial` request. Do not use the raw image as the normal user view; use the App
Function route with `.jpeg`/`.jpg` or omit `--out`, and convert outside pico-cli if needed.

## Real-Device Screen State

A headset on a desk can turn its display off after the normal timeout. A successful wake receipt
does not mean the compositor has produced a frame: the ROM can report `mWakefulness=Awake` while
the first frame is still pending, and an immediate screenshot can be black. Readiness is a state
the Agent must observe on the device, not a fixed delay. Follow this order:

1. Run `pico-cli app-function system status --device <id> --format json` and read `display.on`;
   cross-check `mWakefulness` with `pico-cli adb shell dumpsys power --device <id>`. Save the
   original `screenOff.picoPolicy.levelSeconds` and serial for the final restore.
2. Set always-on: `pico-cli app-function system screen-timeout off --device <id>`. This writes -1
   and wakes an asleep headset; an already-on headset is left alone. If an older CLI/ROM does not
   wake, run `pico-cli adb shell cmd power wakeup --device <id>` and re-run `screen-timeout off`.
3. **After any wake, observe the real device readiness instead of sleeping a fixed time.** Poll
   the device state until the signals agree: `dumpsys power` reports `mWakefulness=Awake`,
   `dumpsys display` reports an `ON` state, and the requested application or scene is the
   visible/resumed foreground content (`dumpsys activity activities`, `dumpsys window`). If the
   headset just booted or its boot state is unknown, also require `getprop sys.boot_completed` to
   return `1` and `getprop init.svc.bootanim` not to report `running`. Then take a probe
   screenshot to a throwaway path (for example `/tmp/pico-render-probe.jpeg`) and validate its
   decoded pixels with the Validation rules below. If it is mostly black, shows only a loading
   spinner/status icon, or is partially rendered, continue observing and retry the probe with a
   bounded budget (for example a short poll interval and a 30-second deadline); record the
   observed timeline. A VST or passthrough background with a loading spinner is not a ready
   target scene even when its pixel mean is high; require the requested application/window in the
   foreground and a stable probe. The screenshot command itself is not business validation: a
   black frame at that moment is still a valid capture, so only the Agent's readiness gate decides
   when to use it as evidence. Do not capture the evidence image until the probe is valid and the
   requested application or scene is visible.
4. If the display was already on, do not send a redundant wake, but still run
   `screen-timeout off` to keep -1 and run the same readiness observation and probe before
   capture. A queued ROM auto-off task may still fire; if the screen turns off, wake it and
   re-run `screen-timeout off`.
5. Capture the evidence screenshot with a new unique path.
6. Restore only the screen timeout this run changed, using the saved original level: for a finite
   original run `pico-cli app-function system screen-timeout on --timeout-level <saved-level>
--device <id>`; for a saved `-1`, keep/restore `screen-timeout off`. Verify
   `screenOff.picoPolicy.levelSeconds` equals the saved value; do not use the default 60. After a
   finite restore, if the user confirms the headset is idle, sleep/wake once and observe that the
   saved timeout actually sleeps; a foreground keep-screen-on window or an interrupted recorder
   can mask it. Then, if the user is not wearing or actively using the headset, sleep it through
   the ADB passthrough: `pico-cli adb shell cmd power sleep --device <id>`. Do not sleep a display
   the user is using.

## Validation

After the command succeeds:

1. Confirm the output path exists on the host.
2. Confirm the file is a readable image in the transport's native format (JPEG for App Function,
   PNG for ADB or spatial capture), not just a successful command message. The output path must
   match that native format; the CLI rejects a mismatched path before capture. If a different
   format is required, convert the native artifact outside pico-cli.
3. Check the decoded image, not only the command result: decode it and compute the pixel
   statistics. A mean near 0 (for example below 10 on a 0-255 scale), a frame whose non-black
   pixel ratio is tiny, or a mostly black frame with only a loading spinner or status icon is not
   ready. A frame that is only partially rendered (for example, one half or a clear split) is also
   invalid, even when the command reported success. A successful receipt is not proof that the
   compositor has presented the requested scene. That is expected: the screenshot command does
   not perform scene or business validation, and a black frame at that moment is still a valid
   capture. The Agent's readiness gate decides when the frame is usable evidence.
4. Compare the file size and dimensions with a known-good capture from the same mode and size. An
   all-black full-size PNG can still be tens of kilobytes, so an undersized file is a hint but the
   decoded pixels are the decision.
5. On a failed check, retry with a new unique filename, up to 3 attempts. For a real device, first
   re-run the readiness observation and probe (display on, requested scene visible, decoded pixels
   valid); do not replace it with a fixed sleep. For an emulator, check `pico-emulator-usage`
   health before reporting an app rendering defect.
6. Record the target type, device ID, capture mode, dimensions, and artifact
   path.
7. If capture fails or the image is distorted after the retries, report the exact failure and
   do not present the artifact as valid evidence.

`pico-cli capture screenshot` is the single screenshot entry point. It owns direct capture, optional
camera movement, temporary files, publication, and exact remote cleanup.
