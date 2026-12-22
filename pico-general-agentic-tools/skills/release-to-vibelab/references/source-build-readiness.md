# Source Build Readiness

Read this after Stage 2 resolves the publish root and before publishing that root to GitHub. The
gate proves that the remote build service can resolve every external Gradle/Maven dependency
without private credentials, internal repositories, a developer's Maven local repository, or
pre-populated machine caches.

## Scope

- Apply this gate to every Android Spatial publish root and every Unity-exported Android Gradle
  repository.
- Apply the same gate to a UE, Godot, or custom-stack publish root when it contains a Gradle build.
  Otherwise keep the requirement to document how the reviewed APK is produced and obtained.
- Repository visibility does not weaken this gate. A private GitHub repository may use the
  read-only VibeLab Deploy Key, but its external build dependencies must still be anonymously
  available from public repositories.
- Project-owned modules and generated artifacts committed inside the publish root are not external
  Maven dependencies. They must use repository-relative paths and must not depend on files elsewhere
  on the developer's machine.
- Unity's exported installation paths are a documented exception: preserve `unity.androidSdkPath`,
  `unity.androidNdkPath`, `unity.jdkPath`, and module `ndkPath` declarations. The cloud handles these
  paths. Clear `unityProjectPath` and `unity.projectPath`, omit `org.gradle.java.home`, and keep
  all other machine-local dependencies subject to this gate.

## First-release validation timing

Before first-release `add`, run these checks against the approved working-tree build inputs.
Requirements below that say committed or included in the approved Git commit mean inclusion in the
single combined source/config commit after `add`, not a preliminary commit before it. Validate the
files now; before that commit is pushed, verify every required local module, binary, and prebuilt
runtime asset is tracked in it and preserves the validated build inputs. If build inputs change,
repeat static inspection and package validation; use the build-evidence reuse rules below to decide
whether isolated resolution must also be repeated before source publication.
Existing-app checks continue to use the selected published revision. This timing adjustment does
not weaken the public Maven, credential isolation, supported toolchain, or clean-cache requirements.

## Submitted project and release-output gate

Read [submission-tree-check.md](submission-tree-check.md) before the first build and every source
push. Run the bundled checker against planned working-tree inputs before first-release `add`, then
against the staged index and the exact selected commit before its push. Do not substitute a clean
working tree or locally present wrapper for the Git tree that the cloud receives.

Require repository root = Android project root, exactly one Application module, no submitted
`local.properties`, no `org.gradle.java.home`, and no keystore/private-secret input. Spatial must
submit `gradlew`, `gradlew.bat`, and the preserved `gradle/wrapper/` directory including
`gradle-wrapper.jar` and properties. Inspect evaluated convention plugins/included builds when
static module detection cannot establish their effect; unresolved evidence blocks readiness.

For Spatial, run the wrapper from that root with `assembleRelease`, not a selected module task;
for Unity use the matched launcher with `:launcher:assembleRelease`. Follow the current-build
verification in [submission-tree-check.md](submission-tree-check.md).
Parse the final APK package, compare with the installed creation template's actual default and, for updates, the previous published APK package. Choose a
formal package before first submission and preserve it afterward. Cross-application uniqueness
needs platform evidence; local template/history checks cannot prove it.

### Conditional Spatial native toolchain

Only a Spatial project containing C/C++ source needs the native NDK/CMake branch. Precompiled
`.so` files, including those packaged in third-party AARs, do not trigger this branch. For source
builds, the official guide recommends omitting `ndkVersion` to use AGP's default, or using
`27.2.12479018`; CMake uses `3.22.1` (also the stated default when omitted). Keep the NDK version
recommendation separate from a mandatory fixed-version gate. Verify effective native configuration
and successful source compilation only when this branch applies.

The official public PICO Spatial SDK Maven source is
`https://artifact.bytedance.com/repository/Volcengine`; preserve the PICO CLI template configuration.
Verify anonymous resolution rather than replacing it with an internal or local fallback.

## Public source path gate

For a public repository, run the bundled [source path checker](../scripts/Check-VibeLabSourcePaths.py)
against the publish root before staging, then against the exact approved source SHA before every
push. This checks the candidate source and all reachable history of the selected commit separately:

