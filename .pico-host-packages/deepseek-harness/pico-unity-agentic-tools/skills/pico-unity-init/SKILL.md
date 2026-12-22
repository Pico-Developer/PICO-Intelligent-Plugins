---
name: pico-unity-init
description: >-
  One-time PICO Unity project initialization wizard. Use it when the developer
  invokes `/pico-unity-init`, or when pico-project-setup or another PICO Unity
  Skill continues it because a task needs a working PICO Unity project that has
  not completed initialization, such as creating a Unity project in an empty
  directory or developing in a Unity project without the PICO packages. Do not
  activate it for Unity questions that change no project, or once
  initialization has completed. On
  invocation, inspect `.pico-cli/config.json`: when
  `pico_unity_init_completed` is `true`, skip initialization and report that it
  has already run; when the field is absent or not `true`, run the initialization
  once. Empty projects use pico-cli to create a PICOXR, OpenXR, or PICOSpatial template;
  valid existing Unity projects receive incremental package setup. Record the selected
  development `mode` as `picoxr`, `openxr`, or `picospatial`, prepare Android,
  open the project, and set the completion marker only after success.
license: 'Apache-2.0'
---

# pico-unity-init

For bundled Python scripts, load `pico-env-doctor` and follow its Python script readiness
section before the first invocation. Use verified system or managed uv Python, preserving this
Skill's installation/network policy, pinned dependencies and any prepared interpreter.

PICO Unity project one-time initialization wizard. It runs in two ways:

- **Direct**: the developer invokes `/pico-unity-init`.
- **Continued**: `pico-project-setup` has configured the project for Unity, or another PICO Unity Skill such as `spatialml` found the PICO Unity SDK missing, and the current task needs a working PICO Unity project. The developer does not need to type `/pico-unity-init`. When initialization finishes, return to the original task in the same session.

Do not run it for a Unity question that changes no project, such as an API explanation or a knowledge lookup. Once invoked, the value of `pico_unity_init_completed` in `.pico-cli/config.json` is the sole completion signal. The existence of the file by itself is not a completion signal. This skill has no reset or post-init repair mode.

## When to Use

- First-time PICO Unity project initialization and configuration
- Setting up PICO XR SDK packages and project settings in a new Unity project
- Configuring Unity build settings for PICO platform

## When NOT to Use

- Adding building blocks after initialization — use `pico-unity-buildingblocks`
- Package management after setup — use `pico-unity-package-manager`
- Spatial SDK (Android/Kotlin) projects — use `pico-project-setup` with spatial platform

## Pre-trigger check (GUARDRAIL)

1. Resolve the absolute engineering project path from the user or calling continuation (hereafter `$PROJECT_ROOT`), not the session cwd. Preserve any distinct resource workspace root in configure and later diagnostics: `pico-cli doctor --project "$PROJECT_ROOT" --workspace-root <session-root>`, including the same pair for an approved `--fix`. Doctor `--project` alone does not infer a resource association from parent directories; do not guess a parent or create a mapping. The project name `project_name` is the basename of `$PROJECT_ROOT`; there is no need to ask the developer.
2. If `$PROJECT_ROOT/.pico-cli/config.json` exists, parse it before doing anything else. Do not decide from file existence alone:
   - **`pico_unity_init_completed` is exactly `true`** → stop immediately without asking questions, changing files, installing packages, or opening Unity. On a direct invocation, reply exactly: `pico-unity-init has already been used`. On a continued run, say nothing about initialization and return to the original task. Do not delete `.pico-cli/config.json` for an SDK refresh or repair, and do not tell the developer to delete it. Route post-init package changes to `pico-unity-package-manager`, which uses `pico_xr_package` after the Unity Editor and MCP bridge are running. If the bridge is unavailable, ask the developer to restore the Editor/MCP connection first; do not fall back to rerunning initialization or editing `Packages/manifest.json`. A full project reset is a separate destructive workflow outside this skill and requires explicit authorization plus a backup.
   - **The field is absent or not `true`** → initialization has not completed under this contract. Continue with the initialization flow below. Preserve unrelated existing config fields when writing the final config.
   - **The file is malformed JSON** → stop and report the parse error. Do not overwrite it or treat it as an uninitialized project.
