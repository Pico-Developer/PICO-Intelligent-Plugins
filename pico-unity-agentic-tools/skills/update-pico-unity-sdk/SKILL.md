---
name: update-pico-unity-sdk
description: Migrates legacy PICO Unity packages to com.bytedance.pico.xr, including backend selection and Unity 6000+ MCP prerequisites. Use when com.unity.xr.picoxr or com.unity.xr.openxr.picoxr is detected or explicitly named for migration. NOT for generic PICO Unity SDK updates or unified-SDK repair; use pico-unity-package-manager.
license: 'Apache-2.0'
---

# Migrate to the Unified PICO XR SDK

The new **PICO XR SDK** (`com.bytedance.pico.xr`) merges the two previous PICO Unity packages into one. It ships **both** backends in a single package — the proprietary PXR loader path and the Unity OpenXR feature path — but renames every package, assembly, and root namespace. This skill drives the migration when a developer is on one of the legacy SDKs.

## When to Use

- The developer explicitly requests migration from PICO Integration (`com.unity.xr.picoxr`) or PICO OpenXR (`com.unity.xr.openxr.picoxr`) to `com.bytedance.pico.xr`.
- Read-only package inspection detects either legacy package and the SDK update request requires adopting `com.bytedance.pico.xr`.
- Post-import namespace, assembly, native-library, or loader errors occur in a confirmed legacy-to-unified migration. Error text alone is not legacy-package evidence.

## When NOT to Use

- Generic "update / upgrade the PICO Unity SDK" requests without legacy-package evidence, or ordinary unified-SDK package maintenance — use `pico-unity-package-manager` for read-only package status and the applicable update/repair procedure.
- First-time project initialization without legacy packages — use `pico-unity-init`.
- Building-block feature configuration without a legacy migration — use `pico-unity-buildingblocks`.

An explicitly named legacy migration permits read-only intake, not mutation. Verify a legacy package in the validated project before migration-specific Editor/install-source intake or Phase B. If no legacy package is found, return the request and inspection evidence to `pico-unity-package-manager`; a developer confirming "this is a PICO project" does not satisfy the legacy gate.

## SDK Identity Map (verified from the packages in this workspace)

|                         | Legacy Integration SDK                                   | Legacy OpenXR SDK                      | **Unified PICO XR SDK**                                                                                                                                                                 |
| ----------------------- | -------------------------------------------------------- | -------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Package name            | `com.unity.xr.picoxr`                                    | `com.unity.xr.openxr.picoxr`           | `com.bytedance.pico.xr`                                                                                                                                                                 |
| Display name            | PICO Integration                                         | PICO OpenXR Plugin                     | PICO XR                                                                                                                                                                                 |
| Example version         | 3.4.0 / 3.2.0                                            | 1.4.1 / 1.4.0                          | 0.13.1                                                                                                                                                                                  |
| Min Unity               | 2021.3                                                   | 2021.3                                 | **2022.3**                                                                                                                                                                              |
| Runtime asmdef          | `Unity.XR.PICO`                                          | `Unity.XR.OpenXRPICO`                  | `ByteDance.PICO.XR`                                                                                                                                                                     |
| Root namespace (PXR)    | `Unity.XR.PXR`                                           | —                                      | `ByteDance.PICO.XR`                                                                                                                                                                     |
| Root namespace (OpenXR) | —                                                        | `Unity.XR.OpenXR.Features.PICOSupport` | `ByteDance.PICO.OpenXR`                                                                                                                                                                 |
| Other assemblies        | `Pico.Platform`, `Pico.Spatializer`, `PICOXR.TobSupport` | `PICO.Platform`, etc.                  | `ByteDance.PICO.Platform`, `ByteDance.PICO.Enterprise`, `ByteDance.PICO.XR.Spatializer`, `ByteDance.PICO.Interaction`, `ByteDance.PICO.CameraPack`, `ByteDance.PICO.Spatial.Stage`, ... |

Key point: in the unified SDK **all PICO XR runtime code is gated behind a scripting define**. The PXR loader backend uses `ENABLE_PICO_XR_SDK`; the Unity OpenXR backend uses `ENABLE_PICO_OPENXR_SDK`. **Without the appropriate define, every `PXR_*` type compiles to nothing** — the developer will see hundreds of `CS0103: The name 'PXR_MixedReality' does not exist in the current context` errors. The AI must add the define in Phase B before running the compile check.

### Unity 6000+ AI/MCP package prerequisite

The PICO MCP Extensions package supports Unity `6000.0+` and depends on Unity Assistant. When the selected migration target is Unity `6000.0` or newer, the AI **must ensure both packages resolve before the final compile check**:

