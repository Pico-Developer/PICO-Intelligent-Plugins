# Hand tracking (virtual hands)

## Tool

`pico_xr_hand` — actions: `enable` / `disable` / `status`

Trigger words: virtual hand / hand / hand interaction / hand tracking / hands.

## Runtime policy

Hand tracking uses Unity XR Hands on **both** supported runtimes:

- The tracking data source is always an `XRHandSubsystem`.
- The hand models are always the XR Hands `HandVisualizer` sample prefabs
  (`Left Hand Tracking` / `Right Hand Tracking`), mounted as
  `[PICO_MCP] Hand Left` / `[PICO_MCP] Hand Right`.
- PICO-native projects consume the `XRHandSubsystem` provider supplied by the
  PICO SDK (the "PICO Hands" subsystem created by `PXR_Loader` when
  `com.unity.xr.hands` is installed) and use the PICO `handTracking` project
  setting as the runtime gate.
- OpenXR projects use the OpenXR Hand Tracking subsystem and the
  `HandTracking` / `HandInteractionProfile` features.
- `pico_xr_hand` never mounts the PICO `PXR_Hand` / `HandLeft` / `HandRight`
  prefabs. The PICO-native hand model is not part of this block.
- XR Hands owns tracking, visuals, and hand-joint data only. Pinch-to-select
  remains runtime-specific: PICO-native delivers it through the
  `PicoHandInteraction` input device; OpenXR delivers it through the
  `HandInteraction` profile. This block does not rewire the XRI `Select` source.

Consequence: `com.unity.xr.hands` and its `HandVisualizer` sample are required
on both runtimes; they are not OpenXR-only.

## Dependency

- XR Origin present.
- **Consent before shared dependencies.** Complete orchestration B.0 before B.1
  for every call chain that includes Hand enable, including selected Hand Grab.
  Reuse `pico_xr_status().data.hand` or query `pico_xr_hand(action=status)`.
  Require boolean `agentOriginPresent` and `legacyHandModels`; a missing field
  or failed query stops the flow. With legacy markers, obtain approval before
  any XR Origin, package, sample, scene, or project-setting write. Declined or
  unanswered consent stops the entire Hand flow without those writes.
- **Unity XR Hands package `com.unity.xr.hands` + its `HandVisualizer` sample**
  on **both** runtimes. The models are always the XR Hands
  `Left Hand Tracking` / `Right Hand Tracking` prefabs
  (root = `XRHandSkeletonDriver`). Pre-resolve them through
  `pico-unity-package-manager` before calling `enable` when possible; if the
  package is missing, `enable` auto-installs it and returns a two-phase
  `skipped`; if `HandVisualizer` is missing, `enable` imports it and returns a
  two-phase `skipped`. A package/sample failure is a hard error.
- **PICO-native**: the PICO SDK must supply the `XRHandSubsystem` provider
  ("PICO Hands"). `handTracking = true` +
  `handTrackingSupportType = ControllersAndHands` are the runtime gate. The
  PICO `HandLeft` / `HandRight` prefabs are **not** used. If the PICO SDK is
  missing or `handTracking` cannot be applied, enable is an error; do not
  auto-install the SDK.
- **OpenXR**: the OpenXR loader and the `HandTracking` /
  `HandInteractionProfile` features must be available. Hand enable flips the
  features on (reflection, R3) and no model branch is needed.
- **XRI `Hands Interaction Demo` sample** — resolve this sample from
  `com.unity.xr.interaction.toolkit` before enable to source the hand-interactor
  rig. Importing it copies assets and triggers an Editor recompile, so settle
  before calling enable. If this pre-resolution is bypassed, the C# layer retains
  a two-phase on-demand import fallback. If XRI is not installed and cannot be
  resolved, the interactor cannot be mounted.
- The XR Hands package install and the two sample imports (`HandVisualizer`,
  `Hands Interaction Demo`) are independent recompile stages on either runtime.
  Each may return `skipped` with `data.recompiling=true`; run one bounded settle
  loop per distinct stage.

## Cheatsheet

### Enable Hand

