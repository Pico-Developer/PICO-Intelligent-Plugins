---
name: spatialadapter-lighting
description: Use for Unity Spatial lighting setup with approval. Enable dynamic lights with IBL 0.35. Not for XR setup.
license: 'Apache-2.0'
---

# SpatialAdapter Lighting

## Compatibility and Scope

Confirm Unity Spatial / PICO Spatial context from the saved `mode` in
`.pico-cli/config.json`, installed packages, and scene evidence. Ask before changes
if they conflict. General Spatial setup belongs to
[pico-unity-spatial](../pico-unity-spatial/SKILL.md); camera presence and fitting
belong to [scene setup](../spatialadapter-scene-setup/SKILL.md).

Inspect only the requested scenes, defaulting to the active scene. The PICO
lighting settings are **project-wide**. Disclose this scope before approval.
This workflow changes only the two project settings, not scene-light intensities.
API explanations and validation-only requests remain read-only.
Use **Unity MCP** for scene inspection, Project Settings changes, persistence,
and readback. Discover the actual tools and schemas, and verify the running
Editor's project before any write. Prefer a discovered Project Settings tool
that can read and write both named settings. Otherwise use the discovered
`Unity_RunCommand` tool with Unity Editor APIs and its Undo contract. Do not
invent a dedicated settings tool or fall back to runtime SDK API calls.

## Detect Authored Lighting

During authorized Spatial scene setup, enumerate `UnityEngine.Light` components
under every scene root with `GetComponentsInChildren<Light>(true)`. Do not scan
prefab assets or unrelated loaded scenes. Report hierarchy path, type, enabled and
active state, intensity, and bake mode for each light.

- Active, enabled **Point** and **Spot** lights qualify.
- Active, enabled **Directional** lights qualify unless verified as the unchanged
  directional light supplied by the project's Unity scene template.
- Record inactive, disabled, and zero-intensity lights as dormant or
  non-illuminating. Do not activate them or increase their intensity. If they are
  the only candidates, report that they do not currently illuminate the scene;
  a known runtime activation can establish intended use.
- Area lights alone do not trigger this workflow.

Exclude at most one verified Unity template directional light. Compare against
the actual template or documented baseline for the project's Unity version and
render pipeline, not a universal intensity value. Check hierarchy, name,
transform, color/temperature, intensity, shadows, culling/rendering layers, and
pipeline-specific light settings, ignoring asset IDs and editor-only metadata.
Use sensible floating-point tolerances.

The name `Directional Light` or its assignment as `RenderSettings.sun` alone is
not proof that it is Unity's default. A modified template light or an additional
directional light qualifies. If the baseline or provenance is ambiguous, report
the default status as unknown in the single confirmation rather than silently
excluding a potentially authored light.

## Unity MCP Project Settings

Target **Edit > Project Settings > PICO Spatial > Runtime Settings** in the
connected Unity Editor. Read the current values through Unity MCP before asking
for approval. When using `Unity_RunCommand`, operate on the existing asset backing
this Project Settings panel with `UnityEditor.AssetDatabase` and
`UnityEditor.SerializedObject`. Use this mapping:

| PICO Spatial Runtime Setting      | Serialized Field                  | Unity Lighting Value |
| --------------------------------- | --------------------------------- | -------------------- |
| Enable Dynamic Lights             | `m_enableDynamicLights`           | `true`               |
| Global Image Based Lighting Scale | `m_globalImageBasedLightingScale` | `0.35f`              |

Locate and verify the backing settings asset through Unity MCP, not by reading
SDK source code or resolving SDK runtime types. For asset discovery, use
`AssetDatabase.FindAssets` and load candidates with `LoadMainAssetAtPath`;
prefer the project's existing settings directory. Verify both serialized
properties exist with Boolean/Float types and identify the actual PICO Spatial
settings asset. If multiple candidates are ambiguous, stop rather than guess.
Do not create or save an asset during read-only detection.

If the asset is missing, include Editor initialization of the settings asset in
the confirmation. Do not instantiate SDK settings types or invoke SDK helpers.
Read an existing asset's dirty state through Unity MCP with
`EditorUtility.IsDirty` and disclose any pre-existing edits that saving includes.

Changing these settings does not prove support for every Unity light type.
**Spot lights still trigger this skill.** Use Editor capability information,
official documentation, or verified Unity MCP observations for support caveats;
do not inspect runtime source code. When support is unknown, say so. If Spot
lights are unsupported, explain that enabling dynamic lights will not reproduce
their illumination. Setting IBL to zero can leave a spot-only or dormant-light
scene dark; this workflow retains IBL at 0.35 instead of disabling it. State
applicable caveats before confirmation; never convert Spot
lights to Point lights or promise the complete Unity lighting pipeline.

## Confirm Project Settings

If no qualifying or unresolved directional signals exist, report that no authored
lighting switch is needed and leave settings unchanged.
If both target settings are already applied, report that Unity dynamic lighting
is already selected with applicable support caveats; do not ask to rewrite matching
settings.