3. If `$PROJECT_ROOT/.pico-cli/config.json` does not exist, continue with the initialization flow below.

> This skill is executed by the **local agent running on the developer's own machine**. All file reads/writes and command execution act directly on the **developer's local project directory**. Always use the local shell (local `bash`) and local file operations directly; no remote sandbox is involved, and there is no need to go through proxy tools such as `mira_local_*`.

## Initialization flow overview

**Emptiness check first → branch handling**:

- **Valid existing Unity project** (Stage B): do not copy a template; directly **incrementally install the 3 packages** (AI Assistant / Unity MCP Extensions / PICO Unity SDK XR), skipping or upgrading based on existing dependency state.
- **Empty project** (Stage C → D): call `pico-cli project create` with the selected `mode` as an explicit Unity `--template` and with explicit `$PROJECT_ROOT`. The CLI delegates template acquisition, validation, and copying to Primer. After creation succeeds, modify `productName` / `ProjectVersion.txt` and install the 3 packages.
- **Incomplete or invalid Unity project layout**: report every missing, wrong-type, or invalid core path and stop before collecting preferences or changing the project. Do not treat it as an empty project and do not attempt automatic repair.

**Shared wrap-up**: after preparing the Editor and Android modules, both branches run the [shared environment check](references/environment.md) before opening the project with `unity open ... --build-target Android`. Verify Hub availability before Hub guidance, reconcile any required browser login, and separately verify terms and an active Editor license. Confirm the target project opened past those blockers before finalization. These checks do not depend on MCP tools.

---

### Stage A — Read-only probing (do not ask the developer; run first)

Before popping up any form, complete the following read-only probing (shared by all branches):

1. **Classify the core Unity layout** (highest priority) using these three paths and expected types:

   - `$PROJECT_ROOT/Assets/` must be a directory.
   - `$PROJECT_ROOT/Packages/manifest.json` must be a regular file.
   - `$PROJECT_ROOT/ProjectSettings/ProjectVersion.txt` must be a regular file.

   Classify the project without changing it:

   - All three core paths are missing → **empty project**. Continue to Stage C → D. Other files such as `.git/`, `.gitignore`, or `README.md` do not make the directory an existing Unity project.
   - All three core paths have the expected types → **candidate existing Unity project**. Continue with the metadata validation below.
   - Any other combination, including a core path that exists with the wrong type → **incomplete or invalid Unity project layout**. List every missing or wrong-type core path, then stop. Do not open the form, copy a template, modify any project file, install packages, open Unity, or write `pico_unity_init_completed`. Do not create the missing paths or otherwise attempt automatic repair.

2. **Validate candidate project metadata** before classifying it as a valid existing Unity project:

   - Parse `$PROJECT_ROOT/Packages/manifest.json`. It must be valid JSON with a top-level object and a `dependencies` object.
   - Read `m_EditorVersion` from `$PROJECT_ROOT/ProjectSettings/ProjectVersion.txt`. It must be present and contain a recognizable Unity version with a numeric major version.
   - If either validation fails, classify the project as an **incomplete or invalid Unity project layout**, report the exact file and reason, and stop with the same no-change guarantees as above. Do not overwrite malformed metadata or silently substitute defaults.

3. **Additional reads for valid existing Unity projects**: retain the validated `m_EditorVersion` for the low-version gate in Stage B and the validated `dependencies` for the package checks in Stage B.
4. **Check installed editors** (only needed for empty projects): run `unity editors --installed` to split candidate Unity 6+ LTS versions into "installed / not installed" groups. **For a valid existing Unity project, if Stage B does not change the version, you may skip this step to save time.**

---

## Stage B — Valid existing Unity project branch (runs first; goes straight to incremental installation)

**Enter Stage B only when Stage A confirms that all three core paths have the expected types and both metadata files pass validation. Do not enter this branch merely because one core path exists. Execute B.1 → B.6 in order.**

### B.1 Low-version gate

- **Current version < Unity 6 (major version < 6000)**: ask "The current project's Unity version is `xxx`, which is below Unity 6. Upgrade?"
  - Choose "No" → **exit initialization immediately** (do not write config, do not continue).
  - Choose "Yes" → let the developer select a target Unity 6+ LTS version in the B.2 form.