- Pre-check (read-only): complete orchestration B.0 **before B.1**, using status
  fields `agentOriginPresent` and `legacyHandModels`. Approval is limited to
  the current project, scene, and agent-owned hand marker scope; B.0 records
  consent without calling enable.
- Pre: resolve XR Origin through B.1, then Hand dependencies through B.2.
- Call: `pico_xr_hand(action=enable)`.
- **Legacy PICO hand models are consent-gated.** If `[PICO_MCP] Hand Left` /
  `[PICO_MCP] Hand Right` still holds the old PICO hand prefab (no XR Hands
  components), `enable` does NOT replace it. In an interactive Editor the call
  shows a Migrate / Keep dialog; in batchmode, or when the developer chooses
  Keep, it returns `status=skipped` with `data.legacyHandModels=true` and
  changes neither the scene nor the package set. Relay that result and ask the
  developer; only after explicit approval call
  `pico_xr_hand(action=enable, migrate_legacy=true)`. Once authorized, the
  normal two-phase package/sample flow applies.
- Retain `migrate_legacy=true` and the selected `model_source` on every approved
  enable/recompile retry, including `hand:PicoHandAdapterTemplates`. Re-run B.0
  if the project, scene, or affected object scope changes. Migration approval
  does not select the PICO mesh or authorize global skin-weight changes.
- **Mounts the XR Hands hand models on both runtimes**: the Unity XR Hands
  `Left Hand Tracking` / `Right Hand Tracking` prefabs from the `HandVisualizer`
  sample (imported on demand — two-phase like the interactor rig). They are
  mounted under the XR Origin's Camera Offset as agent-owned markers
  (`[PICO_MCP] Hand Left` / `[PICO_MCP] Hand Right`), the PICO project settings
  `handTracking = true` and `handTrackingSupportType = ControllersAndHands` are
  applied when the PICO SDK is present, and the mounted hands are wired into the
  XR Origin's `XRInputModalityManager`. No PICO `PXR_Hand` /
  `HandLeft` / `HandRight` prefab is mounted on either runtime.
- **Mounts the XRI hand INTERACTOR rig** (defect ② + ③ fix): the XR Hands hand
  models are visual/tracking only and carry **no** interactor, so on their own a pinch
  can never become an XRI select and `pico_xr_grab` has nothing to grab with.
  Enable instantiates the sample's top-level `XR Origin Hands (XR Rig)` prefab
  (identified reflection-first by an `XROrigin` component + a
  `Camera Offset/Left Hand|Right Hand` structure, so we do not hardcode its
  filename), **unpacks it**, then **EXTRACTS its `Left Hand` / `Right Hand`
  interactor groups** into Camera Offset as agent-owned markers
  (`[PICO_MCP] Hand Interactor L` / `[PICO_MCP] Hand Interactor R`) and destroys
  the temporary rig. Each carries an Interactor component + a pinch-driven
  select `InputActionReference` + an Attach Transform — the three things XRI
  grab requires. This mirrors the PICO SDK's own `XRI Hand Interaction` building
  block. **Do NOT** try to source the interactor by instantiating stray leaf
  prefabs like `HandInteractorAffordances` or `PinchPointStabilized` —
  `Left Hand` / `Right Hand` only exist as GameObjects INSIDE the rig prefab,
  not as independent prefab assets.
- **Repairs the far-ray origin references** (defect ③ fix). The interactor
  groups rely on prefab OVERRIDES to point `NearFarInteractor.attachController`
  - both casters (`SphereInteractionCaster` / `CurveInteractionCaster`) +
    `LineVisual/CurveVisualController` at their sibling `Aim Pose` transform.
    Reparenting an inner object out of a prefab instance discards those overrides
    and every reference collapses to `null` — the ray then falls back to the
    interactor GameObject (Camera Offset origin) and no longer follows the hand.
    Enable therefore explicitly re-wires the four references to each hand's own
    `Aim Pose` after reparent (reflection-set: `transformToFollow`, `castOrigin`
    on both casters, `lineOriginTransform`). Skip this step and the pinch still
    grabs but the far-ray visually shoots from the head/rig root.