| Package                             | Required source                                                                                                                                      |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- |
| `com.bytedance.pico.mcp-extensions` | `https://github.com/Pico-Developer/Unity-MCP-Extensions.git#main`                                                                                    |
| `com.unity.ai.assistant`            | A Unity Registry version compatible with the selected Unity 6000 Editor; PICO MCP Extensions `0.1.1` declares a minimum dependency of `2.9.0-pre.2`. |

Rules:

- Do **not** add either package to Unity `2022.3` or earlier projects. Both are Unity 6000+ prerequisites.
- Preserve an existing direct `com.unity.ai.assistant` version when it resolves for the target Editor.
- When no direct Assistant dependency exists, resolve PICO MCP Extensions first, read the Assistant version Unity selected in `packages-lock.json`, then add that resolved version as a direct `manifest.json` dependency and resolve once more. This makes the Assistant installation explicit and reproducible.
- After resolution, verify `packages-lock.json` contains both package identities. Verify the MCP Extensions package's `package.json` name is `com.bytedance.pico.mcp-extensions`.
- Package metadata readback follows the headless Phase B resolution step, not the initial manifest staging. Wait for the live Editor reload to settle and confirm tool rediscovery in Phase C before attempting any `pico_xr_*` MCP tool; a successful headless process is not a running MCP bridge.

### Platform / Framework namespace split (must-know)

The legacy `Pico.Platform` namespace was a single grab-bag. In the unified SDK it is split across several sub-namespaces, so a one-line `using Pico.Platform;` rarely covers everything:

| Legacy `using ...`                                                                                                | Unified replacement(s)                                      |
| ----------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| `using Pico.Platform;`                                                                                            | `using ByteDance.PICO.Platform;` (top-level enums, helpers) |
| (services like `CoreService`, `UserService`, `RoomService`, `MatchmakingService`, `NetworkService`, `IAPService`) | `using ByteDance.PICO.Platform.Service;`                    |
| (`Message`, `Message<T>`, `MessageArray<T>`, `MessageQueue`)                                                      | `using ByteDance.PICO.Platform.Framework;`                  |
| `using Pico.Platform.Models;`                                                                                     | `using ByteDance.PICO.Platform.Models;`                     |
| (CLIB enums like `GameConnectionEvent`, `GameInitializeResult`)                                                   | `using ByteDance.PICO.Platform.CLIB;`                       |

When the developer's code touches any service or `Message<T>`, the AI must add **all** the sub-`using`s in that file, not just rename the top one.

## Auto-detection (the AI does this silently before asking anything)

Do not assume the session's current working directory is the Unity project root. Before talking to the developer or changing any file, the AI must:

1. Resolve the absolute project root from the caller or Host-provided `PROJECT_ROOT`. If it is unavailable, use a project path supplied by the developer or Host as the candidate; only as a fallback, walk upward from the session cwd to locate a candidate. Never use the cwd itself merely because this skill is installed under `<project>/.trae/skills/`.
2. Canonicalize and validate `$PROJECT_ROOT`. It must be the unique directory whose `Assets/` is a directory, whose `Packages/manifest.json` is a regular file containing valid JSON with a top-level `dependencies` object, and whose `ProjectSettings/ProjectVersion.txt` is a regular file containing `m_EditorVersion`. If no candidate or more than one candidate remains, stop without changing files and ask the developer for the absolute Unity project path. Use the validated absolute `$PROJECT_ROOT` for every later read, command, write, deletion, and replacement; before any destructive operation, verify its canonical target remains inside `$PROJECT_ROOT`.
3. Detect the legacy package — check **both** `$PROJECT_ROOT/Packages/manifest.json` **and** any embedded folder under `$PROJECT_ROOT/Packages/`. Legacy SDKs are very often shipped as a sibling folder (e.g. `Packages/PICO Unity Integration SDK-3.0.0-240902/`) whose `package.json` contains `"name": "com.unity.xr.picoxr"`. In that case `manifest.json` will _not_ list the package — Unity auto-resolves embedded packages by folder. Detection rule:
   - Look for `com.unity.xr.picoxr` / `com.unity.xr.openxr.picoxr` as a key in `manifest.json`, **and**
   - Glob `$PROJECT_ROOT/Packages/*/package.json` and read each `"name"` field.
   - Only `com.unity.xr.picoxr` present → candidate backend = **PXR**; only `com.unity.xr.openxr.picoxr` present → candidate backend = **OpenXR**. Validate the candidate against the project configuration below; conflicting evidence requires an explicit choice.
   - Both present → backend = **unresolved**. Package presence does not choose the active backend. Inspect `$PROJECT_ROOT/.pico-cli/config.json` (`mode=picoxr` or `mode=openxr`), the Android XR Plug-in Management loader assets and their GUID-resolved references under `$PROJECT_ROOT/ProjectSettings/` and `$PROJECT_ROOT/Assets/`, and Android `scriptingDefineSymbols` in `$PROJECT_ROOT/ProjectSettings/ProjectSettings.asset`. Use configuration only when it identifies exactly one backend and does not conflict with other available configuration. `mode=picospatial`, both/no active loaders, both/no backend defines, unresolved GUIDs, or disagreeing signals leave the backend unresolved; namespaces and package order are not tie-breakers.
   - If the backend remains unresolved, ask the developer to choose **PXR** or **OpenXR** before any mutation. Preserve a uniquely established current backend unless the developer explicitly requests a switch. Record the selected backend and its configuration evidence or explicit choice in the final approval; do not enable both defines to avoid making a choice.
   - Neither present → STOP this migration without changing files and hand off to `pico-unity-package-manager` with the validated project root and package inspection evidence. Do not continue migration merely because the developer confirms this is a PICO project.
