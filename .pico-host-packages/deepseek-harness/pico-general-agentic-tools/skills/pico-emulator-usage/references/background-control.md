## VST Background Control

Use this reference for querying, switching, or resetting the PICO emulator VST
scene or skybox.

> Requires PICO Emulator 6.3.0 or newer. Earlier bundles, including 6.2.1, do
> not ship the Test Server; the CLI fails fast with
> `EMULATOR_CAPABILITY_UNSUPPORTED` and reports the required and current
> versions.

### Workflow

1. Confirm a supported PICO emulator is running. When environment readiness is
   unknown, use the normal emulator preflight before changing state.
2. Read the current background:

   ```bash
   pico-cli emulator config get background --format json
   ```

3. Choose one target:

   - Built-in: `bedroom_day`, `bedroom_night`, `livingroom_day`,
     `livingroom_night`, `museum_day`, or `museum_night`.
   - Custom: a readable PNG, JPG, JPEG, HDR, or EXR image that is at least
     `1024 x 512` and exactly `2:1`.

4. Apply it and keep the structured receipt:

   ```bash
   pico-cli emulator config set background <preset-or-image> --format json
   ```

   The command is complete only after scene readback confirms the requested
   background. An accepted or pending request alone is not completion.

5. If the user needs visual proof, use `pico-cli-screenshot` to take a fresh
   screenshot after the successful receipt. A Test Server receipt proves Host
   state; the screenshot is the independent Guest-visible evidence.

Restore the stable default with:

```bash
pico-cli emulator config reset background --format json
```

### Boundaries

- Do not use background control on a physical headset. It is emulator-only.
- Do not silently crop or resize an invalid custom image. Return the validation
  error so the user or Agent can supply a compliant panorama.
- Custom background switching is asynchronous. If readback times out, preserve
  the unknown outcome and inspect current state before deciding whether to retry.
- Do not retry a state-changing request merely because its connection closed;
  first query the current background.

### Verification

- [ ] The final structured receipt identifies the requested preset or custom image.
- [ ] The receipt reports confirmed readback rather than only accepted or pending.
- [ ] When visual proof is required, a fresh Guest screenshot shows the new scene.