- **Current version ≥ Unity 6**: ask "The current project's Unity version is `xxx`. Change the version?"
  - Choose "No" → keep the current version as `unity_version`; the B.2 form no longer shows the version selection item.
  - Choose "Yes" → the B.2 form requires selecting a target Unity 6+ LTS version.

### B.2 Minimal form collection (valid existing Unity project)

A valid existing Unity project does not copy a template, but the config still requires one concrete development mode. Reuse a valid existing `mode`, or map a legacy `sdk` value (`picoxr` → `picoxr`, `openxr` → `openxr`, `spatial` → `picospatial`). If neither is available, collect `mode` in the form. The form **collects only necessary preferences**:

| Field           | Control       | Options                           | When shown                                     |
| --------------- | ------------- | --------------------------------- | ---------------------------------------------- |
| `mode`          | Single-select | `picoxr`, `openxr`, `picospatial` | Only when it cannot be reused or migrated      |
| `unity_version` | Single-select | See "Version options" below       | Only when B.1 chose "upgrade / change version" |
| `devices`       | Multi-select  | `PICO Space Pro`, `pico 4 ultra`  | Always (**required, at least one**)            |
| `business_type` | Single-select | `Yes`, `No`                       | Always                                         |

> The values and mapping rules for `devices` and `business_type` are the same as in Stage C.

### B.3 Reconcile bootstrap package dependencies (core logic)

Complete the compatibility preflight without modifying `Packages/manifest.json`. Only after every blocking decision is resolved may you build the full dependency change and commit it once. **Preserve all of the developer's other existing dependencies; only make incremental additions/changes.**

> **Why init writes the manifest directly (bounded exception):** `AGENTS.md` and `pico-unity-package-manager` forbid hand-editing `Packages/manifest.json` and require every package change to go through the `pico_xr_package` MCP tool. Initialization is the explicit exception: the Unity Editor is not open yet and the MCP bridge is not running, so `pico_xr_package` is unavailable — and MCP Extensions (which backs that bridge) is itself one of the packages installed here. Direct manifest writes are therefore limited to this bootstrap step. Once init finishes and the Editor/MCP bridge is up, all subsequent package changes must go through `pico_xr_package`.

#### B.3.1 Read-only compatibility preflight

Use the validated dependency snapshot retained by Stage A to determine every package action before writing anything:

1. **AI Assistant (`com.unity.ai.assistant`)**:
   - Present with a non-empty dependency value → preserve it; capture that value as `expected_ai_assistant_version` before any bootstrap write. Do not downgrade an existing version to a Skill example.
   - Not present → plan to add `2.17.0-pre.1`, the fallback for an existing project without a template baseline; capture it as `expected_ai_assistant_version`. This fallback does not override the version supplied by a new-project template.
   - If package resolution later rejects the preserved or fallback version for the selected Editor, stop and report the compatibility error without writing the completion marker.
2. **Unity MCP Extensions (`com.bytedance.pico.mcp-extensions`)**:
   - Not present → select the dependency address now: SSH by default; if the developer has not configured a GitHub SSH key, use HTTPS as described in Stage D.4. Plan to add that selected address.
   - Already present and pointing to that repository → plan no change and preserve its existing address and ref.
3. **Required PICO SDK dependency keys**: evaluate these three keys independently. The state of `com.bytedance.pico.xr` must not suppress either sibling check.
   - **PICO Unity SDK XR (`com.bytedance.pico.xr`)**: when present, try to read its version from the git URL `#ref`, then from `Library/PackageCache/com.bytedance.pico.xr@*/package.json`.
     - Not present → plan to add only the XR value listed in B.3.2.
     - Version ≥ 6.0.0 → plan no XR change; preserve its existing address and ref.
     - Version < 6.0.0 → ask: "The detected PICO Unity SDK (XR) version `xxx` is below 6.0.0. Upgrade to 6.0.0?"
       - Choose "No" → exit initialization immediately. If the developer declines any blocking change, exit with the original manifest unchanged; do not write config or alter any other project file.
       - Choose "Yes" → plan to replace only the XR key with the value in B.3.2.
     - Version cannot be determined → plan no XR change and report: "PICO SDK XR is present but its version is unknown; upgrade skipped. Missing required sibling dependencies will still be repaired during initialization. After initialization completes and the Unity Editor/MCP bridge are running, route an explicit XR refresh request to `pico-unity-package-manager`." Do not tell the developer to change the `#ref`, `Packages/manifest.json`, or `Packages/packages-lock.json` manually.
   - **PICO Spatial Adapter (`com.bytedance.pico.spatialadapter`)**:
     - Not present → plan to add its value from B.3.2.
     - Present → plan no change; preserve its existing address and ref.
   - **glTF exporter (`com.plattar.unitygltf`)**:
     - Not present → plan to add its value from B.3.2.
     - Present → plan no change; preserve its existing address and ref.