4. Run `unity projects info` against the validated `$PROJECT_ROOT` to read the project's current Editor version (used to validate the Q1 answer below).
5. When the chosen Editor is Unity `6000.0+`, inspect `$PROJECT_ROOT/Packages/manifest.json` and `$PROJECT_ROOT/Packages/packages-lock.json` for `com.bytedance.pico.mcp-extensions` and `com.unity.ai.assistant`. Record whether each is direct, transitive, missing, or version-locked.
6. Grep `$PROJECT_ROOT/Assets/` for `using Unity.XR.PXR;` / `using Unity.XR.OpenXR.Features.PICOSupport;` / `using Pico.Platform` / `using Pico.Platform.Models` and the `PXR_*` / `PICO*ControllerProfile` types so the namespace replacements in Phase B are scoped correctly.
7. Inventory every `*.asmdef` under `$PROJECT_ROOT/Assets/`. Any that reference `Unity.XR.PICO`, `Unity.XR.OpenXRPICO`, `Pico.Platform`, `PICO.Platform`, `Pico.Spatializer`, or `PICOXR.TobSupport` will need their references rewritten in Phase B.

When `$PROJECT_ROOT` is uniquely resolved and validated, the AI does **not** ask the developer to repeat it. If resolution or validation fails, asking for the absolute project path is mandatory; never guess it from the session cwd.

## Interactive Intake (the AI MUST ask these up-front)

Q1 and Q2 always need a developer answer. Ask both in a single batch when possible; include the conditional backend question below if detection left it unresolved. Do not assume defaults; do not start Phase B until Q1, Q2, and the backend are resolved.

### Conditional backend choice

If configuration cannot establish one current backend, ask "Which backend should the migrated project use: PXR or OpenXR?" Record the explicit answer before any mutation. If configuration establishes one backend, preserve it and show it in the approval summary; ask again only if the requested target conflicts with it.

### Q1. Unity Editor version

First run `unity editors --installed` to enumerate locally installed Editors, then ask:

> "Which Unity Editor version should the migrated project use?"

- Build the option list dynamically from the `unity editors --installed` output; use the **Version** column for the choices, the **Revision** column for `m_EditorVersionWithRevision`, and the **Status** column to check installation readiness. Mark versions `< 2022.3` as "(below required minimum)" but still list them.
- Add **"Keep current version"** — only valid if the project's current Editor version (from `unity projects info`) is already ≥ 2022.3. If it is < 2022.3, the AI must reject this choice and re-ask.
- Add **"Install a new version"** — if the developer wants something not in the list. Then ask Q1a.

#### Q1a. (Conditional) Which version to install?

> "Type the exact Unity version to install, e.g. `2022.3.62f2` or `6000.0.73f1`."

- The AI then calls `unity install <version> -m android -m android-sdk-ndk-tools -m android-open-jdk --accept-eula` in Phase B.

### Q2. Unified SDK install method

> "How will you supply `com.bytedance.pico.xr`?"

- `Git URL` → ask Q2a.
- `Local disk folder` → ask Q2b.
- `Tarball (.tgz)` → ask Q2c.
- `Embedded in Packages/ already` → ask Q2d (just confirm path).

#### Q2a. Git URL

