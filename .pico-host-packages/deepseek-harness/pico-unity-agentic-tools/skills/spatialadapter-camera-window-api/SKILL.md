---
name: spatialadapter-camera-window-api
description: Use to explain or configure SpatialCamera window lifecycle, camera modes (Constrained / Shared Space, Unconstrained / Fullspace), dimensions, configuration assets, OutputConfiguration, or metadata in Spatial Adapter. Use when switching an existing scene camera between Shared Space and Fullspace. Scene camera presence and target following belong to their topic skills. Platform names alone do not activate this skill.
license: 'Apache-2.0'
---

# SpatialAdapter Camera And Window API

## When NOT to Use

- Camera movement or recording in Spatial SDK — use general’s `capture-camera` Skill
- General Spatial Adapter overview — use `spatialadapter-runtime-overview`
- Input handling or ray interaction — use `spatialadapter-input-api`

## Overview

Use this skill when you need the public camera-facing APIs that create and control Spatial Adapter windows. It covers `SpatialCamera`, reusable `SpatialCameraConfiguration` assets, the Shared Space / Fullspace output mode of an existing scene camera, and the mode-specific metadata that gets sent to the host system.

## Compatibility and Scope

Confirm Spatial mode from the saved `mode`, installed package, and scene evidence before changing the scene; ask if they conflict. Verify `ByteDance.PICO.SpatialAdapter` APIs against the installed package. API explanations are read-only. Before scene changes, verify the running Editor and an available scene-editing tool; if unavailable, report the blocker and provide manual steps. Preserve Undo and save the intended scene after authorized changes. For camera creation use [scene setup](../spatialadapter-scene-setup/SKILL.md); for target following use [camera focus](../spatialadapter-spatial-camera-focus/SKILL.md).

## Mode Terminology

Treat these terms as the same mode, in any spelling or casing ("Fullspace", "Full Space", "full-space"):

| User term                               | `SpatialCamera.CameraMode` | Packaged configuration asset                                                                                    |
| --------------------------------------- | -------------------------- | --------------------------------------------------------------------------------------------------------------- |
| Shared Space, window, bounded window    | `Constrained`              | `Packages/com.bytedance.pico.spatialadapter/Resources/Default Spatial Camera Configuration.asset`               |
| Fullspace, Full Space, stage, immersive | `Unconstrained`            | `Packages/com.bytedance.pico.spatialadapter/Resources/Default Unconstrained Spatial Camera Configuration.asset` |

When answering, give both names, for example "Fullspace (Unconstrained)". Before assigning an asset, load it by path and check that its `mode` field matches the table.

## Trigger Keywords

- open, close, or query a spatial window
- configure SpatialCamera window mode or dimensions
- switch the scene to Shared Space or Fullspace (Full Space)
- Constrained or Unconstrained spatial camera mode
- `SpatialCameraConfiguration`
- "Default Spatial Camera Configuration" or "Default Unconstrained Spatial Camera Configuration"
- window OutputConfiguration, DefaultConfiguration, or CurrentConfiguration

Platform names alone do not activate this skill. Require a camera/window API or configuration topic. Use [spatialadapter-scene-setup](../spatialadapter-scene-setup/SKILL.md) to inspect or create the scene camera and [spatialadapter-spatial-camera-focus](../spatialadapter-spatial-camera-focus/SKILL.md) for target following. If only `SpatialCamera` is mentioned, clarify the intended action.

## When to Use

- Use when opening, closing, or checking the active spatial window with `SpatialCamera`.
- Use when choosing between `CameraMode.Constrained` (Shared Space) and `CameraMode.Unconstrained` (Fullspace).
- Use when switching an existing scene camera between Shared Space and Fullspace.
- Use when reading or assigning `OutputConfiguration`, `DefaultConfiguration`, or `CurrentConfiguration`.
- Use when calculating the backend root transform for a spatial window.
- Use when debugging window sizing, default config fallback, or platform metadata generated from a camera configuration.

## Output Mode Selection

Use this section when configuring an existing camera's `OutputConfiguration` or mode. Creating a camera belongs to [scene setup](../spatialadapter-scene-setup/SKILL.md).

