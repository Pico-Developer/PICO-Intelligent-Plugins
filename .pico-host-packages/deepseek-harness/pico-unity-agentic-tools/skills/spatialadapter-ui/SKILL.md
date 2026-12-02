---
name: spatialadapter-ui
description: Detect screen-space UI in Unity Spatial scenes and ask before converting Overlay or Camera canvases to World Space for SpatialAdapter compatibility. Use for scene setup or UI conversion. NOT for normal SpatialCamera scene setup without screen-space UI — use spatialadapter-scene-setup.
license: 'Apache-2.0'
---

# SpatialAdapter UI

## Compatibility and Scope

Confirm Unity Spatial / PICO Spatial context from the saved `mode` in
`.pico-cli/config.json` when available, the installed Spatial Adapter package, and
scene evidence. Ask before changing anything if they conflict. Do not apply this
conversion to an ordinary Unity, PICO XR, or OpenXR project solely because it has UI.

Discover a running Unity Editor and an available scene-editing tool before writing.
For `Unity_RunCommand`, verify its schema and use
`internal class CommandScript : IRunCommand`. If scene editing is unavailable,
report the missing capability and provide manual steps, without claiming conversion.

## Trigger Keywords

- screen-space UI detected in a Unity Spatial scene
- convert Screen Space Overlay canvases to World Space
- convert Screen Space Camera canvases to World Space
- make all screen-space UI world-space in a Spatial Adapter scene
- prepare a Unity Spatial scene containing screen-space canvases

Platform names alone do not activate this skill. Screen-space UI intent or verified
scene evidence is required. During authorized Spatial scene setup, hand off here
when inspection detects screen-space canvases, even if the user did not name this
skill. Detection activates the confirmation workflow, not automatic conversion.
General scene-setup authorization or a request to apply this skill does not replace
the UI conversion confirmation below.

## When NOT to Use

- Normal Unity Spatial scene setup without screen-space UI belongs to `spatialadapter-scene-setup`.
- SpatialCamera window dimensions, camera modes, or window metadata belong to `spatialadapter-camera-window-api`.
- Spatial Adapter input or interaction behavior belongs to `spatialadapter-input-api`.
- Native text, video, hover, grounding shadow, or canvas sorting APIs belong to `spatialadapter-components-api`.

## Required Behavior

1. Resolve the requested scene scope. Use the active scene by default. For an
   explicit all-scenes request, enumerate scene assets under `Assets`, not package
   samples, and process each intended scene. Preserve the original open scenes and
   active scene; do not discard or silently save unrelated unsaved work.
2. Enumerate every `Canvas` in each scene with
   `root.GetComponentsInChildren<Canvas>(true)`, including inactive GameObjects and
   disabled components. Identify both `RenderMode.ScreenSpaceOverlay` and
   `RenderMode.ScreenSpaceCamera`. Do not stop at the first match.
3. Report every matching hierarchy path, original render mode, active/enabled state,
   root-versus-nested status, `worldCamera`, and `RectTransform` size and scale.
   If no screen-space canvases remain, report no change.
4. For an explanation, audit, or validation-only request, report the findings and
   keep the request read-only. Do not treat inspection or validation as permission
   to change canvases.
5. Upon detecting screen-space UI, explain that World Space UI is needed for
   SpatialAdapter compatibility and ask for confirmation **before any conversion,
   placement, scaling, camera/input changes, or dirtying or saving scenes**:

   > Found screen-space UI in this Spatial scene. Would you like to convert all
   > detected Screen Space Overlay and Screen Space Camera canvases to World Space
   > UI for SpatialAdapter compatibility?

   Include the affected scenes and canvas count so the proposed scope is clear.
   Use the available user-question tool with **Yes, convert** and **No, keep
   screen-space UI** choices, or ask in plain text and wait for a reply.
   - **Yes:** convert **all** detected screen-space canvases in the approved scope,
     including inactive and disabled UI. An affirmative reply is authorization
     for this conversion, including after an initially read-only inspection.
   - **No:** leave the UI unchanged and report that the screen-space compatibility
     issue remains. Continue any unrelated authorized work without claiming the
     UI is compatible.
   - **No answer or unavailable confirmation:** stop before conversion. Never
     default to Yes or interpret skill activation as approval.
   - Reuse an affirmative answer to this confirmation for the same detected scope;
     do not ask twice. Ask again if additional canvases or scenes would be changed.

