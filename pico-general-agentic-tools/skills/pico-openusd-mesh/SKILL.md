---
name: pico-openusd-mesh
description: >-
  Create precise static triangle meshes with simple materials as USD, USDZ and GLB
  from one MeshSpec. Use when an asset task selects procedural OpenUSD modeling,
  needs dimensioned geometric assets, or needs this method's isolated Python environment.
  NOT for SGS cloud generation — use pico-sgs-cli; NOT for general CLI or plugin
  environment repair — use pico-cli or pico-env-doctor.
license: 'Apache-2.0'
compatibility: Requires preexisting CPython 3.9–3.14 with venv and pip, a writable workspace, and a compatible pinned usd-core wheel. No Editor is required for file generation.
---

# OpenUSD Mesh production

For bundled Python scripts, load `pico-env-doctor` and follow its Python script readiness
section before the first invocation. Use verified system or managed uv Python, preserving this
Skill's installation/network policy, pinned dependencies and any prepared interpreter.

Produce static geometry from one validated MeshSpec. The asset Agent owns source
selection, request interpretation and operation lifecycle. This Skill owns only
procedural modeling, its private environment and file generation.

## When to Use

- The asset Agent selects OpenUSD for a rule-based or precisely dimensioned asset.
- Generate or revise a static triangle mesh with simple solid materials in USD,
  USDZ and GLB while preserving the same geometry and dimensions.
- Prepare the isolated Python environment needed for this selected operation.

## When NOT to Use

- SGS cloud generation, task polling or downloads — use `pico-sgs-cli`.
- Generic CLI commands — use `pico-cli`.
- Plugin, Host or device environment repair — use `pico-env-doctor`.
- SDK/app creation and scene delivery — use `pico-project-setup`.

## Workflow

1. Read [mesh-profile.md](references/mesh-profile.md). Translate the asset goal
   into a MeshSpec JSON file in the operation's writable task directory. Preserve
   requested size, orientation, material groups and existing revision history.
   The profile is static, opaque, untextured triangle meshes. Report unsupported
   requirements rather than approximating away required animation or detail.
2. Locate this installed Skill's resource root. Workflow callers receive the same
   resource tree at `dist/asset-resources/pico-openusd-mesh`; resolve relative to
   the actual installed package. Do not assume the parent's plugin is visible or
   search a development checkout for missing resources.
3. Read [environment.md](references/environment.md). Only now, for this selected
   operation, invoke the private preparation helper with an existing Python:

   ```bash
   python3 "<skill-root>/scripts/prepare_env.py" --workspace "<workspace>"
   ```

   Workflow tasks supply `context.openusdPreparation`: run that Python entry instead
   of the raw helper above. It binds the caller's workspace and policy flags, so
   omitting flags cannot enable installation or network access for that task.
   For direct Skill use without a task entry, follow the caller's policies:
   add `--offline` when network use is forbidden. Add `--no-install` when
   `installationPolicy` is `deny`, even if network access is available. Both flags
   allow valid cache reuse and block installation on a cache miss. Add `--python` to select another
   existing compatible interpreter. On Windows use an existing Python executable
   or `py -3` to launch the helper. Never install Python, use global pip, run
   source builds, or prepare this environment from plugin install hooks.

4. Read the stdout JSON and require `ready: true`. Use the exact absolute
   `interpreterPath` for export; activating the venv or changing PATH is unnecessary.
   If preparation fails, preserve `errorCode` and `remediation` in the operation.
   Do not bypass permission or offline restrictions with another provider.
5. Generate the asset with the fixed exporter:

   ```bash
   "<interpreterPath>" "<skill-root>/scripts/export_mesh.py" --spec "<task>/mesh.json" --output-dir "<task>/revision-1" --name asset
   ```

   PowerShell needs the call operator `&` before a quoted executable. Commands
   take paths as separate arguments; do not interpolate model text into shell code.
   The helper validates the MeshSpec before loading pxr. It writes real UsdGeom.Mesh,
   packages USDZ and writes static GLB from the same float32 geometry. The caller
   assigns revision directories and retains history; rerunning the helper replaces
   the named outputs in the selected candidate directory.

6. Preserve the MeshSpec, receipt and all three output files. Return the receipt's
   actual paths and digests to the caller for generic asset-result registration.
   Preserve the USD original. Select delivered runtime representations using the
   caller's consumer context and explicit output requirements. Spatial consumers
   support USDZ and GLB; prefer USDZ for newly authored OpenUSD geometry. Generic
   consumers default to GLB. Explicit format requirements take precedence.
   Put the preferred runtime representation first; the consuming workflow owns
   its import preference. The caller owns file registration, revision
   budgets, import review and scene integration; these helpers never contact SGS
   or modify an Editor scene.

For a runnable modeling starting point, generate an asymmetric two-material wedge:

```bash
python3 "<skill-root>/scripts/example_mesh.py" --output "<task>/mesh.json" --width 2 --height 1 --depth 0.6
```

Adapt the task's modeling script to its actual geometry. Do not separately model
USD and GLB or use the example wedge as a substitute for an unrelated request.

## Verification

- Preparation exits 0 and returns `ready: true`, pinned `runtimeVersion` and an
  existing venv interpreter. A repeated preparation returns `reused: true`.
- Export exits 0 and returns `ready: true`, the input digest, dimensions/bounds,
  triangle count and three nonempty files with SHA-256 values. USD and USDZ have
  been reopened and checked for coordinate metadata, points and topology.
- Compare bounds and material assignments with the request. Use an independent
  glTF validator for delivery validation when available. File generation alone
  does not claim visual acceptance or actual Editor/Codegen loading.
- Keep preparation receipts internal to the asset operation. The public asset
  result exposes usable files and geometry, not venv internals or MeshSpec inputs.

## Error Recovery

- Missing Python, venv/pip, wheel or network: follow the structured preparation
  error and [environment.md](references/environment.md). A failed install has no
  ready receipt; rerun the helper after fixing the specific prerequisite.
- Invalid numeric values, indices or array shapes: correct the MeshSpec using
  [mesh-profile.md](references/mesh-profile.md). This helper adds no model-quality gate.
- Missing pxr during export: run with the preparation receipt's interpreter.
- Missing packaged helper or lock: report the incomplete resource package to the
  caller; do not install additional geometry libraries or borrow checkout files.