- **Does NOT surface a controller** (defect ① fix): a hand-only enable must never
  show the generic (non-PICO) Starter-Assets controller. Enabling the modality
  manager alone would resurface those baked-in controllers, so when the Controller
  module is not active the C# layer nulls the manager's `leftController` /
  `rightController` refs. A controller appears **only** when the user runs
  `pico_xr_controller` (which mounts the PICO prefab and re-binds those refs).
- **Also enables the OpenXR `HandTracking` + `HandInteractionProfile` features
  on the Android build target** (reflection, R3 — mirrors
  `PXR_Utils.EnableHandTrackingFeature()`) so the pinch is delivered as a select
  input on the OpenXR path. On the PICO-native path this is a harmless no-op and
  pinch is delivered via the native `PicoHandInteraction` device.
- **Adds the PICO hand pinch/grasp bindings to the XRI `Select` action** (defect
  ② part 2 — the ACTION half). Mounting the interactor rig only builds the
  _receiver_ of a select; something must still _deliver_ one. On the hand path the
  XRI `Select` action ships with **no** PICO device binding (the controller path
  worked only because its Starter-Assets preset already binds `Select`), so a
  pinch never became a select and nothing grabbed. Enable now invokes the PICO
  SDK's own `XRI Hand Interaction` building block
  (`PXR_BuildingBlocks(OpenXR)XRIHandInteraction.ExecuteBuildingBlockStatic()`, by
  reflection, R3) which adds `<PicoHandInteraction>{LeftHand|RightHand}/pinchTouched`
  - `/graspFirm` (and the OpenXR `<HandInteraction>{…}/pinchTouched`) to the
    shared `Select` / `Select Value` / `UI Press` actions. Idempotent (only adds a
    binding when absent) and has NO scene side effects — it only edits + saves the
    XRI Input Actions asset. Runs on **every** enable so it self-heals a project
    whose input asset predates this fix. If the SDK type is absent it logs a warning
    and the user must run that building block once manually.
- **Import/recompile fallback.** If an expected sample was not pre-resolved,
  `enable` may import it and return `skipped` with `data.recompiling=true`. Record
  the imported sample, run the post-write settle loop, and retry. Allow each
  distinct documented stage once: either runtime may first import `HandVisualizer`
  and later import `Hands Interaction Demo`; repeating the same stage means no
  progress and must stop. Once both samples are present, enable is single-phase.
- An `error` mentioning a missing `com.unity.xr.hands` package or
  `HandVisualizer` sample means the XR Hands dependency is unresolved on either
  runtime; relay it and resolve the package/sample through
  `pico-unity-package-manager`. On PICO-native, an `error` about the PICO SDK
  or `PXR_ProjectSetting.handTracking` means the SDK install is incomplete or
  the project gate could not be applied; do NOT auto-fix—relay the error and
  ask the user to verify/update the PICO SDK and the `handTracking` project
  setting.

## PICO hand mesh and weight recommendations (developer gate)

After the baseline XR Hands hand tracking is enabled, present these two
recommendations and wait for an explicit developer choice. Never run either
adaptation on your own, and never treat a missing answer as consent.

### Recommendation 1 — PICO hand mesh drive

Ask exactly:

> [Recommendation] Use the PICO hand mesh to drive hand gestures?
> The hand appearance will match the PICO system instead of the current Unity
> XR Hands HandVisualizer models.
>
> - Yes: adapt the PICO hand mesh and replace the mounted hand models.
> - No: keep the current XR Hands models; no assets or scene changes.
>
> No files are written until you choose.

- **Yes** -> call `pico_xr_hand(action=enable, model_source=pico_mesh)`. This
  path requires the unified `com.bytedance.pico.xr` SDK, works on PICO-native
  and PICO OpenXR, and generates project-owned prefabs under
  `Assets/PICOXRHandsAdapter` (26 semantic joint mappings, no raw `PXR_Hand`).
  - Complete B.0 before resolving dependencies; retain any scoped
    `migrate_legacy=true` approval together with `model_source=pico_mesh` on
    the first call and every retry. This mesh choice is separate from migration consent.
  - Save the open scene first. The generator restores the Editor scene setup,
    so unsaved changes in any loaded scene cause an `error` before adapter
    template copying or generation. Earlier Hand enable steps may already
    have changed the XR Origin, project settings, or imported samples;
    report any such changes.
  - The first call may copy the bundled adapter templates and return
    `status=skipped`, `data.recompiling=true`, and
    `data.transition=hand:PicoHandAdapterTemplates`. Run ONE bounded settle loop
    on `pico_xr_status`, then retry the same call.
  - A repeated `hand:PicoHandAdapterTemplates` transition means no progress:
    stop and report.
  - On success, `pico_xr_hand(action=status)` must report
    `handModel=pico_mesh` and `picoMeshAdapted=true`.
  - `pico_xr_hand(action=validate_mesh)` must return zero validation errors
    before you report the adaptation as complete.
