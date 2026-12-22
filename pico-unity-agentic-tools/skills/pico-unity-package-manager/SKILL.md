---
name: pico-unity-package-manager
description: >-
  Manage PICO Unity packages and samples with pico_xr_package, including guarded
  official com.bytedance.pico.xr Git repair and reload-safe mutations. Trigger for
  concrete package install/remove/update/query, installed package/version lists,
  named sample lists/imports, and generic PICO Unity SDK updates/upgrades without
  legacy-package evidence. Also owns ordinary updates/repairs of the unified SDK.
  NOT for detected or explicitly named legacy-to-unified migration; use
  update-pico-unity-sdk. NOT for feature configuration such as hand tracking or
  passthrough; use pico-unity-buildingblocks. MCP operations require a running
  Unity Editor with PICO MCP Extensions and a connected client; read-only
  filesystem inspection does not.
license: 'Apache-2.0'
---

# pico-unity-package-manager

## When to Use

- Installing, updating, or removing Unity packages for PICO XR
- Managing package samples and resolving package dependency conflicts
- Checking package versions or available PICO XR packages

- Generic PICO Unity SDK update/upgrade requests that have not established a legacy migration

## When NOT to Use

- Detected or explicitly named migration from `com.unity.xr.picoxr` or `com.unity.xr.openxr.picoxr` to `com.bytedance.pico.xr` — use `update-pico-unity-sdk`; it verifies package evidence and resolves the backend before any migration mutation. Its explicitly approved Phase B owns the bounded manifest exception.

- First-time Unity project setup — use `pico-unity-init`
- Building block configuration — use `pico-unity-buildingblocks`
- Spatial SDK package management — not applicable to Unity packages

## 1. Background

### Generic SDK update routing gate

For a generic PICO Unity SDK update/upgrade request, begin with read-only package
status: inspect the validated `$PROJECT_ROOT/Packages/manifest.json` dependency
keys and `$PROJECT_ROOT/Packages/*/package.json` names, and use
`pico_xr_package(action=list)` when its read-only tool pre-check passes. A missing
Editor/MCP bridge does not authorize installation or manifest edits; report the
missing capability and retain any filesystem inspection evidence.

- If `com.unity.xr.picoxr` or `com.unity.xr.openxr.picoxr` is detected and the
  requested update requires adopting `com.bytedance.pico.xr`, hand off to
  `update-pico-unity-sdk` with the original request, validated project root,
  package identities/locations, and known backend configuration. Do not remove
  or update legacy packages in this flow before its migration approval.
- Without legacy-package evidence, stay in this skill and use the applicable
  update/repair procedure (§4.6/§4.7). Do not infer legacy migration from a generic
  upgrade request, missing namespace errors, or confirmation that this is a
  PICO project. Read-only status does not authorize a package write; preserve
  the requested scope and require the target/source decisions of that procedure.

This skill is the **low-level package/sample subsystem** of the PICO Unity MCP
extension. It wraps a single MCP tool:

```
pico_xr_package(action, identifier?, packageName?, version?, sampleName?, overwrite?)
```

where `action` is one of:

| action          | parameters                                                             | purpose                                   |
| --------------- | ---------------------------------------------------------------------- | ----------------------------------------- |
| `list`          | —                                                                      | Snapshot of all installed packages        |
| `info`          | `packageName`                                                          | Is package X installed? At what version?  |
| `add`           | `identifier` (e.g. `com.unity.xr.hands` or `com.unity.xr.hands@1.5.0`) | Install / switch version                  |
| `remove`        | `packageName`                                                          | Uninstall                                 |
| `update`        | `packageName`, `version?` (explicit to change an installed package)    | Install missing / switch explicit version |
| `list_samples`  | `packageName`, `version?`                                              | Samples declared by the package           |
| `import_sample` | `packageName`, `sampleName`, `overwrite?`, `version?`                  | Copy a sample into Assets/Samples/…       |

The underlying C# layer is **idempotent**:

