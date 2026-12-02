---
name: scene-inspector
license: 'Apache-2.0'
description: Inspect live Spatial Entity/Component data, wait for runtime field changes, or export a scene subtree with PICO CLI. Use for Scene Inspector, Scene Export, and EC debugging requests. NOT for performance tracing or Editor scene authoring; use spatial-app-performance-workflow or spatial-editor for those tasks.
---

# Scene Inspector

Use the installed PICO CLI's `pico-cli scene-inspector` commands. These capabilities work without
running Android Studio or Spatial Editor. Do not start an Editor authoring Workflow to inspect EC data.

## When to Use

- Inspecting entities, components, and fields in a running Spatial SDK app
- Observing runtime field changes or modifying a field with readback verification
- Exporting a running scene's entity subtree to USDZ for inspection or preview

## Keep the target app running

- Use the running app and its current PID for normal inspection. Check `status` after disconnects.
  An empty hierarchy, an event timeout or a lost connection can be investigated on the same PID.
- Replacing an installed APK ends its running process. If the user has authorized redeployment on
  this target, perform the needed build, installation and relaunch yourself. Otherwise obtain
  authorization for the temporary replacement and its restoration before disrupting that process.
  Respect an explicit requirement to preserve a PID or leave a device free. Release your own
  active lease before a replacement and resolve the new PID after launch.

## Before the first attach

Read this Skill before the first `scene-inspector start`, including when the request names the
command directly and when testing a fresh project template. Use the CLI configured for this
project. Check the target without attaching:

1. For a running app, use `pico-cli app info PACKAGE --device SERIAL --format json` to identify
   the package, PID and installed `apkPaths`. Inspect the exact APK you installed, or use
   `pico-cli files pull BASE_APK LOCAL_APK --device SERIAL` to obtain the installed base APK.
   For a fresh template, build the intended debug variant and inspect that artifact before its
   first deployment.
2. Verify the app is debuggable and that `aapt2 dump permissions LOCAL_APK` lists
   `android.permission.INTERNET`. The on-device Inspector Agent opens a WebSocket from the app
   process, including for local debugging. Both Inspector and Scene Export require the permission.
