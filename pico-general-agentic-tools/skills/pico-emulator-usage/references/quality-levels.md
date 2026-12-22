## Graphics Quality Levels

Use this reference for querying and switching the PICO emulator's persistent
`low`, `medium`, or `high` graphics level.

> Requires PICO Emulator 6.3.0 or newer. Earlier bundles, including 6.2.1, do
> not ship the Test Server; the CLI fails fast with
> `EMULATOR_CAPABILITY_UNSUPPORTED` and reports the required and current
> versions. A restart that cannot be verified is reported as not applied, not
> as saved.

### Level Contract

- `low`: lowest emulator rendering cost and lowest unified 2D clarity.
- `medium`: balanced default.
- `high`: clearest unified 2D output, with increased GPU, CPU, and memory use;
  warn that host responsiveness can decrease.

The level affects the emulator unified 2D rendering path. It does not change
Unity or application-owned rendering quality and does not guarantee that every
blurry asset becomes sharp.

### Workflow

1. Read the effective running value rather than a CLI cache:

   ```bash
   pico-cli emulator config get quality --format json
   ```

2. If it already matches, return the receipt without restarting.
3. Otherwise preserve the selected AVD and its installed bundle location, then
   apply the requested level:

   ```bash
   pico-cli emulator config set quality <low|medium|high> \
     --avd <name> --location <emulator-bundle> --format json -y
   ```

   Pass the installed emulator bundle root to `--location`, not the AVD data directory
   (for example, `~/.pico/avd`). An explicitly selected bundle must match the running
   Test Server's emulator even when the requested level is already active.

   Changing level persists in the AVD. The Test Server receipt determines
   whether a restart is required. When `restartRequired` is true, the CLI waits
   for complete exit, starts the same AVD, and verifies target readback. When
   it is false, the CLI verifies the level in place and returns `restarted: false`.
   Both branches require matching readback. SpatialCraft does not store a
   pending/default level; before the write the CLI records the previous effective
   level in a host-side restore marker (see below).

4. On `PARTIAL`, report which step the receipt confirms and which remains unknown. An
   accepted write or a summary saying "saved" does not establish the effective level.
   Confirm the intended AVD is running, then repeat the read-only query in step 1.
   Claim the level took effect only if the readback matches.
   Confirm any claimed restart separately from lifecycle evidence. If the Test Server
   is unavailable, report the version and readback error and leave the write pending
   verification. Do not repeat the write to find out what happened.

### Restoring the Previous Level

`emulator config set quality` records the effective level before the change in
`~/.pico/cli/quality-restore/<avd>.json`. The marker is host state, not an
emulator setting, and survives emulator restarts. Repeated `set quality` calls
keep the earliest recorded level, so one restore returns to the pre-workflow
level.

- After a temporary high-quality capture, restore with:

  ```bash
  pico-cli emulator config restore quality --avd <name> \
    --location <emulator-bundle> --format json -y
  ```

- Without `--avd`, the command restores the only marker and fails with
  `EMULATOR_QUALITY_RESTORE_TARGET_REQUIRED` when several exist.
- `marker: none` means no CLI quality change is outstanding; the command does not
  touch the emulator.
- A verified restore removes the marker. `PARTIAL` keeps it for a retry.
- A recorded `custom` level cannot be applied by the CLI; the command reports
  `EMULATOR_QUALITY_RESTORE_CUSTOM_UNSUPPORTED` and keeps the marker so the level
  can be set manually and the marker deleted.
- The restore follows the same restart and readback rules as `set quality`.

### Clearer Media Composition

When a user asks for clearer media after an unclear result:

1. Keep the original artifact as before-evidence.
2. Explain the high-level resource cost and that the receipt may require a restart.
3. Set and verify `high` through this workflow.
4. If `restarted` is true, restore the application state after restart.
5. Use `pico-cli-screenshot` for a still image or `capture-camera` for a
   recording, then verify the new host artifact.
6. Do not restore the previous level unless the user requested temporary high
   quality; each restore is another persistent change and may require a restart.

### Boundaries

- `emulator config reset` supports background only. Restore the level recorded by
  `emulator config set quality` with
  `pico-cli emulator config restore quality --format json -y`, retaining any
  explicit AVD and bundle location from the workflow above. If no marker exists,
  set the intended level explicitly with
  `pico-cli emulator config set quality medium --format json -y`.
- Do not run quality-level control on a physical headset.
- Do not infer effective quality from screenshot dimensions alone; use graphics
  level readback, then use the image only as visual evidence.
- If lifecycle parameters for an externally started emulator are unknown, get
  the AVD and bundle location before setting a different level because the
  receipt may require the emulator to exit.

### Verification

- [ ] The final readback reports the requested effective level.
- [ ] If `restartRequired` is true, lifecycle evidence confirms the same AVD and bundle restarted.
- [ ] If `restartRequired` is false, the receipt confirms in-place readback and `restarted: false`.
- [ ] A temporary quality change is followed by `emulator config restore quality` and a final level readback.
- [ ] A clearer-media workflow verifies the new artifact separately from level readback.