> "Paste the Git URL, including any `#<tag|branch|commit>` and `?path=<subfolder>` if needed."
> Example: `https://git.example.com/pico/com.bytedance.pico.xr.git#v0.13.1`

#### Q2b. Local disk folder

> "Provide the absolute or project-relative path to the folder containing `package.json`."
> Example: `../PICO Unity SDK`

#### Q2c. Tarball path

> "Provide the path to the `.tgz` file."
> Example: `../Packages/com.bytedance.pico.xr-0.13.1.tgz`

#### Q2d. Embedded path

> "Confirm the embedded folder path under `Packages/` (must match `package.json`'s `name`)."
> Example: `Packages/com.bytedance.pico.xr/`

After Q1, Q2, and the backend are resolved, the AI summarizes the plan ("Will upgrade to Unity X, install new SDK via method Y from Z, preserve/use backend B, replace namespaces, etc."). The summary must display the validated absolute `$PROJECT_ROOT`, the selected backend and its configuration evidence or explicit developer choice, every legacy package or shared-module directory planned for recursive deletion, and the `$PROJECT_ROOT/Assets/` files / `.asmdef` files in the batch-replacement scope. Ask for explicit confirmation that these operations should run against that exact project path. Do not touch files until the developer confirms; if later discovery expands the deletion or replacement scope, stop and obtain confirmation again.

## Human vs AI Responsibilities (timeline)

Migration is split across three phases. The AI must follow this order and **must not** jump ahead — XR Plug-in Management settings are configured **after** the code migration, not before.

### Editor invocation boundary

Phase B permits only headless package resolution and script compilation after the file-preparation gate below. Patching the project version or staging dependencies does not launch the Editor. Interactive Editor launch and XR settings belong to Phase C, after Phase B verification succeeds. This boundary applies to the prerequisite, migration and CLI-reference steps below; do not interpret "no GUI" as "no Editor process".

The developer must save and close any Editor already using the project before Phase B writes. Verify the project is not in use before writing or launching headless Unity; if it is, stop and ask the developer to close it. Do not terminate the developer's Editor automatically, bypass its project lock, or start a second process against the same project.

### Phase A — Before migration (developer)

1. (Recommended) **Back up the project** via Git commit or directory copy. The AI does not block on this, but should remind the developer once at the start.
2. Answer **Q1** (Unity Editor version), **Q2** (unified SDK install source), and the conditional backend question if configuration is unresolved.

### Phase B — During migration (AI-automated; developer just waits)

This is the explicitly approved Phase B manifest exception: direct dependency edits are limited to the confirmed legacy migration and its required SDK/MCP prerequisites. Every other post-init package change goes through `pico_xr_package`.

After the path-and-scope confirmation above, the AI executes the following only with verified legacy-package evidence and a resolved, approved backend; otherwise stop before any mutation. Continue without further interaction unless the backend, deletion, or batch-replacement scope changes. See the "Reference: Phase B step details" section below for exact commands and `manifest.json` snippets.

- Verify the recorded legacy-package evidence and selected backend still match the project before writing. If evidence disappears or backend configuration changes/conflicts, stop and return to detection/intake; do not carry out a stale plan.
- If the chosen Editor version is not yet installed, run `unity install`.
- **Switch the project's Editor version by patching `ProjectSettings/ProjectVersion.txt` directly**, do **not** run `unity projects upgrade`. The `upgrade` command launches the Editor immediately to perform the upgrade, but at this point the legacy SDK is still in place, the new SDK isn't installed, the scripting define isn't set, and namespaces aren't replaced — opening the Editor here triggers hundreds of compile errors, asset-import failures, and possibly destructive auto-fixes. Instead, write the file in place:

  ```
  m_EditorVersion: <version>
  m_EditorVersionWithRevision: <version> (<revision>)
  ```

  Get `<revision>` from the **Revision** column of the `unity editors --installed` output or from another known-good `ProjectVersion.txt`. This file edit does not invoke the Editor; the first headless run waits for the file-preparation gate, and interactive launch waits for Phase C.

- **Stage Unity `6000.0+` MCP dependencies without launching the Editor:** add or retain the direct `manifest.json` entry below and preserve any existing direct `com.unity.ai.assistant` version. If Assistant is not direct, defer its version selection to the headless resolution step after the SDK/define/code preparation; do not invoke the Editor to resolve packages here.

  ```json
  "com.bytedance.pico.mcp-extensions": "https://github.com/Pico-Developer/Unity-MCP-Extensions.git#main"
  ```