- Adding an already-installed package returns `status=already_present` (no-op).
- Removing a not-installed package returns `status=ok`, `data.changed=false`,
  and a "no change made" summary (no-op).
- Importing an already-imported sample returns `status=already_present` (no-op).
- Importing a sample whose **package is not installed** returns
  `status=skipped` with a `warning` — DO NOT treat as failure; treat as
  "need to install the package first."

### MCP tool pre-check

Before any package call, inspect the AI IDE/CLI tool registry and compute the
tools required by the current package operation and its call chain:

- Read-only `list`, `info`, and `list_samples` require `pico_xr_package` only.
- Mutating `add`, `remove`, `update`, and `import_sample` require both
  `pico_xr_package` and `pico_xr_status`; the latter is required by the
  post-write settle loop if the result confirms a recompile-triggering change.
- An `info` pre-check in an "ensure installed" call chain may run with only
  `pico_xr_package`. If it determines that a write is needed, verify that
  `pico_xr_status` is visible before the first mutation.

Compute `missing_tools = required_tools - visible_tools`. If `missing_tools` is
not empty, STOP and report the exact missing tool names. Do not start the
available prefix of a partial call chain, and do not mutate a package when the
settle tool is absent.

If only `get_unity_relay_status` is exposed or required native tools are missing,
follow [Unity MCP relay recovery](../pico-unity-buildingblocks/references/mcp-recovery.md).
Restore the bridge before retrying; this is not permission to edit the manifest.

## 2. Result envelope

Every call returns a `PXR_MCP_Result`:

```json
{
  "status":  "ok" | "already_present" | "skipped" | "error",
  "summary": "human-readable one-liner",
  "warning": "set when status=skipped",
  "error":   "set when status=error",
  "data":    { ... raw Step 1 POCO ... }
}
```

Unity MCP may serialize only the standard `success`, `message`, and `data`
fields into the Host-visible response. Treat `message` as the visible summary
when `summary` is absent. For `remove`, use `data.changed` as the authoritative
mutation/reload signal; do not require the internal `status` field to be
visible.

When relaying outcomes to the user, echo the `summary`. When the status is
`skipped`, echo the `warning` and classify it by action and workflow context:

- An `info` pre-check inside an explicit install / "ensure installed" request
  may continue to `add` under §4.1. The same result from a read-only query means
  "not installed" and MUST NOT trigger a write.
- An `import_sample` whose warning says its package is not installed is
  **transitional** only when the user requested that import or the current
  building-block flow already authorized dependency resolution. Follow
  §4.2/§4.3 (auto-install + settle loop + one retry).
- For any other `skipped`, propose the obvious fix and ask the user to confirm.

## 3. Mandatory workflow: domain-reload-safe writes

Successful package changes trigger a Unity Editor recompile / domain reload.
After a successful `add`, `update`, or `import_sample`, run the **post-write
settle loop** before invoking another PICO MCP tool. For `remove`, settle only
when a successful result includes `data.changed=true`. A missing-package remove
returns `data.changed=false` and is a no-op; relay its `message` / `summary` and
continue without settling. The internal result is `status=ok`, but Unity MCP
may omit that field from the Host-visible response. `status=already_present`
is also a no-op and does not need a settle loop.

### Post-write settle loop

This is the single authoritative readiness loop for package changes and the
documented feature reload transitions in `pico-unity-buildingblocks`. Only
`pico_xr_status` uses this readiness predicate; each caller retains its own
result-driven reload boundary.

```
poll_pico_xr_status_until_ready(max_retries=10, interval_seconds=3):
    for i in 1..max_retries:
        try:
            r = call_mcp("pico_xr_status", {})
        except (tool_not_found, timeout, network_error):
            # Bridge is most likely mid-reload; just wait.
            sleep(interval_seconds)
            continue

        if r.success == true or r.status == "ok":
            return ok                # Editor is back online
        sleep(interval_seconds)

    return timeout("Unity did not become ready within "
                   + (max_retries * interval_seconds) + "s; "
                   + "ask the user to check the Unity Console for compile errors.")
```

