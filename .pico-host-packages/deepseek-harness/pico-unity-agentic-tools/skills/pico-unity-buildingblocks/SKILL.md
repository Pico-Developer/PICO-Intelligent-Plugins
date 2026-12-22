---
name: pico-unity-buildingblocks
description: >-
  Orchestrate PICO XR building blocks through pico_xr_* MCP tools: XR Origin,
  passthrough/VST, controllers, controller vibration/haptics, locomotion, spatial mesh, plane detection, hand
  tracking/XR Hands, and grab/drag. Handle tool pre-checks, dependencies, reload
  waits, enable/disable/configure/status, and scene saving.
  Own Play-to-PICO run/preview, start/stop/status, wired/wireless transport,
  and target-device selection in a Unity PICO project confirmed as mode=picospatial.
  PICO physical-device or PICO Emulator run/preview and result inspection default
  to Play-to-PICO even without naming it; only explicit application packaging or
  APK requests use pico-unity-build. NOT for general Spatial setup or Spatial
  Adapter API implementation — use pico-unity-spatial or the matching topic skill.
license: 'Apache-2.0'
---

# pico-unity-buildingblocks

## When to Use

- Adding PICO XR building blocks (XR Origin, passthrough, hand tracking, controllers) to a Unity project
- Configuring or troubleshooting building block components via MCP tools
- Orchestrating building block setup through `pico_xr_*` MCP tools
- Run or preview a confirmed Unity PICO Spatial project through Play-to-PICO.
- Start, stop, or query Play-to-PICO; choose its wired/wireless transport or target device.

## When NOT to Use

- Unity project initialization — use `pico-unity-init`
- General PICO Spatial setup or feature selection — use `pico-unity-spatial`.
- Concrete Spatial Adapter API or scene work — use the matching `spatialadapter-*` topic skill.
- Unity Package Manager operations — use `pico-unity-package-manager`.

## SpatialAdapter preview routing

In Spatial mode, this skill owns only Play-to-PICO execution and session controls.
General Spatial setup and concrete API work remain with their respective skills.
Use this branch directly for start/stop/status, wired/wireless transport, and
target-device selection; do not load the general Spatial setup skill first.

For confirmed `mode=picospatial`, an intent to run the current Unity app on a
PICO physical device or in an Emulator, or inspect its effect selects
Play-to-PICO by default. The request or
existing context can establish that intent; the user does not need to say
Play-to-PICO, play-2-pico, or a skill/tool name. Only an explicit application packaging or APK request selects the build workflow. The owning skill is `pico-unity-build`. Negated requests such as
"Do not build an APK; preview it in the emulator" keep the preview default.

Read [Play-to-PICO](references/blocks/play-to-pico.md) before execution. Do not
ask the user to choose preview versus APK when the default already applies.
Keep explanation/status-only requests read-only, and clarify conflicting mode
evidence before switching workflows. Pure Emulator management without app
preview intent remains an Emulator operation.

## Prerequisites

**Choose the mode before applying prerequisites.** For SpatialAdapter
Play-to-PICO, read [Play-to-PICO](references/blocks/play-to-pico.md) and use its
tool pre-check and workflow. Do not run XR Origin dependency resolution, require
a PICO/OpenXR loader, disable cameras, or switch modes for this branch. The XR
provider requirements below apply only to the XR building blocks.

- Unity Editor running with PICO MCP Extensions installed.
- The complete 12-tool `pico_xr_*` registry consists of `pico_xr_vst`,
  `pico_xr_controller`, `pico_xr_haptics`, `pico_xr_locomotion`,
  `pico_xr_spatial_mesh`, `pico_xr_plane`, `pico_xr_hand`, `pico_xr_grab`,
  `pico_xr_package`, `pico_xr_status`, `pico_xr_origin`, and `pico_xr_play_to_pico`.
  This inventory is not an all-tools readiness gate: an ordinary operation does
  not require all 12 tools. Step 0 computes the exact direct and transitive subset
  for the requested call chain; every member of that subset must be enabled in
  `Edit > Project Settings > AI > Unity MCP`. Validate the complete registry
  only for an explicit whole-extension diagnostic. An unrelated missing tool
  must not block a narrower operation.
