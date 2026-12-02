# MeshSpec v1 and helper interface

MeshSpec is private input to this Skill, not the public asset request. The asset
Agent constructs it from the user's goal; the parent workflow consumes files.

## Commands

- `python3 scripts/prepare_env.py --workspace <writable-workspace> [--python <existing-python>] [--offline] [--no-install]`
- `<interpreterPath> scripts/export_mesh.py --spec <mesh.json> --output-dir <new-output-directory> [--name asset]`
- `python3 scripts/example_mesh.py --output <mesh.json> [--width 2] [--height 1] [--depth 0.6]`

Resolve scripts relative to the installed Skill resource root. Preparation returns
one stdout JSON object: `ready`, `interpreterPath`, `runtimeVersion`, `errorCode`,
`cacheKey`, `reused`, `receiptPath`. Failure adds `message` and `remediation` and
exits nonzero. Export returns `ready`, `schemaVersion`, `meshSpecSha256`,
`boundsMeters`, `triangleCount`, and `files` (format, path, sha256, sizeBytes), and
writes the same object to `<name>.receipt.json`. All paths returned are absolute.
The exporter places `<name>.usd`, `<name>.usdz`, `<name>.glb`, and
`<name>.receipt.json` side by side in `--output-dir`.
The caller assigns revision directories and owns immutability/history. The helper
replaces existing named outputs when rerun in the same candidate directory; the
receipt is replaced last. Do not run concurrent writers against the same names.

## Data shape

```json
{
  "schemaVersion": 1,
  "name": "Asset",
  "materials": [{ "name": "Blue", "baseColor": [0.05, 0.2, 0.8], "roughness": 0.5, "metallic": 0 }],
  "meshes": [
    {
      "path": "Body/Panel",
      "points": [
        [0, 0, 0],
        [2, 0, 0],
        [0, 1, 0]
      ],
      "triangles": [[0, 1, 2]],
      "normals": [
        [0, 0, 1],
        [0, 0, 1],
        [0, 0, 1]
      ],
      "uvs": [
        [0, 0],
        [1, 0],
        [0, 1]
      ],
      "materialIndices": [0]
    }
  ]
}
```

- Required: `schemaVersion: 1`, nonempty `meshes`, and each mesh's `path`,
  `points`, `triangles`. `name` defaults to `Asset`.
- Coordinates are meters, Y-up, right-handed. Triangle fronts use counterclockwise
  winding as seen from outside. No conversion or axis guess occurs.
- Names and each path component match `[A-Za-z_][A-Za-z0-9_]*`.
  Mesh paths are unique relative paths under `/<name>/Geometry`; no mesh may be
  another mesh's ancestor. Intermediate paths become identity Xforms / GLB nodes.
- `points` is an array of finite float32 triples. `triangles` contains integer
  triples indexing points. Nonfinite values, out-of-range indices, non-triangular
  faces and empty meshes are rejected because the static writer requires valid
  numeric arrays and triangle primitives. Repeated indices, zero-area triangles
  (including after float32 rounding) and unused points are accepted. Unused points
  are retained as unindexed GLB vertices so both formats preserve source bounds.
- Optional `normals`: one finite vector per point, normalized for export.
  Missing normals produce one flat normal per triangle corner. Zero input normals
  and undefined normals of zero-area triangles use `[0,1,0]` so serialization has
  finite unit normals without rejecting the mesh or changing its topology. Split
  points when an edge needs separate normals or UVs.
- Optional `uvs`: one finite float32 pair per point. UVs are retained as numeric
  values (`st` in USD, `TEXCOORD_0` in GLB). No textures are supported in v1.
- Optional `materials`: nonempty array of unique named materials; absent means
  one `Default` material. `baseColor` defaults to `[0.8,0.8,0.8]`, `roughness` to
  `0.5`, and `metallic` to `0`. All components are linear values in `[0,1]`.
  Materials are opaque, single-sided, with no textures or emission.
- Optional `materialIndices`: one material index per triangle; absent means all
  triangles use material 0. USD uses materialBind subsets; GLB uses primitives.
- Unknown fields are accepted and ignored by this version, and remain part of the
  input digest. This does not add support for transforms, subdivision, animation,
  skinning, external textures or arbitrary USD conversion. Only the documented
  static profile is exported; the caller decides whether it meets the request.

## Asset origin and placement

`points` are positions in a shared asset-local coordinate system. The exporter
preserves their offsets from `[0, 0, 0]` in all three formats and uses identity
transforms in the exported hierarchy. Use `[0, 0, 0]` as the asset's rotation
pivot and placement anchor. For a custom pivot at point `p`, subtract `p` from
every mesh's points before export. To preserve the original placement, place
the imported anchor at the original location of `p`. Apply scene translation,
rotation, and scale to the imported asset in the consuming app or Editor.

## Representation and verification

USD contains a default Xform, explicit Y-up and metersPerUnit=1, UsdGeom.Mesh
prims with `subdivisionScheme=none`, right-handed orientation, extent, normals,
optional UV primvars, and bound UsdPreviewSurface materials. USDZ packages that
USD using OpenUSD. Both are reopened before success. For the static glTF 2.0
output (GLB), the exporter expands positions to one vertex per triangle corner
to preserve each corner's normal and optional UV, then writes indexed triangle
primitives grouped by material. Unreferenced source points are retained to
preserve the original bounds. Position counts can therefore differ between USD
and GLB. Compare triangle counts, bounds, and material groups when checking
equivalence.

The standard-library writer does not convert an arbitrary USD stage into GLB.
Keep the MeshSpec JSON with the operation's evidence for reproducibility. Its
receipt digest hashes the canonical input JSON (sorted keys, compact separators).
Use the receipt's file sizes and hashes to check artifact integrity. For
independent GLB format validation, run a glTF validator on the exported file
if one is available.
File validity and matched geometry do not prove visual acceptance or downstream
Editor/Codegen loading; the caller owns those checks.
