---
name: spatialadapter-scene-setup
description: Use to inspect, create, fit, or repair SpatialCamera presence in a Spatial Adapter scene, including a missing or duplicate scene camera. General project setup belongs to pico-unity-spatial; window configuration and target following belong to their topic skills. Platform names alone do not activate this skill.
license: 'Apache-2.0'
---

# SpatialAdapter Scene Setup

## When NOT to Use

- Input handling or ray interaction — use `spatialadapter-input-api`
- Runtime initialization — use `spatialadapter-runtime-core-api`
- Spatial SDK scene building — use the Spatial plugin scene builder skill

## Overview

Use this skill when preparing a Unity scene for `Spatial Adapter`, `PICO Spatial`, or `Unity Spatial`. The first setup check enumerates every `SpatialCamera` component in the active scene, including inactive GameObjects. Leave exactly one existing camera unchanged unless the user explicitly asks to fit or refit it. Create and fit one when none exists and setup is authorized. Treat multiple cameras as a blocking duplicate condition until the user chooses which camera to keep.

Full scene setup also checks materials in the project's used scenes for Shader
Graph shaders and enables the two required PICO Spatial export settings when found.

## Compatibility and Scope

Confirm Spatial mode from `.pico-cli/config.json` when available, installed packages, and scene evidence; ask before changing anything if they conflict. Verify that the installed package exposes `ByteDance.PICO.SpatialAdapter.SpatialCamera`. A validation-only request reports whether the component is missing or duplicated and does not create or remove it. Before scene editing, verify the running Editor and `Unity_RunCommand` availability and schema. If unavailable, report the missing capability and provide the manual Editor steps below without claiming a scene change.

## Trigger Keywords

- inspect scene SpatialCamera presence
- add or create SpatialCamera
- repair a missing or duplicate SpatialCamera
- fit or refit SpatialCamera
- setup Unity Spatial scene

Platform names alone do not activate this skill. Require a request to inspect, create, fit, refit, or repair the scene camera. Use [pico-unity-spatial](../pico-unity-spatial/SKILL.md) for general project setup, [spatialadapter-camera-window-api](../spatialadapter-camera-window-api/SKILL.md) for window configuration, and [spatialadapter-spatial-camera-focus](../spatialadapter-spatial-camera-focus/SKILL.md) for target following.

## When to Use

- Use when a user explicitly asks to inspect, add, fit, refit, or repair `SpatialCamera` in a scene.
- Use when checking a new or imported scene for a missing or duplicate `SpatialCamera`.
- Use when a scene is missing its `SpatialCamera` setup.
- Use when a user asks to fit or refit an existing `SpatialCamera` to the scene content.
- Do not use when the task is only to explain the `SpatialCamera` API without changing the scene.

## Required Behavior

- Enumerate all `SpatialCamera` components in the active Unity scene, including inactive GameObjects.
- If exactly one `SpatialCamera` exists, preserve it and its configuration unless the user explicitly asked to fit or refit it.
- If none exists and the user authorized scene setup:
  - Create an empty GameObject named `SpatialCamera` at the scene root.
  - Add the `SpatialCamera` component.
  - Fit the camera to the scene content (see Fitting Rules).
  - Register the creation with Unity Undo support.
- If multiple `SpatialCamera` components exist, report every hierarchy path and stop. A validation-only request must not remove anything.
- Repair duplicates only after the user explicitly authorizes the repair and identifies the `SpatialCamera` to keep. Remove duplicate components with Undo support; do not delete their GameObjects or unrelated components.
- Keep camera edits in the active scene. The Shader Graph export check below
  inspects the project's used scenes and changes only project-wide export settings.

## Shader Graph Export Settings

Run this check during full Spatial scene setup even when exactly one camera
already exists and the camera command returns without changes. A camera-only
inspection, repair, or refit does not authorize export-setting changes.
Validation-only requests report findings without writing or creating assets.
Use the connected project's Unity MCP tools for inspection, editing, and readback.

### Detect Scene Usage

1. Resolve "used scenes" as the loaded project scenes (including unsaved scenes)
   plus enabled scenes in the effective Build Settings / active Build Profile
   scene list. Deduplicate paths. Check whether the active profile overrides
   `EditorBuildSettings.scenes`; do not assume that list is always effective.
   Include additional runtime-loaded scenes identified by the user or project
   configuration. Report the inspected list and unresolved scope; do not scan
   every sample or unused scene asset merely because it exists in the project.