- The AI client is connected to the Unity MCP bridge.
- **An XR runtime provider is enabled in `Project Settings > XR Plug-in
Management` (Android tab).** These blocks run on EITHER PICO runtime —
  PICO-native (`PICO` loader) or PICO OpenXR (`OpenXR` loader + the PICO OpenXR
  feature group). The building-block code auto-selects the right path at
  compile time (`#if ENABLE_PICO_OPENXR_SDK` vs `ENABLE_PICO_XR_SDK`), and the
  MR blocks (VST / Spatial Mesh) additionally auto-enable the required OpenXR
  _feature_ asset (Passthrough / PICO Spatial Mesh) when running on the OpenXR
  path. But **the loader/provider itself is a user prerequisite** — this skill
  does NOT install or toggle XR Plug-in Management loaders. If no PICO loader is
  enabled (neither define is set), STOP and guide the user to enable one; see
  §3.1.

## 1. What this skill orchestrates

Eight PICO XR feature blocks exposed as MCP tools:

| Block        | Tool                   | Actions                                                                 |
| ------------ | ---------------------- | ----------------------------------------------------------------------- |
| VST          | `pico_xr_vst`          | `enable` / `disable` / `status`                                         |
| Controller   | `pico_xr_controller`   | `enable` / `disable` / `status`                                         |
| Locomotion   | `pico_xr_locomotion`   | `enable` / `disable` / `configure` / `status`                           |
| Spatial Mesh | `pico_xr_spatial_mesh` | `enable` / `disable` / `status`                                         |
| Plane        | `pico_xr_plane`        | `enable` / `disable` / `status`                                         |
| Hand         | `pico_xr_hand`         | `enable` / `disable` / `status` / `validate_mesh` / `configure_weights` |
| Grab         | `pico_xr_grab`         | `enable` / `disable` / `status` / `make_grabbable`                      |
| Aggregate    | `pico_xr_status`       | (no params) snapshot of all seven blocks                                |

For controller vibration or named effects, follow [Controller haptics](references/blocks/haptics.md)
and use `pico_xr_haptics` with its exact actions, not the generic `enable` / `disable` flow.
For writes, verify the PICO-native loader and existing agent XR Origin via `pico_xr_status`
before changing the scene. Do not create an XR Origin as part of this flow or choose when effects fire.

For a standalone XR Origin request, read [XR Origin](references/blocks/xr-origin.md)
and use `pico_xr_origin(action=ensure)`. Prepare only its XRI package/sample
dependencies, verify `data.xr_origin.installed` and the camera invariant, and save
the scene. The ensure result does not trigger a domain reload.

All blocks share the same XR Origin in the scene. For `enable` / `configure`
only, this skill ensures the **XR Origin and its required package/sample
dependencies are in place** before running the block action. `status` / `disable`
skip dependency resolution: they never install packages, import samples, or
create an XR Origin or other scene objects; they perform only the requested
query or disable action.

Hand tracking has two explicit developer recommendations after the baseline
enable: PICO hand mesh drive and the PICO-recommended global skin-weight
configuration. Read [Hand](references/blocks/hand.md) before offering them; do
not run either adaptation without an explicit choice.

> **Single-active-camera invariant.** The agent XR Origin ships its own Main
> Camera. To avoid a multi-camera render conflict (which notably breaks VST
> passthrough), any time a block ensures the XR Origin the C# layer collapses
> the scene to **one** active camera: it switches off every _other_ enabled
> scene camera by setting `Camera.enabled = false` (and its paired
> `AudioListener`). This is **non-destructive and reversible** — foreign camera
> GameObjects are never disabled or destroyed, and every flip is `Undo`-able
> (Ctrl+Z) or restorable via `PICO MCP > Camera > Restore Foreign Cameras`.
> `pico_xr_status` reports the current camera picture under `data.camera`
> (`activeCameras`, `managedDisabled`, `single`).

## 2. Step 0 — MCP connection pre-check (MANDATORY)

For SpatialAdapter Play-to-PICO, `required_tools = {pico_xr_play_to_pico}`.
Compute `missing_tools` before the first mutation and stop on every missing
tool. Use `pico_xr_play_to_pico(action=status)` as the initial read-only gate;
do not call the XR aggregate status or resolve XR dependencies for this branch.
Follow [Play-to-PICO](references/blocks/play-to-pico.md) for pending operations.

For standalone XR Origin creation, `required_tools = {pico_xr_origin, pico_xr_status}`.
Run the read-only snapshot first, add `pico_xr_package` if the missing Origin needs
package/sample dependency work, and recompute missing tools before mutation.
An existing Origin can be ensured without requiring the package tool.

The following pre-check applies to XR block requests.

