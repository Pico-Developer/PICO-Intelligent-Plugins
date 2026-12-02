---
name: spatialadapter-input-api
description: Use for concrete Spatial Input implementation in Spatial Adapter, migration of mouse/touch click and drag interactions, or assessment and migration of keyboard-only application controls across a Unity Spatial project's used scenes; covers target selection, tap, pinch, manipulation, spatial tap/drag handlers, target colliders, EnhancedTouch mapping, SpatialInputSupport, SpatialInputDevice, and interaction IDs. Platform names alone do not activate this skill. NOT for canvas render-mode conversion — use spatialadapter-ui.
license: 'Apache-2.0'
---

# SpatialAdapter Input API

## When NOT to Use

- Native text, video, or visual components — use `spatialadapter-components-api`
- Camera or window lifecycle — use `spatialadapter-camera-window-api`
- Scene setup or SpatialCamera presence — use `spatialadapter-scene-setup`
- Canvas render-mode conversion without an input migration — use `spatialadapter-ui`

## Overview

Use this skill when you need the Spatial Adapter input bridge between backend interaction data and Unity input systems. It covers interaction enums, state structs, target lookup, required collider setup for interactive objects, drag/manipulation patterns, scene-wide migration of application input, and the custom `SpatialInputDevice` and `SpatialInputControl` types.

## Compatibility and Scope

Confirm Spatial mode from the saved `mode`, installed package, and scene evidence; ask if they conflict. Verify `ByteDance.PICO.SpatialAdapter`, Input System APIs, and the project's render pipeline before using the templates or creating a fallback selection material. API explanations are read-only. Before scene changes, verify the running Editor and an available scene-editing tool; if unavailable, report the blocker and provide manual steps. Preserve existing scripts and configured materials, wait for successful compilation after script writes, register Undo, and save the intended scene after authorized changes.

## Trigger Keywords

- `SpatialInputSupport`
- `Spatial Input`
- `IndirectPinch`
- target selection, click, tap, or pinch in Spatial Input
- drag or manipulate objects with Spatial Input
- Spatial Input target colliders and EnhancedTouch mapping
- convert mouse clicks or touchscreen taps to spatial taps across used scenes
- convert mouse or touchscreen drag/slide handlers to spatial drag across used scenes
- assess or migrate keyboard-only application controls to Spatial Input

Platform names alone do not activate this skill. Require a Spatial Input API or interaction task. Ordinary Unity input or collider work without a Spatial Adapter integration remains with generic Unity skills; backend `ColliderData` conversion belongs to [spatialadapter-components-api](../spatialadapter-components-api/SKILL.md).

## When to Use

- Use when converting Spatial Adapter interaction data into idiomatic Unity `EnhancedTouch.Touch` or custom Input System flows.
- Use when reading or mutating `SpatialInputState`.
- Use when mapping `touchId` values to Spatial Adapter interaction slots.
- Use when routing interaction logic based on the currently hit `GameObject`.
- Use when handling click, tap, pinch, or target-selection interactions through Spatial Input.
- Use when deciding what collider an interactable GameObject should have for Spatial Input.
- Use when a user wants to drag or manipulate GameObjects with Spatial Adapter input.
- Use when debugging primary versus secondary spatial input device state.
- Use when migrating an application's existing mouse or touchscreen interactions
  in the project's used Unity Spatial scenes to spatial tap and drag handling.
- Use when a Unity Spatial application has only keyboard controls and needs an
  assessment or migration to suitable spatial tap, hold, drag, or UI controls.

## Migrate Input Across Used Scenes

Apply this workflow when asked to adapt application interactions to Spatial
Input, including an app-wide input conversion. An API explanation, audit, or
validation-only request remains read-only. Verify the installed Spatial Adapter
package's input/event behavior before changing scripts or scenes.