This is the **only** correct way to bridge a domain reload from an external
MCP client.

This section owns `pico_xr_package` results only. Do not generalize its
mutating-action rule to every `pico_xr_*` feature mutation. Feature tools use
the result-driven boundary in `pico-unity-buildingblocks` §4.1: a normal
`status=ok` feature result does not require settling, while a documented
first-enable `status=skipped`, `data.recompiling=true` import transition does.

### When to call it

| Action          | Settle required?                  |
| --------------- | --------------------------------- |
| `list`          | No (read-only)                    |
| `info`          | No (read-only)                    |
| `list_samples`  | No (read-only)                    |
| `add`           | **Yes**                           |
| `remove`        | **Only when `data.changed=true`** |
| `update`        | **Yes**                           |
| `import_sample` | **Yes**                           |

## 4. Standard procedures

### 4.1 Install a package (idempotent)

```
1. Optional pre-check (only when user asked "make sure X is installed"):
     call pico_xr_package(action=info, packageName=X)
     - status=ok at desired version → tell user "already installed", STOP.
     - status=skipped (not installed) → continue.

2. call pico_xr_package(action=add, identifier=X[@version])
     - status=already_present → relay summary, STOP (no settle needed).
     - status=ok               → run post-write settle loop, then relay summary.
     - status=error            → relay summary + error, STOP and ask user.
```

### 4.2 Import a sample (idempotent)

```
1. call pico_xr_package(action=import_sample,
                         packageName=P, sampleName=S, overwrite=false)
     - status=already_present → relay summary, STOP.
     - status=skipped (warning="package P is not installed; ...")
         → fall back to 4.3 (auto-install then retry).
     - status=ok               → run post-write settle loop, then relay summary.
     - status=error            → relay summary + error, STOP and ask user.
```

### 4.3 Auto-install package then import sample

```
1. call pico_xr_package(action=add, identifier=P)
     - status=error            → STOP and ask user.
     - status=already_present  → relay summary, proceed directly to step 2 (no settle needed).
     - status=ok               → run post-write settle loop, then proceed to step 2.
2. call pico_xr_package(action=import_sample, packageName=P, sampleName=S)
     - status=already_present → relay summary, STOP.
     - status=ok              → run post-write settle loop, then relay summary.
     - status=skipped         → this is the one retry; relay summary + warning,
                                STOP and ask the user. Do NOT fall back to 4.3 again.
     - status=error           → relay summary + error, STOP and ask user.
```

### 4.4 Remove a package

```
call pico_xr_package(action=remove, packageName=X)
  - successful result, data.changed=true  → run post-write settle loop, then relay message / summary.
  - successful result, data.changed=false → relay the "no change made" message / summary; do not settle.
  - failed result                         → relay message / summary + error and STOP.
```

### 4.5 Query

```
- "What packages are installed?"
    call pico_xr_package(action=list) → render `data.packages` as a table.

- "Is X installed?"
    call pico_xr_package(action=info, packageName=X) →
      status=ok       → "X is installed at version <data.version>."
      status=skipped  → "X is NOT installed."

- "What samples does X expose?"
    call pico_xr_package(action=list_samples, packageName=X) →
      render `data.samples` (displayName + imported flag) as a table.
```

### 4.6 Update or repair a package

Before classifying a request as **post-init package repair**, inspect
`$PROJECT_ROOT/.pico-cli/config.json`:

- If the file parses and `pico_unity_init_completed` is exactly `true`, the
  project is initialized under this contract and the repair may continue.
- If the file does not exist, or the field is absent or not `true`, STOP before
  any package mutation in this repair flow and continue `pico-unity-init` in the same
  session, preserving the engineering and resource roots. Follow its completion
  guard and confirmation steps, then return to the original repair request. The
  developer does not need to type `/pico-unity-init`. Do not continue initialization
  for a read-only package question.