Before ANY `pico_xr_*` call, verify that the AI IDE/CLI sees every tool needed
by the requested MCP operation and its direct and transitive call chain. Do not
treat one visible `pico_xr_*` tool as proof that the required subset is
complete, and do not block the operation because an unrelated registry tool is
missing.

```
1. Resolve the requested action and every feature block it directly names.
2. Initial read-only gate:
     required_tools = {pico_xr_status} + every directly called feature tool
   For a composite grab call chain, this includes pico_xr_grab plus the requested
   pico_xr_controller or pico_xr_hand input tool.
3. Compute missing_tools = required_tools - visible_tools.
   If missing_tools is not empty, STOP and use the warning below. Do not call
   any PICO MCP tool.
4. Run the step-A pico_xr_status snapshot. For ENABLE / CONFIGURE, expand
   required_tools before the first mutation:
     - add pico_xr_package when the snapshot shows that XR Origin package/sample
       dependency work is required;
     - add pico_xr_vst when Spatial Mesh / Plane must enable VST first;
     - retain every feature tool used by a composite call chain.
5. Recompute missing_tools. If it is not empty, STOP before mutation and use
   the warning below. Never execute the available prefix of a partial call chain.
```

`status` / `disable` skip dependency resolution, so they require only
`pico_xr_status` plus the directly called feature tools. The package manager has
its own read-versus-write tool-set rules; apply them whenever this workflow
delegates dependency work.

### Warning template (verbatim, adjust language to the user)

> ⚠ **Unity MCP connection issue**
>
> I cannot complete this workflow because these required PICO XR MCP tools are
> missing from my tool list: `<missing_tools>`. No mutation was attempted. The
> Unity MCP bridge may be disconnected, or part of the PICO MCP Extensions tool
> set may not be exposed.
>
> Follow [Unity MCP relay recovery](references/mcp-recovery.md): check the
> intended project with `pico-cli unity doctor`, verify Unity 6+ and AI Assistant
> installation, enable the missing tools, reconnect only this Unity MCP server
> through the Host's supported action, and rediscover the required native tools.
> Resume the original request when the exact required tool set is available.

## 3. Dependency matrix

The blocks have these prerequisites. Resolve from the **outside in**:

| Block            | Requires                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **XR Origin**    | Package `com.unity.xr.interaction.toolkit` + Sample `Starter Assets`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **VST**          | XR Origin present + a PICO runtime enabled (§3.1). On the OpenXR path the C# layer auto-enables the `PassthroughFeature` OpenXR feature.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| **Controller**   | XR Origin present + PICO controller-model prefabs in PICO SDK                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| **Locomotion**   | XR Origin present (Locomotion node is a child of XR Origin)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| **Spatial Mesh** | XR Origin present + **VST enabled** (passthrough required by PICO) + a PICO runtime enabled (§3.1). On the OpenXR path the C# layer auto-enables the `PICOSpatialMesh` OpenXR feature and reads the mesh from the OpenXR subsystem.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **Plane**        | XR Origin present + **VST enabled** (passthrough required by PICO) + the **PICO-native** runtime enabled (§3.1). **PICO-native ONLY** — there is no plane-detection OpenXR feature, so on the PICO OpenXR runtime `pico_xr_plane(action=enable)` returns `error`; STOP and guide the user to the PICO-native loader.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| **Hand**         | XR Origin present + package `com.unity.xr.hands` + sample `HandVisualizer` on **both** runtimes, plus the XRI `Hands Interaction Demo` sample for the hand-interactor rig. PICO-native consumes the PICO SDK's "PICO Hands" `XRHandSubsystem` provider and the `handTracking` project setting; OpenXR uses the OpenXR Hand Tracking subsystem/features. The hand models are always the XR Hands prefabs; PICO `HandLeft`/`HandRight` prefabs are not mounted. Resolve these dependencies before `enable`; every new package/sample import has its own settle boundary. XR Hands supplies tracking/visuals only — the XRI `Select` source stays runtime-specific (PicoHandInteraction / OpenXR HandInteraction). Hand-only enable does NOT surface a controller. Legacy PICO hand markers are migrated only after explicit confirmation; `migrate_legacy=true` requires developer approval. |
| **Grab**         | XR Origin present + XRI package + `Starter Assets` sample (interaction broker + interactable). Decoupled from hand/controller — needs an enabled input block (`pico_xr_controller` / `pico_xr_hand`) to supply the interactor. `make_grabbable` needs XRI only.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            |

Implementation note: the `pico_xr_*` MCP tools themselves contain an
`EnsureXROrigin` call internally, so they will not crash if XR Origin is
missing — but you should still resolve it explicitly so the user sees what
happened, and so the agent can detect "Starter Assets sample missing" before
the C# layer logs an error.