A current or unknown XR version must not suppress checks or repairs for missing Spatial Adapter or glTF dependency keys.

This phase is read-only: do not write AI Assistant or MCP Extensions first and defer the SDK decision.

#### B.3.2 Build one complete dependency delta

Build one complete dependency delta in memory from the original validated manifest and the resolved preflight decisions:

- Add `com.unity.ai.assistant` with the captured `expected_ai_assistant_version` only when missing; preserve the preflight value when already present.
- Add `com.bytedance.pico.mcp-extensions` with the selected SSH or HTTPS address only when it is missing.
- Apply each required SDK dependency decision independently, using these values only for a key whose preflight action was add or replace:
  ```json
  "com.bytedance.pico.spatialadapter": "https://github.com/Pico-Developer/PICO-Unity-SDK.git?path=/SpatialAdapter#main",
  "com.bytedance.pico.xr": "https://github.com/Pico-Developer/PICO-Unity-SDK.git?path=/XR#main",
  "com.plattar.unitygltf": "https://github.com/Pico-Developer/gltf-exporter.git?path=package/com.plattar.unitygltf#master"
  ```
- Never replace a present Spatial Adapter or glTF dependency solely because XR is missing or upgraded. Never skip a missing Spatial Adapter or glTF dependency solely because XR is current or its version is unknown.
- Leave every package whose preflight action was "no change" untouched, including its existing address or ref.

If the resulting dependency object is identical to the original, skip the manifest write.

#### B.3.3 Commit the manifest once

Apply the resolved delta as one atomic manifest update: preserve the original top-level object, replace only its `dependencies` value with the in-memory result, write valid JSON to a temporary sibling file in `$PROJECT_ROOT/Packages/`, parse that staged file to validate it, then atomically replace the original manifest. If staging or validation fails, remove the temporary file, leave the original manifest unchanged, report the error, and stop. Re-read the committed manifest, verify all planned values, and verify that all three required SDK dependency keys (`com.bytedance.pico.xr`, `com.bytedance.pico.spatialadapter`, and `com.plattar.unitygltf`) are present before continuing to B.4. If any required key is missing, report it and stop without writing the completion marker.

### B.4 Sync `ProjectVersion.txt` (only when B.1 chose to change the version)

If B.1 chose "upgrade / change version", set `m_EditorVersion` and `m_EditorVersionWithRevision` in `$PROJECT_ROOT/ProjectSettings/ProjectVersion.txt` to the `unity_version` selected in B.2.

### B.5 Prepare the Unity version

Refer to [references/unity-versions.md](references/unity-versions.md):

- If `unity_version` comes from the "not installed" list → `unity install <unity_version> -m android` (bundle-installs Android Build Support; this takes a while — inform the developer before running).
- If it comes from the "installed" list or you keep the current version → `unity install-modules -e <unity_version> -m android` to confirm Android is installed (check the **Status** column in the output; skip if already installed).

### B.6 Open the project and write the completed config

- Before registering/opening the project, complete [Before opening Unity](references/environment.md), Steps 1–3. Use `scripts/environment.py` for the probes and any required login. Continue only with `ready_to_open=true`; an already valid license does not require browser login unless the requested operation needs an account.
- Run `unity projects add $PROJECT_ROOT`; then run:
  ```bash
  unity open $PROJECT_ROOT --build-target Android
  ```
  `--build-target Android` is passed directly to the Unity Editor (equivalent to the official Editor launch argument `-buildTarget Android`); Unity switches the Active Build Target to Android during startup — no need to switch manually afterward, and no dependency on any MCP tool.
- If the local `unity` wrapper does not recognize `--build-target`, use the equivalent form (pass the argument through to the Editor):
  ```bash
  unity open $PROJECT_ROOT -- -buildTarget Android
  ```
  or directly `.../Unity -projectPath $PROJECT_ROOT -buildTarget Android`.
