# 3D Scene Budget, Visual Quality & 90 FPS Rendering — 3D Sub-Profile

Focused, **pipeline-agnostic** PICO Spatial OS 6 3D budgeting and rendering sub-profile under [kotlin-performance-profile.md](kotlin-performance-profile.md). Covers **the 5-section `app-budget.md` output contract (`T0`–`T3` pool, lighting/particle matrices, per-asset catalog), Spatial Editor vs offline/runtime division of labor, lighting & reflections, VR PBR material craft, ASTC Spatial Bundle packaging, spatial chunking/`Unlit`/particle overdraw governance, 3D asset intake hygiene, and stereo visual QA**.

> **Scope & Evidence Notice**: Load this sub-profile on demand (during Plan, design, implementation, or review) whenever the task involves 3D scenes, multi-asset XR budgeting, lighting, PBR materials, particles, asset intake, or GPU optimization. Pure 2D/UI/logic tasks stay in [kotlin-performance-profile.md](kotlin-performance-profile.md). Treat pre-build estimates as provisional and verify performance on the target device, rendering path and workload. Apply [budget authority across sessions](kotlin-performance-profile.md#budget-authority-across-sessions) to any claimed delivery limit.

---

## 0. 3D Scene Budget Plan & Required Output Contract

Extends Steps 3–5 and 7 of [kotlin-performance-profile.md](kotlin-performance-profile.md) for multi-asset 3D/XR scenes (whether authored in Spatial Editor, asset libraries, AI 3D generators, external DCC tools, or runtime code).

### Required Output Contract (`<project-root>/docs/performance/app-budget.md`)

When persisting a multi-asset 3D/XR project budget, include these **5 required sections** (not post-hoc FPS results alone):

1. **Concurrent Scene Pool** — Peak on-screen caps (cadence/deadline, culled active tris, compressed texture + 6-face IBL residency, separate loading/upload peak memory, runtime lights, particle/UI guardrails), plus static primitive and unique material counts and a batching/instancing plan. Track runtime Draw Calls/passes separately as on-device diagnostic and regression telemetry, not pre-build quotas.
2. **Asset Priority Tiers (`T0`–`T3`) & Zero-Sum Quota Split** — Rank assets, assign project-specific allocations and record the headroom and rationale for each pool.
3. **Lighting, Reflection & Particle Matrices** — Explicit split of bake-only vs IBL vs runtime lights/reflections, plus concurrent particle emitters, live particle caps, and transparency overdraw limits.
4. **Per-Asset & Per-Effect Catalog** — Concrete table listing each core asset/effect's ID, source/owner, tier, physical dimensions, depth band, geometry/particle budget, texture/compression estimate, shader/blend path, and culling/lifecycle rule.
5. **Toolchain Division of Labor & Three-State Evidence Tracking** — Ownership across Spatial Editor, offline prep, and runtime, keeping **Provisional Budget**, **Static Intake Audit**, and **On-Device Measurement** strictly separated.

### A. Concurrent Scene Pool

Declare the combined **peak on-screen concurrent working envelope** (visible static sectors + dynamic actors + active lights/reflections + active particles/VFX + UI + environment IBL + loading/transition overlap) before authoring or importing:

| Pool Dimension                        | Counting Scope                                                                                                | Provisional Envelope                                          | Calibration / Verification Method                         |
| ------------------------------------- | ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- | --------------------------------------------------------- |
| **Frame Deadline**                    | App CPU critical path & runtime/compositor GPU independently                                                  | Target cadence interval (e.g., `90 Hz` → `11.11 ms`)          | On-device compositor + app frame timing & trace           |
| **On-Screen Active Triangles**        | Geometry expected in the project's busiest view after culling | Estimate from co-visible assets in this view, separately from the complete static inventory | Scene/chunk audit + on-device GPU frame time |
| **Primitives, Materials & Instancing** | Non-empty primitive bindings across declared presentable model instances and deduplicated full material keys before runtime culling; use the master Profile's counting and evidence conventions (runtime SPR Draw Calls are telemetry) | Project-defined primitive/material references + batching/`MeshInstancesResource` instancing plan | Static primitive/material audit + on-device SPR Trace regression              |
| **Resident Texture & IBL VRAM**       | Hardware-compressed GPU memory incl. mipmaps, **all 6 IBL cubemap faces** (tracked separately from ASTC), particle atlases, and derived maps | Project-defined cap (packed ASTC payload ≠ runtime PSS/Graphics residency) | Binary compressed texture audit + on-device PSS/Graphics  |
| **Loading / Upload Peak Memory**      | Decode/upload spike + old/new scene overlap                                                                   | Tracked separately from steady residency                      | Transition & reload profiling                             |
| **Lighting & Reflection Budget**      | Bake-only lights separated from active runtime lights, shadow casters, and global/local IBLs                  | Static-first baseline                                         | Isolated on-device A/B comparison                         |
| **Particles & Transparency Overdraw** | Concurrent emitters, live particle count, and stereo screen-coverage of alpha-blended layers                  | Compact sprites; avoid stacked full-screen translucent sheets | On-device GPU frame time during peak VFX                  |
| **UI & Simulation Cadence**           | UI layers, translucency/overdraw, state refresh cadence, physics/audio/haptics                                | Avoid nested translucent layers; throttle non-critical UI updates | App main-thread / frame-driving thread timing             |

In the scene pool, name the reference sample, the resource figures used and why
the project's assets or viewing conditions justify keeping or changing them.
For example, the Shared Space diorama illustrates a material mix and instanced
traffic. Estimate what is visible in a close-up separately. If visibility is
unknown, name the view to check and leave its cap provisional.

### B. Priority Tiers (`T0`–`T3`) & Zero-Sum Quota Split

Rank assets by visual dominance, proximity, dwell time and interaction criticality. Assign each active tier a project target in triangles and resident bytes from the busiest representative view. Keep headroom in each pool for the project's overlapping work and uncertainty; state how much, why, and which measurement will confirm or revise it. A tier may be empty.

**Zero-sum rule:** balance each fixed pool separately, using the same unit and concurrent state. Extra triangles assigned to one tier must fit the unallocated triangle allowance or come from another tier's triangle allocation; apply the same rule separately to resident bytes. Record quota revisions in `app-budget.md`. Removing geometry while adding a light is a candidate trade-off: keep the light count and geometry changes separate, and test the frame-time impact on the target device before claiming a saving.

| Tier | Geometry allocation basis | Texture, shading and visibility |
|---|---|---|
| T0 — Focal subject or interaction | Closest intended view: preserve silhouette and interaction detail alongside co-visible assets. | Fund the detail and material response that remain visible at that distance. |
| T1 — Primary gameplay and near environment | Bound visible zones and concurrent actors; choose chunk boundaries from sightlines and independent motion. | Reuse compatible materials within a visible zone; retain surface response needed by gameplay. |
| T2 — Supporting props and landmarks | Count repeated placements and their combined screen coverage at the intended distance. | Reuse meshes and texture sets; bake or simplify shading where the result reads the same. |
| T3 — Distant backdrop and filler | Preserve the skyline, horizon continuity and recognizable silhouettes along the camera path. | Prefer a lightweight backdrop when it preserves the required lighting and coverage. |
| Headroom | Record unassigned geometry for credible peaks in the same state. | Record unassigned resident bytes for overlap; check GPU time and thermals separately. |

### C. Lighting, Reflection & Particle Matrices

| Lighting / Reflection Category                        | Authoring Owner                           | Provisional Cap                                                                                                  | Counting & Validation Scope                                                                          |
| ----------------------------------------------------- | ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| **Baked Illumination / AO / Emissive Appearance**     | Offline DCC / texture prep (pre-import)   | Unlimited bake-only lights (0 runtime light cost)                                                                | Verify UVs, color space, and zero double-counted diffuse light                                       |
| **Environment HDR IBL** | Spatial Editor / offline HDR EXR | Full Space: one Stage map if needed, with an optional local hero map. Shared Space: start with the system environment; add a local map only for objects that need it. | Count unique app-owned maps, including **all 6 faces and mip levels**; exclude the system environment from the app inventory. Record intensity separately from exposure. |
| **Runtime directional / point / spot lights** | Spatial Editor / runtime | Budget active lights and shadow passes for the view that needs them. | Record affected surfaces, contribution and on-device GPU delta. |
| **SSR / Built-In Planar Reflections / Custom RTT (`SceneCaptureComponent`)** | No built-in SSR, ray tracing, or planar-reflection component; custom RTT only via `SceneCaptureComponent` | `0` by default | Do not budget SSR or built-in planar reflections; if custom `SceneCaptureComponent` RTT is required, throttle (`MANUAL` or `captureIntervalSeconds`), cap resolution, and measure the extra render pass on-device |

| Effect | Concurrent emitters | Live particles and lifetime | Coverage and validation |
|---|---|---|---|
| Ambient rain, dust or mist | Set a target from the zones active together. | Size the live set from emission rate and the lifetime needed for the appearance. | Check projected sprite size, overlap and stereo coverage in the densest view. |
| Gameplay bursts | Count events that can coincide, including bursts still fading. | Set a peak from particles per event and overlapping lifetimes; verify retirement. | Replay peak activity at the intended distance and check frame time and readability. |
| Transparent world surfaces | Not applicable unless particle-driven. | Track visible surfaces separately. | Check depth sorting, overlapping screen area and GPU cost along the camera path. |

### D. Per-Asset & Per-Effect Catalog Template

Populate this table inside `<project-root>/docs/performance/app-budget.md` **before** authoring or importing. Keep planned and audited counts distinct. Identify any binding limits where they apply, including limits shared by several assets. Note material sharing and any batching/instancing conditions in the lifecycle cell. Deduplicate shared material keys when rolling rows up to the scene inventory.

| ID / Naming Prefix | Name                     | Source / Owner                 | Tier  | Real Size (`m`) | Depth Band (`m`) | Geometry (tris / primitives / materials) or particles | Texture / IBL Budget (Res, Packing, Est. VRAM) | Shader / Blend Path               | Culling / Lifecycle                |
| ------------------ | ------------------------ | ------------------------------ | ----- | --------------- | ---------------- | ----------------------------- | ---------------------------------------------- | --------------------------------- | ---------------------------------- |
| Focal subject | Hero | Library / DCC / Editor | T0 | Project bounds | Closest view | Target: tris / primitives / materials; audit: pending | Target and audited bytes incl. mips | Required material response | Interaction and visibility states |
| Playable zone | Environment chunk | Editor / asset prep | T1 | Zone bounds | Near–mid | Target and audited counts per co-visible chunk | Shared and unique texture bytes | Chosen shading model | Culling and batching boundaries |
| Burst | Gameplay effect | Particle system | VFX | Emitter bounds | Active range | Target emitters / live particles; observed peak | Atlas footprint | Blend and coverage | Trigger, lifetime and retirement |
| Backdrop (if needed) | Horizon | Library / asset prep | T3 | Outer bounds | Far | Target and audited counts for the required silhouette | Project texture target and audited bytes | Chosen backdrop material | Visibility along the camera path |

---

## 1. PICO Spatial OS 6 Toolchain Division of Labor & Execution Routing

Assign each 3D production stage to the tool that owns that capability when that pipeline is selected (follow `AGENTS.md`'s **Spatial Editor Activation** rules — do not bypass the `spatial-editor` skill or force Spatial Editor on pure Kotlin/code-owned scenes):

| Stage / Responsibility                                                                      | Recommended Owner                                                                 | Why / Current Capability Boundary                                                                                                                                                                                                                     |
| ------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Scene Layout, Assembly & Viewport Preview**                                               | **Spatial Editor**                                                                | Interactive 3D placement, hierarchy authoring, asset library/AI 3D intake (`search_3d_assets`, `generate_3d_model`, `import_assets`), and live viewport visual verification                                                                           |
| **Shader Graph, Material Tuning & Environment HDRI**                                        | **Spatial Editor**                                                                | Native material presets/Shader Graph (`apply_material_preset`, `validate_material_usda`, `set_environment_hdri`) aligned with Spatial Runtime shaders                                                                                                 |
| **Native Particle Systems & VFX Authoring**                                                 | **Spatial Editor**                                                                | Built-in particle templates, parameter tuning, and playback preview (`list_particle_templates`, `create_particle_component`, `start_particle_workflow`)                                                                                               |
| **Spatial Bundle Packaging & Hardware ASTC Compression**                                    | **Spatial Editor (`pack_project` / `pack_editor_bundle`)** or SDK `spatialbundle` | Recommended production packaging step (when shipping textured 3D assets) for ASTC texture compression, mipmap generation, precomputed batching, and unused-resource pruning                                                                          |
| **Offline Light / AO Baking & Baked `Unlit` Appearance Textures**                           | **Offline DCC / Texture Prep (Pre-Import)**                                       | **Current Spatial Editor does NOT support offline lightmap baking.** Bake static lighting/AO (or pre-composited static illumination/emissive maps on `Unlit` surfaces) offline before importing into Spatial Editor, or rely on HDR IBL + minimal runtime lights |
| **Heavy Retopology, Decimation, Procedural Geometry, Spatial Chunking & Atlas/ORM Packing** | **Offline DCC / Asset Prep (Pre-Import)**                                         | Choose preparation steps that fit the asset pipeline and protect source files from unintended edits. Merge compatible sub-meshes, partition large worlds into compact chunks, and normalize UVs and animated root transforms on the runtime assets. |
| **Runtime Culling, Physics, Audio, Haptics, Lifecycle & Telemetry**                         | **Kotlin Spatial SDK Runtime**                                                    | Async `AssetBundle` loading/disposal (see [kotlin-performance-profile.md](kotlin-performance-profile.md)), dynamic sector culling (`ModelComponent.isVisible`), gameplay simulation, and on-device budget calibration via `pico-cli perf live run` |

### Layer-3 Execution Routing (On-Demand)

- **Spatial Editor workflow**: Route concrete Editor MCP operations (scene layout, asset import, Shader Graph, native particles, `pack_project`) to the built-in **`spatial-editor`** skill. Before placement, review the `T0`–`T3` catalog in `<project-root>/docs/performance/app-budget.md` under the intake rules in Section 6.
- **External DCC (Blender) workflow**: Load the optional guide [blender-guide.md](blender-guide.md) **only** when the project uses Blender for offline authoring, baking, decimation/LOD, spatial chunking, or glTF creation.

---

## 2. Lighting & Reflections (Static-First + Controlled Dynamic Specular)

Prefer precomputed lighting and environment data where they preserve the required appearance and interaction. Verify each technique on the target rendering path and device.

### Lighting Principles

- **Static-first baseline**: Bake illumination, static shadows, and occlusion for fixed surfaces where practical (offline before import when targeting Spatial Editor). Choose direct light, indirect light, and emissive fill to preserve intended contrast and readability.
- **Document baked vs runtime contributions**: Record which lighting contributions are baked and which are evaluated at runtime; avoid counting the same diffuse light twice. Document whether the runtime uses a native lightmap, combines a light texture with the base material in a shader, or displays a baked appearance texture on an `Unlit` surface. Verify material inputs and UVs after export and import.
- **No static fake emissive for view-dependent reflections**: Avoid painting fixed specular streaks into an `emissive` map on large glossy/wet surfaces when the camera rotates or moves past the surface — baked streaks appear frozen when a live reflection is required (a baked sheen is acceptable only when a fixed sheen meets the visual need).
- **Budget active runtime lights by contribution**: Start with baked lighting and the applicable environment IBL. Add runtime lights or shadows where the required moving highlights, contrast or interaction justify them; record the affected surfaces and compare the target view on-device.
  - *Optional grazing specular technique*: On large glossy/wet floors, aiming a single shadowless world-space directional light at a low grazing pitch lowers diffuse `N·L` on horizontal floors while emphasizing view-dependent Fresnel GGX highlights as the viewer moves. Because a low pitch produces high `N·L` on **vertical walls facing the light**, control wall washout via azimuth, restrained intensity, darker wall albedo, or `Unlit`/baked distant facades rather than assuming low pitch reduces wall `N·L`.
- **Exclude moving objects from static shadow bakes**: Use a grounded contact-shadow approximation where it gives enough grounding, or retain dynamic shadows only when interaction requires them and the GPU cost is measured.
- **Hero vs Environment Exposure Isolation**: When a `T0` hero subject (e.g., high-contrast metallic product, dark glossy focal object) needs crisp studio reflections while the surrounding environment must remain balanced:
  - **Full Space (Stage):** use `StageEnvironmentLightingComponent` if the app supplies a global environment map. **Shared Space (Planar/Volumetric):** keep the system environment as the baseline; the Stage component is inactive.
  - In either mode, if the subject needs its own reflections, use a local `ImageBasedLightComponent` source and bind its `ImageBasedLightReceiverComponent` to the subject. Adjust the environment contribution with `EnvironmentLightingSettingsComponent` while checking the subject against its surroundings.
- **Bake invalidation**: When a light, occluder, receiving surface, or lightmap UV changes, identify dependent baked assets, rebake affected assets, and compare from identical viewpoints (including the former location of a moved or removed object).

### Reflections Principles

- **Precomputed HDR environment maps (IBL) are the primary reflection path**: Use precomputed equirectangular HDR OpenEXR environment maps (`StageEnvironmentLightingComponent` for global **Full Space / Stage** reflections, plus optional static local `ImageBasedLightComponent` + `ImageBasedLightReceiverComponent` for `T0` heroes). **In Shared Space (Volumetric/Planar)**, `StageEnvironmentLightingComponent` is inactive — use local `ImageBasedLightComponent` + `ImageBasedLightReceiverComponent` paired with `EnvironmentLightingSettingsComponent` to balance custom local reflections against the system environment IBL. Track unique IBL cubemaps (`128²` 6-face `R11F_G11F_B10F` ≈ `0.50 MiB`; `256²` ≈ `2.00 MiB`), IBL source entities, and per-surface sampling separately from ASTC texture payloads. Rotating or switching precomputed maps reuses environment data without extra render passes.
- **No built-in SSR, ray tracing, planar-reflection, or auto-probe component in SDK 6.2.8**: Do not plan or promise screen-space reflections (SSR), ray-traced reflections, or one-click built-in planar reflection / automatic spatial probe components. If a mirror or dynamic view truly requires custom offscreen render-to-texture via `SceneCaptureComponent` + `RenderTexture`, treat it as an extra full render pass (`0` by default), throttle capture (`SceneCaptureMode.MANUAL` or bounded `captureIntervalSeconds` rather than every frame), keep render-target resolution minimal, and validate GPU and stereo cost on-device.
- **Inspect visible emitter vs bounce independently**: Check the visible emitter (e.g., lamp lens), the light reaching nearby surfaces (e.g., adjacent wall), and any bloom independently at the intended viewing exposure.
- **Validate moving reflections**: Move sideways and turn through the project's viewing path. Check that highlights move as intended and nearby reflected objects align; record limitations of the selected IBL map.

---

## 3. VR Grazing-Angle & Large-Surface PBR Craft

Large horizontal surfaces (floors, plazas, tabletops, water, stone, wet pavement) occupy a large fraction of both stereo eyes at steep grazing angles and are frequent sources of grazing Fresnel artifacts and fragment cost.

- **Avoid `Clearcoat` on full-screen floors unless A/B justified**: Dual-lobe Clearcoat BRDF adds extra per-fragment specular evaluation over large stereo ground coverage and can blow out grazing-angle Fresnel into milky whitewash. Prefer reserving Clearcoat for compact `T0` hero subjects (e.g., glossy product casing, glass canopy) and measure any large-surface Clearcoat cost via isolated on-device A/B comparison before adopting it.
- **Preserve material identity**: Use dielectric inputs for stone, water or painted surfaces and metallic inputs where metal is exposed. Judge reflections at the intended grazing angle; surface area alone does not determine metallicity.
- **Use roughness + normal contrast instead of extra shader lobes**: Express matte vs glossy/wet variation through roughness and normal maps rather than stacking Clearcoat or fake static emissive; when deriving normal maps from photos or AI textures, use a small high-pass blur radius so medium-frequency blobs do not leak into the normal map.
  - For wet dielectric surfaces, distinguish smooth puddles, damp edges and rough dry areas using roughness and normal variation. Tune against material references at the intended angle and exposure.
- **Preserve visual anchors & readability**: Keep gameplay obstacles, spatial boundaries, and contact points readable under grazing reflections, using subtle contact-shadow grounding along bases/edges where helpful.

---

## 4. Spatial Bundle Packaging & Hardware ASTC Compression

Before importing library/AI assets or authoring new meshes, establish the project's **Concurrent Scene Pool → Priority Tiers (`T0`–`T3`) → Combined Asset, Lighting & Particle Quotas** following Section 0 above.

- **Avoid shipping raw `.glb`/`.usdz` with uncompressed PNGs on hardware**: Uncompressed RGBA8888 textures with mipmaps consume `4 bytes/texel` (~`5.33 MB` for one `1024²` texture + mips; ~`21.33 MB` for `2048²`), inflating GPU residency, load memory peaks, and sampling bandwidth compared to hardware ASTC (~`1 byte/texel` for ASTC 4×4, ~`1.33 MB` at `1024²` with mips — a 4× per-texture reduction before deduplication).
  - **Before ASTC packaging**: Budget the decoded format (for RGBA8888, `4 bytes/texel` plus mips), unique resident textures and overlapping uploads. Adjust resolution or loading if the working set exceeds the project's memory allocation; report ASTC estimates separately from current residency.
- **Pack via Spatial Bundle (Spatial Editor or SDK CLI)**:
  - **Spatial Editor pipeline**: Use the Editor's project packing workflow (`pack_project` / `pack_editor_bundle`) with hardware texture compression enabled.
  - **Standalone CLI pipeline** (Windows PowerShell shown; use `spatialbundle` on macOS/Linux):
    ```powershell
    spatialbundle.exe pack `
      -s <staging_dir> `
      -o <out_dir>\<app>.bundle `
      --formats glb `
      --override-output `
      --compress-textures `
      --discard-unused-resources
    ```
    - `--compress-textures` is a boolean flag (no trailing value) generating hardware **ASTC** + mipmaps + precomputed batching in a Zstd container.
    - **Keep `BundleCache` out of APK assets**: Output to a staging directory outside `app/src/main/assets/` and copy **only** `<name>.bundle` into `app/src/main/assets/Bundle/`.
- **Runtime async loading & disposal**: Follow the main-thread async loading (`Dispatchers.IO`) and teardown ordering (`entity.destroy(true)` before `bundle.close()`) in [kotlin-performance-profile.md](kotlin-performance-profile.md). Repeated `bundle.loadModelSuspend(...)` calls for the same asset reuse cached GPU mesh/texture resources.
- **Binary ASTC & deduplication audit (whenever packaging a `.bundle`)**:
  - Run `spatialbundle.exe info -i <name>.bundle` (or inspect bundle archive entries) to confirm model names, material types (`UNLIT` vs `PHYSICALLY_BASED`), and zero unintended texture duplication across files.
  - Verify `*.texture_raw.data` uncompressed byte sizes match expected ASTC+mipmap footprints (e.g., `1024²` ASTC 4×4 + mips ≈ `1.33 MB`; `512²` ≈ `341 KB`). Never infer ASTC compression from ZIP/APK disk size alone.
- **Grade texture & IBL sizes to Priority Tier & screen density**:
  - Allocate texture budgets by tier (`T0` hero vs `T1` core env vs `T2` mid atlas vs `T3` backdrop), use ORM/channel packing and multi-item atlases where supported, and avoid constant-value textures (use scalar material parameters).
  - Choose HDR source resolution, encoding and generated cubemap face size from the smallest reflection detail needed in the target view. Set `ImageBasedLightingGenerationOption.desiredCubemapFaceSize` accordingly; audit six faces and mips, then check initialization cost and appearance.

---

## 5. Spatial Chunking, Material Batching, Unlit Fast-Path & Overdraw Governance

- **Balance spatial partitioning against intra-chunk material batching**:
  - **Partition large worlds by visibility**: Choose rooms, sectors or sightline boundaries that let the renderer cull unseen content without fragmenting co-visible surfaces. Test transitions for popping; add a lightweight far backdrop if horizon continuity requires it.
  - **Merge compatible static sub-meshes within an asset or visible chunk** when they share a material and culling scope. Keep independently animated parts separate. Check the resulting primitive count against the project's static inventory; measure actual submissions on-device.
- **Selective `Unlit` fast-path for non-reactive `T2`/`T3` assets (`KHR_materials_unlit` / Unlit Shader → `Type: UNLIT`)**:
  - Author or convert `T2`/`T3` non-reactive assets to true `Unlit` materials (verified as `Type: UNLIT` in the packed `.bundle`) so they skip PBR IBL and directional BRDF evaluation.
  - Prime candidates: distant backdrops/skylines, mid-distance baked-appearance facades, emissive signage/light strips, flat guide overlays, sky domes, and ground void aprons.
  - Treat any required dynamic light or normal-map response on an `Unlit` surface as a separate feature to implement and verify.
- **Avoid unnecessary hidden-surface PBR overdraw**:
  - Remove redundant overlapping floor surfaces where possible. If a gap filler is needed, choose the simplest geometry and shading that cover the gap from the intended camera path.
- **Inspect repetitive close-up geometry**: Check which repeated parts affect the silhouette or interaction detail at the closest intended view. When simplifying geometry, start with detail that is imperceptible at the intended viewing distance.
- **Particles, VFX & Transparent Overdraw Governance**:
  - Author native particle effects in **Spatial Editor** (`list_particle_templates`, `create_particle_component`, `set_particle_parameters`) within explicit budgets for **concurrent emitters**, **max live particles**, and **stereo screen-coverage**.
  - Choose sprite size, atlas resolution and blend mode from the intended appearance and screen coverage. Check stereo overlap, any shadow cost, measured live peaks versus configured capacity, and retirement after repeated bursts.

---

## 6. Pipeline-Agnostic 3D Asset Intake & Hierarchy Hygiene

Applies to assets coming from **Spatial Editor, existing `.glb`/`.usdz` libraries, AI 3D generators, or any external DCC**:

- **Review the allocation**: Compare geometry, materials, textures and expected reuse with the scene budget. A provisional overage calls for review. Keep automated checks advisory for such targets and never reduce quality solely to meet them. Consider reallocating budget across co-visible assets.
- **Preserve asset fidelity**: Protect user-provided sources from unintended destructive changes. Prefer reversible edits where practical. Choose a technique that fits the pipeline, such as changing generation parameters, simplifying a mesh or using distance-based LODs.
- **Validate the intended outcome**: Preserve the appearance and interactions the project requires. For visually important changes, a matched view can reveal lost silhouette or surface detail. Check the relevant outcome, such as packaged size, memory use or loading time. For frame-time claims, compare the same workload on the target device.
- **Bake/normalize transforms on animated or rotating sub-nodes**: Any unapplied non-identity local rotation/scale baked into a mesh node will be overwritten when runtime ECS calls `TransformComponent.setQuaternion(...)`, causing wrong spin/pivot axes. Verify identity local transforms on animated asset roots in the exported glTF/USD before runtime animation.
- **Use a 2-level hierarchy for combined multi-axis rotation**: Separate independent rotation axes into nested parent→child nodes (e.g., `ParentAxisNode [yaw/aim]` → `ChildAxisNode [pitch/spin]` → `IdentityMeshAsset`) to avoid Euler gimbal coupling.
- **Validate UV attributes on every textured/merged mesh**: Merging a UV-less sub-mesh into a textured mesh can emit malformed `texCoord` attributes that fail runtime loaders (`Member "texCoord" was not of type "uint"`). Ensure every primitive of a textured mesh carries valid UVs after merging or decimation.

---

## 7. 3D Budget Accounting, Stereo Visual QA & Hardware Validation

- **Full 3D resource & memory accounting**:
  - Count bake-only lights separately from active runtime lights. For dynamic lighting and reflection work, record its purpose, affected objects or surfaces, update policy, and measured cost; mark missing measurements and state how to obtain them.
  - Audit light coverage and overlap, shadow work, material passes, texture sampling, and overdraw.
  - Include **all environment-map faces (6 cubemap faces), mip levels, particle atlases, and derived maps** in texture memory estimates. Measure **runtime memory residency** and **peak memory during loading and upload** separately.
- **Exposure, color space, texture quality & stereo consistency checks**:
  - Record **environment-light intensity**, **directional light intensity**, and **camera exposure** separately so a change in one can be traced independently.
  - Check **runtime color space (sRGB vs linear)**, **UV seams**, **texel density**, **mipmaps**, and **compression quality**.
  - Inspect corners and near-to-far transitions while moving, and **check both eyes for stereo rendering consistency** (no eye mismatch, clipping, crushed blacks, grazing washout, frozen reflections, or sector popping).
- **When measuring runtime performance on hardware**:
  - Assess visual quality and performance separately under matched device, refresh rate, view and workload. Record warmup and steady measurement windows and measure loading separately; avoid concurrent screenshot capture. For tabletop scenes, distinguish enlarging content at fixed distance from physically approaching it. On PICO Space Pro, compare material variants at the same distance and near-view translucency/vergence state.
  - Use `pico-cli perf live run` for structured on-device budget calibration — verify **both `SPR FPS` and `App FPS` (plus App CPU / ECS submission)** alongside GPU usage, **GPU clock headroom**, temperature, and jank summary, with space mode (`Full` vs `Shared`) and active light/zone/emitter counts (90 SPR FPS can still mask App-side dips, and 90 FPS pinned at maximum GPU clock has far less thermal margin than 90 FPS with clock headroom); if deeper bottleneck or frame-level diagnosis is needed, route to the `spatial-app-performance-workflow` skill.
  - **Keep estimates, documented support, runtime verification, and device measurements distinct.**
