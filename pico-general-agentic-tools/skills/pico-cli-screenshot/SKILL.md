---
name: pico-cli-screenshot
description: Captures and validates PICO screenshots with pico-cli. Use when capturing a screenshot, 2D image, spatial FOV, layer image, or visual evidence on an emulator or connected PICO device. NOT for camera movement, continuous recording, target classification, or emulator startup. Use capture-camera for camera movement or recording.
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

- Camera movement, orbits, or continuous recording — use `capture-camera`
- Device target classification — use `pico-cli-device-target`
- Emulator startup or app installation — use `pico-emulator-usage`

## Required Target Gate

Before choosing a capture mode, load `pico-cli-device-target` and resolve:

```text
emulator | real-device
```

Keep the selected device ID from the caller and do not capture when the target
is missing, ambiguous, or cannot be classified.

## Capture Selection

Emulator screenshots must not use the gRPC transport.

- `real-device`, user-view screenshot: use App Function JPEG. Omit `--out` (defaults to `.jpeg`)
  or request `.jpeg` explicitly:

  ```bash
  pico-cli capture screenshot --device <id> --out <path>.jpeg
  ```

- `real-device`, spatial PNG: request `.png`; this uses `screencap --spatial` so the file is a real
  PNG:

  ```bash
  pico-cli capture screenshot --device <id> --out <path>.png
  ```

- emulator: default capture uses standard ADB PNG and does not probe App Function:

  ```bash
  pico-cli capture screenshot --device <id> --out <path>.png
  ```

- explicit App Function on a real device: use the atomic App Function command. It calls the system
  screenshot function and never falls back to ADB:

  ```bash
  pico-cli app-function screenshot --device <id> --out <path>.jpeg
  ```

  If the target image does not register the screenshot function, report the ROM's
  function-not-found error instead of switching to ADB.
  App Function is currently not supported on the emulator.

- Use explicit `--spatial --size <width>x<height>` only when the request requires the raw spatial
  FOV path. It remains an ADB capture on both target kinds.
- Add `--layer-id <id>` only when the request names a specific spatial layer.
- Pass `--replace` only when overwriting an existing artifact is explicitly allowed.

The capture command is a screenshot operation only. Do not route recording requests here.
App Function screenshots are JPEG. A default real-device capture that fails App Function falls back
to a `.png` spatial artifact and reports the fallback and new path; an explicit `.jpeg` failure
should be reported rather than silently changing format.

## Spatial layer IDs

`--layer-id` names a ROM surface `containerId`, not a SurfaceFlinger layer number or an
accessibility window ID. Read current numeric window metadata on the selected target:

```bash
pico-cli adb shell "dumpsys window windows | grep -E '^ *taskId \['" --device SERIAL
```

Use the `containerId` column, retaining the same device and current application. Metadata
does not prove that the ROM can snapshot that container. If the fields are absent or the native
capture rejects an observed ID, report the per-container limitation and omit `--layer-id` for
full FOV capture. Do not guess IDs or restart an otherwise working emulator for this rejection.
Support depends on the selected ROM on both emulators and headsets; do not infer it from device type.

## Real-Device Screen State

A headset on a desk can turn its display off after the normal timeout. Before a real-device
screenshot:

1. Run `pico-cli app-function system status --device <id> --format json` and read `display.on`.
2. If `display.on` is false, wake it through the ADB passthrough:
   `pico-cli adb shell cmd power wakeup --device <id>`. The ROM exposes no wake App Function.
   The capture command also wakes and verifies the display; `DISPLAY_WAKE_TIMEOUT` means stop and
   ask the user to put on/wake the headset.
3. Follow the [pico-app-function session workflow](../pico-app-function/SKILL.md#real-device-session-workflow)
   to save the original PICO policy before a temporary always-on change.
4. Capture the screenshot.
5. Restore the saved policy through that workflow, including on failure/resume, then, if the user
   is not wearing or actively using the headset, sleep it through the ADB passthrough:
   `pico-cli adb shell cmd power sleep --device <id>`. Do not sleep a display the user is using.

## Validation

After the command succeeds:

1. Confirm the output path exists on the host.
2. Confirm the file is a readable image in the route's format (JPEG for App Function, PNG for
   spatial/emulator capture), not just a successful command message.
3. Check the decoded image, not only the command result: decode it and compute the pixel
   statistics. A mean near 0 with every channel extremum at 0 is a black frame; a frame that is
   only partially rendered (for example, one half or a clear split) is also invalid, even when the
   command reported success.
4. Compare the file size and dimensions with a known-good capture from the same mode and size. An
   all-black full-size PNG can still be tens of kilobytes, so an undersized file is a hint but the
   decoded pixels are the decision.
5. On a failed check, retry with a new unique filename, up to 3 attempts. For a real device, first
   verify the display is on and the App Function route is available; for an emulator, check
   `pico-emulator-usage` health before reporting an app rendering defect.
6. Record the target type, device ID, capture mode, dimensions, and artifact
   path.
7. If capture fails or the image is distorted after the retries, report the exact failure and
   do not present the artifact as valid evidence; retain and report `error.details.devicePath` if returned.

Use the raw escape hatch only when the installed CLI does not expose the
required screenshot option:

```bash
pico-cli adb shell screencap --spatial --size 1920x1080 \
  -p /data/local/tmp/<unique-capture-id>.png --device <id>
pico-cli files pull /data/local/tmp/<unique-capture-id>.png <path> --device <id>
```

Allocate a unique remote filename for this attempt. After pull/validation, or on failure,
remove only that attempt's remote temporary file on the same device; never delete a shared
filename or another capture's artifact. Report cleanup failures separately from capture results.

The high-level `pico-cli capture screenshot` command remains the preferred
path because it handles temporary files, host-side image validation, and exact remote cleanup.
