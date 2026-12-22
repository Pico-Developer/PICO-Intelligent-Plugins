# Kotlin Spatial Performance Budget Profile

## What this covers

- Seven-step budget procedure, evidence discipline, and `<project-root>/docs/performance/app-budget.md` persistence.
- Android/Kotlin Spatial SDK costs, space modes, workload reference samples (Full Space `1–9`, Shared Space `1`), coupling, and lifecycle checks.
- Conditional routing to 3D scene budgeting, visual rendering, and Blender appendices.

Read `<project-root>/docs/performance/app-budget.md` when present. Verify version-sensitive capabilities against the project's actual SDK, and never save application files inside installed plugin resources.

Treat performance as a design constraint from planning onward.

## Core budget principles

- **Device spec ≠ app allocation**: A hardware specification describes the whole device, not the application's sustainable share. Record actual device, OS/SDK, runtime mode, rendering settings, observed state, and test conditions before applying evidence.
- **Concurrent work, not independent maxima**: Account for visible content, material/effect passes, animation, UI updates, physics, loading, and temporary resource overlap together. Independent maximum recommendations do not form a safe combined scene.
- **Memory & sustainability**: Total device RAM does not define an application memory budget — track resident resources, decode/upload peaks, old/new overlap, release ownership, and repeated lifecycle transitions separately. A short successful run does not establish sustained performance under thermal/power drift.
- **Preserve required experience**: Representation choices, concurrency limits, loading strategy, and lifecycle controls must state which visual appearance and interaction they preserve and how that will be checked.

## Budget authority across sessions

Estimates, sample values and per-asset shares of a scene budget stay advisory
when saved or reused. Treat an unsourced limit the same way. Enforce a limit
only within the scope of an explicit user requirement or verified delivery
contract. Cite that source once wherever the same limit applies.

## Seven-step budget procedure