- Remove the legacy SDK:
  - If listed in `manifest.json` → delete the dependency entry.
  - **If embedded as a folder under `Packages/` (the common Integration SDK 3.x layout), delete the confirmed folder recursively.** Resolve it to an absolute canonical path, verify it is inside `$PROJECT_ROOT/Packages/`, and match its `package.json` name to the detected legacy package before deletion. On Windows the folder name often contains spaces (`PICO Unity Integration SDK-3.0.0-240902`); use a PowerShell script file driven by `powershell -NoProfile -ExecutionPolicy Bypass -File <path>.ps1` calling `Remove-Item -LiteralPath '<full path>' -Recurse -Force`. Inline `powershell -Command "..."` invocations through this skill's `Bash` tool can silently echo without executing — always read back the directory after deletion to **verify it is gone**, and re-run the script-file approach if it is not.
  - Also delete only the confirmed leftover folders / shared modules under `$PROJECT_ROOT/Assets/` and `$PROJECT_ROOT/Packages/` (`Pico.Platform` / `PICO.Platform`, `Pico.Spatializer`, `PICOXR.TobSupport`, old Enterprise native libs). If an additional candidate is discovered after confirmation, stop and add its absolute path to a new confirmation instead of deleting it immediately.
- Install the unified SDK using whichever of the four methods Q2 returned. Methods A–C: Verify by reading back `manifest.json` and confirming the SDK dependency matches the approved Git URL or local/tarball path; inspect the package name when its content is available. Method D: verify the approved embedded directory is inside `$PROJECT_ROOT/Packages/` and its own `package.json` reports `name=com.bytedance.pico.xr`; no SDK entry in the project manifest is required.
- **Add only the approved backend scripting define to `ProjectSettings/ProjectSettings.asset`** under `scriptingDefineSymbols`. PXR backend → append `;ENABLE_PICO_XR_SDK` to both the `Android:` and `Standalone:` lines. OpenXR backend → append `;ENABLE_PICO_OPENXR_SDK`. If the opposite backend define is already present, include its removal in the approved scope rather than enabling both or silently changing the selection. Without this step the compile check below will fail with `CS0103` for every `PXR_*` type even though the SDK is installed.
- Batch-replace namespaces in `Assets/`:
  - `using Unity.XR.PXR;` → `using ByteDance.PICO.XR;`
  - For OpenXR backend: `using Unity.XR.OpenXR.Features.PICOSupport;` → `using ByteDance.PICO.OpenXR;` (interaction types live under `ByteDance.PICO.OpenXR.Interactions`).
  - `using Pico.Platform.Models;` → `using ByteDance.PICO.Platform.Models;` (do this **before** the `Pico.Platform` substitution, otherwise the regex will swallow the `.Models` suffix).
  - `using Pico.Platform;` → `using ByteDance.PICO.Platform;`
  - For any file that uses services / `Message<T>` / CLIB enums, also add the extra sub-namespace `using` lines listed in the "Platform / Framework namespace split" table above.
  - Use a PowerShell script file (Get-ChildItem + ReadAllText/WriteAllText with UTF-8 BOM preserving) to do the rewrite — multi-line PowerShell pipelines piped via `powershell -Command` lose `$` variables in some shell wrappers.
- Repoint custom `.asmdef` references found in step 4 of auto-detection: `Unity.XR.PICO` → `ByteDance.PICO.XR`; `Unity.XR.OpenXRPICO` → `ByteDance.PICO.OpenXR`; `Pico.Platform` / `PICO.Platform` → `ByteDance.PICO.Platform`; `Pico.Spatializer` → `ByteDance.PICO.XR.Spatializer`; `PICOXR.TobSupport` → drop (folded into `ByteDance.PICO.Enterprise`).
- Replace deprecated/renamed APIs per the official changelog.
- **File-preparation gate — before the first headless invocation:** read back the selected Editor version, approved SDK source, removal of every approved legacy package/folder, the selected backend define and all scoped namespace/assembly/API rewrites. For SDK-source evidence, Methods A–C use the approved SDK dependency in `manifest.json`; Method D uses the approved embedded directory and its own `package.json` with `name=com.bytedance.pico.xr` (no SDK entry in the project manifest is required). These are on-disk checks, not proof that packages resolve or scripts compile. If preparation is incomplete or the project is in use, stop without launching the Editor. Do not defer an unfinished SDK swap or code rewrite to the resolution pass.
- **Resolve packages in headless Phase B:** use the `unity run` command below with the selected installed Editor and a fresh log only after the file-preparation gate passes. This run may resolve packages and compile scripts; it is not a package-only operation that bypasses compilation.
  1. Capture the exit result and fresh log. Check for package-resolution/download/authentication failures and compiler errors before accepting resolved metadata; an old lockfile alone is not proof that this run succeeded.
  2. For Unity `6000.0+`, read the resolved MCP Extensions `package.json` and verify its name is `com.bytedance.pico.mcp-extensions` and its source is the required Git URL. If Assistant was not direct, copy the Assistant version selected in `packages-lock.json` into `manifest.json`, then resolve again with a new log under the same headless boundary. Preserve an existing compatible direct Assistant version; if it cannot resolve, stop instead of silently replacing it.
  3. Read back `manifest.json` and `packages-lock.json`. For Unity `6000.0+`, require both package identities and the direct Assistant entry to agree with resolved metadata; for other targets verify the approved SDK and its dependencies without adding Unity 6000 prerequisites. Never hand-edit `packages-lock.json` or accept stale metadata after a failed run.
  4. A headless process exiting is not a live Editor domain reload or MCP readiness signal. Do not call `pico_xr_*` tools in this headless flow; live reload and tool rediscovery are verified after the developer opens the Editor in Phase C.
