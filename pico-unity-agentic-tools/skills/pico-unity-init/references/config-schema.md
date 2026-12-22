# .pico-cli/config.json structure

Written to `$PROJECT_ROOT/.pico-cli/config.json` after initialization completes. If the file already exists without a completed marker, merge these fields while preserving unrelated fields.

## Fields

| Field                       | Source       | Type                    | Values                                                                                                                                                                                                                                                               |
| --------------------------- | ------------ | ----------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `project_name`              | Auto         | string                  | Directory name of the current project (basename of `$PROJECT_ROOT`)                                                                                                                                                                                                  |
| `mode`                      | Stage B/C    | string (single-choice)  | One of `picoxr`, `openxr`, or `picospatial`. For an empty project, persist the selected lowercase Unity template identifier as its development mode: `PICOXR` → `picoxr`, `OpenXR` → `openxr`, `PICOSpatial` → `picospatial`.                                        |
| `unity_version`             | Version form | string                  | Selected Unity 6+ LTS full version, e.g. `6000.0.73f1`                                                                                                                                                                                                               |
| `platform`                  | Fixed        | string                  | Fixed to `android` (PICO is an Android platform; no other platforms allowed)                                                                                                                                                                                         |
| `devices`                   | Form         | string[] (multi-choice) | `PICO Space Pro`, `pico 4 ultra`                                                                                                                                                                                                                                     |
| `business_type`             | Form         | string (single-choice)  | `toB` or `toC`. The form asks "Building an enterprise edition?" — "Yes" → store `toB`, "No" → store `toC`.                                                                                                                                                           |
| `pico_unity_init_completed` | Finalization | boolean                 | `true` only after every initialization step succeeds, all three required SDK dependency keys are verified present, terms and an active Editor license are reverified, and the target project opens past those blockers. This is the sole one-time completion marker. |

## Example

```json
{
  "project_name": "MyPicoApp",
  "mode": "picoxr",
  "unity_version": "6000.0.73f1",
  "platform": "android",
  "devices": ["PICO Space Pro", "pico 4 ultra"],
  "business_type": "toB",
  "pico_unity_init_completed": true
}
```

Whenever `pico-unity-init` runs, directly through `/pico-unity-init` or continued by another Skill, it must parse this file before initialization. If `pico_unity_init_completed` is exactly `true`, skip every initialization action: reply `pico-unity-init has already been used` on a direct invocation, and return to the original task on a continued run. If the field is absent or not `true`, run the initialization once. Config existence alone does not mean initialization completed. A malformed JSON file must be reported instead of overwritten. Other Skills read this marker to decide whether to continue `pico-unity-init`.

If the `.pico-cli/` directory does not exist, create the directory before the final write. Immediately before writing `pico_unity_init_completed: true`, re-read `Packages/manifest.json` and verify that `com.bytedance.pico.xr`, `com.bytedance.pico.spatialadapter`, and `com.plattar.unitygltf` are all present in `dependencies`; a current or unknown XR version does not waive either sibling requirement. Write valid JSON atomically, preserve unrelated fields in an existing config, and remove the obsolete `sdk` field. Do not write the completion marker when a required SDK dependency key is missing or when the run failed or was cancelled. Do not delete `.pico-cli/config.json` for an SDK refresh or repair. Route post-init package changes to `pico-unity-package-manager` after the Unity Editor and MCP bridge are running. If the bridge is unavailable, restore the Editor/MCP connection first; do not fall back to rerunning initialization or editing `Packages/manifest.json`. A full project reset is a separate destructive workflow outside `pico-unity-init` and requires explicit authorization plus a backup.

Use the bundled `../scripts/write_config.py` helper for the final atomic merge. It validates `mode` and `business_type`, accepts repeated `--device` arguments, preserves unrelated fields, removes legacy `sdk`, and sets `pico_unity_init_completed` to `true`. Invoke it only after the initialization flow has succeeded and the complete required SDK dependency set has been verified. Follow [the shared environment check](environment.md) before opening and finalization. Pass `--editor-open-verified` only after verifying that the target project actually opened past terms/license blockers; an accepted launch alone does not establish completion. Pass `--expected-ai-assistant-version` with the value captured from the new template or existing-project preflight before bootstrap writes. The writer first rechecks Unity terms and an active Editor license. Immediately before the atomic config write, it rereads the manifest and verifies all five bootstrap dependencies and the exact AI Assistant value. Do not recapture the expected version after a mismatch. Failed or unknown checks must leave the existing config unchanged.