- If Unity reports "requested build target is not supported / Android module missing" on startup → go back to B.5 and use `unity install-modules -e <unity_version> -m android` to install Android Build Support, then re-run the `unity open` above.
- Complete [Before opening Unity](references/environment.md), Step 4: verify the target project actually opened past terms/license blockers, then recheck the environment. An accepted launch alone does not establish completion. Stop without the completion marker when opening fails, is cancelled or cannot be verified.
- Immediately before finalizing, re-read `Packages/manifest.json`, verify AI Assistant still equals the value captured before bootstrap changes, and verify that all three required SDK dependency keys (`com.bytedance.pico.xr`, `com.bytedance.pico.spatialadapter`, and `com.plattar.unitygltf`) are still present. If any is missing, stop and do not write `pico_unity_init_completed: true`.
- Only after that dependency verification, all other preceding initialization steps have succeeded, terms and valid license have been reverified, and the target project has opened past those blockers, merge `project_name`, `mode`, `unity_version`, `platform` (fixed `android`), `devices`, `business_type`, and `pico_unity_init_completed: true` into `$PROJECT_ROOT/.pico-cli/config.json`. Preserve unrelated existing fields, remove the obsolete `sdk` field if present, and write valid JSON atomically. See [references/config-schema.md](references/config-schema.md). If `.pico-cli/` does not exist, create it first.
- Perform that final merge with the bundled `scripts/write_config.py` helper. It checks all five bootstrap dependencies and the captured AI Assistant version before writing; a mismatch leaves the config unchanged. Do not recapture the expected version from the final manifest to bypass a mismatch. Resolve the directory containing this `SKILL.md` as `$PICO_INIT_SKILL_DIR`, and pass one `--device` argument for each selected device. For example:
  ```bash
  python3 "$PICO_INIT_SKILL_DIR/scripts/write_config.py" \
    --project-root "$PROJECT_ROOT" \
    --project-name "$project_name" \
    --mode "$mode" \
    --unity-version "$unity_version" \
    --device "PICO Space Pro" \
    --business-type "$business_type" \
    --expected-ai-assistant-version "$expected_ai_assistant_version" \
    --editor-open-verified
  ```
- If any initialization step fails or the developer cancels/exits at an earlier gate, do **not** write `pico_unity_init_completed: true`; a later run, direct or continued, may resume the one-time initialization.

---

## Stage C — One-shot form collection for empty projects

**Only executed when Stage A determines the project is empty.** Merge into **a single form** collected all at once:

| Field           | Control       | Options                           | When shown                          |
| --------------- | ------------- | --------------------------------- | ----------------------------------- |
| `mode`          | Single-select | `picoxr`, `openxr`, `picospatial` | Always                              |
| `unity_version` | Single-select | See "Version options" below       | Always                              |
| `devices`       | Multi-select  | `PICO Space Pro`, `pico 4 ultra`  | Always (**required, at least one**) |
| `business_type` | Single-select | `Yes`, `No`                       | Always                              |

> **`devices` is required**: if the developer submits without selecting any device, prompt "Please select at least one target device" and require re-selection; only after validation passes may Stage D begin.
>
> **`business_type` value mapping**: the form question is "**Are you developing an enterprise edition?**" with options "Yes / No". **"Yes" → `business_type = toB`; "No" → `business_type = toC`**. Store the final mapped value when writing config.json.

**Version options (refer to [references/unity-versions.md](references/unity-versions.md)):** use the `unity editors --installed` results from Stage A to split into "installed / not installed" groups for display.

---

## Stage D — Batch execution after empty-project submit

### D.1 Create the template with `pico-cli`

Before creating any project files, inspect the installed CLI:

```bash
pico-cli --version
pico-cli project create --help
```

Confirm that the help exposes Unity `--template` values `picoxr`, `openxr`, or `picospatial`, and `--format json`. If the CLI is missing, either inspection command fails, or these options are unavailable, stop and report the installed version and exact missing capability. Route an installation or upgrade request to `pico-env-doctor`, then retry D.1 only after the supported interface is verified.

Pass the form's selected lowercase `mode` unchanged as the Unity template identifier. Primer maps `picoxr` to `PICOXR`, `openxr` to `OpenXR`, and `picospatial` to `PICOSpatial`:

