# XR Origin

## Dependency

- Package `com.unity.xr.interaction.toolkit`
- Sample `Starter Assets` (imported from that package)

## Cheatsheet

Standalone creation is owned by `pico-unity-buildingblocks` and executes
`pico_xr_origin(action=ensure)`. The MCP tool uses `EnsureXROrigin()` to create or
reuse the agent rig without enabling another feature. Package/sample imports only
prepare the prefab; they do not instantiate a scene object.

Before the first call, require `{pico_xr_origin, pico_xr_status}`. Call the read-only
`pico_xr_status()` snapshot. When `data.xr_origin.installed=false`, require
`pico_xr_package` before preparing XRI and Starter Assets. Stop before mutation if
any required tool is missing. For an existing Origin, call ensure directly.

The ensure response contains `data.created` (new rig versus reuse),
`data.xr_origin.installed`, `data.xr_origin.instanceId`, `data.xr_origin.name`,
and `data.camera.single`. A missing prefab returns an error. A repeated ensure
reuses the same rig and may repair tracking, manager, or camera state, so save the
scene after verification even when `data.created=false`. The ensure itself does
not require a settle loop; package/sample changes use the shared post-write loop.

## Notes — PXR_Manager on every XR Origin

`EnsureXROrigin()` mounts the PICO SDK **`PXR_Manager`** component on the XR
Origin **root** GameObject (above the Main Camera) — on both the create path
and the reuse path, so pre-existing rigs are upgraded in place. `PXR_Manager`
is the runtime event dispatcher: its `PollEvent()` fires the static
`SpatialMeshDataUpdated` / `PlaneDetectionDataUpdated` events that the Spatial
Mesh and Plane drivers subscribe to. Mounting it once here (rather than per
block) means **every** agent-generated XR Origin can drive the MR sense-data
features, not just VST/SpatialMesh/Plane.

- Reflection-resolved (`ByteDance.PICO.XR.PXR_Manager`, R3); silently skipped
  if the PICO SDK is not installed.
- Idempotent (R1): mounted only if absent.
- Non-destructive (R2): block `disable` never removes the shared
  `PXR_Manager` — only the per-block capability flag is cleared (see the VST /
  Spatial Mesh / Plane block docs).

The per-feature checkboxes shown in the `PXR_Manager` Inspector
(Video Seethrough / Spatial Mesh / Plane Detection / Hand Tracking …) are NOT
fields on the component — they are `bool` flags on the `PXR_ProjectSetting`
ScriptableObject, consumed at BUILD time by `PXR_BuildProcessor` to emit the
Android manifest `<meta-data>` + permissions. Each block turns on its own flag
on enable; without it the OS delivers no sense data even though the driver is
mounted.

## Typical pipeline — standalone XR Origin

```
pico_xr_status()                              → inspect data.xr_origin.installed
  └─ if false, require pico_xr_package before the first dependency mutation:
       pico_xr_package(action=info, packageName=com.unity.xr.interaction.toolkit)
         └─ if not installed: pico_xr_package(action=add, identifier=com.unity.xr.interaction.toolkit)
                              → settle on a reloading result
       pico_xr_package(action=list_samples, packageName=com.unity.xr.interaction.toolkit)
         └─ if Starter Assets not imported:
              pico_xr_package(action=import_sample, packageName=com.unity.xr.interaction.toolkit,
                               sampleName="Starter Assets")
              → settle on a reloading result
pico_xr_origin(action=ensure)                  → created or reused agent Origin
pico_xr_status()                              → data.xr_origin.installed=true
                                               data.camera.single=true
Save Scene                                   → persist creation or repairs
```

Stop and relay an ensure error; do not claim creation from a successful sample
import. A pure Origin status request uses `pico_xr_status()` only and does not
create objects, import dependencies, or save the scene.

## Notes — single-active-camera invariant

The agent XR Origin ships its own Main Camera. A scene with more than one
active camera produces a multi-camera render conflict (most visibly it breaks
VST passthrough). So `EnsureXROrigin()` — which runs on **every** block
enable/configure, not just first creation — collapses the scene to a single
active camera:

- Every _other_ enabled scene camera has `Camera.enabled` set to `false`
  (and its paired `AudioListener` disabled). Cameras belonging to the agent
  XR Origin subtree are never touched.
- This is **non-destructive** (R2): foreign camera GameObjects are never
  `SetActive(false)`-ed or destroyed — only the `Camera` component is
  switched off, so it stops rendering but the object graph is intact.
- It is **reversible** (R5): every flip is `Undo`-recorded (Ctrl+Z restores
  it), and the MCP layer tracks exactly which cameras it disabled so
  `PICO MCP > Camera > Restore Foreign Cameras` re-enables only those —
  never a camera the user disabled themselves.
- It is **idempotent** (R1): cameras already off are skipped.

Observability: `pico_xr_status` returns `data.camera`:

| field             | meaning                                              |
| ----------------- | ---------------------------------------------------- |
| `activeCameras`   | cameras currently active-and-enabled (should be `1`) |
| `managedDisabled` | foreign cameras the MCP layer is holding disabled    |
| `single`          | `true` when exactly one active camera remains        |

Note: `disable`-ing a block (e.g. `pico_xr_vst(action=disable)`) does **not**
auto-restore foreign cameras — as long as the agent XR Origin and its Main
Camera remain in the scene, the invariant must still hold. Restore is an
explicit user action (menu item or Ctrl+Z).
