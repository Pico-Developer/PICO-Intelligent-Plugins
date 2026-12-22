## Eye-Hand and Controller-Ray Input

Use this reference for emulator Host input against spatial or volumetric UI.

> Requires PICO Emulator 6.3.0 or newer. Earlier bundles, including 6.2.1, do
> not ship the Test Server; the CLI fails fast with
> `EMULATOR_CAPABILITY_UNSUPPORTED` instead of treating the missing Test Server
> as a stopped emulator.

### Required Priority

This is a slower coordinate-input fallback, not the primary application
operation path. Use `pico-app-interaction` first whenever the application
exposes a native accessibility control, semantic action, Contract action, or
JEV goal.

Load this reference only when both conditions hold:

- available application evidence shows no usable semantic operation
- the target is a running PICO emulator, not a physical headset

This fallback requires fresh visual evidence, target-coordinate inference, Host
input dispatch, and fresh outcome evidence. Do not choose it while a semantic
operation is available, run it in parallel with `pico-app-interaction`, or use
it for performance-sensitive repeated actions.

### Workflow

1. Inspect the running capability and input ownership:

   ```bash
   pico-cli emulator input status --format json
   ```

2. Identify the target in a fresh emulator image and convert its center to Qt
   Guest viewport coordinates: normalized `x,y` in `[0,1]`, origin at the
   viewport top-left. Do not apply Retina/DPI scaling.
3. Choose the source:

   - `controller`: controller ray; choose `left` or `right`.
   - `eye_hand`: pointer plus pinch state; omit `--hand` to use the emulator's
     unambiguous online hand.

4. Submit one action and wait for its exact `actionId`:

   ```bash
   pico-cli emulator input tap --source eye_hand --x 0.5 --y 0.5 --format json
   pico-cli emulator input drag @./drag-path.json --source controller \
     --hand right --format json
   ```

   The CLI rejects competing pointer, synthetic-hand, or gaze transactions,
   switches to the matching interaction mode when safe, waits through the Host
   terminal state, and never retries a timed-out write automatically.

   Tap and drag default to a 500 ms press hold. PICO Emulator 6.3.0 often drops
   shorter presses before they reach the Guest app, so keep the default unless
   the target needs a shorter interaction; lower `--hold-ms` (tap) or
   `--hold-before-ms`/`--hold-after-ms` (drag) only after confirming delivery.

   The selected mode remains active after tap or drag; it is not automatically
   restored. If the workflow requires eye-hand mode again, explicitly run
   `pico-cli emulator input mode eye_hand --format json` and verify its readback.

5. Capture fresh Guest evidence after `completed`. Current protocol receipts
   prove Host dispatch only; `guestResultAvailable=false` means they do not
   identify the hit entity or prove that Guest UI consumed the action.

Drag path files contain 2-64 complete points. The first uses `atMs=0`, later
times strictly increase, and total movement is 60-10000 ms:

```json
[
  { "x": 0.5, "y": 0.7, "atMs": 0 },
  { "x": 0.5, "y": 0.3, "atMs": 600 }
]
```

### Boundaries

- Do not use these commands on a physical headset.
- Do not substitute `pico-cli shell input tap` for spatial or volumetric UI.
- Do not claim a Guest hit, click, or business outcome from `accepted` or
  `completed`; pair Host receipts with a fresh screenshot, app state, or log.
- Do not start a new input while another action, synthetic hand, or gaze owns
  the emulator. Wait or release the existing owner first.

### Verification

- [ ] The exact submitted `actionId` reaches a terminal Host state.
- [ ] The result distinguishes Host dispatch from Guest consumption.
- [ ] Claimed Guest behavior has fresh screenshot, app-state, or log evidence.