2. For loaded scenes, use live scene objects so unsaved material assignments are
   included. Enumerate roots, including inactive objects, and gather referenced
   materials with `EditorUtility.CollectDependencies` on those roots.
   Include `Renderer.sharedMaterials`, UI and Terrain materials, and serialized
   material references; do not use `Renderer.material` or instantiate materials.
   Disabled renderers still count here, unlike the camera-fitting bounds check.
3. For unloaded used scenes, inspect their saved dependencies with
   `AssetDatabase.GetDependencies(scenePath, true)` and load material assets,
   including material sub-assets via `AssetDatabase.LoadAllAssetsAtPath`.
   Do not open, close, save, or replace scenes just to perform this inspection.
   Report unresolved runtime material assignments as a coverage limitation.
4. For each referenced material, inspect `material.shader` and
   `AssetDatabase.GetAssetPath(material.shader)`. A shader asset path ending in
   `.shadergraph` (case-insensitive) is positive evidence. Record scene,
   material, and shader paths, plus hierarchy paths where available.
   Shader names, the presence of the Shader Graph package, or unused
   `.shadergraph` / `.shadersubgraph` assets alone are not evidence of scene use.
   Null shaders or unresolved shader origins are unknown, not a negative match.

If no referenced material is confirmed to use Shader Graph, preserve both
settings, including settings already enabled. Report a complete negative scan
separately from an incomplete scan. A confirmed match is sufficient to enable
both flags even if other scenes could not be inspected; disclose that limitation.

### Apply and Verify