```bash
python3 "<skill-dir>/scripts/Check-VibeLabSourcePaths.py" --project "<publish-root>" --worktree
python3 "<skill-dir>/scripts/Check-VibeLabSourcePaths.py" --project "<publish-root>" --revision "<approved-source-sha>"
```

Require an exit status of 0 at both applicable checkpoints. A clean working tree or final commit
does not clear a finding in a reachable ancestor. Report only the category, repository-relative
file, line, and commit if present. Stop and reconcile the approved source when a finding is present
or history cannot be inspected. Do not rewrite history or force-push as an automatic recovery.

## Blocking repository contract

Inspect every repository declaration and dependency source reachable from the selected build,
including `settings.gradle`, `settings.gradle.kts`, root and included builds, `buildSrc`,
`build.gradle`, `build.gradle.kts`, version catalogs, and Gradle properties.

Require all of the following:

1. Every external Maven coordinate resolves anonymously from a declared public HTTPS repository.
   Standard declarations such as `google()`, `mavenCentral()`, and `gradlePluginPortal()` are
   acceptable. A custom repository is acceptable only when the required artifacts can actually be
   fetched from it without authentication or private network access.
2. No build file, plugin-management block, dependency-resolution block, init script, or generated
   Gradle file calls `mavenLocal()`. Do not accept it merely because a public repository appears
   later in the repository order.
3. No repository uses `file:`, a developer home directory, an absolute local path, localhost, a
   private network address, an internal-only hostname, or another machine-specific location.
4. No repository requires a username, password, token, HTTP header credential, credential-bearing
   URL, environment-provided secret, or organization-only authentication helper.
5. Every repository-relative local module or binary referenced by the build exists in the publish
   root and is included in the approved Git commit. It must not be resolved from `~/.m2`, another
   Maven local path, an untracked export directory, or an undeclared sibling checkout.

Treat a repository declaration hidden in an included build, convention plugin, generated export, or
subproject exactly like one in the root project. Do not infer compliance from the root
`repositories` block alone.

## Build-tool contract

The final Gradle build must use only the supported Gradle, JDK, and Android SDK toolchain. Inspect
Gradle tasks and plugins, included builds, shell or PowerShell scripts, package manifests, generated
build files, and other commands reachable from the selected release/package task.

### Android Spatial version requirements

Apply this version matrix to Android Spatial publish roots. These are blocking release
requirements, not upgrade recommendations. Unity-exported repositories retain the matching
Unity-bundled toolchain and the separate [Unity export contract](unity-android-export.md);
do not apply this Spatial matrix to Unity, UE, Godot, or another stack by inference. The public
dependency, credential-isolation, and clean-build gates still apply to every supported Gradle root.

| Build input                     | Required version                                                                                     |
| ------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Gradle wrapper                  | `8.13`                                                                                               |
| Android Gradle Plugin (AGP)     | `8.13.x`                                                                                             |
| `compileSdk`                    | `35` or `36`                                                                                         |
| `targetSdk`                     | `35` or `36`                                                                                         |
| `minSdk`                        | At most `35`; preserve an existing lower minimum instead of forcing it to `35`                       |
| Java compilation targets        | `sourceCompatibility`, `targetCompatibility`, and `options.release`, when used, must not exceed `17` |
| Kotlin JVM target               | `jvmTarget` must not exceed `17`                                                                     |
| Java/Kotlin compiler toolchains | The effective compiler/toolchain language version must not exceed `17`                               |

Before the isolated build, resolve the effective values from `gradle-wrapper.properties`,
plugin-management and module declarations, version catalogs, Gradle properties, convention plugins,
and included builds that contribute to the selected release task. Inspect every relevant Android
module and Java/Kotlin compile task, including values supplied through variables or plugins; a
matching literal in the root build file is not sufficient. An omitted setting does not prove a
compliant effective default. Distinguish the JVM that launches Gradle from compilation targets and
the selected compiler toolchain; a bytecode target of `17` alone does not prove the toolchain is
at most `17`.