- Compile-check via `unity run "$PROJECT_ROOT" --editor-version <version> --timeout <s> -- -batchmode -nographics -quit -logFile <path>`. Apply the Editor invocation boundary above to each resolution or verification run. The final verification must follow the last manifest/code edit and confirm 0 errors **before** handing back: require exit code 0, a fresh log with positive compilation-completion evidence (for example `compilation time: ...s`), no compile/package errors, and the resolved-metadata checks above. `Grep` the full log for `error CS|Aborting batchmode|compilation time` and inspect package failure diagnostics; absence of error matches alone is not success. On nonzero exit, timeout, missing log or missing completion evidence, STOP Phase B and do not hand off to Phase C. Diagnose package, compiler, license or project-lock failures and retain the log/result. Retry only after a diagnosed correction within the approved scope; an expanded rewrite/backend/deletion scope needs renewed approval. Never retry the same failed run unchanged, and never fall back to `unity open` or `unity projects upgrade` to get past a failure.
- At the end, hand the project back and tell the developer to perform Phase C only after the final verification succeeds; otherwise report the remaining blocker and evidence.

### Phase C — After migration (developer; do these only after Phase B compiles clean)

> Doing these earlier is wasted effort because Phase B may rewrite settings.

1. Open the project in Unity. Go to **Project Settings → XR Plug-in Management → Android**:
   - PXR backend: enable the **PICO** provider.
   - OpenXR backend: confirm `ENABLE_PICO_OPENXR_SDK` is in the scripting define symbols (the AI added it in Phase B), enable **OpenXR**, then enable the **PICO XR Support** feature group and required features/controller profiles.
2. Run **Project Validation** and click **Fix** on each item.
3. Re-enter the **PICO Platform App ID** and any other private settings (the AI never fills credentials).
4. Build to a PICO device and smoke-test: tracking, controllers/hands, passthrough/MR, Platform/Enterprise calls.

For Unity `6000.0+`, also confirm **Edit → Project Settings → AI → Unity MCP** is Running and exposes the PICO MCP Extensions tools after the domain reload. If the tools are absent, restart the AI client before attempting building-block automation.

When the AI starts the confirmed migration, it should explicitly tell the developer: "Phase A — answer the Editor/source questions and choose a backend if unresolved; Phase B — I will handle the approved migration automatically; Phase C — you will do XR settings, App ID, and device verification at the end." This prevents the developer from prematurely opening the XR Plug-in Management panel.

## Reference: Phase B step details

### Unity CLI commands

- `unity editors --installed` — list installed Editor versions with their Revision and Status (used in Q1).
- `unity install <version> [-m <module>...] --accept-eula` — install a missing Editor + Android modules.
- `unity projects info` — show the project's current Editor version (used in auto-detection).
- **Do NOT use `unity projects upgrade` in Phase B.** It launches the interactive Editor before preparation and verification are complete. Patch `ProjectSettings/ProjectVersion.txt` directly and follow the Editor invocation boundary above for headless resolution/compilation; interactive launch remains Phase C only.
- `unity projects require` — assert the required version is installed (auto-installs if missing).
- `unity build [project] --target Android --execute-method <Type>.<Method>` — full-build path; both `--target` and `--execute-method` are required, so prefer `unity run` for a pure compile check.
- `unity run "$PROJECT_ROOT" --editor-version <version> --timeout <s> -- -batchmode -nographics -quit -logFile <path>` — headless package-resolution and script-compilation path under the Editor invocation boundary and file-preparation gate above. It runs the Editor without a GUI; it is not a package-only bypass. Always pass the validated absolute project root and a fresh log path rather than `.` or another cwd-relative path. Anything after `--` is forwarded to the Editor; validate the exit, log and resolved metadata before handoff.
- `unity open [project] --editor-version <version>` — launch the **interactive** Editor. **Phase C only.** Never call this from Phase B.
- `unity request` — send commands to a running Editor instance (use only when a specific automation case calls for it; do not assume it can replace the GUI steps in Phase C).