- **No** -> keep the default `model_source=xr_hands`. Skip Recommendation 2 and
  do not call `configure_weights`.

### Recommendation 2 — PICO recommended mesh weight configuration

Only ask this when Recommendation 1 was accepted. Ask exactly:

> [Recommendation] Apply the PICO-recommended mesh weight configuration?
> This operation only sets every Quality level's Skin Weights to 4 Bones. It is
> a project-wide setting and affects every skinned asset, not just the hands.
> The previous setting is restored automatically on failure.
>
> - Yes: run it after a second explicit confirmation.
> - No: leave the current import and Quality settings unchanged.
>
> No global setting is changed until you confirm again.

The hand model import stays at the default Standard (4 Bones); no Custom
importer change is made. Only ProjectSettings/QualitySettings.asset is modified.
Re-run this after regenerating the hand models.

- **Yes** -> after the developer explicitly confirms, call
  `pico_xr_hand(action=configure_weights, confirm_global_skin_weights=true)`.
  Without `confirm_global_skin_weights=true`, the tool returns `status=skipped`
  with the same warning and changes nothing.
- **No** -> leave the import and Quality settings unchanged. The adapted hand
  mesh still works, but its deformation may differ from the PICO-recommended
  profile.

### Choice matrix

| PICO hand mesh | Global 4 Bones | Action                                                                                              |
| -------------- | -------------- | --------------------------------------------------------------------------------------------------- |
| No             | not asked      | Keep XR Hands models; generate no assets; change no Quality setting.                                |
| Yes            | No             | Adapt and mount the PICO hand mesh; leave import and Quality settings unchanged.                    |
| Yes            | Yes            | Adapt and mount the PICO hand mesh; after explicit confirmation set every Quality level to 4 Bones. |
| No             | Yes            | Not offered. Never change global Quality without adapted hand models.                               |

### Disable Hand

- No deps to check.
- Call: `pico_xr_hand(action=disable)`.
- Removes the `[PICO_MCP] Hand Left` / `[PICO_MCP] Hand Right` **and**
  `[PICO_MCP] Hand Interactor L` / `[PICO_MCP] Hand Interactor R` markers.
- `disable` does not remove `Assets/PICOXRHandsAdapter`: its generated asmdefs
  reference `Unity.XR.Hands` and `ByteDance.PICO.XR` by name, so removing
  `com.unity.xr.hands` afterwards breaks project compilation.

### Status

- Call: `pico_xr_hand(action=status)`.
- Both this result and `pico_xr_status().data.hand` expose `agentOriginPresent`
  and `legacyHandModels`. The legacy flag uses the same read-only detection as
  the enable guard: only agent-owned Left/Right markers directly under the
  managed XR Origin's Camera Offset. It remains true if the other hand has
  missing scripts; `reason` retains both defects.
- Without a managed origin, both flags are false and `installed=false`; this
  allows a new setup through B.0 → B.1. It does not scan or authorize migration
  of custom rigs or other scenes. Missing flags or query errors stop B.0.
- `installed` is true only when both XR Hands model markers (`[PICO_MCP] Hand Left` /
  `[PICO_MCP] Hand Right`, carrying the XR Hands model marker) AND both Hand
  Interactor markers (`[PICO_MCP] Hand Interactor L` / `[PICO_MCP] Hand Interactor R`)
  are present. The models alone provide visuals/tracking but cannot initiate Grab.
- A legacy PICO `HandLeft` / `HandRight` marker pair reports `installed=false`
  with a migration reason. Do not retry enable blindly: it asks the developer to
  confirm the replacement (`migrate_legacy=true` authorizes it) and otherwise
  returns `skipped`.