6. After approval, plan placement and scaling before the first mutation using the
   rules below.
   Inspect scripts, animations, prefab overrides, and existing world-space UI
   conventions. Report any code that restores a screen-space render mode at runtime.
   Do not claim a lasting conversion while such a writer remains unresolved.
7. Register Undo for each changed `Canvas`, its `RectTransform`, and any other
   component before modifying it. With `Unity_RunCommand`, call
   `result.RegisterObjectModification` before writes. Set
   `canvas.renderMode = RenderMode.WorldSpace` for every detected canvas.
8. Preserve UI children, anchors, pivots, layout components, bindings, materials,
   sorting settings, active/enabled state, and existing input components. Keep
   nested canvases in their hierarchy and convert them without independently
   scaling or relocating each nested layer. Do not modify source prefabs or
   package assets; retain changes as scene overrides where appropriate.
9. Mark only the intended scenes dirty. Verify the complete conversion, then save
   those scenes in a separate step. Restore the original Editor scene layout
   without closing a scene that still has unsaved changes.

## Placement and Scale

- Changing `renderMode` alone is not enough for pixel-sized UI. Capture the resolved
  screen-space root `RectTransform.rect.size` before conversion; preserve its
  aspect ratio and child layout. For inactive UI with unresolved dimensions, use
  valid authored dimensions or the existing `CanvasScaler.referenceResolution`;
  do not activate UI merely to measure it. Stop and report a zero or invalid size.
- Prefer the project's existing world-space UI placement and metre-based scale.
  Otherwise choose a panel size that fits the scene's SpatialCamera volume and
  report the chosen placement and size. Use a uniform root scale based on the
  chosen world width divided by the captured pixel width; account for parent
  transforms rather than multiplying nested scales repeatedly.
- Reuse the original screen-space camera or the scene's unambiguous UI/view camera
  to place a root panel in front of the viewer, outside the near clipping plane,
  with its front face toward the viewer. Resolve camera ambiguity before writing.
  `SpatialCamera` is a spatial volume component, not a Unity rendering `Camera`;
  do not assign it to `Canvas.worldCamera`.
- Set `Canvas.worldCamera` only to an appropriate Unity `Camera` for UI events.
  Preserve an already suitable camera reference. Do not create cameras or switch
  Shared Space / Fullspace modes as a side effect of UI conversion.
- Preserve already-world-space canvases and unrelated objects. If transforming a
  screen-space parent would disturb a separately authored world-space descendant,
  resolve that placement before editing instead of silently moving it.
- Preserve `CanvasScaler`, `GraphicRaycaster`, and `EventSystem` configuration by
  default. Do not replace input modules, install XR packages, or add colliders
  solely because the render mode changed. For missing Spatial Input behavior,
  use [spatialadapter-input-api](../spatialadapter-input-api/SKILL.md). Native text
  and canvas sorting belong to
  [spatialadapter-components-api](../spatialadapter-components-api/SKILL.md).

## Verification

- Confirm conversion had an affirmative answer for the affected scope. If
  confirmation was declined or is pending, verify no UI conversion changes were
  made and stop the conversion verification here.
- Re-enumerate all canvases, including inactive and disabled UI, and confirm no
  `ScreenSpaceOverlay` or `ScreenSpaceCamera` canvases remain in each converted scene.
- Confirm already-world-space canvases were not unnecessarily changed, UI
  hierarchy and bindings remain intact, and converted roots have a usable
  metre-based size and placement without double-scaling nested canvases.
- Verify readable text, layout, facing direction, clipping, and interactive
  controls with available Editor or preview tools. Distinguish serialized checks
  from visual and input testing; report any untested behavior.
- Check known runtime writers do not revert the conversion. Repeat conversion
  should be a no-op when every canvas is already `WorldSpace`.
- Save each changed scene and report the save result, converted canvas count and
  hierarchy paths, any blockers, and verification performed.