### Installing `com.bytedance.pico.xr` — four supported methods

After install, let Unity resolve dependencies (`com.unity.xr.management`, `com.unity.xr.interaction.toolkit`, `com.unity.xr.core-utils`, `com.unity.ugui`, `com.unity.textmeshpro`, plus `com.unity.xr.openxr` if the OpenXR backend is enabled). Use the Q2-specific source evidence from the file-preparation gate, then confirm resolution against fresh resolved metadata and the headless log. A missing project-manifest SDK entry is valid for Method D, not proof of a missing embedded package.

#### Method A — Git URL

Add to `Packages/manifest.json`:

```json
{
  "dependencies": {
    "com.bytedance.pico.xr": "https://git.example.com/pico/com.bytedance.pico.xr.git#v0.13.1"
  }
}
```

- Append `#<tag|branch|commit>` to pin the version.
- Append `?path=<subfolder>` if the package lives in a sub-directory of the repo (monorepo layout).
- The developer's machine must have `git` on `PATH`; private repos need pre-configured SSH/HTTPS auth.

#### Method B — Local disk folder

Add to `Packages/manifest.json` using the `file:` scheme; path is relative to the `Packages/` folder (or absolute):

```json
{
  "dependencies": {
    "com.bytedance.pico.xr": "file:../../PICO Unity SDK"
  }
}
```

- Useful when the developer keeps the SDK alongside the project.
- Unity treats it as a live mutable package — edits to that folder are reflected immediately.

#### Method C — Tarball (`.tgz`)

Add to `Packages/manifest.json`, again with `file:` plus a relative or absolute path to the tarball:

```json
{
  "dependencies": {
    "com.bytedance.pico.xr": "file:../Packages/com.bytedance.pico.xr-0.13.1.tgz"
  }
}
```

- Recommended for shipping a frozen, version-locked SDK to a team.

#### Method D — Embedded package

Copy the SDK folder into `Packages/` directly:

```
<project>/Packages/com.bytedance.pico.xr/
    package.json
    Runtime/...
    Editor/...
```

- Folder name must match `package.json`'s `"name"` field.
- No `manifest.json` entry is required — Unity auto-detects embedded packages.
- Typical when migrating from `Assets/` placement of the legacy SDK.

Preparation example (Unity 2022.3): `$PROJECT_ROOT/Packages/manifest.json` has no SDK dependency:

```json
{
  "dependencies": {}
}
```

The approved `$PROJECT_ROOT/Packages/com.bytedance.pico.xr/package.json` identifies the package:

```json
{
  "name": "com.bytedance.pico.xr",
  "version": "0.13.1"
}
```

With the remaining version, legacy-removal, define and code checks satisfied, this layout passes the file-preparation gate without adding a synthetic SDK manifest entry. This is source-preparation evidence only; package resolution and compilation still require the headless evidence above. For Unity 6000+, stage its MCP/Assistant prerequisites independently without converting the embedded SDK into a manifest dependency.

## Common Pitfalls

