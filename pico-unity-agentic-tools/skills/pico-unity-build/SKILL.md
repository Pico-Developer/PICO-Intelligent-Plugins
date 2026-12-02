---
name: pico-unity-build
description: |
  Build and verify Android APKs for existing PICO Unity projects in picoxr,
  openxr, or picospatial mode using the Unity CLI. Use for explicit application
  packaging, APK builds, build-and-install requests, or Android build guidance.
  Owns the APK build and hands verified artifacts to pico-emulator-usage when
  installation or launch is requested. NOT for picospatial runtime preview or
  Play-to-PICO session controls — use pico-unity-buildingblocks; existing APK
  installation belongs to pico-emulator-usage.
license: 'Apache-2.0'
---

# PICO Unity Android APK Build

This skill owns explicit application packaging through `unity build`. It uses the
project's existing Android configuration and does not introduce a pico-cli Workflow
package or require a PICO MCP build tool.

## When to Use

- Build or package an existing PICO Unity application as an Android APK.
- Build an APK and install or launch it on PICO hardware or in PICO Emulator.
- Explain the Android APK build steps without executing them.
- Build the completed application after another Unity skill implements a feature,
  when the original request explicitly includes application packaging.

## When NOT to Use

- In confirmed `mode=picospatial`, run or preview the current application without
  explicit packaging intent — use `pico-unity-buildingblocks` for Play-to-PICO.
- Install or launch an existing APK, or manage an Emulator — use `pico-emulator-usage`.
- Initialize a Unity project — use `pico-unity-init` according to its activation rules.
- Configure Spatial mode or Spatial Adapter features — use `pico-unity-spatial`
  or the specific Spatial Adapter skill.
- Change packages or import samples — use `pico-unity-package-manager`.

An explanation or status request remains read-only. An APK mentioned as existing
input or a negated request does not authorize building the Unity application.
Missing preview capabilities do not authorize an APK fallback.

## Workflow

### 1. Establish the build inputs

1. Resolve `PROJECT_ROOT` to the absolute Unity project path. Check `Assets/`,
   `Packages/`, and `ProjectSettings/ProjectVersion.txt`; read project-local build
   instructions and the saved `.pico-cli/config.json` mode when present.
2. Preserve the configured `picoxr`, `openxr`, or `picospatial` mode. An Android
   build request does not authorize changing the SDK backend, scene, signing,
   permissions, or Gradle configuration.
3. Identify the intended enabled scenes and an existing Android Build Profile or
   project build method. Prefer the project's documented build entry when present.
   Ask only for missing or conflicting inputs, such as multiple applicable profiles.
4. Verify the project's Editor version, Android Build Support, SDK, NDK, JDK,
   authentication, and license through the installed CLI's supported read-only
   checks. Route shared tooling failures to `pico-env-doctor`; do not claim a build
   succeeded while a prerequisite is unresolved.
5. Save the intended scene and assets before building. A batch build cannot share
   the same project with an open Editor: use a discovered safe save/close mechanism
   or report that the developer must save and close it. Do not kill the Editor or
   discard unsaved work to bypass the project lock.
6. Choose an absolute `APK_PATH` ending in `.apk` and a `BUILD_LOG` path. Prefer a
   new output path for this attempt so an earlier APK cannot masquerade as success.

### 2. Discover the executable build path

Run `unity commands --json` and inspect the `build` command and its options.
Check `unity build --help` when required flags remain unclear. APK builds require
a verified Android Build Profile or an existing static C# build method.
`--target Android` alone is not an APK build entry.

Choose an entry supported by the installed CLI:

- Unity 6+ Android Build Profile: use `--profile` with an existing profile whose
  target and enabled scenes match the request. If no profile exists and the CLI
  advertises `--create-profile`, create an Android profile for this authorized
  build with the command below, then use its returned path. Preserve the project's
  existing SDK mode and scene list; do not create a competing runtime configuration.
- Project-owned build method: verify that `BUILD_METHOD` names an existing static
  C# method and that it honors the requested output path. Never invent
  `Builder.Build` or assume a passed `--output` makes a custom method write there.
- If neither entry is available, report the missing Android profile/build method
  and the CLI/Editor capability needed. Do not improvise an unavailable workflow.

Create a profile only when needed and supported:

```bash
unity build "$PROJECT_ROOT" --create-profile Android --format json
```

Build through the verified Android profile, checking each option is supported:

```bash
unity build "$PROJECT_ROOT" --profile "$BUILD_PROFILE" --output "$APK_PATH" \
  --android-export-type apk --log-file "$BUILD_LOG" --format json
```

For a verified project method instead:

```bash
unity build "$PROJECT_ROOT" --target Android --execute-method "$BUILD_METHOD" \
  --output "$APK_PATH" --android-export-type apk --log-file "$BUILD_LOG" --format json
```

The custom method remains responsible for writing the APK. A compile-only check
or a profile-creation result is not a completed application build.

Use the discovered timeout option to bound the build. When the developer requests
a build of current uncommitted edits and the CLI offers `--allow-dirty-build`, use
that option rather than committing, resetting, or stashing their work. Do not use
`--allow-install` or change signing options merely to get past a failed preflight.

### 3. Build and verify the artifact

Run the selected command once and wait for its completion. Record the attempt's
start time, exit code, CLI result, output path, and build log.

- Require exit code 0 and a successful CLI build result.
- Require a non-empty APK at the exact `APK_PATH`, produced by this attempt. For
  a reused output path, compare its timestamp with the recorded build start.
- Record the artifact size and SHA-256. Check the selected scenes/profile against
  the CLI result or build log when that information is available.
- A compile-only `unity run` check is not APK build evidence.
- On failure, stop before installation; report the build log and concrete compiler,
  SDK, Gradle, license, or project-lock error. An old APK does not make a failed
  build successful. Do not retry unchanged failures or switch to preview implicitly.

### 4. Hand off installation only when requested

For build-only requests, return the verified APK path and build evidence.
When installation or launch was requested, use `pico-emulator-usage` with the
verified absolute APK path, package identity, and selected device serial. It owns
device discovery/selection, Emulator lifecycle, installation, launch, and logs.
An APK build succeeds independently of whether a device is connected.

## Verification

Report the project and mode, selected build entry, exit code, build log, APK path,
size, SHA-256, and artifact freshness. Distinguish APK creation from installation
and launch: report the latter only with device-side evidence from the owning skill.

## Routing Examples

| Request                                                           | Owner                                          |
| ----------------------------------------------------------------- | ---------------------------------------------- |
| Build an APK for this PICO Unity project                          | `pico-unity-build`                             |
| Build an APK and install it in PICO Emulator                      | `pico-unity-build`, then `pico-emulator-usage` |
| Preview this picospatial app in the Emulator; do not build an APK | `pico-unity-buildingblocks`                    |
| Install and launch this existing APK                              | `pico-emulator-usage`                          |
| Explain the APK build steps without running anything              | `pico-unity-build`, read-only                  |