3. If the permission is missing, carry out [temporary debug permission](#temporary-debug-permission)
   before the first attach. If the APK changed after preflight and `start` returns
   `PERMISSION_MISSING`, reconcile the installed build and repeat that procedure. Start only after
   the prepared APK is on the intended device and you have resolved its current PID.

### Temporary debug permission

As the AI agent, own the temporary change and its cleanup for this inspection or export.

1. Identify the selected device, application ID, app module and debug build variant. Compare the
   installed APK with the variant's merged manifest. If the APK already has the permission, keep
   the original declaration. If only the build has it, use that build without editing its source.
2. Before replacing an existing installation, retain the original APK and any splits. For a
   newly created app, keep its clean debug build from preflight. Record the device, package, variant, manifest path and exact temporary
   edit in the task's working notes so cleanup can resume after an interruption.
3. If the debug build lacks the permission, add the following child of `<manifest>` to that
   variant's app manifest overlay, commonly `app/src/debug/AndroidManifest.xml`. Create a minimal
   overlay with the Android XML namespace if needed. Keep main, release and shared templates
   untouched. Keep this edit out of commits.

   ```xml
   <uses-permission android:name="android.permission.INTERNET" />
   ```

4. Build the selected debug variant and verify the artifact with `aapt2 dump permissions FILE.apk`.
   Reinstall it on the same authorized target while preserving app data, and relaunch it. Resolve its new PID and
   retry `scene-inspector start`. `INTERNET` is an install-time permission; `pm grant` and
   `pm revoke` cannot perform this change.
5. When the task finishes, fails or is cancelled, release your own Inspector lease and undo the
   exact declaration you added. Delete an overlay you created only if it still contains solely
   your edit. Preserve other edits and pre-existing permissions. If you installed the temporary
   APK, install the retained clean build on the same target and verify that the installed manifest
   has its original permission state. A soft `stop` only pauses observation. If the device is unavailable or
   another active user prevents restoration, restore the source, record the pending device
   cleanup, and report it explicitly.

## Existing connections and Agent versions

- If `start` reuses a live CLI session for the same process, use the returned `agentVersion` as the
  running version. Use `status` to check an existing session before choosing a version-dependent
  operation. A configuration change cannot replace the Agent in a live session.
- If a known session loses its socket, run `start` for the same process to reconnect to the loaded
  Agent. Use the returned cursor after the refreshed snapshot. Do not run raw attach commands or
  change Agent versions during recovery.
- On `TARGET_BUSY`, ask the user to close the Inspector connection that owns the process. Wait for
  the user to confirm it is closed before retrying. Leave the other owner's session and port mapping
  alone.
- On `TARGET_RECOVERY_REQUIRED`, or when the task requires a different Agent version, stop the
  attach attempt and explain that a restart is required. Follow the process-preservation rule
  above before starting a fresh session with the configured Agent selection. Never use raw ADB to
  force another attach or switch the Agent version in a running process.

## Scene Export version requirement

Scene Export requires **SceneInspector Agent 6.2.0 or later**. Before export, check `agentVersion`
from `start` or `status`; this is the device Agent version, not the app's `sdkVersion` or the host
JVM runtime version. Compare version components numerically, not as strings.

If the Agent version is below 6.2.0 or cannot be determined, stop the export attempt and report the
current version and the minimum requirement. To switch to a compatible Agent, follow the restart
procedure above. This floor applies to export; do not block otherwise supported Inspector operations.
If the Agent reports `CAPABILITY_UNSUPPORTED`, explain the unsupported capability instead of
repeatedly sending `EXPORT_SCENE`.

## Usage

1. Read and complete [Before the first attach](#before-the-first-attach). On first use, run
   `pico-cli --version` and `pico-cli scene-inspector --help` using the CLI configured for the project. If the command group is unavailable, report the selected executable and version
   and stop. Confirm the device and exact running process before `start`.
   Attaching loads an Agent into the process. `set` changes live fields and `export` writes files.
2. After preflight succeeds, run `pico-cli scene-inspector start --device SERIAL --package PACKAGE --pid PID --format json`.
   Preserve `sessionId`, `leaseId` and the initial cursor. For parallel clients, give each client a
   distinct `--client NAME`. Use the same name for commands on its live session.
3. Read `hierarchy` for the cached snapshot of loaded entities. Request `hierarchy --refresh` only
   when a fresh device snapshot is needed, such as after `resyncRequired`. Use `events read` or
   bounded `events wait` with the returned cursor and optional entity/component/field filters.
   On a normal timeout, continue from `nextCursor`. Cancellation stops only your request.
   If the result contains `resultFile`, read the JSON at `resultFile.path` for the complete data.
   Missing inline `entities` or `events` then means the data is in that file, not an empty scene.
4. For field changes use `set --entity ID --component NAME --field NAME --value-file FILE`.
   The command already reads back the device value. Report success when `tool_status` is `SUCCESS`
   and `verified` is `true`, using the returned actual `value`.
   Supply all numeric members of a vector or quaternion. For `INVALID_VALUE`, correct the input.
   For a missing entity, component or field, inspect the hierarchy to identify the intended target.
   On a readback mismatch, report `requested`, `actual` and `deviceChanged` from the result.
5. Check the Scene Export version requirement above, then export only an explicitly selected entity
   with `export --entity ID --output NEW.usdz`.
   Add `--open` only when the user wants Spatial Editor. Preserve successful files on open failure.
   If waiting was interrupted and the CLI reports an export ID, use
   `export --resume EXPORT_ID --output NEW.usdz` to retrieve the existing result.
6. Keep the session for follow-up adjustments. Confirmed sessions do not expire from inactivity;
   do not send heartbeat commands. `stop` pauses only this client's observation and keeps the
   connection and saved context. A later data command resumes a healthy connection; use `start`
   for the same target if it disconnected. Use `stop --close` when the user requests release or
   when restoring the original app at the end of a temporary permission session. Explain that
   closing the last lease requires a restart before the next attach. Check `reattachRequiresRestart`
   in the close result and finish any temporary permission cleanup.

Use `--format json` and inspect `tool_status`, errors and resource paths. Missing runtime, regional
configuration or credentials is a blocker to that operation; do not substitute another region.

### Continue adjusting a known field

When the session is healthy and the entity, component and field are already identified, prepare the
new typed JSON value and call `set` directly. Retain the original `--client NAME` if one was used;
otherwise use the existing default session:

```sh
pico-cli scene-inspector set --entity ENTITY --component COMPONENT --field FIELD --value-file value.json --format json
```

- For a relative change, reuse the last verified value when no intervening change is expected.
  Otherwise read `hierarchy`, adding `--refresh` if its cached value may be stale. Preserve original
  values and command records when requested.
- A successful, verified `set` is sufficient readback evidence. Do not routinely repeat help,
  app discovery, `status`, `hierarchy --refresh`, screenshots or `events wait` after each adjustment.
  Use those checks when the session is uncertain, resynchronization is required, or the user asks
  to observe stability or appearance. Do not resend a failed or unconfirmed write automatically.
- Prefer the existing commands to new wrapper scripts. A small calculation may prepare a value,
  such as converting a relative rotation to a quaternion; inspection and writes still use the CLI.
  Do not implement another attach, ADB or WebSocket path.

### Floating-point readback mismatches

The CLI compares numeric readback strictly. A Float32 representation can produce a mismatch.
Use the returned actual value to assess it and keep the original write as the only attempt.

- If the result lacks readback data, use one `hierarchy --refresh` on the same session and inspect the exact entity,
  component and field. Report the requested value, actual value and CLI error; if readback is
  unavailable, keep the outcome unconfirmed and follow the normal session recovery guidance.
- For a field confirmed to be Float32, compare finite Float32 values rather than decimal text;
  apply this to numeric members of a structure only when their types are known. If they match,
  report that device readback matches at Float32 precision while the CLI reported a strict
  comparison failure. Do not claim that the command returned success or `verified=true`.
- Three decimal places are an optional acceptance precision only when the user or field contract
  allows it and the units and scale fit. Define an absolute error bound, for example
  `abs(actual - requested) <= 0.0005`, instead of rounding both values to three places. Label this
  as approximate acceptance, not proof of Float32 rounding or successful CLI verification.
- Do not apply a universal three-decimal rule, truncate the value sent to the device merely to
  pass verification, or relax IDs, integers, booleans or strings. Unknown types or differences
  outside an established precision remain unconfirmed.

## Use exported scenes in Spatial Editor

The exported USDZ contains the selected entity subtree and can be visually inspected in Spatial
Editor, following the IDE plugin's Scene Debugger workflow. When the user asks to export and preview
the scene, use:

```sh
pico-cli scene-inspector export --entity ENTITY --output ./scene-preview.usdz --open --format json
```

Choose a new output path and satisfy the Agent version requirement above. `--open` discovers the
installed Spatial Editor and launches the file in Scene Debugger mode. Spatial Editor must be
installed and discoverable for preview; exporting the file alone does not require it.

- Check `fileReady`, the returned `file` path and `outputStatus` before reporting where the USDZ was
  saved. Report its path and SHA-256 so the developer can locate and reuse it.
- Check `openStatus` separately. `opened` confirms the launch request, not that the rendered scene
  has been visually verified. If visual verification is requested, inspect the opened scene using
  available Host UI/screenshot tools or report that visual confirmation is still pending.
- For `PARTIAL`, preserve the valid file and explain which step failed. If output placement failed,
  use the returned file location; if Editor opening failed, report that the USDZ was exported but
  preview did not open. Do not delete the file or repeat export just to retry opening it.
- For an existing export, reuse its USDZ path for manual preview in Spatial Editor. Without a
  preview request, return the file as the export result and leave Editor closed.

## When NOT to Use

- SDK API explanations or source implementation guidance belong to `spatial-sdk-guideline`.
- Creating or editing authored scenes belongs to `spatial-editor`.
- Performance trace analysis belongs to `spatial-app-performance-workflow`.
- Icon generation uses Primer's existing `icon create` command.

## Verification

- Check `tool_status` and the returned session, running Agent version, and cursor.
- For observed changes, use returned events. A wait timeout is an empty successful result.
- Confirm field writes through `verified` and exports through `fileReady`, the file path, and SHA-256.
- Check `detached` after soft stop and `released` after `stop --close`.