- If the file is malformed JSON, STOP and report the parse error. Do not
  overwrite it or run a post-init repair.

Config existence alone does not mean initialization completed. This gate
applies only when a workflow claims to be post-init repair; it does not block
ordinary package operations that do not depend on initialization state.

```
1. For a registry package, call:
     pico_xr_package(action=update, packageName=P, version=V?)
     - To change an installed package, provide an explicit target `version`.
       Omitting `version` can install a missing package at the registry default,
       but an installed package may return `already_present`; that result does
       not prove it is the latest version.
     - status=already_present → relay summary, STOP (no settle needed).
     - status=ok              → run post-write settle loop, then relay summary.
     - status=skipped         → relay summary + warning, STOP and ask user.
     - status=error           → relay summary + error, STOP and ask user.

2. For an installed Git dependency, choose by source:
     - The official PICO Unity SDK (`com.bytedance.pico.xr`) pinned to its
       recognized moving branch uses the guarded refresh in §4.7; re-adding
       that exact captured Git URL there is the supported repair.
     - For any other Git dependency, the user must supply a different immutable
       tag or commit; call pico_xr_package(action=add, identifier=<new Git URL>)
       and apply the normal result handling above. Re-adding the same moving Git
       URL (for example, the same `#main` or `#develop` reference) may return
       `status=already_present`; treat that result as a no-op that does not
       refresh `Packages/packages-lock.json`.
     - Never remove the package, hand-edit `Packages/manifest.json` or
       `Packages/packages-lock.json`, or claim that a lock was refreshed
       without verification.
```

### 4.7 Guarded refresh of an initialized official PICO Unity SDK

Use this procedure only after the completion gate in §4.6 passes and either the
developer explicitly requests a refresh or an already-authorized SDK-dependent
workflow reports concrete stale/missing capability evidence. An unknown version
alone is not permission to mutate the project.

```
1. Run the Unity MCP connection pre-check. The project must be open and the
   bridge ready before any package mutation.
2. Read Packages/manifest.json and capture the exact value of
   com.bytedance.pico.xr without rewriting it.