- **Forgetting the scripting define.** This is the #1 source of confusion: SDK installed, namespaces renamed, but compile fails with `CS0103: 'PXR_MixedReality' / 'PXR_System' / 'PXR_Plugin' does not exist`. Cause: `ENABLE_PICO_XR_SDK` (or `ENABLE_PICO_OPENXR_SDK`) missing from `scriptingDefineSymbols` in `ProjectSettings.asset`. Adding it makes hundreds of errors disappear at once.
- **Embedded legacy SDK not removed.** When the old SDK lives as `Packages/PICO Unity Integration SDK-3.x-yymmdd/` (not in `manifest.json`), simply editing `manifest.json` does nothing. The folder must be physically deleted. After deletion, the AI must list `Packages/` again and confirm the folder is gone — Windows path quoting bugs frequently make a delete look successful when it wasn't.
- **`Pico.Platform` only partially renamed.** Renaming the top-level using is not enough. Files using services or `Message<T>` must add `using ByteDance.PICO.Platform.Service;`, `using ByteDance.PICO.Platform.Framework;`, and (for CLIB enums like `GameConnectionEvent`/`GameInitializeResult`) `using ByteDance.PICO.Platform.CLIB;`. See the namespace-split table at the top.
- **Sed-style regex eats `.Models`.** Always replace `using Pico.Platform.Models;` _before_ `using Pico.Platform;`, otherwise a greedy regex on the latter consumes the `.Models` line.
- **`unity projects upgrade` opens the broken project in the GUI Editor.** Calling it during Phase B (when SDK swap / namespace replace / define add are not yet done) launches Unity against a still-broken project, triggering an avalanche of compile errors, popups, and possibly destructive auto-import side effects. **Don't run it.** Set the Editor version by editing `ProjectSettings/ProjectVersion.txt` in place — Unity only reads that file, no Editor launch is needed.
- **`ProjectVersion.txt` mismatch breaks `unity run`.** If the file still pins the old version, `unity run` reports "Editor X.Y.Z is not installed". Either patch the file (preferred) or pass `--editor-version <version>` explicitly to `unity run`.
- **PowerShell silently no-op'ing through `Bash`.** `powershell -Command "..."` from this skill's `Bash` tool may echo the command without executing it (variables get stripped). Use `powershell -NoProfile -ExecutionPolicy Bypass -File <script.ps1>` instead and write the actual PowerShell to a temporary file.
- **Unresolved namespaces** because `using Unity.XR.PXR;` / `using Unity.XR.OpenXR.Features.PICOSupport;` were not updated to the `ByteDance.PICO.*` equivalents.
- **Duplicate assemblies / native libs** when the old package or its shared modules (Platform, Spatializer, Enterprise, TobSupport) weren't fully removed before importing the unified SDK.
- **OpenXR features missing** because `ENABLE_PICO_OPENXR_SDK` isn't defined — the OpenXR backend code is compiled out without it.
- **No XR loader enabled / Unity version too low** — the unified SDK needs Unity 2022.3+ and the PICO (or OpenXR) provider re-enabled in XR Plug-in Management.
- **Missing Unity 6000 MCP prerequisites** — PICO XR can compile while `com.bytedance.pico.mcp-extensions` or `com.unity.ai.assistant` is absent, but PICO MCP tools will not become available. For Unity `6000.0+`, install and resolve both packages before declaring the migration complete.
- **Touching XR Plug-in Management before Phase B finishes** — Phase B may rewrite settings; configure it only in Phase C.
- **Silently switching backends** (PXR ↔ OpenXR) — different namespaces and components; do not switch unless the developer explicitly asked, and treat it as an intentional rewrite.

## Deprecated / changed PICO APIs (sanity-check after namespace replace)

Many `PXR_Input`, `PXR_MotionTracking`, `PXR_System`, `PXR_Boundary`, `PXR_FoveationRendering` members were deprecated/removed/renamed in recent versions:

- Many haptics / face APIs are deprecated.
- Body Tracking and Motion Tracker callbacks were renamed (e.g. `MotionTrackerConnectionAction`, `MotionTrackerPowerKeyAction`, `RequestMotionTrackerCompleteAction` replaced older equivalents).
- `Action<int> SessionStateChanged` became `Action<XrSessionState> SessionStateChanged`.

Cross-check against the official changelog (https://developer.picoxr.com/document/updates-unity/) for the exact starting and target versions before applying replacements.

## Verification

- Read back the Q2-specific source evidence (project manifest for Methods A–C; approved package directory and its own `package.json` for Method D) and fresh resolved package metadata to verify the selected SDK source and required package identities. Do not require a synthetic SDK manifest entry for an embedded package.
- Confirm each approved legacy package or directory is gone and no deletion or replacement exceeded the confirmed scope.
- Record the validated project root and actual manifest/embedded legacy package identities before mutation; without them, stop migration and hand off to `pico-unity-package-manager`.
- Record one approved backend with configuration evidence or explicit choice. Dual packages never imply PXR; missing or conflicting configuration requires the conditional choice before writing.
- Verify the chosen backend define is present and the opposite define is absent in each modified target; include any removal in approval. Verify package identities, namespace/assembly rewrites, Unity 6000 prerequisites when applicable, and the clean Phase B compile log before handoff.
- Report Phase C device/runtime verification as pending until the developer supplies that evidence; static inspection and compilation do not establish runtime success.

## References

- Documentation: https://developer.picoxr.com/document/unity/
- Changelog / updates: https://developer.picoxr.com/document/updates-unity/
- Always verify the exact unified-package version, install source, and loader steps against the build the developer actually installs.