When Shader Graph use is confirmed during full scene setup, automatically enable
both controls under **Edit > Project Settings > PICO Spatial > Exporter Settings**
(not Unity's Player panel). Do not ask for separate confirmation to enable these
two settings. Camera-only and read-only requests leave them unchanged.

| Setting                     | Serialized Boolean Field | Value  |
| --------------------------- | ------------------------ | ------ |
| Export ShaderGraphs         | `m_exportShaderGraphs`   | `true` |
| Export Spatial Asset Bundle | `m_exportAssetBundle`    | `true` |

Prefer an advertised Project Settings tool. With `Unity_RunCommand`, locate the
existing backing asset using `AssetDatabase`, normally
`Assets/Editor/SpatialAdapterExporterSettings.asset`. Verify it is the installed
SDK's exporter-settings asset and that both properties exist and are Boolean
before changing either. Do not guess among ambiguous assets, use runtime SDK
APIs, or edit serialized files outside Unity. Missing or different fields require
installed-version verification or a blocker report, not fabricated fields.

Read both values first. If both are already true, report a no-op. Otherwise
register `result.RegisterObjectModification(settings)` before writing, set both
properties through one `SerializedObject`, and call `ApplyModifiedProperties`.
Preserve export format, material export, texture options, and all other fields.
Use `EditorUtility.SetDirty` and `AssetDatabase.SaveAssetIfDirty` for this asset
only. Disclose pre-existing dirty edits before saving them; do not silently save
unrelated assets or scenes. If the asset is absent, initialize it only with
authorization through the installed PICO Spatial settings provider
(`SettingsService.OpenProjectSettings("Project/SpatialAdapter")`) and rediscover
it. Provider initialization can create other settings assets and save pending
assets: defer it when unrelated dirty work cannot be preserved or explicitly
included in the authorization.

Perform a separate Unity MCP readback confirming both flags are true and saved.
Report the detected material evidence, settings asset path, old/new values, and
save outcome. Unavailable tools/provider or failed persistence means blocked or
unsaved, not success. Offer the same two manual checkboxes as recovery.
Do not start a build/export, rewrite shaders/materials, or promise full Shader
Graph compatibility; the installed exporter supports only a subset.

## Lighting Setup Handoff

During authorized Spatial scene setup, also inspect scene lights through
[spatialadapter-lighting](../spatialadapter-lighting/SKILL.md). Run this handoff
even when the camera already exists and the camera command returns without
changes. Point, Spot, and non-default Directional lights trigger one confirmation
for switching to Unity dynamic lighting with global image-based lighting scale 0.35.
Exclude only a verified unchanged Unity template directional light; disclose the
project-wide settings scope and installed-SDK support limitations before approval.
General camera-setup authorization is not lighting approval. No or no answer
preserves settings.
Camera validation-only requests do not apply lighting changes.

## Fitting Rules

- Collect every `Renderer` in the active scene whose GameObject is active in the hierarchy and whose `enabled` is true. Skip renderers on the SpatialCamera's own hierarchy and renderers whose `bounds.size` is zero. Inactive renderers are skipped because their bounds are not reliable.
- Start from the first renderer's `bounds` and `Encapsulate` every other renderer's `bounds` to get the combined world-space bounds.
- Set the camera transform to `position = bounds.center`, `rotation = Quaternion.identity`, `localScale = Vector3.one`. `Dimensions` is measured in the camera's local space, so the camera must be unrotated and unit-scale for world-space bounds to map 1:1.
- Compute `size = bounds.size + Vector3.one * padding * 2`, with `padding = 0.1` (meters per side) by default, then make it a cube: `edge = min(max(size.x, size.y, size.z), 25)` and `Dimensions = (edge, edge, edge)`. The clamp caps `Dimensions` at `(25, 25, 25)`. The padding keeps flat content, such as a plane with zero thickness, from producing a zero dimension; `GetRootTransform()` divides by each `Dimensions` component.
- When the clamp applies, do not keep the combined bounds center. Choose the center so the 25 m cube fully contains the largest number of renderer bounds, with each renderer kept `padding` inside the cube faces:
  - A renderer can only be contained if every axis of its bounds size is at most `25 - 2 * padding`. Larger renderers, such as room walls or floors, are excluded.
  - Per axis, a renderer is contained when `b.max - h <= c <= b.min + h`, where `h = 12.5 - padding`. Search candidate centers at each renderer's lower interval end (`b.max - h`) on each axis and keep the point contained by the most renderers.
  - Set the camera position to the center of the combined bounds of that contained set. This keeps every contained renderer inside and centers the content in the cube.
  - Report how many renderers are contained out of the total, and which large renderers were excluded.
- If no qualifying renderer exists, place the camera at the world origin and fall back to `Dimensions = (1.5, 1.5, 1.5)`.
- When refitting an existing camera that has a parent, the parent must have identity rotation and unit lossy scale. Otherwise report the problem and do not refit, because the fitted world bounds would not match.
- Report the renderer count, combined bounds center and size, and the resulting position and `Dimensions`.

## Unity MCP Pattern

After tool discovery confirms `Unity_RunCommand` and its `IRunCommand` contract, wrap the creation logic in `internal class CommandScript : IRunCommand`. The `Unity_RunCommand` compiler does not reference the `ByteDance.PICO.SpatialAdapter.Runtime` assembly, so `using ByteDance.PICO.SpatialAdapter;` with a typed `SpatialCamera` fails with CS0246, and `System.Reflection` is blocked by the tool. Resolve the type by its assembly-qualified name with `Type.GetType(...)`, use the non-generic `GetComponentsInChildren(Type, bool)` / `AddComponent(Type)`, and read or write the serialized `Dimensions` field through `SerializedObject`. Report expected outcomes such as the duplicate-camera block, clamp, or no-renderer fallback with `result.Log` / `result.LogError`, not `result.LogWarning`: `Unity_RunCommand` returns an error ("executed partially, but reported warnings or errors") for any warning even though changes may have been applied, so re-read the scene before retrying after such an error. Run this write example only for an authorized setup request, not for read-only validation. Set `RefitExisting = true` only when the user explicitly asked to fit or refit an existing camera.

```csharp
using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEditor;
using UnityEngine.SceneManagement;
using UnityEditor.SceneManagement;

internal class CommandScript : IRunCommand
{
    private const string SpatialCameraTypeName = "ByteDance.PICO.SpatialAdapter.SpatialCamera, ByteDance.PICO.SpatialAdapter.Runtime";
    private const bool RefitExisting = false;
    private const float Padding = 0.1f;
    private const float MaxDimension = 25.0f;
    private static readonly Vector3 FallbackDimensions = new Vector3(1.5f, 1.5f, 1.5f);

    public void Execute(ExecutionResult result)
    {
        Scene scene = SceneManager.GetActiveScene();
        if (!scene.IsValid())
        {
            result.LogError("No active scene is available.");
            return;
        }

        Type cameraType = Type.GetType(SpatialCameraTypeName);
        if (cameraType == null)
        {
            result.LogError("SpatialCamera type not found; check that the Spatial Adapter runtime package is installed.");
            return;
        }

        List<Component> cameras = FindSpatialCamerasInScene(scene, cameraType);
        if (cameras.Count > 1)
        {
            result.LogError("Found {0} SpatialCamera components in the active scene:", cameras.Count);
            foreach (Component existingCamera in cameras)
            {
                result.LogError("- {0}", GetHierarchyPath(existingCamera.transform));
            }

            result.LogError("Choose the SpatialCamera to keep before authorizing duplicate repair.");
            return;
        }

        if (cameras.Count == 1 && !RefitExisting)
        {
            result.Log("SpatialCamera already exists on {0}; configuration preserved", cameras[0].gameObject);
            return;
        }

        Component camera = cameras.Count == 1 ? cameras[0] : null;
        if (camera != null)
        {
            Transform parent = camera.transform.parent;
            if (parent != null && (parent.rotation != Quaternion.identity || parent.lossyScale != Vector3.one))
            {
                result.LogError("SpatialCamera parent {0} is rotated or scaled; refit skipped.", parent.gameObject);
                return;
            }

            result.RegisterObjectModification(camera.transform);
            result.RegisterObjectModification(camera);
        }
        else
        {
            GameObject cameraObject = new GameObject("SpatialCamera");
            result.RegisterObjectCreation(cameraObject);
            camera = cameraObject.AddComponent(cameraType);
        }

        FitToScene(scene, camera, result);
        EditorSceneManager.MarkSceneDirty(scene);
        result.Log("Fitted {0}: position {1}, Dimensions {2}", camera.gameObject, camera.transform.position, GetDimensions(camera));
    }

    private static void FitToScene(Scene scene, Component camera, ExecutionResult result)
    {
        List<Bounds> rendererBounds = new List<Bounds>();
        foreach (GameObject rootObject in scene.GetRootGameObjects())
        {
            foreach (Renderer renderer in rootObject.GetComponentsInChildren<Renderer>(false))
            {
                if (!renderer.enabled || renderer.transform.IsChildOf(camera.transform))
                {
                    continue;
                }

                Bounds bounds = renderer.bounds;
                if (bounds.size != Vector3.zero)
                {
                    rendererBounds.Add(bounds);
                }
            }
        }

        // Dimensions are in the camera's local space, so keep it unrotated and unit-scale.
        camera.transform.rotation = Quaternion.identity;
        camera.transform.localScale = Vector3.one;

        if (rendererBounds.Count == 0)
        {
            camera.transform.position = Vector3.zero;
            SetDimensions(camera, FallbackDimensions);
            result.Log("No enabled renderers found; using fallback Dimensions {0}", FallbackDimensions);
            return;
        }

        Bounds combined = Combine(rendererBounds);
        Vector3 size = combined.size + Vector3.one * Padding * 2.0f;
        float edge = Mathf.Max(size.x, Mathf.Max(size.y, size.z));
        result.Log("Combined bounds of {0} renderers: center {1}, size {2}", rendererBounds.Count, combined.center, combined.size);

        if (edge <= MaxDimension)
        {
            camera.transform.position = combined.center;
            SetDimensions(camera, new Vector3(edge, edge, edge));
            return;
        }

        // Clamped: move the center so the max-size cube fully contains as many renderers as possible.
        List<Bounds> contained = FindLargestContainedSet(rendererBounds, MaxDimension * 0.5f - Padding);
        Vector3 center = contained.Count > 0 ? Combine(contained).center : combined.center;
        camera.transform.position = center;
        SetDimensions(camera, new Vector3(MaxDimension, MaxDimension, MaxDimension));
        result.Log("Fitted edge {0} exceeds {1}; clamped and centered on {2} of {3} renderers",
            edge, MaxDimension, contained.Count, rendererBounds.Count);
    }

    // A renderer fits inside a cube of half-extent `half` centered at c when, per axis,
    // b.max - half <= c <= b.min + half. Search candidate centers on the lower interval ends.
    private static List<Bounds> FindLargestContainedSet(List<Bounds> all, float half)
    {
        const float Epsilon = 1e-4f;
        List<Bounds> fits = all.FindAll(b => b.size.x <= 2 * half && b.size.y <= 2 * half && b.size.z <= 2 * half);
        int bestCount = 0;
        Vector3 best = Vector3.zero;

        foreach (Bounds bx in fits)
        {
            float x = bx.max.x - half;
            List<Bounds> inX = fits.FindAll(b => b.max.x - half <= x + Epsilon && x <= b.min.x + half + Epsilon);
            if (inX.Count <= bestCount) continue;

            foreach (Bounds by in inX)
            {
                float y = by.max.y - half;
                List<Bounds> inY = inX.FindAll(b => b.max.y - half <= y + Epsilon && y <= b.min.y + half + Epsilon);
                if (inY.Count <= bestCount) continue;

                foreach (Bounds bz in inY)
                {
                    float z = bz.max.z - half;
                    int count = inY.FindAll(b => b.max.z - half <= z + Epsilon && z <= b.min.z + half + Epsilon).Count;
                    if (count > bestCount)
                    {
                        bestCount = count;
                        best = new Vector3(x, y, z);
                    }
                }
            }
        }

        return fits.FindAll(b =>
            b.max.x - half <= best.x + Epsilon && best.x <= b.min.x + half + Epsilon &&
            b.max.y - half <= best.y + Epsilon && best.y <= b.min.y + half + Epsilon &&
            b.max.z - half <= best.z + Epsilon && best.z <= b.min.z + half + Epsilon);
    }

    // SpatialCamera.Dimensions is a public serialized field.
    private static Vector3 GetDimensions(Component camera)
    {
        return new SerializedObject(camera).FindProperty("Dimensions").vector3Value;
    }

    private static void SetDimensions(Component camera, Vector3 dimensions)
    {
        SerializedObject serializedCamera = new SerializedObject(camera);
        serializedCamera.FindProperty("Dimensions").vector3Value = dimensions;
        serializedCamera.ApplyModifiedProperties();
    }

    private static Bounds Combine(List<Bounds> boundsList)
    {
        Bounds combined = boundsList[0];
        for (int i = 1; i < boundsList.Count; ++i)
        {
            combined.Encapsulate(boundsList[i]);
        }

        return combined;
    }

    private static List<Component> FindSpatialCamerasInScene(Scene scene, Type cameraType)
    {
        List<Component> cameras = new List<Component>();
        foreach (GameObject rootObject in scene.GetRootGameObjects())
        {
            cameras.AddRange(rootObject.GetComponentsInChildren(cameraType, true));
        }

        return cameras;
    }

    private static string GetHierarchyPath(Transform target)
    {
        string hierarchyPath = target.name;
        while (target.parent != null)
        {
            target = target.parent;
            hierarchyPath = target.name + "/" + hierarchyPath;
        }

        return hierarchyPath;
    }
}
```

## Duplicate Repair

Treat duplicate detection and duplicate removal as separate operations. First enumerate and report the hierarchy paths without changing the scene. After the user explicitly chooses the camera to keep and authorizes the repair, resolve that path back to exactly one camera in the same active-scene list. If the path is missing or ambiguous, stop without mutation.

In normal Editor code, duplicate detection can enumerate each root object with `GetComponentsInChildren<SpatialCamera>(true)`. In the `Unity_RunCommand` sample above, use the non-generic `GetComponentsInChildren(cameraType, true)` variant instead because the tool compiler does not reference the Spatial Adapter runtime assembly.

For every other camera, call `Undo.DestroyObjectImmediate(camera)` to remove the duplicate component only. Do not delete the containing GameObject, because it may hold unrelated components or user content. Mark the active scene dirty, save the intended scene, and re-enumerate the scene to confirm exactly one `SpatialCamera` remains.

## Manual Editor Steps

1. Inspect the active scene hierarchy, including inactive objects, and list every `SpatialCamera` component by hierarchy path.
2. For validation-only requests, report whether the count is zero, one, or multiple and stop without changing anything.
3. For authorized setup with no camera, create an empty GameObject named `SpatialCamera` at the scene root, add the component, and fit it to scene content.
4. If exactly one camera exists, leave it unchanged unless the user explicitly asked to refit it.
5. To fit or refit, select all active objects with renderers and read their combined bounds. For example, use the Scene view frame-selected (`F`) result, or the bounds reported by the MCP script.
6. Set the SpatialCamera transform Position to the bounds center, Rotation to `(0, 0, 0)`, Scale to `(1, 1, 1)`, and Dimensions to a cube `(edge, edge, edge)`, where `edge` is the largest axis of the bounds size plus `0.2` (`0.1` padding per side), clamped to at most `25`. With no renderers, use position `(0, 0, 0)` and Dimensions `(1.5, 1.5, 1.5)`.
7. If duplicates exist, ask which hierarchy path to keep. After explicit authorization, remove only the other `SpatialCamera` components with Undo support.
8. Save the intended scene. For an unsaved scene, ask for the asset path rather than choosing one silently.
9. For full scene setup, inspect materials in the used scenes listed above. If
   any shader asset is a `.shadergraph`, enable **Export ShaderGraphs** and
   **Export Spatial Asset Bundle** under **Project Settings > PICO Spatial >
   Exporter Settings** within the authorized scope. Verify both settings are
   saved; leave them unchanged for read-only requests or no confirmed match.

## Verification

- Re-enumerate the active scene and confirm exactly one `SpatialCamera` exists after setup or repair.
- Confirm a fitted camera has identity rotation, unit scale, a position equal to the combined renderer bounds center when unclamped, and cubic `Dimensions` whose edge equals the largest axis of bounds size plus `2 * padding`, clamped to at most `25`.
- Confirm an existing camera that was not asked to refit kept its configuration.
- For duplicate repair, confirm the user-selected camera remains unchanged and the other GameObjects and unrelated components still exist.
- Optionally capture the Scene view and check that the yellow SpatialCamera gizmo box encloses the scene objects.
- Before runtime testing, verify a usable explicit or default configuration with [camera and window APIs](../spatialadapter-camera-window-api/SKILL.md).
- Save the intended scene after changes and report the save result. Marking a scene dirty is not the same as saving it.
- For full setup, report Shader Graph inspection scope and evidence, including
  inactive objects and used scenes that were not open. An existing camera must
  not skip this check.
- A confirmed Shader Graph material results in both export flags saved as true;
  if only one was enabled, enable the other. Both already true is a no-op.
- No match, unused graph assets only, and read-only requests preserve settings.
  Missing fields, ambiguous assets, or incomplete inspection are reported;
  unrelated settings and dirty scene content remain unchanged.

## Quick Reference

- Search target: every `SpatialCamera` component in the active scene, including inactive GameObjects.
- Create only when missing; refit an existing camera only on explicit request.
- Preserve exactly one existing camera unless refit is explicitly requested.
- Multiple cameras require an explicit keep choice before repair.
- New object name: `SpatialCamera`.
- New component: `SpatialCamera`.
- Position: center of the combined bounds of enabled, active scene renderers; when clamped, center of the largest set of renderers that fits fully inside the 25 m cube.
- `SpatialCamera.Dimensions`: cube `(m, m, m)` where `m = max(x, y, z)` of combined bounds size `+ 2 * 0.1` padding, clamped to `(25, 25, 25)`; fallback `(1.5, 1.5, 1.5)` when there are no renderers.
- Camera transform: identity rotation, unit scale.
- Use Undo-aware creation through `result.RegisterObjectCreation(...)` and `result.RegisterObjectModification(...)` before refits.
- Use Undo-aware duplicate component removal through `Undo.DestroyObjectImmediate(camera)`.

## Common Mistakes

- Creating duplicate `SpatialCamera` objects instead of checking the scene first.
- Returning after the first `SpatialCamera` match, which hides duplicate components elsewhere in the scene.
- Silently choosing which duplicate camera to keep or deleting an entire GameObject during component repair.
- Searching assets or prefabs instead of the active scene hierarchy for cameras;
  saved scene dependencies are appropriate for the Shader Graph export check.
- Forgetting to register object creation, which weakens Undo and tracking behavior.
- Rotating or scaling the SpatialCamera after fitting, which makes `Dimensions` no longer match the world-space bounds.
- Including inactive or disabled renderers, or the SpatialCamera's own renderers, in the combined bounds.
- Leaving `Dimensions` non-cubic instead of using the largest padded axis for all three components.
- Skipping the `(25, 25, 25)` clamp, or clamping without moving the center to the largest set of renderers that fits inside the cube.
- Using zero padding, which can produce a zero `Dimensions` component for flat content.
- Refitting an existing camera the user did not ask to change.
- Renaming the created GameObject to something other than `SpatialCamera`.