- A model-only Hand state reports `installed=false`; relay `reason`, complete
  B.0, and call `pico_xr_hand(action=enable)` again with retained approval/model_source
  to repair/mount the missing interactors
  before treating Hand as ready.
- `handModel` reports `xr_hands`, `pico_mesh`, `mixed`, or `none`. A `mixed`
  state means the two mounted hands come from different model sources; re-run
  enable with the intended `model_source`.
- `picoMeshAdapted` is true when the generated PICO hand prefabs and manifest
  exist under `Assets/PICOXRHandsAdapter/Generated`. It can be true while
  `handModel` is `xr_hands` if the adapted assets exist but are not mounted.
- `skinWeights` reports the current global Quality Skin Weights values and the
  adapter import mode (`Standard` or `Modified`); it is `null` before
  adaptation. `globalSkinWeights=-1` means not all Quality levels are 4 Bones.
  Inspect `qualityLevelSkinWeights` to determine whether the levels differ.
- `pico_xr_hand(action=validate_mesh)` runs the adapter's static validator. Use
  it as the completion evidence for the adapted assets; it never edits the
  scene or project settings.
- `status`, `disable`, `validate_mesh`, and `configure_weights` do not imply
  Hand enable or dependency resolution. Global weights still require their
  separate `confirm_global_skin_weights=true` confirmation.

## Typical pipeline — enable, PICO-native cold start

All enable recipes below start with B.0 before B.1, including Hand Grab.
They assume no legacy markers; when migration is approved, retain
`migrate_legacy=true` and the selected `model_source` on every enable and retry.

```
pico_xr_status()               → runtime=native, xr_origin=ok, hand=off
pico_xr_package(action=info, packageName=com.unity.xr.hands)
                               → skipped if package is missing
pico_xr_package(action=add, identifier=com.unity.xr.hands)
                               → ok when installation is needed
pico_xr_status() [settle loop] → poll until the MCP bridge returns
pico_xr_package(action=list_samples, packageName=com.unity.xr.hands)
                               → HandVisualizer not imported
pico_xr_package(action=import_sample, packageName=com.unity.xr.hands,
                sampleName=HandVisualizer) → ok
pico_xr_status() [settle loop] → poll until the MCP bridge returns
pico_xr_package(action=list_samples, packageName=com.unity.xr.interaction.toolkit)
                               → Hands Interaction Demo not imported
pico_xr_package(action=import_sample,
                packageName=com.unity.xr.interaction.toolkit,
                sampleName="Hands Interaction Demo") → ok
pico_xr_status() [settle loop] → poll until the MCP bridge returns
pico_xr_hand(action=enable)    → ok   (XR Hands models + interactors mounted)
pico_xr_status()               → hand=on   (internal verify)
Save Scene                     → ok
```

## Typical pipeline — enable, OpenXR cold start

```
pico_xr_status()               → runtime=openxr, xr_origin=ok, hand=off
pico_xr_package(action=info, packageName=com.unity.xr.hands)
                               → skipped if package is missing
pico_xr_package(action=add, identifier=com.unity.xr.hands)
                               → ok when installation is needed
pico_xr_status() [settle loop] → poll until the MCP bridge returns
pico_xr_package(action=list_samples, packageName=com.unity.xr.hands)
                               → HandVisualizer not imported
pico_xr_package(action=import_sample, packageName=com.unity.xr.hands,
                sampleName=HandVisualizer) → ok
pico_xr_status() [settle loop] → poll until the MCP bridge returns
pico_xr_package(action=list_samples, packageName=com.unity.xr.interaction.toolkit)
                               → Hands Interaction Demo not imported
pico_xr_package(action=import_sample,
                packageName=com.unity.xr.interaction.toolkit,
                sampleName="Hands Interaction Demo") → ok
pico_xr_status() [settle loop] → poll until the MCP bridge returns
pico_xr_hand(action=enable)    → ok   (XR Hands models + interactors mounted)
pico_xr_status()               → hand=on   (internal verify)
Save Scene                     → ok
```

