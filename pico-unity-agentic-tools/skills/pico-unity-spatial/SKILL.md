---
name: pico-unity-spatial
description: |
  Guide Unity PICO Spatial app setup and feature routing.
  Invoke for general Unity Spatial or PICO Spatial setup, Shared Space,
  Full Space, spatial UI, or supported XR Hands and AR Foundation
  feature selection in PICO Spatial.
  Use concrete spatialadapter topic skills directly when the task is known;
  use runtime-overview for API exploration or comparison.
  PICO OS 6 alone does not establish Spatial mode.
  NOT for runtime preview or session controls — use pico-unity-buildingblocks.
license: 'Apache-2.0'
---

# pico-unity-spatial

## When NOT to Use

- Explicit application packaging or APK builds — use `pico-unity-build`.

- Unity project initialization — use `pico-unity-init`
- Package management — use `pico-unity-package-manager`
- Spatial SDK (Android/Kotlin) development — use Spatial plugin skills
- Play-to-PICO run/preview, start/stop/status, wired/wireless transport, or target-device selection — use `pico-unity-buildingblocks` directly.
- Concrete Spatial Adapter API or scene work — use the matching `spatialadapter-*` topic skill below.

## Purpose

Use this skill for general **PICO Spatial** setup and feature selection in Unity projects.

This is a routing and implementation-guidance skill. For Play-to-PICO execution,
route to the SpatialAdapter branch of
[pico-unity-buildingblocks](../pico-unity-buildingblocks/references/blocks/play-to-pico.md).
Other `pico_xr_*` building blocks belong to the Unity PICO XR workflow.

## When To Use

Use this skill for general setup or feature selection when no concrete Spatial Adapter topic fits:

- `Unity Spatial`
- `PICO Spatial`
- `PICO OS 6` together with explicit Spatial intent or Spatial project evidence
- `Shared Space` or `Full Space`
- `Unity spatial app`
- `spatial UI`
- `XR Hands` in a PICO Spatial app
- `AR Foundation` in a PICO Spatial app

For explicit PICO XR feature orchestration, use the PICO XR workflow instead. A shared feature term such as hands or spatial mesh does not by itself authorize switching a configured Spatial project to another mode.

Platform names alone route here for general setup or feature selection. When a concrete API or scene task is known, use its topic skill directly. For API exploration or comparison, use [spatialadapter-runtime-overview](../spatialadapter-runtime-overview/SKILL.md).

This published plugin does not ship a broad cross-mode SDK snapshot skill. For Unity OpenXR or cross-mode auditing, migration, builds, and diagnostics, inspect the project and installed packages, then select an available specific workflow instead of routing to an absent general skill. For concrete Spatial Adapter APIs, use the topic skills below instead of the general setup flow.

## Default Route

1. Confirm the project is a Unity project and targets Android for PICO devices.
2. Confirm the intended mode is `PICO Spatial`, not `PICO XR` or generic `Unity OpenXR`.
3. Read the saved `mode` from `.pico-cli/config.json` when available and compare it with the user's request, installed packages, and scene components. If they conflict, ask before switching modes or changing the scene.
4. If the Unity workflow is ambiguous, ask whether the user targets PICO Spatial / Spatial Adapter, PICO XR, or Unity OpenXR before switching assumptions.
5. Verify namespaces and APIs against the installed package. The Spatial Adapter topic skills describe `ByteDance.PICO.SpatialAdapter`; do not mechanically substitute `ByteDance.PICO.Spatial` from another SDK snapshot.
6. Keep API questions and read-only validation read-only. For scene changes, verify the running Editor and an available scene-editing tool; report missing capabilities instead of inventing calls or claiming execution.
7. For confirmed `mode=picospatial`, an intent to run the current Unity app on a PICO physical device or in an Emulator, or inspect its effect selects Play-to-PICO by default. Only an explicit application packaging or APK request selects the build workflow. The owning skill is `pico-unity-build`. Hand off to [buildingblocks Play-to-PICO](../pico-unity-buildingblocks/references/blocks/play-to-pico.md) without asking the user to choose preview versus APK; the intent may come from existing context and does not require naming Play-to-PICO. Keep explanation/status-only requests read-only.
8. Guide general setup requests through PICO Spatial setup and validation. For a known topic, hand off to its specific skill without repeating the general setup flow.

## Setup Guidance

For a new Unity PICO Spatial project:

1. Install Unity with `Android Build Support`, `Android SDK & NDK Tools`, and `OpenJDK`.
2. Prefer a clean `Universal 3D` project unless project-local docs say otherwise.
3. Import the PICO Unity SDK package from disk.
4. Open `PICO Unity SDK Portal`.
5. Select `PICO Spatial` and apply the setup actions supported by the installed SDK Portal; use `Apply All` when available, otherwise apply the required items individually.
6. Run `Setup Project` / `Confirm Project Setup`.
7. Run `XR Plug-in Management > Project Validation` and fix required items.
8. Use Play-to-PICO for PICO physical-device and Emulator iteration and effect inspection. Build the Unity application only when the developer explicitly requests packaging or an APK.

