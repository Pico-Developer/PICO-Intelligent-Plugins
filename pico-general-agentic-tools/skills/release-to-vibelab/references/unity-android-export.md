# Unity Android Export

Read this before the Unity branch of Stage 2 runs a full Android Gradle export. It records how to
invoke the bundled export scripts, the required project shape, the output contract, and known
warnings. The scripts live in this Skill's `scripts/` directory and the Editor template in its
`assets/` directory. Resolve the installed directory that contains the orchestration `SKILL.md` as
`$SKILL_DIR`.

Apply this export contract only to Unity projects targeting the PICO platform in one of three
modes: PICO XR, Unity OpenXR, or PICO Spatial. Preserve the project's SDK, Android loader
configuration, and application entry point.

The authority is the official [Unity application requirements](https://developer-cn.picoxr.com/document/distribute/pico-vibelab-requirements/)
and its embedded export/precompile procedure (reviewed 2026-11-26). Android Spatial's Gradle/AGP/SDK
requirements and conditional native-toolchain guidance do not apply to Unity exports.

## Prerequisites

- Install Python 3.9 or newer as `python` on Windows or `python3` on macOS.
- Windows uses the PowerShell launcher; macOS uses the shell launcher.
- Install Unity Android Build Support with Android SDK & NDK Tools and OpenJDK.
- Use the Unity version recorded in `ProjectSettings/ProjectVersion.txt`.
- Require Unity 6 (`6000.x`) or newer; `6000.0` requires `6000.0.38f1` or newer. Prefer LTS.
- Keep SDK, NDK, OpenJDK, and Gradle set to **Installed with Unity**.
- Reserve at least 15 GB on the working volume and more for large projects; account separately for
  source import caches and the target repository when they are on different volumes.
- Inspect project build instructions and resource-generation steps before exporting. Freeze
  required AssetBundle, Addressables, or other generated runtime content into the source project;
  a direct export does not run a project's custom build menu.

## Windows

1. Run the deterministic preflight:

   ```powershell
   pwsh -File "$SKILL_DIR/scripts/Export-VibeLabAndroid.ps1" `
     -PreflightOnly `
     -TargetRepo C:\path\to\gradle-repository
   ```

2. Close the Unity Editor for this project if preflight reports that it is open. Do not kill
   unrelated Unity processes.
3. Run the complete export:

   ```powershell
   pwsh -File "$SKILL_DIR/scripts/Export-VibeLabAndroid.ps1" `
     -TargetRepo C:\path\to\gradle-repository
   ```

4. Review the generated report and target diff. The calling release orchestrator owns source
   commit/push under the approved publishing plan; the export script never performs those writes.

Use explicit parameters when paths differ:

```powershell
pwsh -File "$SKILL_DIR/scripts/Export-VibeLabAndroid.ps1" `
  -ProjectPath C:\path\to\UnityProject `
  -TargetRepo C:\path\to\GradleRepo `
  -UnityEditorPath C:\path\to\Editor\Unity.exe `
  -PageSizePolicy warn
```

## macOS

Use the shell entry point and pass the target repository:

```bash
bash "$SKILL_DIR/scripts/Export-VibeLabAndroid.sh" \
  --preflight-only \
  --target-repo "/path/to/gradle-repository"
```

Close this project's Unity Editor if preflight reports it is open, then run:

```bash
bash "$SKILL_DIR/scripts/Export-VibeLabAndroid.sh" \
  --target-repo "/path/to/gradle-repository"
```

The script discovers the standard Unity Hub application at
`/Applications/Unity/Hub/Editor/<version>/Unity.app`. Android Build Support lives beside
`Unity.app`, at `<installation>/PlaybackEngines/AndroidPlayer`, not inside `Unity.app/Contents`.
SDK, NDK, OpenJDK and Gradle are resolved from that AndroidPlayer directory. Pass `--unity-editor-path` for a custom
installation. `VIBELAB_TARGET_REPO` can replace `--target-repo`.

Use `-ValidateOnly` on Windows or `--validate-only` on macOS to inspect an already processed target
repository without rebuilding.

## Required project shape

- Build backend: IL2CPP
- ABI: `arm64-v8a` only
- Target SDK: 35 or 36; Automatic is accepted only when the export resolves to 35 or 36
- Debug Symbols: disabled; exported `unity.debugSymbolLevel` is `none`
- Android entry: preserve Activity, GameActivity, or a custom entry such as SpatialAdapter
- Minimum SDK: record the project's value; VibeLab sets no additional Unity minimum
- Custom keystore: disabled
- At least one enabled build scene
- A formal, non-template package name, kept stable after the first submission

SDK-specific requirements still apply to the source project; for example, a PICO SDK may require
Activity or minSdk 29. Report a failed SDK build check rather than bypassing it or changing SDK
routes to satisfy this export workflow. No XR loader or SDK package version is a VibeLab gate.

The scripts read the Unity version, application ID, SDK levels, and tool versions from the project
and selected Unity installation. Check Debug Symbols and the effective Android settings after
export because Unity stores some build settings outside the text Player Settings asset.

## Inputs

- Unity project: defaults to the workspace running the orchestration; pass the project path when
  exporting a project elsewhere.
- Target Gradle repository: required through `-TargetRepo`, `--target-repo`, or
  `VIBELAB_TARGET_REPO`; separate from and outside the Unity project. Its root is the exported
  Gradle project root, containing only one application.
- Unity Editor: discovered from the version in `ProjectSettings/ProjectVersion.txt` using Unity
  Hub's standard installation path, or supplied explicitly.
- Export report: defaults to `Docs/VibeLab-Android-Gradle-Export-YYYY-MM-DD.md` under the Unity
  project.

The script derives Android SDK, NDK, OpenJDK, Gradle, `zipalign`, and `llvm-readelf` from the
selected Unity Editor. Keep the `llvm-readelf` invocation name when making the tool path absolute;
resolving its symlink to `llvm-readobj` changes the output format and breaks LOAD alignment parsing.
This applies to both pre-slim and post-slim APK checks; retain genuine low-alignment warnings.
Keep the exported Unity installation paths and `ndkPath` declarations
unchanged; the platform handles them during its build. Clear only `unityProjectPath` and
`unity.projectPath`. Do not add `org.gradle.java.home`.

Preserve `gradle/`, including `gradle/wrapper/gradle-wrapper.properties`. Unity exports normally
have no `gradlew` or `gradlew.bat`; use Unity's matching Gradle launcher and do not add wrappers.
VibeLab applies platform signing. Preserve Unity's standard exported release-to-debug binding;
do not enable Custom Keystore or submit keystores/passwords. Discover the unique generated release
APK instead of requiring `launcher-release-unsigned.apk`; the standard locally debug-signed APK is
allowed. A separate debug preview can be built when capture requires it.
An enabled source-project custom keystore fails export preflight. The application caller repairs that setting only within its approved Unity-source scope, preserves the keystore and reruns preflight. Custom signing generated into the raw export can fail before target synchronization; repair its source/generator and rerun the export. Hand edits to a failed temporary stage are not a completed target and will be replaced on the next full export.

After a successful export, follow [application icon readiness](application-icon-readiness.md) in the verified Android application module. For resource-only icon repair, rebuild that processed module with the matching Unity Gradle launcher and rerun APK validation; do not erase the repair by repeating IL2CPP export. Changes covered by the rebuild triggers require a full export, followed by fresh icon checks/integration.

Before each Unity invocation, retain an external baseline and backup of `Assets/`, `Packages/`,
and `ProjectSettings/`. Compare after each Unity exit, including failure, and report additions,
changes, and deletions as Unity automatic rewrites. Preserve legitimate generated changes for
review rather than claiming the source project stayed unchanged.

## VibeLab Method B

Run these steps in order:

1. Export a complete Unity Android Gradle project.
2. Reject configured `skipIl2CppBuild` properties, including empty or false values: Unity's
   default task checks property presence. Preserve its inactive `hasProperty` fallback branch and
   original task body; the query alone is not an enabled switch. The exporter also rejects injection
   from Gradle user properties and environment/JVM options and never passes `-PskipIl2CppBuild`.
   Run `:unityLibrary:buildIl2Cpp --rerun`.
3. Prove that task actually ran, then run `:launcher:assembleRelease` and retain the first APK.
4. Validate the APK and freshly built `libil2cpp.so` before removing intermediates.
5. Keep `libil2cpp.so` under `unityLibrary/src/main/jniLibs/arm64-v8a`, clear `jni.srcDirs`,
   append the disable statement without rewriting the original task body, and remove
   `Il2CppOutputProject`.
6. Remove `local.properties` and module-root build caches; set `JAVA_HOME`, `ANDROID_HOME`, and
   `ANDROID_SDK_ROOT` to the Unity toolchain and run `:launcher:assembleRelease` again.
7. Require `:unityLibrary:buildIl2Cpp SKIPPED` and identical APK native names, ABI, and SHA-256 hashes.
8. Remove the final build outputs, write the prebuilt manifest, and synchronize the validated
   staging copy to the approved target repository.

Use only `:launcher:assembleRelease`. A root `assembleRelease` also builds unityLibrary's AAR and
can fail on custom manifests that reference launcher-only resources. GameActivity and frame pacing
may add CMake glue; preserve it and additional library modules. Third-party native plugins must
already be `.so` or AAR binaries; the cloud does not compile their source.

## Final APK for direct publication

Method B removes its APKs before synchronizing the processed export. Its report/prebuilt manifest
proves the export boundary; it does not supply the final APK for later icon, feature and version
checks. After application-resource preparation, validate the clean processed target and retain
its approved source inventory. Copy those inputs to an independent build directory outside the
publish root, preserving bytes and the prebuilt manifest. Build that copy with the selected Unity
OpenJDK and matching `gradle-launcher-<version>.jar`, process-scoped SDK/JDK paths and source-readiness
isolation and build-evidence reuse rules. Align the release version before this final build;
later resource-only repairs may reuse the validated task-owned caches across matching build copies.
Do not add wrappers, switch SDKs or rerun IL2CPP for resource-only repair. Invoke the
verified module from the build-copy root, for example:

```text
<Unity-OpenJDK>/bin/java -cp <Unity-Gradle>/lib/gradle-launcher-<version>.jar org.gradle.launcher.GradleMain :launcher:assembleRelease
```

Use the host's quoted process/PowerShell invocation and retain the real terminal status and log.
Require the processed `buildIl2Cpp` task to remain skipped. Check that the build copy's source
inputs still match the approved clean target; unexpected generated-source changes require source
repair, not approval of a different tree. Copy the actual release APK and completed log into an
artifact directory outside the publish root. Keep Gradle caches/build outputs in the build copy.
Read the expected IL2CPP hash from the clean target's `.vibelab-prebuilt.json` and run the validator:

```text
python <skill-root>/scripts/Validate-VibeLabApk.py --project <clean-target> --manifest <clean-target>/.vibelab-prebuilt.json --after-apk <external-artifacts>/release.apk --expected-il2cpp <recorded-sha256> --apksigner <SDK-build-tools>/lib/apksigner.jar --java <Unity-OpenJDK>/bin/java --expected-debug-sha256 <recorded-debug-cert-sha256> --ndk <Unity-NDK> --readelf <Unity-readelf> --zipalign <Unity-zipalign> --gradle-log <external-artifacts>/completed-build.log
```

Use `python3` on macOS and `python` on Windows. Resolve tool paths from the already selected Unity
installation; preserve the wrapper/launcher version match. The validator's native checks and final
Manifest/icon checks are complementary. Require both before review or publication. `--project`
always identifies the clean publication inputs, never the build copy containing `launcher/build`.
Do not remove the validator's clean-source checks or copy APKs/logs back into the publish root.
After another resource repair, create a new matching build copy and revalidate the clean target;
a complete re-export required by the source rebuild
triggers replaces generated resources and must be followed by fresh icon integration/checks.

## Actual release APK signing

The source `signingConfigs.debug` name and certificate subject `CN=Android Debug` do not prove
signer identity. For each signed release APK, the validator runs SDK `apksigner verify --verbose
--print-certs` and compares the sole signer SHA-256 with the expected default AGP debug certificate.
The exporter reads that certificate digest with the selected JDK's read-only `keytool -list` from
the standard `debug.keystore`, records the baseline in local validation/report evidence, and reuses
it for post-slim and later APK checks. Never derive the expected baseline from the APK being checked
or substitute a custom keystore just because its name/subject says debug. A missing tool/baseline,
invalid signature, extra signer or mismatched fingerprint blocks the Unity signing exception.
Unsigned APKs need no debug certificate. Do not add the baseline to the platform prebuilt manifest.

Use the SDK `lib/apksigner.jar` with the selected Unity Java executable on both platforms; avoid
Windows batch launchers. `--project` implies the Unity signing policy and cannot be overridden by
`--signing-policy spatial-observe`. APK-only native checks without a policy do not establish signing
eligibility. Standalone Spatial observation is signature-only, skips Unity native-library requirements, and
can verify and record a signature using that explicit policy, but still requires separate source/build proof of the missing-signing-file fallback; it does
not apply Unity's debug-certificate restriction or edit Gradle configuration.

## Prebuilt manifest and directory exchange

Write `.vibelab-prebuilt.json` exactly as official Appendix A: `schema: 1`,
`processor_revision: il2cpp-prebuild-v6`, and the documented fields. Do not add `application_id` or
invent a revision based on local implementation changes. Package identity remains a separate
Gradle/APK check. The native inventory records all source `jniLibs/arm64-v8a` libraries; compare its
hashes with current source files to detect later replacements. Source-to-APK hashes must match only
for `libil2cpp.so`, `libunity.so`, and `libmain.so`. Burst and third-party libraries may be stripped;
check their presence and record APK hashes. Before/after APK comparison still covers all native
names, ABI and hashes; retain metadata and ELF/alignment checks.

The exporter exchanges a fully validated sibling staging directory with the target using official
Appendix B's `.vibelab-swap-<uuid>.json` and `prepared`, `original_moved`, `staging_promoted` phases.
It moves the original `.git` metadata rather than copying it, serializes swaps with an OS lock,
and atomically writes the journal. Git resolves the actual `index.lock` path for ordinary
repositories and linked worktrees; the exporter holds a transaction-marked index lock through
metadata movement, promotion and cleanup. Existing Git locks retain the original target.
Staging/old paths use the journal UUID; unjournaled sibling directories are retained as conflicts.
On resume,
recover only the matching target and recognized path state: discard prepared staging (or finish
journal cleanup if staging was already removed), restore a
moved original, or finish cleanup after promotion, including when the old directory was already
removed before interruption. Ambiguous states retain all paths for manual
recovery. Do not start another export or delete old/staging directories to hide an interrupted swap.

## Required result

The export must:

- export enabled scenes as an Android Gradle project;
- force a fresh `:unityLibrary:buildIl2Cpp --rerun`;
- reject `SKIPPED`, `UP-TO-DATE`, or `FROM-CACHE` precompile results and never use
  `skipIl2CppBuild` or global `--rerun-tasks`;
- build and inspect a release APK before slimming;
- retain prebuilt ARM64 libraries in `jniLibs`;
- remove `Il2CppOutputProject`, clear `jni.srcDirs`, and disable `buildIl2Cpp`;
- build a second release APK and prove `:unityLibrary:buildIl2Cpp SKIPPED`;
- compare both APK native-library names and SHA-256 hashes;
- validate ELF64 AArch64 libraries, zip alignment, and the configured page-size policy;
- generate `.vibelab-prebuilt.json`;
- remove APKs, signing files, local machine properties, and build caches;
- mirror the processed project into the target repository while preserving `.git`;
- verify source and destination file hashes;
- write the export report with the host platform.

## Boundaries

- Require IL2CPP, ARM64 only, supported Unity/target SDK, no debug symbols, and no custom keystore.
- Support Windows and macOS only; reject Linux instead of guessing toolchain paths.
- Treat any package name, scene, Addressables, managed code, or native plugin change as requiring a
  complete rerun.
- Keep `page_size_policy=warn` for the current PICO plugin set unless the deployment target
  explicitly requires 16 KB pages.
- Never claim 16 KB compatibility while any packaged native library has `0x1000` LOAD alignment.
- Files over 50 MB produce a GitHub warning; files over 100 MB block submission. An oversized
  `libil2cpp.so` is unsupported: stop and ask the developer to contact the platform. Never use
  Git LFS, compression, or splitting as a workaround, or rewrite `.git`, commit, or push automatically.
- On failure, preserve the temporary workspace and logs for diagnosis. Remove only the temporary
  Unity export entry from the source project.

## Warnings

- Run a full export on each supported host platform before claiming that platform is validated; a
  simulated preflight does not validate Unity or IL2CPP execution.
- Some PICO native plugin versions contain libraries with `0x1000` LOAD alignment. Keep
  `PageSizePolicy=warn` unless the deployment target explicitly requires 16 KB pages.
- Do not describe an export as compatible with 16 KB page devices while any packaged native library
  has alignment below `0x4000`.
- The final cleaned build proves local buildability only. Cloud end-to-end build success is
  separate evidence; do not promise that submission will build successfully.
- Unity export can update Addressables content state and generate
  `Assets/AddressableAssetsData/link.xml`; retain legitimate Unity-generated changes.
- Local validation does not replace PICO headset installation, input, tracking, Addressables
  loading, or performance validation.

## Rebuild triggers

Always run the complete workflow after changing any of the following:

- package name or version;
- enabled scenes;
- managed code or stripping settings;
- Addressables content;
- native plugins or PICO SDK;
- graphics or Android player settings;
- Unity Editor, NDK, SDK, Gradle, or AGP version.