Skip a package/sample mutation when `info` / `list_samples` shows the dependency
is already installed/imported. If the idempotent mutation itself returns
`already_present`, proceed without a settle loop because it was a no-op.

## Typical pipeline — enable (all dependencies already present)

```
pico_xr_status()               → xr_origin=ok, hand=off
pico_xr_hand(action=enable)    → ok   (XR Hands models + interactors)
pico_xr_status()               → hand=on   (internal verify)
Save Scene                     → ok
```

## Typical pipeline — enable PICO hand mesh (after baseline enable)

```
pico_xr_hand(action=enable)                         → ok (baseline XR Hands)
Save Scene                                          → ok (required before pico_mesh)
pico_xr_hand(action=enable, model_source=pico_mesh) → skipped (templates copied, recompiling)
pico_xr_status() [settle loop]                      → poll until the MCP bridge returns
pico_xr_hand(action=enable, model_source=pico_mesh) → ok, data.handModel=pico_mesh
pico_xr_hand(action=validate_mesh)                  → ok, zero validation errors
pico_xr_hand(action=status)                         → data.handModel=pico_mesh, data.picoMeshAdapted=true
pico_xr_hand(action=configure_weights, confirm_global_skin_weights=true)
                                                    → ok, globalSkinWeights=4
Save Scene                                          → ok
```

The `configure_weights` line runs only after the Recommendation 2 warning and a
second explicit developer confirmation. Skip it when the developer declined
Recommendation 2.

### Typical pipeline — disable

```
pico_xr_hand(action=disable)   → ok
pico_xr_status()               → hand=off (internal verify)
Save Scene                     → ok
```

## Notes

- The default hand models come from the Unity XR Hands `HandVisualizer` sample,
  which enable imports on demand (two-phase, same handshake as the interactor
  rig) on both runtimes. PICO-native projects still need the PICO SDK for the
  `XRHandSubsystem` provider and the `handTracking` gate. The default path never
  mounts the raw PICO `HandLeft` / `HandRight` prefabs. The explicit
  `model_source=pico_mesh` path mounts project-owned adapted copies instead; it
  still never mounts the raw `PXR_Hand` prefabs.
- The INTERACTOR rig comes from the XRI `Hands Interaction Demo` sample, which
  enable imports on demand (two-phase — see above). This is the ONLY thing that
  makes a pinch actually grab; mounting the models without an interactor (the old
  behaviour) looked correct but could not pick anything up.
- This block is idempotent for the same `model_source`: re-enabling when both
  hand markers AND both interactor markers already exist is a no-op (returns
  `already_present`). Changing `model_source` intentionally replaces the two
  hand model markers while keeping the XRI interactor markers.
- Enabling applies the PICO project settings (`handTracking = true` +
  `handTrackingSupportType = ControllersAndHands`) via reflection on the
  PICO-native runtime. If the PICO SDK project-setting type is absent or the
  gate cannot be applied, `enable` returns `error` instead of mounting models
  that would never track; verify/reinstall the PICO XR SDK, enable Hand
  Tracking in the PICO XR project settings, and retry. On OpenXR the setting
  is irrelevant, so a reflection failure is only a warning.
- `handTracking` is the ONLY runtime gate for the PICO-native provider; if
  XR Hands models mount but do not track at runtime, verify this project setting
  and that the PICO SDK exposes the "PICO Hands" subsystem.
- **Pinch → grab** has TWO halves and enable now wires BOTH:
  (1) the _action_ — a pinch must be DELIVERED as an XRI `Select`. This needs two
  things, both done on enable: the OpenXR `HandTracking` + `HandInteractionProfile`
  features are flipped on (OpenXR path; native path uses the `PicoHandInteraction`
  device), AND the PICO hand device bindings (`…/pinchTouched`, `…/graspFirm`) are
  added to the XRI `Select` action via the PICO SDK's `XRI Hand Interaction`
  building block. Enabling the OpenXR feature alone is NOT enough — without the
  `Select`-action binding the pinch is never routed to a select (this is exactly
  why controller grab worked but hand grab did not: the controller preset binds
  `Select`, the hand action did not).
  (2) the _receiver_ — the Hand Interactor rig (from the sample) is the GameObject
  that consumes that select and drives `pico_xr_grab`. Supplying either half alone
  (the old bug) meant nothing grabbed: no interactor = nothing receives the pinch;
  no `Select` binding = nothing delivers it.