Otherwise, during setup or an explicit application of this skill, list all
detected signals and the current settings. Ask **once for the entire detected
scope**, not separately for each light or scene:

> This Spatial scene uses authored Unity lights. Would you like to use Unity
> scene lighting alongside the spatial engine's image-based lighting at a scale of 0.35?
> This enables Enable Dynamic Lights and sets Global Image Based Lighting Scale
> to 0.35 for the entire Unity project.

Adapt the signal list and wording to the actual evidence. Do not call the current
configuration "default IBL" when the inspected values show an existing custom
configuration. Include any required settings-asset creation and support warnings.
Inspect `EditorUtility.IsDirty(settings)` before asking. If saving the settings
asset would also save pre-existing edits, include that scope in the same
confirmation or offer to apply the lighting change without saving the asset.

- **Yes, use Unity lighting:** apply both target values through Unity MCP below.
- **No:** preserve the current settings and continue unrelated authorized setup.
- **No answer or unavailable confirmation:** do not change lighting settings.

Skill activation and general scene-setup authorization are not approval. Reuse a
single affirmative answer for the stated project-wide change; do not ask per
light. If the target project, planned changes, or disclosed support limitations
change before writing, pause and confirm the revised plan.

## Apply Project Settings After Approval

1. Through Unity MCP, recheck the project, Editor state, settings asset, and
   confirmed plan. Verify write and post-write readback capabilities before the
   first mutation. Stop if concurrent changes conflict.
2. If the asset is missing and its initialization was approved, use Unity MCP to
   open the PICO Spatial panel. With `Unity_RunCommand`, use Unity Editor's
   `SettingsService.OpenProjectSettings("Project/SpatialAdapter")`, letting the
   Editor initialize its own settings. Re-discover the backing asset afterward.
   If the provider or asset is still unavailable, report the blocker and stop.
   Do not manufacture an asset using SDK types, install packages, or change
   scripting defines.
3. With a discovered Project Settings tool, write the two named settings using its
   advertised schema and Undo/persistence contract. Otherwise, execute the
   following asset-editing steps **inside `Unity_RunCommand`**, not through local
   file edits or runtime SDK APIs.
4. Load the verified settings asset with `AssetDatabase`, register Undo with
   `result.RegisterObjectModification(settings)` before writes, and verify both
   properties with one `SerializedObject`. Set
   `FindProperty("m_enableDynamicLights").boolValue = true` and
   `FindProperty("m_globalImageBasedLightingScale").floatValue = 0.35f`, then call
   `ApplyModifiedProperties`. Preserve every other existing setting.
5. Through the same Unity MCP editing path, mark the settings asset dirty and save
   **only that asset**. In `Unity_RunCommand`, use `EditorUtility.SetDirty` and
   `AssetDatabase.SaveAssetIfDirty` when available. Do not silently save unrelated
   dirty assets or scenes. Save pre-existing edits only when included in the
   confirmation; otherwise leave the asset unsaved. Pause on conflicting edits.
6. Perform a separate Unity MCP readback of both named settings and verify
   **Enable Dynamic Lights = enabled** and **Global Image Based Lighting Scale =
   0.35**, including persistence. Report the asset path, project-wide effect, save
   outcome, and remaining support caveats.

Do not read or modify runtime SDK source code or invoke SDK runtime APIs.
Project-settings approval changes only its two settings. Leave scene-light
intensities unchanged. Do not start Play Mode,
export, build, restart, rebake lightmaps, or change light types, bake modes,
enabled states, skybox, Unity ambient lighting, reflection probes, materials,
cameras, runtime scripts, or unrelated unsaved scenes.

## Verification

- An unchanged, verified Unity default directional light alone produces no switch.
- A Point, Spot, modified default, or additional Directional light produces one
  confirmation covering all detected lighting, with applicable support warnings.
- No or no response produces no lighting-setting writes or asset creation.
- Yes produces saved `m_enableDynamicLights = true` and
  `m_globalImageBasedLightingScale = 0.35f` through Unity MCP Project Settings
  editing; already-matching values are a no-op.
- All scene-light intensities remain unchanged, regardless of their value or
  whether dynamic lighting was already enabled. No intensity threshold triggers
  scene edits or additional scene saves.
- Distinguish settings readback from runtime rendering. Never claim visual parity
  or a device test based only on saved values.

## Manual Editor Steps

After the same confirmation, open **Edit > Project Settings > PICO Spatial >
Runtime Settings**, enable **Enable Dynamic Lights**, and set **Global Image
Based Lighting Scale** to **0.35**.
Verify the settings asset is saved and leave scene-light intensities unchanged.
If Unity MCP, required editing/readback tools, or the settings provider are
unavailable, report the blocker and provide the applicable manual steps rather
than using SDK APIs or claiming a change.