3. Classify the captured value:
     - recognized official PICO-Unity-SDK Git URL whose ref is a known moving
       branch (the shipped default is
       https://github.com/Pico-Developer/PICO-Unity-SDK.git?path=/XR#main)
       → continue.
     - pinned commit or tag, local/file dependency, embedded package, registry
       version, custom/unrecognized source, or branch-uncertain Git ref
       → report BLOCKED, show the current value, and ask the developer for an
       explicit target identifier. Do not replace it automatically.
4. call pico_xr_package(action=add, identifier=<the exact captured Git URL>)
     - status=error           → relay summary + error and STOP.
     - status=skipped         → relay summary + warning, report BLOCKED, and STOP.
     - status=ok              → run the post-write settle loop.
     - status=already_present → relay the summary; do not settle or retry the
                                same request.
5. Verify the requested outcome:
     - rerun the original SDK-dependent operation or capability probe; for
       SpatialML this may be setup, doctor, or the original Pipeline Zoo install;
       or
     - for an explicit refresh-only request, read the resolved package/lock
       metadata and report the resolved revision as evidence.
   If the expected capability/target is still absent, report BLOCKED instead of
   looping the same package request.
```

Re-adding the exact recognized official moving Git URL is the guarded refresh
operation: the MCP implementation passes it to Unity Package Manager
`Client.Add`. Do not substitute generic
`pico_xr_package(action=update, packageName=com.bytedance.pico.xr)`, do not
remove the package first, and never route this post-init repair back to
`/pico-unity-init`.

## 5. Identifier hints

- Package names use reverse-DNS (e.g. `com.unity.xr.interaction.toolkit`).
- Pin a version with `@`: `com.unity.xr.hands@1.5.0`.
- Git URLs work too (`https://github.com/...` or `git@github.com:...`); the
  underlying `Client.Add` handles them. Pass them as `identifier` unchanged —
  the C# layer's `SplitIdentifier` recognises `git@` prefixes and won't
  mistake them for `name@version`.
- Prefer an immutable tag or commit when changing an installed Git dependency
  outside the guarded official PICO Unity SDK repair in §4.7. A moving branch
  reference such as `#main` is not a general refresh instruction.
- Common reverse-DNS names for PICO workflows:
  - `com.unity.xr.interaction.toolkit` — XRI
  - `com.unity.xr.hands` — XR Hands
  - `com.unity.xr.openxr` — OpenXR plug-in
  - `com.unity.inputsystem` — Input System
- Common sample displayNames for XRI 3.x: `Starter Assets`, `Hands Interaction Demo`,
  `Meta Gaze Adapter`, `XR Device Simulator`.
- Common sample displayName for `com.unity.xr.hands`: `HandVisualizer`.

## 6. Error & warning surfaces (LLM-facing)

| Returned `status` | What to tell the user                                                                   |
| ----------------- | --------------------------------------------------------------------------------------- |
| `ok`              | Echo `summary`. For `remove`, settle only when `data.changed=true`; `false` is a no-op. |
| `already_present` | Echo `summary` and explicitly say "no change made; existing state kept".                |
| `skipped`         | Echo `summary` + `warning`, then apply the typed rules below.                           |
| `error`           | Echo `summary` + `error`. Suggest checking Unity Console; do NOT retry blindly.         |

Typed `skipped` rules:

- `info` in a read-only query means "not installed"; report it without writing.
- `info` in an explicit install / ensure flow may continue to `add` under §4.1.
- `import_sample` with a missing-package warning in an already-authorized import
  or building-block dependency flow is **transitional**: follow §4.2/§4.3
  (auto-install + settle loop + one retry).
- Any other `skipped`, or the same package/sample import remaining `skipped`
  after its one retry, must stop and ask. A later `skipped` from a different
  documented building-block transition is classified by the owning workflow,
  not as a repeated package transition.

## 7. Anti-patterns (DO NOT)

- DO NOT start a package mutation unless both `pico_xr_package` and
  `pico_xr_status` passed the MCP tool pre-check.
- DO NOT skip the post-write settle loop when a mutating result confirms a
  reload-triggering change. A missing-package remove with `data.changed=false`
  is the explicit no-op exception and must not settle.
- DO NOT call `pico_xr_package(action=add)` followed by `import_sample` in the
  same agent turn without the settle loop in between.
- DO NOT hand-edit `Packages/manifest.json`. The bounded exceptions are `pico-unity-init` bootstrapping before the MCP bridge exists and explicitly approved Phase B of `update-pico-unity-sdk` (scope confirmation and read-back checks). Every other post-init package change goes through `pico_xr_package`.
- DO NOT hard-code package versions in your replies unless the user asks. Let
  the registry resolve "latest" when `version` is omitted.
- DO NOT classify `status=skipped` from its warning text alone. It is
  transitional only for the typed §2/§6 install or import contexts; follow the
  §4.1-§4.3 flow (settle loop + one retry) there. This mirrors the
  transitional-`skipped` exception in
  pico-unity-buildingblocks (`SKILL.md` §8 /
  `pico-unity-buildingblocks/references/orchestration.md` step C); keep the two
  skills consistent — stop-and-ask applies to non-transitional `skipped` or the
  same package/sample transition remaining `skipped` after its retry.
- DO NOT loop a failed `add` more than once without changing parameters; relay
  the error to the user and let them decide.
- DO NOT automatically replace pinned, local, embedded, registry, custom, unrecognized, or
  branch-uncertain PICO SDK sources during repair. Require an explicit target from the developer.
- DO NOT route an initialized project to `/pico-unity-init` for SDK repair.
- Outside the guarded official PICO Unity SDK repair in §4.7, do not present the
  same moving Git URL as a package repair. An `already_present` result means no
  change was made; require a user-supplied different immutable tag or commit.