1. Resolve **used scenes**: loaded project scenes (including unsaved changes),
   enabled scenes in the effective Build Settings or active Build Profile, and
   additional scenes actually loaded at runtime by project code or configuration.
   Deduplicate scene paths; include inactive objects and disabled components in
   the inventory. Do not equate `EditorBuildSettings.scenes` with an overriding
   Build Profile, or treat every scene asset/sample as used. Record missing,
   dynamically selected, or otherwise uninspectable scenes as coverage gaps.
2. Inspect live objects in loaded scenes. For unloaded used scenes, open them
   additively through the Editor for inspection and authorized edits, one at a
   time. Preserve the originally open scenes, active scene, prefab overrides,
   and unrelated unsaved work; never close a dirty scene or discard changes.
   If safe additive inspection/restoration is unavailable, stop for that scene
   and report the gap instead of claiming an exhaustive conversion.
3. For each scene, map interactive object paths and their attached scripts,
   colliders, persistent UnityEvents, `EventTrigger`/EventSystem handlers,
   Input Actions, and prefab instances back to the code receiving input. Inspect
   the referenced project scripts for legacy mouse and touch polling
   (`OnMouse*`, `Input.GetMouseButton*`, `Input.touch*`, `Mouse.current`,
   `Touchscreen.current`), click/tap callbacks, pointer events, and drag/slide
   handlers (`IBeginDragHandler`, `IDragHandler`, `IEndDragHandler`). Check
   scene-bound managers as well as per-object handlers. Record scene, target,
   original input path, listener, and proposed replacement; static search
   alone cannot prove that a callback is reachable or exclusively mouse-driven.
   Also inspect `Input.GetKey*`, keyboard-driven `Input.GetAxis*`,
   `Keyboard.current`, and Input Action keyboard bindings, including axis and
   composite bindings. Resolve legacy axis definitions and active action maps
   to the actual gameplay actions and their press/hold/release behavior.
   If the inspected application uses keyboard input but has no reachable
   mouse/touch interactions, apply [Keyboard-Only Assessment](#keyboard-only-assessment)
   before choosing replacements or editing. Uninspectable scenes or unresolved
   callbacks remain coverage gaps, not proof that the project is keyboard-only.
4. For a spatial 3D tap target, reuse a suitable existing 3D `Collider` or add
   one fitted to the hittable object: `BoxCollider` for box-like geometry,
   `SphereCollider` for round geometry, `CapsuleCollider` for elongated shapes,
   and a verified `MeshCollider` for irregular meshes when a primitive would
   mis-target. Respect convex/Rigidbody constraints, layer filters, triggers,
   parent/child hit routing, and authored collider intent. Do not put a
   collider on every scene object, use a 2D collider for 3D targeting, or add
   one to UI solely because it uses a `GraphicRaycaster`.
5. Move confirmed click/touch-tap behavior into a spatial touch handler on
   the corresponding target (or reuse an existing compatible handler).
   Resolve its hit target through `SpatialInputState.targetObject` or
   `SpatialInputSupport.GetTargetObject(interactionId)`; route to the original
   gameplay action once on a completed tap, not on both pointer and
   EnhancedTouch paths. Distinguish a tap from a moved/dragged interaction
   using the application's threshold, original press target, and phase; cancel
   on `Canceled` or lost target. The installed runtime may emit
   `pointerClickHandler` on `Ended` even after movement, so do not assume that
   callback alone implements tap-versus-drag discrimination. Preserve intended
   desktop mouse/touch fallback when it remains supported, but prevent duplicate
   invocation when spatial input also feeds the Unity EventSystem.
6. Move confirmed mouse/touchscreen drag or slide behavior into a spatial
   input handler or the existing `ManipulationInputManager` pattern. Track each
   `interactionId` independently from `Began` through `Moved` to `Ended` or
   `Canceled`, preserve the original drag effect and target ownership, and
   release selection on exit/lost target. Use spatial hit/pose data for 3D
   movement rather than treating screen pixels as world coordinates. The
   fallback manager below intentionally excludes `InteractionType.Touch`;
   use a separate spatial input handler for direct touch-drag rather than
   changing the sample's selection policy implicitly.
   For UI pointer drags, verify that the installed EventSystem bridge supplies
   the gesture lifecycle needed by the handler rather than assuming a
   `dragHandler` callback includes begin/end state.
7. Edit only confirmed input paths and target colliders, reuse existing
   behavior and persistent bindings, register Undo for scene changes, wait for
   successful script compilation, and save each intended changed scene without
   saving unrelated dirty assets. Restore the original scene layout and active
   scene. Do not silently rewrite shared prefab assets or disable all mouse
   input; report ambiguous callbacks or unsupported targets for a decision.

## Keyboard-Only Assessment

Use this fallback after the used-scene inventory when no reachable mouse/touch
interactions are found and the application uses keyboard controls. Map gameplay
behavior, not key names. A mouse/touch-only conversion request does not authorize
keyboard changes; report the findings and ask before expanding its scope.

| Keyboard behavior                                        | Proposed spatial equivalent                                                                                                                                                                             |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Activates a specific visible object                      | Targeted tap or pinch handler calling the existing action once, with a fitted 3D collider where appropriate (steps 4–5). Preserve required press timing.                                                |
| Holds an object or action                                | Track a held spatial interaction from `Began` to `Ended`/`Canceled`; preserve continuous behavior while stationary and release on lost target. Do not reduce a hold to a completed tap.                 |
| Global restart, pause, or confirm with no natural target | Prefer an existing World Space UI button; propose a new button if needed. Use an untargeted global spatial tap only with explicit user approval.                                                        |
| Directional, axis, or composite movement                 | Use spatial drag/manipulation (step 6) only if it preserves the intended behavior; otherwise propose on-panel controls or another suitable input. WASD locomotion is not automatically object dragging. |
| Text entry                                               | Use verified system/virtual keyboard support; report unsupported capabilities rather than substituting gestures or faking text input.                                                                   |
| Debug, cheat, or Editor-only keys                        | Keep keyboard-only and report them; do not expose them as gameplay gestures.                                                                                                                            |

Report each scene, keyboard binding, existing action, proposed target/control,
press/hold/release semantics, and any behavior that cannot be preserved.
Implement clear equivalents only within authorized input-migration scope.
Ask before ambiguous redesigns, new UI outside that scope, or global gestures;
No or no answer leaves those actions unchanged. Audits remain read-only.

Reuse existing gameplay methods and preserve keyboard fallback unless its removal
is requested. Prevent duplicate invocation when keyboard and spatial paths share
an action or Spatial Input also feeds the Unity EventSystem. For held controls,
keep per-interaction ownership, release on cancellation/lost target or component
disable, and preserve the original repeat rate and movement constraints.
Verify gesture support against the installed SDK; do not invent input events.
The sample manager still excludes direct `InteractionType.Touch`; use a separate
handler for direct touch-drag rather than changing that selection policy.

Keep canvas render-mode conversion under `spatialadapter-ui` and its explicit
confirmation workflow. Input-migration authorization does not approve conversion
of an existing screen-space canvas.

## Verification

- Report every used scene inspected, each converted target and callback, the
  selected collider shape, unchanged desktop/UI paths, and any coverage gaps.
- For keyboard-only assessment, report the mapping decisions, retained keyboard
  controls, unsupported actions, and approvals or declined changes.
- Read back the modified scene objects and compiled scripts. Test spatial tap
  once, spatial drag/slide and release, cancellation/lost target, and two
  concurrent interactions where supported; check that dragging does not
  also trigger a tap and desktop fallback does not double-fire.
- For converted keyboard actions, verify one-shot activation, a stationary hold
  and release/cancellation, preserved axis/composite movement, and keyboard
  fallback without duplicate effects. Verify any approved UI/global control and
  ensure text entry and debug-only keys were not replaced by gameplay gestures.
- Verify changed scenes are saved and originally dirty/unrelated scenes remain
  intact. If no connected Editor or device/preview can exercise spatial
  events, distinguish static inspection from runtime validation.

## Quick Reference

- `InteractionType`: `Touch`, `Pinch`, `IndirectPinch`.
- `SpatialInputSupport.GetTargetObject(int)`: returns the currently targeted `GameObject` for an interaction slot.
- `SpatialInputSupport.GetInputState(Touch)`: returns a copy of the mapped spatial input state.
- `SpatialInputSupport.GetInputStateReference(Touch)`: returns a mutable reference to the stored state.
- `SpatialInputDevice`: custom Unity `InputDevice` with `primary` and `secondary` controls.
- `SpatialInputDevice.Initialize()`: registers custom layouts before scene load in player builds.
- `SpatialInputState`: value type carrying device pose, phase, positions, interaction ID, and target object lookup.
- If a GameObject handles Spatial Input in its scripts, that GameObject must also have a `Collider` so it can be targeted.
- Match collider type to the visual mesh shape when possible:
  - cubic or box-like meshes: prefer `BoxCollider`, or `SphereCollider` when a rounded approximation is acceptable
  - elongated or capsule-like meshes: prefer `CapsuleCollider`
  - round meshes: prefer `SphereCollider`
- Prefer the simplest collider that matches the object shape closely enough for reliable interaction.
- For drag/manipulation scenarios, use the sample pattern from `ManipulationDemo`:
  - first search the project for `PieceSelectionBehavior.cs` and `ManipulationInputManager.cs`
  - if both scripts already exist, add `PieceSelectionBehavior` to each manipulative GameObject, preserve any assigned `PieceSelectionBehavior.selectedMaterial`, create a pipeline-compatible yellow selection material only when that field is empty, and ensure the scene has one active `ManipulationInputManager`
  - if either script is missing, do not pretend the component can be attached anyway; first import the sample scripts or create project-local equivalents with the same responsibilities, let Unity compile, and then attach `PieceSelectionBehavior`
  - let `ManipulationInputManager` read `SpatialInputSupport.GetInputState(touch)` and drive the selected object
- `PieceSelectionBehavior` is the per-object hook for manipulable pieces. `ManipulationInputManager` is the shared manager that performs the actual selection and movement logic.
- In the lighter custom pattern, `PieceSelectionBehavior` does not require a `Rigidbody`; manipulable objects still need a suitable `Collider`, and `Rigidbody` should only be added when the project specifically needs physics behavior.
- After attaching `PieceSelectionBehavior`, follow the guarded selection-material flow below so selected objects have visible feedback without replacing project configuration.

## Selection Material Fallback

- Preserve a non-null `selectedMaterial`; an existing project-configured material is authoritative and must not be replaced automatically.
- Only when `selectedMaterial` is null, determine the effective render pipeline with `QualitySettings.renderPipeline ?? GraphicsSettings.defaultRenderPipeline` before choosing a shader.
- Choose the fallback shader by the detected pipeline:
  - Built-in Render Pipeline (the effective pipeline asset is null): use `Standard`.
  - Universal Render Pipeline (`UniversalRenderPipelineAsset`): use `Universal Render Pipeline/Lit`.
  - High Definition Render Pipeline (`HDRenderPipelineAsset`): use `HDRP/Lit`.
- Detect URP and HDRP by the pipeline asset type or full type name so the fallback script does not require compile-time references to optional render-pipeline assemblies.
- For a custom or unknown SRP, stop and ask the user to provide a compatible material or shader; do not guess a shader.
- If `Shader.Find` returns null for the selected shader, stop and report the missing shader instead of creating a material with an invalid shader.
- Create a yellow material asset and assign it to `selectedMaterial` only after the pipeline and shader checks pass. Register the assignment with Undo and save the intended scene and material asset.

## Manipulation Fallback

- A Unity component cannot be added to a GameObject unless the backing `MonoBehaviour` script exists in the project and compiles successfully.
- If the project does not contain `PieceSelectionBehavior.cs`, create that script first, wait for Unity to recompile, and only then add the `PieceSelectionBehavior` component to the target GameObject.
- If the project does not contain `ManipulationInputManager.cs`, create that script too and add one manager instance to the scene before expecting manipulation to work.
- The fallback implementation should preserve the same division of responsibility:
  - `PieceSelectionBehavior`: per-object selection state and optional visual feedback
  - `ManipulationInputManager`: shared scene manager that reads `SpatialInputSupport.GetInputState(touch)`, tracks the selected object by `interactionId`, and moves it during drag
- Minimum object requirements for the fallback path: `Collider` and `PieceSelectionBehavior`.
- `Rigidbody` is optional in the fallback path and should not be required by default when the manager directly updates the transform.
- After adding `PieceSelectionBehavior`, preserve an assigned selection material or follow [Selection Material Fallback](#selection-material-fallback) when the field is empty.
- If the user only wants simple tap or pinch reactions rather than drag/manipulation, prefer a smaller custom interaction script instead of generating the full manipulation pattern.

## Fallback Templates

- If the sample scripts are absent, generate both scripts before trying to add the component in Unity.
- Place them in a normal runtime scripts folder such as `Assets/Scripts/SpatialAdapterInput/`.
- After Unity recompiles successfully, add `PieceSelectionBehavior` to each manipulable GameObject, apply the guarded selection-material flow above, and create one scene object with `ManipulationInputManager`.
- When a new fallback is required, a good default asset pattern is `Assets/Materials/<ObjectName>Selected.mat` with the pipeline-compatible shader and a yellow base color.

`PieceSelectionBehavior.cs`

```csharp
using UnityEngine;

public class PieceSelectionBehavior : MonoBehaviour
{
    [SerializeField] Material selectedMaterial;

    MeshRenderer m_MeshRenderer;
    Material m_DefaultMaterial;

    public int SelectingPointer { get; private set; } = ManipulationInputManager.Deselected;

    void Awake()
    {
        m_MeshRenderer = GetComponent<MeshRenderer>();

        if (m_MeshRenderer != null)
            m_DefaultMaterial = m_MeshRenderer.sharedMaterial;
    }

    public void SetSelected(int pointer)
    {
        bool isSelected = pointer != ManipulationInputManager.Deselected;
        SelectingPointer = pointer;

        if (m_MeshRenderer != null && selectedMaterial != null)
            m_MeshRenderer.material = isSelected ? selectedMaterial : m_DefaultMaterial;
    }
}
```

`ManipulationInputManager.cs`

```csharp
using System.Collections.Generic;
using ByteDance.PICO.SpatialAdapter;
using UnityEngine;
using UnityEngine.InputSystem.EnhancedTouch;
using Touch = UnityEngine.InputSystem.EnhancedTouch.Touch;
using TouchPhase = UnityEngine.InputSystem.TouchPhase;

public class ManipulationInputManager : MonoBehaviour
{
    struct Selection
    {
        public PieceSelectionBehavior piece;
        public Vector3 positionOffset;
        public Quaternion rotationOffset;
    }

    public const int Deselected = -1;

    readonly Dictionary<int, Selection> m_CurrentSelections = new();

    void OnEnable()
    {
        EnhancedTouchSupport.Enable();
    }

    void OnDisable()
    {
        foreach (var selection in m_CurrentSelections.Values)
        {
            if (selection.piece != null)
                selection.piece.SetSelected(Deselected);
        }

        m_CurrentSelections.Clear();
        EnhancedTouchSupport.Disable();
    }

    void Update()
    {
        foreach (var touch in Touch.activeTouches)
        {
            SpatialInputState inputState = SpatialInputSupport.GetInputState(touch);
            int interactionId = inputState.interactionId;

            switch (inputState.phase)
            {
                case TouchPhase.Began:
                    TryBeginSelection(inputState, interactionId);
                    break;
                case TouchPhase.Moved:
                    UpdateSelectionPose(inputState, interactionId);
                    break;
                case TouchPhase.None:
                case TouchPhase.Ended:
                case TouchPhase.Canceled:
                    Deselect(interactionId);
                    break;
            }
        }
    }

    public static bool CanSelectTarget(bool isTouchInteraction, GameObject targetObject, PieceSelectionBehavior piece)
    {
        return !isTouchInteraction
            && targetObject != null
            && piece != null
            && piece.SelectingPointer == Deselected;
    }

    void TryBeginSelection(SpatialInputState inputState, int interactionId)
    {
        GameObject targetObject = inputState.targetObject;
        PieceSelectionBehavior piece = targetObject != null
            ? targetObject.GetComponent<PieceSelectionBehavior>()
            : null;

        if (!CanSelectTarget(inputState.type == InteractionType.Touch, targetObject, piece))
            return;

        Transform pieceTransform = piece.transform;
        Quaternion inverseDeviceRotation = Quaternion.Inverse(inputState.deviceRotation);

        if (m_CurrentSelections.TryGetValue(interactionId, out Selection existingSelection) && existingSelection.piece != null)
            existingSelection.piece.SetSelected(Deselected);

        piece.SetSelected(interactionId);
        m_CurrentSelections[interactionId] = new Selection
        {
            piece = piece,
            rotationOffset = inverseDeviceRotation * pieceTransform.rotation,
            positionOffset = inverseDeviceRotation * (pieceTransform.position - inputState.currentPosition)
        };
    }

    void UpdateSelectionPose(SpatialInputState inputState, int interactionId)
    {
        if (!m_CurrentSelections.TryGetValue(interactionId, out Selection selection) || selection.piece == null)
            return;

        Quaternion deviceRotation = inputState.deviceRotation;
        Vector3 position = inputState.currentPosition + deviceRotation * selection.positionOffset;
        Quaternion rotation = deviceRotation * selection.rotationOffset;
        selection.piece.transform.SetPositionAndRotation(position, rotation);
    }

    void Deselect(int interactionId)
    {
        if (!m_CurrentSelections.TryGetValue(interactionId, out Selection selection))
            return;

        if (selection.piece != null)
            selection.piece.SetSelected(Deselected);

        m_CurrentSelections.Remove(interactionId);
    }
}
```

- These templates are intentionally minimal and are suitable when the project lacks the sample `ManipulationDemo` scripts.
- If the project already includes richer versions of these scripts, prefer reusing those instead of generating duplicates with the same class names.

## Reference

Read [reference.md](reference.md) for enum values, field layouts, control definitions, and Unity Input System integration details.

## Common Mistakes

- Mixing zero-based Spatial Adapter `interactionId` values with one-based Unity `touchId` values.
- Mutating a copied `SpatialInputState` and expecting internal runtime state to change. Use the reference-returning API when mutation is required.
- Reimplementing target-object lookup instead of using `SpatialInputSupport.GetTargetObject()`.
- Handling Spatial Input on a GameObject that has no `Collider`, which makes the object untargetable.
- Using a collider shape that does not match the object's mesh closely enough, leading to confusing hit results.
- Adding custom drag logic directly to each object when the `ManipulationInputManager` plus `PieceSelectionBehavior` sample pattern already fits the requirement.
- Treating a mouse-up or EventSystem pointer-click after a drag as a spatial tap, or adding drag components to tap-only targets.
- Trying to add `PieceSelectionBehavior` when the project does not contain the backing script yet. Create or import the script first so Unity can compile the component type.
- Adding `PieceSelectionBehavior` to an object without also having a `ManipulationInputManager` active in the scene.
- Replacing an existing `selectedMaterial`, or creating a URP material in a Built-in, HDRP, or unknown-SRP project.
- Continuing after pipeline detection is inconclusive or `Shader.Find` returns null, which can create a broken selection material.
- Keeping outdated `Rigidbody` and `isKinematic` assumptions in a transform-driven manipulation setup where the lighter pattern does not need them.