```bash
pico-cli project create \
  --sdk-type unity \
  --template "$mode" \
  --dir "$PROJECT_ROOT" \
  --format json
```

`pico-cli` delegates Unity creation to its bundled Primer engine. Primer shallow sparse-clones the selected template directory from `https://github.com/Pico-Developer/PICO-Unity-Project-Templates.git`, validates the Unity layout, copies hidden files, preserves existing `.git` and `.pico-cli` metadata, merges `.gitignore`, and cleans its temporary clone. Keep the explicit output directory even when the shell's working directory differs from `$PROJECT_ROOT`. A file conflict is a creation failure; do not add `--force` automatically or delete existing project files.

All three templates depend on GitHub HTTPS and a local Git executable. There is no second shell clone, local-template fallback, or alternate acquisition path in this Skill. On a network, SSL, Git, or GitHub failure, report the Primer/pico-cli diagnostic and retry this stage only after access is restored. Keep the selected mode; do not substitute another template, reproduce the clone manually, or repeat the same GitHub download through a separate shell script.

Continue only when the process exit code is `0` and the parsed JSON result's top-level `tool_status` is `SUCCESS`. On a nonzero exit, `PARTIAL` or `FAILED` result, missing `tool_status`, malformed output, or cancellation, do not continue to D.2-D.6 and do not write `pico_unity_init_completed: true`. Report `errors[0].message` when present; otherwise use `summary` or command stderr.

After CLI success, re-read `$PROJECT_ROOT` using the Stage A core-path and metadata validation. If the generated project is incomplete or invalid, report the exact path/reason and stop with the same failure rules. Otherwise continue to D.2; the selected `unity_version` is applied there regardless of the template's default version.

**Re-align the project configuration**: the CLI preserves the managed `.gitignore` block. After verified template creation, retain the existing Host configuration handoff before D.2:

```bash
pico-cli project configure --platform unity --agent-tool current --yes --project "$PROJECT_ROOT" --format json
```

Keep `$PROJECT_ROOT` as the explicit engineering target. If setup used a distinct resource workspace root, append the same `--workspace-root <session-root>`; do not write a second Host configuration in the child project. This restores the managed `.gitignore` block and records the Unity platform. On `AGENT_HOST_UNRESOLVED`, retry with the earlier explicit Host id. Report other failures without claiming configuration completion; file initialization may continue.

Read `data.continuation.guidance[]` and the matching `data.continuation.skills[].path`; use `data.continuation.mcpAfterReload[]` only for any retained native entries needing Host loading/approval. For subsequent MCP work, discover the global user-level `unity-mcp` MCP in the Host catalog, accepting hyphen/underscore normalization and `mcp__` prefixes. Call only exact advertised names and verify the required native operation tools are visible before using them. Follow `data.hostActions[]` for trust or resource discovery; installing the platform Skills does not prove relay or Editor readiness.

### D.2 Template post-processing: fix productName and ProjectVersion

After the template is generated, make two overrides:

#### D.2.1 Modify `productName` in `ProjectSettings/ProjectSettings.asset`

Change the value of the `productName` field to the **current project directory name** (i.e., `project_name` = basename of `$PROJECT_ROOT`).

`ProjectSettings.asset` is in Unity's YAML format; make a **precise line replacement** (only change the `productName:` line, do not touch other fields):

```bash
sed -i '' -E "s|^(  productName: ).*$|\\1${project_name}|" "$PROJECT_ROOT/ProjectSettings/ProjectSettings.asset"
# For GNU sed (Linux), just drop the '' argument: sed -i -E "..."
```

If `project_name` contains spaces or special characters, escape as needed first to ensure the written YAML is valid.

#### D.2.2 Modify `ProjectSettings/ProjectVersion.txt`

Change `m_EditorVersion` and `m_EditorVersionWithRevision` to the `unity_version` selected in the form (same logic as Stage B.4). The template's default version may differ from the selected version and must be overwritten.

### D.3 Prepare the Unity version

Same as Stage B.5:

- Not installed → `unity install <unity_version> -m android`.
- Installed → `unity install-modules -e <unity_version> -m android` to add Android (skip if already installed).

### D.4 Install bootstrap package dependencies