Record the resolved versions and safe repository-relative evidence locations for the review. A
version outside the matrix, or a value that cannot be resolved, fails this gate until the approved
build configuration is corrected or the missing evidence is supplied. Report `unsupported-build-tool`
without exposing local paths or credentials. Do not silently upgrade/downgrade the project, weaken
the limits, or accept a successful build as proof that the version matrix passed. After an approved
toolchain configuration change, rerun version inspection, isolated resolution, and candidate review.

### Conditional Gradle daemon JVM gate

Before a direct build, inspect each relevant `gradle/gradle-daemon-jvm.properties`.
When `toolchainVersion` is explicitly present, its effective Java major version must be `17`.
Repair a different or invalid value to `17` within the authorized source scope before rebuilding.
If the file or version key is absent, this gate passes; do not create or populate it merely for
review. Comments, escaped keys/values, continuation lines and the final duplicate-key value follow
Java properties semantics. An explicit empty value is invalid configuration, not a declared JDK.

This conditional daemon requirement is separate from the compiler/toolchain ceiling above.
Preserve compatible vendor and provisioning settings; align incompatible provisioning entries
when correcting a declared version. Apply the same check during direct preparation before accepting build evidence.

### Platform signing gate

The [official cloud packager requirements](https://developer-cn.picoxr.com/document/distribute/pico-vibelab-requirements/)
require platform signing and define separate local-source exceptions:

- Unity: preserve the exported launcher's standard `signingConfig signingConfigs.debug` binding.
  Player Settings must not enable Custom Keystore. The generated release APK may be locally debug
  signed; do not rewrite the template or require an `-unsigned.apk` filename. Verify the actual
  signer against the default debug certificate baseline under the Unity export reference; a
  `debug` configuration name alone is insufficient. Reading only that public certificate digest
  with keytool is allowed; do not export private keys or change the keystore.
- Android Spatial: normally omit release signing. A retained configuration is allowed only when
  the root release build succeeds with its signing files absent and signing credentials unavailable.
  Verify this from a clean copy of the reviewed submission tree, not a developer checkout that can
  silently supply an ignored keystore. An unresolved or failing fallback blocks publication.
- Both: never commit keystores, signing passwords, private keys or tokens. Signature presence in a
  local APK alone does not violate the cloud contract and does not prove platform signing.
  Inspect the evaluated signing configuration and report the applicable exception separately from
  APK version/package/resource facts. Cloud signing remains platform-owned.

### Agent signing repair

The caller performs this repair during direct preparation when signing violates the applicable
platform rule. Existing source-repair authorization covers the necessary correction; do not ask
again or return `needs-input` merely because a declaration is removed.

1. Inspect module/root Gradle files, convention plugins, properties and selected build commands.
   Preserve Unity's standard debug binding and a proven Spatial missing-file fallback. Remove
   disallowed custom signing and real secret literals from the approved publish inputs; use
   `RELEASE_PLATFORM_SIGNING` with safe relative locations for unresolved violations.
2. Preserve the original keystore files byte-for-byte. Do not open, delete, regenerate or overwrite
   them or change user-global credential stores. Exclude exact keystore paths from the publishing
   Git index with `git rm --cached -- <path>` only when tracked, and add narrow ignore entries
   within the existing authorized source scope. Preserve working-tree files.
3. Rebuild after actual source changes using the build-evidence reuse rules, then inspect the
   current APK and evaluated signing configuration. Never strip an existing APK signature to
   manufacture compliance. A cached old APK does not prove corrected source behavior.
4. A separate AGP-default debug variant may be built for authorized capture. Never create a key or
   sign an unsigned release copy for preview. Debug APKs remain ignored local material and never
   replace the final release APK evidence. Missing device prerequisites use the owning recovery
   contract rather than changing the release signing rule. For US-region GitHub Releases upload
   only, follow [stage-2-github-publication.md](stage-2-github-publication.md) to upload an already
   signed (user-signed or debug-signed) release APK, or sign an unsigned release APK copy outside
   Git-tracked paths before uploading.

### Build-time command requirements

Inspect actual program positions and known shell payloads. Comments and ordinary data arguments containing Node/Editor names do not invoke those programs; actual build-time invocation remains prohibited.

Require all of the following:

1. The build does not invoke `node`, `npm`, `npx`, `yarn`, `pnpm`, `bun`, or another undeclared
   build-time tool. Installing one of these tools on the build service is not a valid remediation.
2. Web pages and other content that require Node-based generation are built locally before
   publication. Commit the resulting runtime assets inside the publish root and make Gradle consume
   those files without regenerating them.
3. The committed prebuilt artifacts are sufficient for a clean build. Do not rely on ignored output,
   an untracked sibling directory, a global package cache, or a developer-specific absolute path.
4. The isolated validation and any later build succeed with Node-family executables unavailable. A local build that
   finds Node on the developer's `PATH` does not prove readiness.

## Spatial Editor artifact contract

The remote build service does not support modules that start or require PICO Spatial Editor during
the build. Inspect Gradle tasks, scripts, and generated build files for `pico-cli editor`, Spatial
Editor executables, editor projects, or editor-only generation steps.

When an Android Spatial app consumes Editor-authored content:

1. Package the accepted Editor project locally before publication:

   ```bash
   pico-cli editor pack --project <path-to-project.spatialproject> \
     --target-app-root <publish-root> --bundle-name <name>
   ```

2. Require the successful command result to identify co-located
   `app/src/main/assets/<name>.bundle` and
   `app/src/main/assets/<name>.scenes.json`. Both files must exist, be readable, and be included in
   the approved Git commit.
3. Configure the app module's Gradle `androidResources.noCompress` to include `bundle`. Do not
   rename or compress the bundle to work around this requirement.
4. Make the Gradle build consume the committed pair without invoking Spatial Editor, `editor pack`,
   or an editor-only module.
5. After building the APK, run:

   ```bash
   pico-cli app bundle verify <path-to-built.apk> --expected-bundle assets/<name>.bundle
   ```

   Substitute the delivered bundle's exact APK asset path for `assets/<name>.bundle`. Require it
   to be present with ZIP method 0 (stored); generic verification or a skipped check is insufficient. A successful
   Gradle build alone does not prove the bundle is loadable.

6. Keep `<name>.provenance.json` with local delivery evidence outside Android assets. If an older
   pack left a copy beside the bundle, pack reports its path and stops. Move that copy out of
   assets yourself, then pack and rebuild. Check the built APK
   with the [source path checker](../scripts/Check-VibeLabSourcePaths.py):

   ```bash
   python3 "<skill-dir>/scripts/Check-VibeLabSourcePaths.py" --apk "<path-to-built.apk>"
   ```

   Require exit status 0; APK assets must not contain Editor pack provenance or absolute paths
   in Editor scene metadata.

If the current Editor content cannot be prepackaged into this handoff, report an unsupported
build-time Editor dependency and block publication. Do not replace the content with a stale bundle
or omit the module silently.

## Isolated resolution check

Before the first isolated release build, align the proposed publishing version with the application
version and finish all known APK-input changes: launcher/3D/SDF icons, Manifest, runtime language,
signing repairs, toolchain configuration, and prepackaged runtime assets. Do not build a provisional
release merely to discover a version mismatch that source inspection can resolve. Later APK
inspection still verifies the effective version and resources; unexpected findings require repair
and revalidation.

Static inspection is necessary but not sufficient. Run the platform's maintained package
validation or release build once for the prepared inputs with:

- a newly created temporary `GRADLE_USER_HOME`;
- an empty temporary Maven local directory supplied through `maven.repo.local`;
- no private-repository credential variables or user Gradle init scripts;
- the repository's Gradle wrapper for Android Spatial; for Unity, the matching Unity-bundled
  Gradle launcher (Unity exports normally omit wrapper scripts; do not add them);
- Node-family executables and PICO Spatial Editor unavailable to the build;
- `--no-daemon --refresh-dependencies`.

Apply the `execution-reliability.md` contract loaded in Stage 0 on every platform. A clean build uses
one managed process identity with a 30-minute default overall allowance unless repository evidence
requires a larger bounded value. A shorter observer deadline is `OBSERVER_TIMEOUT`, not a build
failure. Continue only by observing the same owned process; never substitute a cache-warm rerun for
the original empty-cache exit result. Success requires exit zero and terminal success evidence from
that same invocation.

Keep required public build inputs such as `JAVA_HOME`, the Android SDK path, and the approved project
configuration. Do not delete or alter the user's normal Gradle or Maven caches. Do not print the
environment while removing credential inputs.

The check passes only when the selected release/package task succeeds from that isolated state and
all external dependencies resolve through the inspected public repositories. Without successful
isolated evidence, a prior normal build, an offline build, or an existing APK does not prove
readiness. If network availability or repository
behavior prevents a clean resolution, report that readiness is unproven and block publication
instead of treating cached success as evidence.

### Build-evidence reuse and invalidation

After terminal isolated success, retain the task-owned Gradle/Maven cache directories for later
builds in this publication task. Record the successful invocation and log, validated source inputs,
dependency/repository and build-logic inputs, effective toolchain, cache locations, and final APK
identity in local evidence outside published source. Cache presence alone is not success evidence.

Before each later build, inspect the actual diff and classify its effect, including changes inside
Gradle files. A changed filename or the number of previous builds does not decide cache reuse:

| Change since isolated success                                                                                                                                                                            | Required action                                                                                                                                |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| Only application version, launcher artwork, runtime copy, ordinary business code, Manifest content or prepackaged assets; dependency resolution and toolchain unchanged                                  | Reuse the validated caches, rebuild the affected variant, and inspect the current APK. A version-only edit in `build.gradle.kts` belongs here. |
| Dependency coordinates/versions/locks, repositories/credentials, Gradle plugins, wrapper, JDK/SDK, init scripts, included builds, convention plugins, dependency selection or build-time commands change | Repeat static inspection and isolated resolution with new empty caches before publication.                                                     |
| Dynamic versions, snapshots or changing dependencies, missing prior terminal success, lost/modified caches, changed publish root without verified matching inputs, or an uncertain diff/toolchain        | Do not claim reuse; establish fresh isolated evidence.                                                                                         |
| Only Release metadata or expected app-ID write-back; APK inputs unchanged                                                                                                                                | Preserve existing APK and media evidence; no build is needed.                                                                                  |

For eligible rebuilds, keep the same task-owned `GRADLE_USER_HOME` and `maven.repo.local`, public
repositories, credential-free child environment, approved wrapper/Unity launcher, SDK/JDK and
Node/Editor exclusions. Do not switch to the user's normal caches, merge caches or add user init
scripts. Keep `--no-daemon`; omit `--refresh-dependencies` and do not create new cache directories
merely because this is a second build. Use `--offline` only when the selected variant's dependencies
are fully cached. A cache miss may resolve from the inspected public repositories in the same
controlled environment; it does not authorize private repositories or credentials. Debug capture
and test variants may need additional public dependencies and never replace final release
evidence.

Require terminal success for each rebuilt variant and repeat the applicable APK version, package,
signing, icon, Bundle and source-path checks. Recheck affected runtime/media evidence after visible
changes. Preserve the original isolated dependency-resolution evidence separately from the latest
APK evidence; a cached rebuild does not prove a fresh empty-cache resolution. On resume, reuse only
when the recorded success, input comparison, toolchain and cache ownership can still be verified.
Clean only task-owned caches after publication finishes or is cancelled, following the applicable
evidence-retention policy; never delete the user's normal Gradle/Maven caches.

## Findings and recovery

Report each failure using only the repository-relative file, safe line or block location, and one of
these categories:

- `maven-local`
- `private-or-internal-repository`
- `repository-credentials`
- `machine-local-dependency`
- `unsupported-build-tool`
- `uncommitted-prebuilt-artifact`
- `editor-at-build-time`
- `editor-handoff-incomplete`
- `bundle-compression`
- `public-resolution-unproven`

Never repeat a discovered credential or credential-bearing URL. Do not silently rewrite repository
configuration or vendor a dependency. Obtain approval for the remediation when required by the
existing source scope, rerun static inspection and package validation, and apply the reuse and
invalidation rules above. Continue only when the complete gate passes.
