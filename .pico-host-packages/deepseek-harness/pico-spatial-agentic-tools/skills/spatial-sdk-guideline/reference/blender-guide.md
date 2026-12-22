# Optional DCC Guide — Blender for PICO Spatial OS 6

> **On-Demand Appendix**: Load this guide **only** when a project uses **Blender** for offline 3D authoring, light/AO baking, decimation/LOD, spatial chunking, or procedural glTF creation alongside PICO Spatial OS 6 / Spatial Editor. It does not apply to pure Spatial Editor + asset library workflows or non-Blender pipelines.

## 1. Exporting True `Unlit` Materials (`KHR_materials_unlit` → `Type: UNLIT`)

- Wire **`ShaderNodeBackground` → `Material Output (Surface)`** instead of `Principled BSDF` for `T2`/`T3` unlit assets (sky domes, baked distant backdrops, mid-distance baked facades, emissive signage/light strips, ground void aprons).
- glTF 2.0 export automatically emits `KHR_materials_unlit`, which Spatial Editor / `spatialbundle` compiles as `Type: UNLIT` (skipping PBR IBL & directional BRDF math).

## 2. Offline Baking (Covering Spatial Editor's Lack of Native Lightmap Baking)

- When baking static lighting or AO, choose resolution from UV coverage, the nearest intended view and the project's resident texture budget. Pre-composite non-reactive surfaces where appropriate before import.
- Choose UV-island padding for the exported resolution, mip chain and compression; inspect seams at the intended distances.

## 3. Spatial Chunking, Material Batching & Shared-Texture Authoring

- Never join a multi-hundred-meter environment into a single world-spanning mesh per material (giant AABBs defeat hardware frustum culling); conversely, merge fragmented static sub-objects sharing the same material **within each asset or spatial chunk** to keep primitive/draw-call counts low.
- Partition large worlds at visibility and streaming boundaries. Group objects that load and cull together; choose export units around those lifetimes, then audit shared textures in the packaged result. Add a distant backdrop only if the camera path needs it.

## 4. Material & glTF Export Hygiene

- **Preserve the surface finish**: For large coated floors, compare a simpler roughness/normal treatment with the coated runtime variant at the same grazing view. Use Clearcoat when the visible difference justifies its measured cost; keep the source material intact.
- **No constant-value textures**: Disconnect flat roughness/metallic PNGs and use scalar `Principled BSDF` inputs instead.
- **Right-handed Y-up export**: Use `export_yup=True`, `export_apply=True`, `export_format="GLB"`.

## 5. Animated Parts, Wheel/Turret Pivots & UV Integrity

- **Apply transforms before export**: Run `bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)` on every part and joined animated mesh so exported glTF nodes have **identity rotation/scale** and runtime `TransformComponent.setQuaternion(...)` rotates on the exact expected axis.
- **2-level hierarchy for multi-axis animation**: Export rotating sub-assets (e.g., wheels, turrets) centered at origin with identity transforms, then nest `PivotNode [Y]` → `SpinNode [-X]` → `Asset` in Spatial Editor or Kotlin ECS.
- **Prevent Assimp `texCoord` loader crashes**: Run an explicit `ensure_uvs(obj)` check (creating a `UVMap` layer if missing) on **every** mesh object **before and after** `bpy.ops.object.join()` so no primitive emits malformed `texCoord` attributes.