## Feature Routing

Use PICO Spatial guidance for:

- Spatial app setup and validation.
- Unity UI in spatial contexts.
- `Shared Space` / `Full Space` decisions.
- `XR Hands` only when the mode and space support it.
- AR Foundation only for the subset supported by PICO Spatial.

Play-to-PICO execution and session controls are not general setup tasks. If they arise
during setup guidance, hand off to `pico-unity-buildingblocks` without repeating setup.

### Spatial Adapter Topic Skills

| Task                                                   | Skill                                                                                  |
| ------------------------------------------------------ | -------------------------------------------------------------------------------------- |
| Explore or compare APIs before choosing a topic        | [spatialadapter-runtime-overview](../spatialadapter-runtime-overview/SKILL.md)         |
| Inspect, create, or repair SpatialCamera presence      | [spatialadapter-scene-setup](../spatialadapter-scene-setup/SKILL.md)                   |
| Configure spatial windows, camera mode, or dimensions  | [spatialadapter-camera-window-api](../spatialadapter-camera-window-api/SKILL.md)       |
| Keep a moving target inside camera bounds              | [spatialadapter-spatial-camera-focus](../spatialadapter-spatial-camera-focus/SKILL.md) |
| Convert screen-space UI to World Space                 | [spatialadapter-ui](../spatialadapter-ui/SKILL.md)                                     |
| Detect authored scene lights and configure lighting    | [spatialadapter-lighting](../spatialadapter-lighting/SKILL.md)                         |
| Spatial Input, colliders, or manipulation              | [spatialadapter-input-api](../spatialadapter-input-api/SKILL.md)                       |
| Native text, video, hover, shadows, or canvas sorting  | [spatialadapter-components-api](../spatialadapter-components-api/SKILL.md)             |
| Runtime initialization, mesh sync, or dynamic textures | [spatialadapter-runtime-core-api](../spatialadapter-runtime-core-api/SKILL.md)         |

During authorized Spatial scene setup, inspect canvases, including inactive UI.
If Screen Space Overlay or Screen Space Camera canvases are found, hand off to
[spatialadapter-ui](../spatialadapter-ui/SKILL.md) to explain SpatialAdapter
compatibility and ask whether to convert all detected screen-space UI in the
requested scope to World Space. Wait for an affirmative answer before conversion;
general scene-setup authorization does not replace this confirmation. On No or
no reply, leave the UI unchanged. Explicit UI conversion routes to that same
confirmation workflow; validation-only requests remain read-only unless the user
subsequently approves conversion.

During authorized Spatial scene setup, inspect scene lights and hand off Point,
Spot, or non-default Directional lights to
[spatialadapter-lighting](../spatialadapter-lighting/SKILL.md). Exclude only a
verified unchanged Unity template directional light, not a name-only match.
Ask once before switching the project's lighting to Unity dynamic lights with
global image-based lighting scale 0.35; explain the project-wide scope and any
installed-SDK support limitations before approval. General setup authorization
does not replace this confirmation. No or no answer leaves settings unchanged.

For concrete Spatial Input implementation, hand off immediately to
[spatialadapter-input-api](../spatialadapter-input-api/SKILL.md). That skill owns target
selection, click / tap / pinch handling, colliders, EnhancedTouch mapping, dragging, and
manipulation.

For `SpatialCamera`, choose by the requested action: presence or creation uses
`spatialadapter-scene-setup`, window configuration uses `spatialadapter-camera-window-api`,
and target following uses `spatialadapter-spatial-camera-focus`. The class name alone
does not choose among those tasks; clarify the intended action when it is missing.

## Key Checks

- Keep target platform on Android.
- For Unity UI, use World Space canvas patterns when the UI must exist in spatial context; route detected screen-space canvases to `spatialadapter-ui` and obtain confirmation before conversion.
- Verify mode support before promising plane detection, environment depth, light estimation, or full XR Interaction Toolkit behavior.
- Do not assume PICO Spatial is a full replacement for PICO XR.

## Risks

- Route Play-to-PICO requests to `pico_xr_play_to_pico` through buildingblocks;
  do not apply XR Origin, loader or XR camera rules to that SpatialAdapter flow.
  Other PICO Spatial requests do not use XR building-block tools by default.
- Do not present Live Preview as the default PICO Spatial workflow; prefer Play-to-PICO.
- Do not auto-install or switch SDK modes without asking when the project already appears configured.
- If user needs high-performance immersive XR, advanced passthrough/VST, locomotion, or PICO XR-specific building blocks, ask whether they want to switch to the PICO XR skill path.