1. Enumerate the `SpatialCamera` components in the active scene, including ones on inactive objects.
   - None: hand off to scene setup.
   - More than one: report each hierarchy path and stop.
   - Exactly one: report its current `OutputConfiguration` asset and mode. If the field is empty, say that the camera falls back to `DefaultConfiguration`.
2. Run the read-only Fullspace signal check and record each result:
   - **XR Origin in the scene:** a `Unity.XR.CoreUtils.XROrigin` component in the active scene, including inactive objects.
   - **XR Hands package:** `com.unity.xr.hands` is installed.
   - **AR Foundation package:** `com.unity.xr.arfoundation` is installed.

   AR Anchors are covered by the AR Foundation package signal; do not scan for them separately.
   Check packages with `UnityEditor.PackageManager.PackageInfo.FindForPackageName`. Resolve component types by their assembly-qualified names. A type that doesn't resolve counts as "not present", not as an error.

3. Decide:
   - **The user explicitly asked for Fullspace / Unconstrained:** assign the unconstrained asset. Report any detected signals, but don't ask again.
   - **The user explicitly asked for Shared Space / Constrained:** assign the constrained asset. If signals were found, mention that XR Origin, XR Hands, and AR Foundation features usually need Fullspace.
   - **No mode was named, and one or more signals were found:** ask before changing anything. Name every detected signal, for example: "This scene has an XR Origin, and the project uses the XR Hands and AR Foundation packages. Use Fullspace (Unconstrained Spatial Camera) mode for this scene's SpatialCamera?"
     - Yes: assign `Default Unconstrained Spatial Camera Configuration`.
     - No: assign `Default Spatial Camera Configuration`.
   - **No mode was named and no signals were found:** assign `Default Spatial Camera Configuration`.
4. A validation-only or explanation request reports the current mode and the detected signals, and changes nothing.
5. Assign `OutputConfiguration` through `SerializedObject` with Undo, and leave `Dimensions` and the transform as they are. Never edit the packaged assets or create new ones to switch modes. If an asset is missing or has the wrong `mode`, stop and report it.
6. Save the scene in a separate step and report the result. Mode changes take effect the next time the window is opened.

See [reference.md](reference.md#unity-mcp-pattern) for the `Unity_RunCommand` detection and assignment scripts.

## Quick Reference

- `SpatialCamera.Current`: the currently open spatial window, or `null` when none is open.
- `SpatialCamera.DefaultConfiguration`: fallback configuration sourced from `SpatialAdapterResourceData`.
- `CurrentConfiguration`: returns explicit `OutputConfiguration` first, then falls back to `DefaultConfiguration`.
- `OpenWindow()`: closes any existing spatial window and opens this one.
- `CloseWindow()`: closes this camera if it is the active spatial window.
- `GetRootTransform()`: computes the matrix used to mirror the camera into the backend.
- `SpatialCameraConfiguration.GetData()`: converts a configuration asset into the compact native payload.
- `SpatialCameraConfiguration.GetCustomMetaData()`: builds host metadata keys for constrained or unconstrained mode.
- Shared Space = `Constrained` = `Default Spatial Camera Configuration`.
- Fullspace = `Unconstrained` = `Default Unconstrained Spatial Camera Configuration`.
- Fullspace signals: XR Origin in the scene, `com.unity.xr.hands`, `com.unity.xr.arfoundation`.

## Reference

Read [reference.md](reference.md) for the full API map, serialized fields, mode behavior, metadata keys, configuration details, and the Unity MCP scripts.

## Common Mistakes

- Opening a camera without a valid configuration and assuming the runtime always has a usable default fallback.
- Choosing Fullspace (`Unconstrained`) for a normal bounded window when Shared Space (`Constrained`) is the intended mode.
- Switching to Fullspace automatically because signals were found, instead of asking.
- Asking about Fullspace without naming which signals were detected.
- Treating "Shared Space" or "Fullspace" as separate settings rather than names for `CameraMode`.
- Editing the packaged configuration assets, or creating a new asset, just to switch modes.
- Changing `Dimensions` or the camera transform when only the mode was requested.
- Treating `WindowOpen` as a separate state flag. It is effectively whether this instance matches `SpatialCamera.Current`.