After the empty-project template is generated, use its `Packages/manifest.json` as the dependency baseline. Before any bootstrap write, capture the non-empty `com.unity.ai.assistant` value as `expected_ai_assistant_version`. If it is missing or invalid, stop and report the template error. Preserve that exact value; the existing-project fallback in B.3 does not apply to a new template.

**Add only missing entries from the following four keys; preserve every dependency already supplied by the template, including its address and ref.** If no key is missing, skip the manifest write. When additions are needed, use the atomic update procedure in B.3.3:

> **Bounded exception (same as B.3):** writing these keys straight into the manifest is allowed only because the Unity Editor is not open yet and the `pico_xr_package` MCP tool is not available during init bootstrap. After initialization completes and the Editor/MCP bridge is running, all package changes must go through `pico_xr_package` — do not hand-edit the manifest post-init.

```json
"com.bytedance.pico.mcp-extensions": "git@github.com:Pico-Developer/Unity-MCP-Extensions.git",
"com.bytedance.pico.spatialadapter": "https://github.com/Pico-Developer/PICO-Unity-SDK.git?path=/SpatialAdapter#main",
"com.bytedance.pico.xr": "https://github.com/Pico-Developer/PICO-Unity-SDK.git?path=/XR#main",
"com.plattar.unitygltf": "https://github.com/Pico-Developer/gltf-exporter.git?path=package/com.plattar.unitygltf#master"
```

Re-read the written manifest, verify that AI Assistant still equals `expected_ai_assistant_version`, and verify that all three required SDK dependency keys (`com.bytedance.pico.xr`, `com.bytedance.pico.spatialadapter`, and `com.plattar.unitygltf`) are present. If any is missing, report it and stop before opening Unity or writing the completion marker.

> **MCP Extensions address note**: SSH by default (`git@github.com:...`); if the developer has not configured a GitHub SSH key, or the local network blocks SSH port 22, switch to HTTPS:
>
> ```json
> "com.bytedance.pico.mcp-extensions": "https://github.com/Pico-Developer/Unity-MCP-Extensions.git"
> ```
>
> The common error `ssh: connect to host github.com port 22: Operation timed out` = SSH 22 is blocked; handle in priority order:
>
> 1. Switch directly to the HTTPS dependency (recommended, uses port 443);
> 2. Route SSH over 443: add to `~/.ssh/config`
>    ```
>    Host github.com
>      Hostname ssh.github.com
>      Port 443
>      User git
>    ```
>    then verify with `ssh -T git@github.com`;
> 3. Use a proxy / switch to a company intranet mirror source.

> **Network prerequisite**: Unity will actually access `github.com` when resolving the 4 git dependencies above. If the developer's machine cannot access github.com or authentication fails (SSH `Permission denied (publickey)`, HTTPS `Authentication failed`, or `Could not resolve host`), this is a network/authentication issue, not a manifest-syntax issue. Tell the developer to handle it per the 3 items above; once network/authentication is restored, Unity re-resolves the dependencies with no need to change other steps.

### D.5 Register and open the project (switch to Android on startup)

Before registering/opening the project, complete [Before opening Unity](references/environment.md), Steps 1–3. Use `scripts/environment.py` for the probes and any required login. Continue only with `ready_to_open=true`; an already valid license does not require browser login unless the requested operation needs an account.

```
unity projects add /path/to/$PROJECT_ROOT
unity open /path/to/$PROJECT_ROOT --build-target Android
```

- First `unity projects add`: add the project to Unity's known-projects list.
- Then `unity open ... --build-target Android`: let the Unity Editor switch the Active Build Target to Android **during startup**. `--build-target Android` is essentially equivalent to Unity's official Editor launch argument `-buildTarget Android`; the platform switch is performed by Unity itself — no need to switch manually after startup, and no dependency on any MCP tool.
- If the local `unity` wrapper does not recognize `--build-target`, use the equivalent form (pass the argument through to the Editor):
  ```bash
  unity open /path/to/$PROJECT_ROOT -- -buildTarget Android
  ```
  or invoke the Editor binary directly: `.../Unity -projectPath /path/to/$PROJECT_ROOT -buildTarget Android`.