1. **Read project inputs.** Inspect configuration, requirements/Spec, and any existing `<project-root>/docs/performance/app-budget.md`. Establish target device, OS/SDK, runtime mode, target cadence, and required effects/interaction. If no writable project root exists, return provisional constraints to the creation caller and persist only once an authorized root exists.
2. **Read references.** Use this master Profile as the baseline. Load conditional sub-profiles only when relevant: [Visual Rendering Performance](visual-rendering-performance.md) for 3D/visual or multi-asset XR work (skip for pure 2D/logic plans), and [Blender Guide](blender-guide.md) only when Blender is selected. Record any missing resources or unknown costs.
3. **Inventory concurrent work.** Cover normal operation, combined peaks, and loading/transitions across static content, dynamic updates, effects, and resource working sets while retaining essential visual and interaction needs.
4. **Form project constraints.** For each relevant dimension, state an actionable control, counting scope, evidence/source, provisional headroom, unknowns, and validation method tied to the preserved experience. For multi-asset 3D/XR scenes (from Spatial Editor, asset libraries, AI 3D, or external DCCs), apply Section 0 of [Visual Rendering Performance](visual-rendering-performance.md) to set a concurrent scene pool, rank assets (`T0`–`T3`), split quotas across geometry/textures, baked vs runtime lighting/IBL, and particles/transparency, and review allocations before authoring or importing content.
5. **Save or reuse the budget.** Apply [budget authority across sessions](#budget-authority-across-sessions) when creating, revising or reusing `<project-root>/docs/performance/app-budget.md`. Explain material changes to the budget. For multi-asset 3D/XR projects, satisfy the 5-section Required Output Contract in [Visual Rendering Performance](visual-rendering-performance.md) rather than recording post-hoc metrics alone. Read-only work returns constraints and an explicit unsaved status.
6. **Save recovery guidance.** Keep a short rule in the application's `AGENTS.md` (outside CLI-managed plugin-reference blocks): read `<project-root>/docs/performance/app-budget.md` before related planning, design, implementation, and review, and after session recovery; revise it when targets, requirements, concurrent load, or evidence change. In read-only work, report that this rule was not saved.
7. **Hand back and check execution.** Reference the budget in the caller's current Plan/handoff, noting adopted constraints, preserved experience, any unmet contract sections, pending checks, reference paths read, saved/unsaved status, and recovery-rule status. Reuse the caller's Plan rather than creating a separate Performance Plan.

Return to the original development/design/review caller and its current execution path. Budget preparation confirms planning readiness, not performance or visual acceptance, and does not independently start capture, diagnosis, SDK migration, or product tradeoffs.

## Space modes and attribution

- Shared Space (Planar/Volumetric) coexists with other content and the shared
  SpatialRuntime. App CPU, shared renderer work, and system/compositor work have
  different owners; shared counters alone cannot be fully attributed to this app.
- Full Space (Stage) changes the content and rendering scope, but does not make
  all device resources available to the app. A WindowContainer can also coexist
  with Stage; inspect actual containers rather than classify by template alone.
- Target cadence comes from the project and actual device. For 90 Hz the interval
  is about 11.11 ms. Check CPU critical path and GPU deadlines separately; ECS,
  Compose, animation, loading, and physics may contend without being serial.
- Count runtime-visible content and concurrent work in the relevant state.
  Asset triangle/primitive totals are not runtime draw-call measurements. Record
  whether a statistic covers app-owned content, the shared runtime, or the system.

## Workload Reference Samples

Use these **scene-level static inventories** for early design and asset intake.
Within the same space mode, compare the mix of geometry, materials, lighting and
animation. An interior with many actors can have fewer triangles but more
primitive instances than a detailed static interior.

Use a sample as a starting point for the whole workload. Its values are advisory
and cannot establish per-asset limits or guarantee 90 FPS. Avoid combining
maxima across dimensions or samples. Calibrate on the target device under
representative load.

If no sample closely matches, estimate from the project's planned scene and
record assumptions and headroom. A larger static inventory alone does not
justify reducing detail or rejecting an asset.

### Counting and evidence conventions

Choose one representative state of a complete scene or concurrently enabled
region. Include the environment, dynamic objects and effects present together.
Exclude disabled replacements, inactive pool entries and mutually exclusive
states. Track loading overlap and resident memory separately.

- **Triangles and Primitives** count each enabled model instance, including GPU-instanced copies, before frustum or occlusion culling. Use the authored mesh (LOD0 by default) and note any other choice. Count each non-empty mesh primitive once per instance. Do not multiply by eye or render pass. `~` marks rounding or estimation.
- **Materials** count unique bound material keys across that same set. Count shared bindings once and distinct material instances separately. Verify graph surface outputs for Unlit and PBR, identify other material types and record blending separately.
- **Real-time lights** count enabled, nonzero app lights by type. The listed lights are shadowless. Exclude baked lighting.
- **IBL configuration** counts unique app cubemaps by per-face resolution. Multiple sources can share a map. Track sources and per-surface sampling separately.
- **Evidence** distinguishes audited counts, estimates and device measurements. Record the state, exclusions and any estimates. Keep unknowns explicit. Track generated particles separately from model geometry and distinguish configured capacity from live counts.

For a project budget, estimate co-visible geometry separately for the busiest
representative view. Compare only like counting scopes. Runtime triangle and
Draw Call counters depend on culling, instancing, batching, stereo and passes.
Avoid fixed conversion factors or direct comparisons between raw counters and
the tables. Record device, OS/SDK, build, view, sampling window and app versus
SpatialRuntime (SPR) attribution when calibrating. Keep project identifiers and
detailed evidence in the source records.

### Full Space (Stage)

|   # | Scene type                                  | Triangles | Primitives | Materials                         | Real-time lights     | IBL configuration       |
| --: | ------------------------------------------- | --------: | ---------: | --------------------------------- | -------------------- | ----------------------- |
|   1 | Indoor                                      |     ~341k |         52 | 31 (13 Unlit + 18 PBR)            | 2 spotlights         | 1 × 128×128             |
|   2 | Indoor                                      |      ~44k |        137 | 62 (23 Unlit + 39 PBR)            | 2 spotlights         | 4 × 128×128             |
|   3 | Indoor                                      |     ~106k |        139 | 53 (15 Unlit + 38 PBR)            | 0                    | 3 × 128×128 + 1 × 64×64 |
|   4 | Indoor                                      |      ~68k |        135 | 43 (15 Unlit + 28 PBR)            | 1 spotlight          | 5 × 128×128             |
|   5 | Large outdoor scene                         |     ~208k |        144 | 54 (22 Unlit + 32 PBR)            | 0                    | 2 × 128×128             |
|   6 | Close-up interaction with complex materials |     ~457k |         28 | 20 (16 Unlit + 3 PBR + 1 Portal)  | 0                    | 2 × 256×256             |
|   7 | Large scene display                         |     ~589k |         45 | 37 (24 Unlit + 12 PBR + 1 Portal) | 0                    | 2 × 256×256             |
|   8 | Unlit ceiling test                          |     ~800k |        100 | 100 Unlit                         | 0                    | 0                       |
|   9 | Medium outdoor scene                        |      ~33k |        102 | 40 (21 Unlit + 19 PBR)            | 2 directional lights | 2 × 128×128             |

- **1–5** include the environment, hand models and held objects. Sample 1 emphasizes static detail. Samples 2–5 include 13, 16, 22 and 10 animated actors respectively, with transient effects inactive and wearable lights off. Geometry is rounded across representative poses. Sample 5 uses baked sunlight. Batch static parts by section and material, and consider `MeshInstancesResource` for repeated props.
- **6–7** cover two distinct stages sharing the same two IBL maps. Sample 6 includes the surrounding environment and an active interaction effect. Sample 7 covers one expanded scene with animated characters after the earlier interaction ends. Check projected coverage, transparent overlap, live particles and effective Ground Shadow participation separately. Neither stage has sustained 90 FPS validation for the selected state.
- **8** isolates opaque, untextured Unlit geometry with one distinct material per primitive and no lights, IBL, particles, HUD or gameplay. On one headset, app and SPR samples read 90 FPS in separate three- and five-minute runs. The 100 primitives are a static count. Runtime Draw Calls were not measured. Apply this comparison only to similarly simple Full Space workloads and budget separately for additional rendering and application work.
- **9** includes persistent scenery, three of eight sectors enabled together, a vehicle with four wheel instances, a moving train and the sky. The selected state has the most triangles among the valid sector combinations. The two-light configuration lacks matching device validation.

Compact six-face `R11F_G11F_B10F` cubemaps with full mip chains use about
`0.50 MiB/map` at `128×128` and `2.00 MiB/map` at `256×256`. Account for them
separately from ASTC textures.

### Shared Space (Planar/Volumetric)

|   # | Scene type          | Triangles | Primitives | Materials                                | Real-time lights | IBL configuration |
| --: | ------------------- | --------: | ---------: | ---------------------------------------- | ---------------- | ----------------- |
|   1 | Large-scale diorama |     ~237k |       ~707 | 68 (33 Unlit + 32 PBR + 3 VideoMaterial) | 0                | 1 × 128×128       |

The single Volumetric sample covers a complete nighttime city with baked
lighting, instanced traffic, three video streams and a control panel. The
200 vehicles and 15 rail cars contribute 645 primitive instances even with
GPU instancing. Two SDK-generated video planes contribute an estimated four
triangles and two primitives. The totals exclude the alternate daytime state
and system-owned resources.

Near and far views of this same scene each ran close to 90 FPS in short
device checks. Sustained app and SPR performance remains unverified. Check
screen coverage, video and UI updates, and coexistence with other windows
under the project's actual viewing conditions.

### Texture and skinning guidance

The legacy planning figures below have no versioned SDK, format or importer limit cited here. Keep them as historical references only. Before enforcing a compatibility limit, identify the target version, asset path and authoritative contract or reproduce the restriction with that importer. Otherwise size textures and rigs from the intended view, deformation quality, concurrent animations and device cost; these figures alone do not justify resizing textures, pruning bones or rejecting an asset.

| Historical planning reference | Texture dimension | Bones per skinned mesh | Weights per vertex | Skinned meshes |
| --------------- | --------------------: | ---------------------: | -----------------: | -------------: |
| Full Space      |                 ≤4096 |                   ≤120 |                  4 |            ≤15 |
| Shared Space    |      ≤2048 (ASTC 6×6) |                    ≤72 |                  4 |            ≤15 |

| Dimension                      | Conditions and counting scope to establish before adopting a value                                                                                                                            |
| ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Geometry & materials           | Concurrent visible geometry, primitives and unique materials with their declared planning/static scope; shading model (PBR vs Unlit), instancing, transparency, shadows and viewport coverage |
| Runtime triangles / Draw Calls | On-device frame/pass counts with app vs SPR attribution, view and window; raw SPR counters can expand over static counts due to stereo/multi-pass and are diagnostic/regression telemetry     |
| App CPU / ECS submission       | Per-frame updates, queries, allocations, video/UI submission, and physics work; static scene nodes have near-zero cost compared to actively simulated nodes                                   |
| Textures                       | Dimensions are per texture, not total memory; format, mipmaps, resident set, decode/upload peaks and reuse determine memory pressure                                                          |
| Skinning                       | Concurrent animated meshes, bones and influences per vertex, animation complexity and visibility                                                                                              |

Do not combine all rows at their maxima into a presumed safe scene.

## Representative combined workloads

These are planning cases, not new numeric limits:

| Case                                          | Costs and coupling                                                                                                   | Project checks                                                                                                   |
| --------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Shared model viewer with SpatialUI controls   | Model materials, panel overlap/transparency, Compose updates, and shared rendering contend in the same view          | Compare normal interaction with rotation/selection peaks; separate app CPU from shared renderer counters         |
| Stage with repeated props and animated actors | Visible geometry and material passes combine with skinning, light/shadow passes and per-frame ECS/physics            | Compare a representative busy view with peak actor/effect activity; inspect CPU critical path and GPU evidence   |
| Model/bundle replacement or space transition  | Temporary old/new resource overlap, decode/upload, entity creation and release can cause CPU stalls and memory peaks | Check transition latency, resource residency after repeated cycles, main-thread waits and return to steady state |

## Capabilities and lifecycle

- Verify selected container and SDK support before promising effects or interaction.
  Opening Stage enters Full Space; do not budget a Full Space-only capability as
  freely available in Shared Space.
- Check light type and shadow support, material opacity, parent opacity and
  transparent sorting together. Consult the bundled materials/lighting reference
  for API details; do not infer capability from a light-count recommendation.
- Scope physics worlds and queries to the actual scene. Bound concurrent bodies,
  collision checks, allocations, and per-frame work by the required behavior.
- Load models/bundles away from the main thread (`Dispatchers.IO`), attach at the appropriate
  initialization point, and release instances/resources in order (`entity.destroy(true)` before
  `bundle.close()`). Give persisted resources (`toGlobal()`) an explicit release owner and point.
- Check repeated open/close, load/unload, and space-transition cycles, not just
  first launch. Retained resources and temporary overlap affect later budgets.

## Visual quality, lighting, reflections & 90 FPS rendering (Conditional 3D Sub-Profile)

- **Skip for pure 2D / logic-only plans**: If the task only involves 2D SpatialUI panels, window
  lifecycle, data logic, or physics without 3D visual/rendering changes, stay in this master Profile
  (no need to load the 3D sub-profile).
- **Load on demand for 3D / visual plans, authoring, or GPU optimization**: Whenever planning,
  designing, implementing, or reviewing 3D scenes, lighting, shadows, reflections, PBR materials,
  particles/VFX, priority-tiered 3D asset budgets, Spatial Editor vs offline prep division of labor,
  or ASTC Spatial Bundle packaging, read
  [3D Scene Budget, Visual Quality & 90 FPS Rendering](visual-rendering-performance.md).

Prefer precomputed lighting and environment data where they preserve the required
appearance and interaction. Verify each technique against the project's actual
SDK, container and rendering path; the sub-profile does not establish SDK support
or a universal numerical budget.

## Common performance risks

The ordering below is a checklist, not a measured ranking or root-cause conclusion.

### 1) Main-thread stalls

- Blocking loads (models/textures/bundles) on main thread
- Heavy allocations inside per-frame systems
- High-frequency 2D Compose HUD recomposition/re-uploads contending with 90 Hz ECS frames

Fixes:

- Use async loading (IO/background dispatcher).
- Incremental work in systems; avoid per-frame list allocations.
- Throttle non-critical 2D Compose HUD state updates (e.g., `5–10 Hz`) instead of mutating Compose state every ECS frame.

### 2) Too many draw calls

- Many unique materials
- Many small meshes that could be instanced

Fixes:

- Use `MeshInstancesResource` for repeated geometry.
- Merge/instance props; reuse materials.

### 3) Transparency overdraw and sorting

- Stacked transparent surfaces
- Large transparent or frosted-glass 2D Compose HUD panels

Fixes:

- Reduce overlap and avoid stacking multiple translucent/frosted-glass layers; preserve `PicoTheme` / SpatialUI design-required window materials, and only switch HUD panels to opaque (`alpha = 0xFF`) when heavy 3D GPU load requires it and translucency is non-essential.
- Use draw-order grouping only when necessary.

### 4) Dynamic lights and shadows

- Many dynamic lights
- Real-time shadows

Fixes:

- Prefer baked static lighting and supported precomputed IBL as the baseline.
- Choose the project light budget from the required light types, shadow passes, affected surfaces and simultaneous effects in the target view.
- Use grounding shadows where possible.

### 5) Physics complexity

- Too many dynamic bodies
- Complex mesh colliders
- High solver iterations

Fixes:

- Prefer simple shapes.
- Reduce dynamic bodies; keep triggers cheap.
- Tune solver iterations conservatively.

### 6) ECS complexity

- Too many entities
- Unconstrained queries every frame

Fixes:

- Query by component, not by name traversal.
- Reduce entity counts for repeated details (instancing).

## Optimization checklist (copy/paste)

### Loading and memory

- [ ] Load models/bundles off the main thread.
- [ ] Explicitly `close()`/`destroy()` resources and entities.
- [ ] Avoid persisting resources (`toGlobal()`) unless you have a clear release point.

### Rendering

- [ ] Opaque first: minimize transparent materials.
- [ ] Reuse materials; reduce unique material instances.
- [ ] Use instancing for repeated meshes.
- [ ] Use LOD for far objects.

### Lighting

- [ ] Prefer static baked lighting/shadows and verify the runtime material/import path.
- [ ] Prefer precomputed global/local IBL reflections; avoid per-frame offscreen `SceneCaptureComponent` capture unless required, throttled, and measured.
- [ ] Keep dynamic lights and shadows only where required and measured.
- [ ] Check baked texture residency, lighting consistency and moving-view appearance.

### Animation

- [ ] Keep skeletal rigs within practical bone limits.
- [ ] Avoid playing many skinned animations simultaneously without profiling.

### Physics

- [ ] Prefer simple colliders.
- [ ] Keep dynamic body count low.

### ECS

- [ ] Systems do minimal work per frame.
- [ ] Queries are constrained.
- [ ] Avoid per-frame allocations.

## Evidence and validation

- Distinguish device measurements, SDK/source-derived facts, unverified guidance,
  and project-provisional allocations. Record shared test conditions once
  per measurement set (device, SDK, space mode, state, duration and counting
  scope). Flag exceptions, evidence gaps and conflicting observations. Missing
  measurements permit a provisional budget, not a measured safety claim.
- Use runtime frame cadence, app CPU critical path/thread states, GPU evidence
  when available, and memory/resource observations to validate the relevant
  dimension. A low frame rate alone does not identify the bottleneck.
- Preserve visual/functional requirements while checking busy views and repeated
  lifecycle states. Static asset audits and emulator checks establish limited
  claims; they do not prove sustained device performance.
- For capture and diagnosis use `spatial-app-performance-workflow` when required
  by the task; an initial provisional budget does not require a profiling run.