- **Hand-only must not show a controller** (defect ①): enable keeps the generic
  Starter-Assets controller hidden by nulling the modality manager's controller
  refs when the Controller module is inactive. Controllers — always the PICO
  prefab — are owned solely by `pico_xr_controller`.
- **Far-ray must originate at the hand, not Camera Offset** (defect ③): the
  interactor group's `NearFarInteractor` casters + line-visual line origin come
  from the XRI rig as **prefab overrides**. Extracting the group with
  `PrefabUtility.InstantiatePrefab` + reparent silently drops those overrides,
  so enable re-wires `InteractionAttachController.transformToFollow`,
  `SphereInteractionCaster.castOrigin`, `CurveInteractionCaster.castOrigin` and
  `CurveVisualController.lineOriginTransform` on the reparented group to the
  hand's own `Aim Pose` transform. Symptom if this step is skipped: pinch still
  grabs, but the far ray visually shoots out from the head / rig root instead
  of the hand.
- Controller auto-hide (when a controller IS enabled) is handled natively by
  XRI's `XRInputModalityManager` (the hand GameObjects are registered as its
  `leftHand` / `rightHand`). Disabling the hand block unwires those references.
- **Migration note:** switching from PICO native hand prefabs to XR Hands visuals
  is a scene-level contract change. PICO's adaptive hand model, `DefaultRay`, and
  app code that reads `PXR_Hand`, its `RayPose`, or `PXR_HandPose` are not
  provided by the XR Hands path. Existing consumers must migrate to
  `XRHandTrackingEvents` / `XRHandSkeletonDriver` (or keep PICO-native visuals
  outside this block). If the PICO-native project gate cannot be applied,
  enable returns an error instead of silently mounting models that never track,
  and never falls back to `PXR_Hand`. The replacement
  is consent-gated: enable returns `skipped` with `data.legacyHandModels=true`
  unless the developer confirms the Editor dialog or the caller passes
  `migrate_legacy=true` after explicit approval.
- Do NOT auto-install the PICO SDK — it is outside the scope of these MCP tools.

## PICO hand mesh adapter — common failures

| Failure                                                           | Required response                                                                                                                                                                                                                               |
| ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Template copy conflict under `Assets/PICOXRHandsAdapter`          | Preserve the project-owned files; do not overwrite. Ask the developer to reconcile or remove the conflicting files, then retry. No files were written.                                                                                          |
| `status=skipped`, `data.transition=hand:PicoHandAdapterTemplates` | Run ONE bounded settle loop on `pico_xr_status`, then retry the same `model_source=pico_mesh` call. A repeat means no progress; stop.                                                                                                           |
| Generation failure (`stage=Generation`, `status=Failed`)          | Read `failureStage` and `failureMessage`; fix the source condition. Never force output or copy generated assets manually.                                                                                                                       |
| `validate_mesh` reports errors                                    | Do not report the adaptation as complete. Read the errors, re-run enable to regenerate, then validate again.                                                                                                                                    |
| `configure_weights` returns `status=skipped`                      | Developer confirmation is missing. Show the weight warning and wait; do not retry with `confirm_global_skin_weights=true` on your own.                                                                                                          |
| `configure_weights` reports a failure                             | The tool restores the previous `ProjectSettings/QualitySettings.asset`; relay the error and stop.                                                                                                                                               |
| `model_source=pico_mesh` without the unified PICO SDK             | The tool returns `error` and does not install the SDK. Ask the developer to install/update `com.bytedance.pico.xr`, then retry.                                                                                                                 |
| `error` about unsaved scene changes                               | Adapter template copying and generation have not started; earlier Hand enable steps may have changed the XR Origin, project settings, or samples. Report those changes, save the open scene, then retry the same `model_source=pico_mesh` call. |
| `handModel=mixed`                                                 | The two hands come from different sources. Re-run enable with the intended `model_source`.                                                                                                                                                      |
| No device evidence                                                | Report static validation only; hand tracking and visual quality remain unverified on both runtimes.                                                                                                                                             |