Hand dependencies, including shared XRI and Starter Assets, require the B.0
read-only migration preflight before B.1 whenever the call chain includes Hand
enable or selected Hand Grab. `migrate_legacy=true` is scoped developer approval,
retained with `model_source` across retries; it does not authorize global weights.

### 3.1 XR runtime provider (PICO-native vs PICO OpenXR) — user prerequisite

Every block runs on ONE of two PICO runtimes, chosen by the loader enabled in
`Project Settings > XR Plug-in Management` (Android):

| Runtime     | XR Plug-in Management loader           | Compile define           |
| ----------- | -------------------------------------- | ------------------------ |
| PICO-native | **PICO**                               | `ENABLE_PICO_XR_SDK`     |
| PICO OpenXR | **OpenXR** + PICO OpenXR feature group | `ENABLE_PICO_OPENXR_SDK` |

What is automatic vs. what the user must do:

- **Automatic (handled by the MCP C# layer).** The block code branches at
  compile time on the define, so it picks the correct runtime path with no
  agent action. On the OpenXR path, the MR blocks also auto-enable the required
  OpenXR **feature** asset on the Android build target (VST → `PassthroughFeature`;
  Spatial Mesh → `PICOSpatialMesh`). **Plane detection is PICO-native only** — it
  has no OpenXR feature and does NOT run on the OpenXR path (on that runtime
  `pico_xr_plane(action=enable)` returns `error`), mirroring the PICO SDK's own building
  blocks.
- **User prerequisite (this skill does NOT do it).** Enabling the **loader /
  provider** in XR Plug-in Management is a project-setup step outside these MCP
  tools' scope — exactly like the PICO SDK itself. This skill NEVER installs a
  provider package nor toggles an XR Plug-in Management loader. If neither PICO
  define is set (no PICO loader enabled), a block returns `error`/`skipped`
  with a message that the driver type never appeared; STOP, relay it, and guide
  the user with the template below. Do NOT auto-install or retry.

#### Provider-missing guidance (verbatim, adjust language to the user)

> ⚠ **No PICO XR runtime is enabled**
>
> These building blocks need a PICO runtime active in
> **Project Settings > XR Plug-in Management** (Android tab). Please enable
> **one** of:
>
> - **PICO** (PICO-native runtime), or
> - **OpenXR** — then, under _OpenXR > Feature Groups_, enable the **PICO**
>   feature group.
>
> Then re-open the scene (let the Editor recompile) and ask me again. I don't
> change XR Plug-in Management providers for you — that's a project-setup step.

## 4. The block-action orchestration loop (summary)

For SpatialAdapter preview, follow the dedicated Play-to-PICO reference. The
loop below applies to XR block actions only.

For ANY request "enable / configure / disable / query block B":

```
A. Snapshot         — call pico_xr_status(); if not ok, STOP.
B. Resolve deps     — for ENABLE/CONFIGURE only (skip for DISABLE/STATUS):
                      B.0 Hand consent preflight, including selected Hand Grab
                      B.1 XR Origin (XRI package + Starter Assets sample)
                      B.2 Block-specific extras (e.g. Spatial Mesh needs VST)
C. Perform action   — call pico_xr_<block>(action=<verb>, ...params)
D. Internal verify  — call pico_xr_status() silently to detect silent failure
E. Save scene       — host Save Scene tool (skip for status-only / no-change flows)
```

**Full step-by-step details and the domain-reload settle loop live in
[`references/orchestration.md`](references/orchestration.md).** Read it before
performing any block action or when a domain reload occurs.

For Hand enable or a selected Hand Grab path, B.0 must finish before B.1 or
any dependency/scene write. Reuse the snapshot's `agentOriginPresent` and
`legacyHandModels` fields; missing fields or query errors stop the flow.
Declined or unanswered migration consent stops the whole Hand flow. Retain
scoped `migrate_legacy=true` approval and the selected `model_source` on every
enable/reload retry. Hand `validate_mesh` / `configure_weights` skip dependency
resolution; migration, PICO mesh selection, and global weights have independent consent.

### 4.1 Reload boundary (authoritative)

Choose whether to settle from the MCP result, not merely from whether the
requested action mutates state:

| Result                                                                                                                                                                             | Settle before the next MCP call?                    |
| ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- |
| Package `add` / `update` / `import_sample` succeeds                                                                                                                                | **Yes**                                             |
| Package `remove` succeeds with `data.changed=true`                                                                                                                                 | **Yes**                                             |
| Package `remove` succeeds with `data.changed=false`                                                                                                                                | **No** — it was not installed; no change was made   |
| Spatial Mesh / Plane / Hand `enable` returns `status=skipped`, `data.recompiling=true`, and an allowlisted `data.transition` (or a legacy response names it in `detail`/`warning`) | **Yes**, once per distinct transition               |
| The same first-enable transition repeats after its one settle/retry                                                                                                                | **No** — stop and report no progress                |
| VST / Controller / Locomotion / Grab `enable` / `configure` / `disable`                                                                                                            | **No**                                              |
| Any feature mutation returns a normal `status=ok` without a recompile transition                                                                                                   | **No** — continue directly to internal verification |
| `status`, package `list` / `info` / `list_samples`, or `status=already_present`                                                                                                    | **No**                                              |

The six allowed first-enable transitions are
`spatial_mesh:SpatialMeshManager`, `plane:PlaneDetectionManager`,
`hand:com.unity.xr.hands`, `hand:HandVisualizer`,
`hand:Hands Interaction Demo`, and `hand:PicoHandAdapterTemplates`.
Do not insert a
settle delay after every feature mutation: scene edits can be verified
immediately unless the result explicitly reports one of these reloads.
For package removal, `data.changed` is the mutation signal carried through the
Unity MCP transport. The Host-visible response may expose `success`, `message`,
and `data` without the internal `status` field. Do not infer a reload from the
verb, `success=true`, or internal `status=ok` alone.

## On-demand references

| File                                | When to read                                                                          |
| ----------------------------------- | ------------------------------------------------------------------------------------- |
| `references/blocks/play-to-pico.md` | SpatialAdapter preview, PICO Emulator, Server installation, wired/wireless, Play Mode |
| `references/orchestration.md`       | Before performing any block action; when a domain reload occurs                       |
| `references/blocks/xr-origin.md`    | When creating / setting up XR Origin                                                  |
| `references/blocks/vst.md`          | When enabling / disabling VST / passthrough                                           |
| `references/blocks/controller.md`   | When adding / removing controller models                                              |
| `references/blocks/locomotion.md`   | When enabling / configuring / disabling locomotion                                    |
| `references/blocks/spatial-mesh.md` | When enabling / disabling spatial mesh                                                |
| `references/blocks/plane.md`        | When enabling / disabling plane detection                                             |
| `references/blocks/hand.md`         | When enabling / disabling hand tracking / virtual hands                               |
| `references/blocks/grab.md`         | When enabling / disabling object grab & drag, or making an object grabbable           |

## 8. Reply style

For Play-to-PICO, report the current Server/transport preparation stage and
target device. Report `no_adb_device` directly. For
`device_selection_required`, use a user-question selection UI when available;
otherwise ask once with a numbered device list, wait for the answer, and retry
with the selected `deviceSerial`. A `pending` result means accepted and
continuing, not completed. Finish only when `stage=running`,
`connectionEstablished=true`, and
`editorPlaying=true`, or report a terminal error. Scene saving is required only
if an authorized scene edit actually occurred.

- Open with one line stating what you are about to do.
- Stream intermediate progress as a checklist (✓ / … / ✗) so device, Server,
  transport, and Play Mode preparation are visible.
- **Close with the checklist only.** Do NOT echo a post-action status
  table — the user doesn't need to see the full block matrix on every
  action; they only asked for the one thing they asked for.
- **Exception**: when the user's request IS a status query
  (e.g. "what's enabled?", "show PICO XR status"), the table IS the answer.
- For mutating flows, the last checklist line must reflect Save Scene:
  `✓ Scene saved` (or `⚠ Scene not saved — please save manually` when the
  host has no Save Scene tool).
- If an action returns `error`, STOP, relay the error, suggest the obvious next
  step, and wait. Do NOT retry blindly.
- If an action returns `skipped`, classify it by action, runtime, and workflow context:
  - **Legacy hand migration consent** — `pico_xr_hand(action=enable)` returning
    `data.legacyHandModels=true` (or a warning about legacy PICO hand models) is
    NOT a transitional recompile stage and is NOT auto-recoverable. STOP, relay
    the warning, and ask the developer whether to migrate. Only after explicit
    approval may you retry with
    `pico_xr_hand(action=enable, migrate_legacy=true)`.
    Normal orchestration obtains this consent in B.0 before shared XR Origin
    dependencies; preserve the scoped approval and model_source on every retry.
  - **Transitional first-enable recompile** — only
    `pico_xr_spatial_mesh(action=enable)`, `pico_xr_plane(action=enable)`, or
    `pico_xr_hand(action=enable)`, when `data.recompiling == true` and the
    transition key is allowlisted for the called tool. Treat a non-empty
    `data.transition` as authoritative: do not require `detail`/`warning` to
    repeat the imported item, and never replace an unknown structured key by
    parsing text. Only when `data.transition` is absent, derive the key from the
    called tool plus the exact imported package/sample/template named in
    `detail`/`warning`, not from `summary`. Run ONE bounded post-write settle loop
    before retrying the SAME action. Each distinct transition may advance once;
    the same transition repeating means no progress and must stop. Hand enable
    may expose up to three distinct dependency stages
    on either runtime (`com.unity.xr.hands`, then `HandVisualizer`, then
    `Hands Interaction Demo`) plus the `hand:PicoHandAdapterTemplates` stage when
    `model_source=pico_mesh` copies the adapter templates. The
    only valid transition keys are `spatial_mesh:SpatialMeshManager`,
    `plane:PlaneDetectionManager`, `hand:com.unity.xr.hands`,
    `hand:HandVisualizer`, `hand:Hands Interaction Demo`, and
    `hand:PicoHandAdapterTemplates`.
  - **Transitional dependency resolution** — only a package/sample dependency
    step within the current, already-authorized `enable` / `configure` flow.
    Follow the pico-unity-package-manager §4.1-§4.3 fallback, including its
    settle boundary and single retry. A read-only package query does not
    authorize an install.
  - For every other `skipped`, and whenever the same transition is still
    `skipped` after its one retry, STOP, relay the warning, suggest the next
    step, and wait.

## 9. Anti-patterns (DO NOT)

- DO NOT skip Step 0 (MCP pre-check). It costs nothing and saves the user
  a confusing failure trace.
- DO NOT start a partial call chain when Step 0 reports any `missing_tools`.
  Stop before mutation and report the exact missing tool names.
- DO NOT chain a mutating `pico_xr_package` call directly with another
  `pico_xr_*` call without the settle loop. The Editor will be reloading.
- DO NOT resolve dependencies for `disable` / `status` actions. They are
  read-only or destructive and should not auto-install packages.
- DO NOT auto-install the PICO SDK. If a Controller prefab is missing,
  ask the user — installing the PICO SDK is outside the scope of these
  MCP tools. The same applies to `model_source=pico_mesh`: if the unified
  PICO SDK or its hand source prefabs are missing, relay the error and ask.
- DO NOT mount the raw PICO `HandLeft` / `HandRight` or `PXR_Hand` prefabs.
  Only the explicit `model_source=pico_mesh` path may mount project-owned
  adapted copies under `Assets/PICOXRHandsAdapter`.
- DO NOT pass `confirm_global_skin_weights=true` without a second explicit
  developer confirmation after showing the weight warning. That action only
  changes the project-wide Quality > Skin Weights setting; it never changes
  model import settings.
- DO NOT claim PICO hand mesh tracking or visual quality without physical-device
  evidence. Static validation and `validate_mesh` are not device evidence.
- DO NOT install or toggle an XR Plug-in Management **loader/provider**
  (PICO or OpenXR) or its provider package. The active runtime is a user
  project-setup prerequisite (§3.1). If no PICO runtime is enabled, STOP and
  use the provider-missing guidance template — never auto-fix it. (The MR
  blocks DO auto-enable the OpenXR _feature_ assets — Passthrough / Spatial
  Mesh — but that is the C# layer's job, not the agent's, and only happens once
  a loader is already active.)
- DO NOT call `pico_xr_locomotion(action=configure)` without parsing the user's
  intent first. The default preset is `Default`; if the user said "all",
  pass `All`; if they said "off", they probably mean
  `pico_xr_locomotion(action=disable)`.
- DO NOT echo raw JSON to the user. Always summarise.
- DO NOT echo `pico_xr_status` data after a single-block mutating action.
  Step D is for internal verification only. The user asked for one thing —
  reply about that one thing.
- DO NOT forget Save Scene at the end of mutating flows. Without it, the
  XR Origin edits vanish on Editor reload. Use the host's built-in Save
  Scene tool (Unity MCP exposes one) — no PICO MCP tool needed for this.
- DO NOT add a `pico_xr_scene` tool. Save Scene already lives in the host
  MCP surface; duplicating it in PICO MCP would be redundant.