> **The platform must be Android** (PICO devices only support Android builds). If Unity reports "requested build target is not supported / Android module missing / Android Build Support not installed" on startup:
>
> - When installing a new version, use `unity install <unity_version> -m android` (bundle install).
> - For an existing version, use `unity install-modules -e <unity_version> -m android` to add it.
>
> After adding it, re-run `unity open ... --build-target Android`.

Complete [Before opening Unity](references/environment.md), Step 4: verify the target project actually opened past terms/license blockers, then recheck the environment. An accepted launch alone does not establish completion. Stop without the completion marker when opening fails, is cancelled or cannot be verified.

### D.6 Write the completed config

Immediately before finalizing, re-read `Packages/manifest.json`, verify AI Assistant still equals the value captured before bootstrap changes, and verify that all three required SDK dependency keys (`com.bytedance.pico.xr`, `com.bytedance.pico.spatialadapter`, and `com.plattar.unitygltf`) are still present. If any is missing, stop and do not write `pico_unity_init_completed: true`.

Only after that dependency verification, D.1-D.5 have succeeded, terms and valid license have been reverified, and the target project has opened past those blockers, merge `project_name`, `mode` (`picoxr`, `openxr`, or `picospatial`), `unity_version`, `platform` (fixed `android`), `devices`, `business_type`, and `pico_unity_init_completed: true` into `$PROJECT_ROOT/.pico-cli/config.json`. Preserve unrelated existing fields, remove the obsolete `sdk` field if present, and write valid JSON atomically. See [references/config-schema.md](references/config-schema.md). If `.pico-cli/` does not exist, create only the directory needed for `config.json`; do not create `downloads/`.

Use the bundled `scripts/write_config.py` helper as shown in B.6, passing the empty-project form's selected `mode`, one `--device` argument per selected device, and `--editor-open-verified` only after verifying the actual open result.

If any initialization step fails or the developer cancels/exits at an earlier gate, do **not** write `pico_unity_init_completed: true`; a later run, direct or continued, may resume the one-time initialization.

---

## After completion

For dependent MCP work, follow [Unity MCP relay recovery](../pico-unity-buildingblocks/references/mcp-recovery.md)
when only recovery status or missing native tools remain. Keep a completed
project's initialization marker and resume the original request after recovery.

For dependent Unity MCP work, a missing relay may expose only `get_unity_relay_status` (discover
its exact advertised name). This is recovery status, not Unity Editor readiness or an operation tool.
Follow its hint to finish AI Assistant preparation, open the project, and enable Unity MCP under
`Edit > Project Settings > AI > Unity MCP`. If the Host supports MCP restart/reconnect, reconnect only `unity-mcp`
with the necessary approval, then rediscover and verify the required native operation tools are visible
before resuming the original task. Otherwise report the Host limitation and supported recovery action.
Do not promise hot recovery on the same transport. Do not require an entire session restart for relay recovery.
Report status-only discovery or missing operation tools as a blocker, separately from file initialization;
do not reset the completion marker or rerun initialization to repair a completed project's bridge.

Give the developer a brief report:

- Project type (empty / valid existing / incomplete or invalid Unity project layout);
- For an empty project, the **template source**: the selected `picospatial|picoxr|openxr` GitHub template created by `pico-cli project create` through Primer, including the explicit output directory;
- Unity version (if `ProjectVersion.txt` was rewritten, note the adjustment from `xxx` to the selected version);
- Handling result of the 3 packages: AI Assistant (**newly installed / existing or template version preserved**, report the captured and final versions), MCP Extensions (**newly installed / already present, skipped**), PICO SDK XR (including gltf-exporter and SpatialAdapter, 3 git dependencies total) (**newly installed / ≥6.0.0 skipped / <6.0.0 upgrade-overwritten / version unknown, skipped**);
- Target platform: switched by Unity on startup via `unity open ... --build-target Android`, noting whether it was "switched to Android by the CLI argument this time / switched to Android after installing Android Build Support and reopening";
- Selected devices and business type (`toB` / `toC`);
- Selected mode (`picoxr` / `openxr` / `picospatial`);
- Hub detection and any CLI/Hub guidance, local login outcome, verified terms/license state, and evidence that the target project opened past those blockers. Distinguish any recovered login timeout from an unverified upstream failure;
- The path where `config.json` was written and confirmation that `pico_unity_init_completed` is `true`.
