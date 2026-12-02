---
name: porting-android-app
description: Migrates existing Android 2D apps to PICO Spatial with platform compatibility and source preservation choices, SDK integration, containers, and UI adaptation. Use when porting a phone or tablet app to PICO OS. NOT for new Spatial apps or SDK upgrades — use spatial-app-dev-workflow or spatial-sdk-update.
license: 'Apache-2.0'
---

# Porting Android Apps to a Spatial Platform

For bundled Python scripts, load `pico-env-doctor` and follow its Python script readiness
section before the first invocation. Use verified system or managed uv Python, preserving this
Skill's installation/network policy, pinned dependencies and any prepared interpreter.

This skill helps refine an existing Android application for a Spatial runtime such as PICO OS. It follows the official porting direction of preparing architecture first, then integrating the Spatial SDK, then migrating screens and interactions incrementally instead of attempting a one-shot rewrite.

## When NOT to Use

- New Spatial app delivery — use `spatial-app-dev-workflow`; use `spatial-app-onboarding` when only a runnable scaffold is requested
- SDK version upgrades — use `spatial-sdk-update`
- Pure UI capability questions — use `spatial-design-to-app`
- Performance diagnosis — use `spatial-app-performance-workflow`

## When to use

- An existing Android app needs to run on a Spatial platform such as PICO OS
- The app must be adapted from a traditional 2D Activity-owned UI into Spatial containers
- The project needs Spatial SDK integration guidance for a staged migration
- The app should support both Spatial runtime and standard Android runtime safely

DO NOT use this skill when:

- the project is a brand-new Spatial app with no existing Android structure to port
- the project is already a PICO Spatial/MR app and the task is primarily an SDK,
  Gradle/toolchain, deprecated-API, or PICO OS version upgrade; use
  `spatial-sdk-update`
- the task is only about adding a single isolated SDK API without broader app migration concerns
- the target platform and SDK version are unknown and cannot yet be confirmed

For edited Spatial Compose surfaces, use `spatial-design-to-app` and its relevant
app-reference materials for implementation and applicable checks. Preserve untouched
mobile-only branches according to their existing platform conventions.

## Inputs to collect

Before making changes, collect the following information from the project or the user:

- current app architecture
  - whether it is single-Activity, multi-Activity, Fragment-based, or Compose Navigation-based
- target screens and flows
  - which screens should become independent Spatial containers
  - which screen is the launcher entry
- target runtime support
  - existing mobile support requirements, shared APK feasibility, and separate mobile/Spatial variants
- source baseline
  - source root, existing uncommitted changes, mobile build task, `minSdk`, ABI coverage,
    launcher, Material/Material3 UI, system Back navigation, and core flows
- Gradle setup
  - Groovy or Kotlin DSL
  - whether `libs.versions.toml` is used
- target Spatial SDK baseline
  - the exact Spatial BOM version proven by existing project metadata, an official template,
    Maven metadata, or PICO development knowledge evidence
- current UI technology
  - Views, Fragments, Compose, or mixed UI
- Spatial feature scope
  - basic windowed migration only, or also MR, tracking, Spatial UI, audio, or ML capabilities
- known compatibility issues
  - Compose dependency conflicts, unsupported mobile assumptions, or platform restrictions

## Step-by-step procedure

### 0. Confirm preservation and output choices

For an implementation request, complete this gate before editing source, Gradle,
dependencies, manifests, or navigation. Platform support and source output are independent
choices; an answer to only one choice does not authorize the other.

1. Inspect the source baseline and prepare a concrete proposal: source/output paths,
   mobile and Spatial targets, required SDK/ABI changes, affected navigation/UI, and
   how the original mobile app will remain buildable. Do read-only assessment first.
2. Ask the user to explicitly choose each unresolved item, presenting these options:
   - **Platform support:** preserve the phone/tablet app (default), using separate
     mobile/Spatial flavors or modules when needed; use one shared APK only when
     dependency and runtime evidence proves compatibility; or deliberately drop
     mobile support for the selected output, with the losses stated.
   - **Source output:** create a new project directory (default), add isolated
     flavors/modules in the current repository, or allow an in-place rewrite of
     the existing app. State the exact paths and impact of the proposed choice.
3. Reuse an item already explicitly chosen in this session; do not ask again.
   Broad autonomy such as "decide for me", "finish the port", or a successful PICO
   build is not consent to drop mobile support or rewrite the original app in-place.
   A directory backup is recovery evidence, not preservation or authorization.
4. For unanswered items, record the unconfirmed protective defaults: preserve mobile
   support and create a new project directory. Continue read-only work and prepare
   that isolated port while awaiting a reply; leave the original source unchanged.
   Silence never selects a destructive option. If no writable new directory is
   available, report that blocker without switching to an in-place rewrite.
5. Record each choice as explicitly confirmed or an unconfirmed default, with the
   baseline and resolved source/output paths. Changes outside this recorded scope
   need a new explicit choice only for the newly affected item. An in-place rewrite
   that drops mobile support requires both items to be explicitly authorized.

## Preservation rules for every migration step

These rules apply to all steps below, including toolchain preparation and sibling Skill work.
Pass the recorded choices, baseline, and allowed paths to any handoff.

- **New directory:** create the port as a separate project; do not rewrite, move,
  delete, or upgrade files in the original source root. Do not overwrite an existing
  output directory. Preserve original uncommitted work; a backup is not the mobile deliverable.
- **Preserved mobile target:** retain its original `minSdk`, ABI coverage (including
  unrestricted ABI configuration), launcher, core flows, Material3/Material UI, and
  system Back behavior. Add explicit Back/Close controls to the Spatial branch;
  do not delete the mobile navigation stack or Back handlers to satisfy Spatial UI.
- **Flavors/modules:** scope higher `minSdk`, PICO ABI filters, Spatial SDK dependencies,
  Compose exclusions, launcher metadata, initialization, and SpatialUI replacements to
  the Spatial target. Keep shared `defaultConfig` and source code compatible with the
  mobile baseline; verify the mobile dependency graph after shared toolchain changes.
- **Shared APK:** a runtime guard cannot undo a higher `minSdk`, missing native ABIs,
  incompatible dependency graph, or unconditional Spatial class loading at startup.
  Verify SDK requirements before choosing it. If it cannot preserve the baseline,
  use isolated flavors/modules or a new project under the recorded output choice;
  if this requires changing a confirmed choice, explain the evidence and resolve that item first.
- **Confirmed Spatial-only output:** apply its requirements only within the authorized
  paths and report mobile support loss there. Spatial-only selection never authorizes
  overwriting the original source root by itself.

## Migration steps

### 1. Upgrade Android-related configurations first

After Step 0, verify the Android build toolchain against the target PICO OS baseline.
Apply upgrades only within the selected output and compatibility boundary.

#### Upgrade Gradle and related plugins

When developing apps for PICO OS 6, use Android Studio 2025.1.x.

If the project is still using an older Gradle version, upgrade Gradle first, and then align the Android Gradle Plugin accordingly.

Pay attention to the following:

- upgrading Gradle usually also requires upgrading AGP
- different Android Studio versions require different minimum AGP versions
- Gradle and AGP versions must remain mutually compatible
- version mapping should be verified against the official Android documentation

#### Upgrade Kotlin with AGP compatibility in mind

After upgrading Gradle and AGP, verify the Kotlin version as well.

Keep Kotlin `2.0.0` unless the project has a confirmed compatibility problem, and verify that the selected Kotlin version is supported by the chosen AGP version through the official Android release notes.

#### Upgrade project configurations if AGP changes significantly

If the previous AGP version was relatively old, especially below `8.0`, expect follow-up project configuration changes.

Common upgrade areas include:

- `BuildConfig` generation changes
- `namespace` configuration requirements
- cascading `R` file behavior changes

Use Android Studio's built-in AGP Upgrade Assistant when possible to help apply required project adjustments.

### 2. Evaluate architecture before porting

Inspect how the app currently organizes navigation and screen ownership.

If the app is a traditional single-Activity app with in-app navigation such as Fragment navigation or Jetpack Compose Navigation, DO NOT directly map that structure into multiple Spatial containers.

Required preparation:

1. identify which screens need independent Spatial ownership
2. refactor tightly coupled screens so they can be migrated independently
3. add explicit Back, Close, or Exit controls in the UI
4. remove system Back assumptions only from the Spatial branch; preserve mobile Back navigation

### 2a. Allocate visible, distinct detail windows

When a migrated flow opens detached or attached windows, load
[references/multi-window-placement.md](references/multi-window-placement.md) before implementing it.
Choose a reusable `Subwindow` for subordinate selected-item detail, or independent
containers for genuinely simultaneous document tasks; do not spawn one side attachment per click.
For multiple active windows, allocate stable identities and distinct slots using a grid
or a bounded cascade. Fit the whole ensemble inside the measured comfortable view,
including outer corners, title and Close controls. A fixed right offset is not a fit policy.
When capacity is exhausted, reuse/focus an existing window or offer explicit tab/overflow
selection; do not stack new windows at one position or shrink below usable UI sizes.

Validate first-open, repeated opens, close/reopen and resize/recenter states with
`scripts/verify-window-layout.py` using observed footprints and the actual capture projection.
Grid layouts require no window overlap; cascade layouts require an explicit occlusion budget
and unobscured protected regions. A cropped window, unmeasured window, occlusion failure,
or required manual dragging prevents a successful window-layout handoff. If runtime
observations are unavailable, report window placement as unverified and retain the test plan.

### 3. Configure repositories

Use the repository configuration from the official PICO Spatial SDK setup guide or from a fresh `pico-cli project create` template. Do not add private or organization-internal Maven repositories to a public project unless the user explicitly provides one for their own environment.

```kotlin
dependencyResolutionManagement {
    repositories {
        google()
        mavenCentral()
        // Add the public PICO Spatial SDK repository documented for your SDK version.
    }
}
```

### 4. Register SDK versions

Resolve the exact Spatial BOM artifact version before adding or changing dependencies:

1. Inspect the current project first. If its version catalog or direct Gradle BOM declaration already
   contains a Spatial BOM version, preserve it unless the migration requires a change, and verify that
   the configured repository or cached artifact actually provides it.
2. For a new Spatial integration, select the version only from a verified official
   `pico-cli project create` template for the target environment, published Maven metadata/version
   directories, or matching PICO development knowledge evidence.
3. Treat **PICO OS 6** as the platform generation, not as a Spatial SDK/BOM artifact version. Never
   derive a Maven version from the OS generation.
4. If none of those sources establishes an available version, stop version selection and report the
   missing evidence as a blocker. Do not guess, default, or silently fall back to a version.

If the requested work is an actual SDK upgrade of an existing Spatial project, hand that upgrade to
`spatial-sdk-update`; keep this skill responsible only for collecting the migration's version facts and
integrating the verified BOM into the port.

If the project uses a version catalog, update `gradle/libs.versions.toml` with the verified Spatial SDK version entry.

Keep the version variable-based and use the single verified value selected above.

Example:

```toml
[versions]
spatialBom = "<verified-spatial-bom-version>"
```

If the project does not use a version catalog, define an equivalent version variable in the module build file and reference it from the BOM dependency.

### 5. Add dependencies in the app module

If the project uses Version Catalogs, declare the SDK artifacts in `gradle/libs.versions.toml`.

```toml
spatial-core = { group = "com.pico.spatial.core", name = "core" }
spatial-ui-platform = { group = "com.pico.spatial.ui", name = "platform" }
spatial-ui-foundation = { group = "com.pico.spatial.ui", name = "foundation" }
spatial-ui-design = { group = "com.pico.spatial.ui", name = "design" }
spatial-ui-sense = { group = "com.pico.spatial.sense", name = "sense" }
spatial-ui-tracking = { group = "com.pico.spatial.tracking", name = "tracking" }
```

Update `app/build.gradle` or `app/build.gradle.kts`.

If used with `libs.versions.toml`:

```kotlin
dependencies {
    implementation(platform(libs.spatial.bom))
    implementation(libs.spatial.core)
    implementation(libs.spatial.ui.platform)
    implementation(libs.spatial.ui.foundation)
    implementation(libs.spatial.ui.design)
    implementation(libs.spatial.ui.sense)
    implementation(libs.spatial.ui.tracking)
}
```

```kotlin
dependencies {
    implementation(platform("com.pico.spatial:bom:$spatialBom"))

    implementation("com.pico.spatial.core:core")

    implementation("com.pico.spatial.ui:platform")
    implementation("com.pico.spatial.ui:foundation")
    implementation("com.pico.spatial.ui:design")

    implementation("com.pico.spatial.sense:sense")
    implementation("com.pico.spatial.tracking:tracking")
}
```

Expected dependency set:

- PICO Spatial SDK BOM
- `com.pico.spatial.core:core`
- `com.pico.spatial.ui:platform`
- `com.pico.spatial.ui:foundation`
- `com.pico.spatial.ui:design`
- `com.pico.spatial.sense:sense`
- `com.pico.spatial.tracking:tracking`

### 6. Add dependency exclusions when required

After adding the Spatial SDK dependencies, inspect dependency resolution first. Add exclusions only for a concrete Compose conflict, only in the Spatial output or configurations, and only for conflicting modules. Do not add the following block globally across preserved mobile flavors or as a default migration step.

If the evidence requires all of these exclusions, use this Gradle configuration and record the conflict it addresses:

```groovy
// Match the actual Spatial flavor's configuration names in this project.
configurations.matching { it.name.startsWith('spatial') }.configureEach {
    exclude group: 'androidx.compose.ui', module: 'ui'
    exclude group: 'androidx.compose.ui', module: 'ui-graphics'
    exclude group: 'androidx.compose.ui', module: 'ui-text'
    exclude group: 'androidx.compose.foundation', module: 'foundation'
}
```

### 7. Migrate app entry into a Spatial container

Map the launcher experience to the default Spatial entry container and ensure the entry is declared correctly in `AndroidManifest.xml`.

Additional windows or stage-like experiences should be declared using the Spatial SDK entry definitions used by the project.

If the launcher Activity is migrated to a Spatial container such as `DefaultWindowContainer` or `DefaultStage`, updating `AndroidManifest.xml` is mandatory as part of the migration.

Required manifest work:

- make sure the Spatial launcher Activity remains the `MAIN` and `LAUNCHER` entry
- make sure the application entry is configured correctly
- add the Spatial container metadata required by the launcher container configuration
- use different metadata keys for `DefaultWindowContainer` and `DefaultStage`

Load [references/entry-examples.md](references/entry-examples.md) for the manifest examples. Apply them only to the selected Spatial output or source set.

For `DefaultWindowContainer`, use `pico.spatial.windowcontainer.*` properties.

For `DefaultStage`, use `pico.spatial.stage.*` properties instead. Do not reuse the window container metadata keys for a stage launcher.

Use the matching metadata keys and values required by the selected launcher container type.

This manifest patch is required during launcher migration, not an optional cleanup after the migration is complete.

### 8. Register containers from the Application entry

After declaring Spatial containers, register them during app startup from the main `Application` class.

This step is required so the containers declared in `mainApp()` are registered in the system before they are used by later code.

If the project does not already have a main `Application` class, create one first, then call `launch(::mainApp)` in `onCreate()`.

Make sure the `Application` class referenced here is also the one configured in `AndroidManifest.xml`.

### 9. Move UI ownership into Spatial content

Traditional Android apps often call `setContent {}` directly inside an Activity. In a Spatial app, the Activity usually delegates to the Spatial runtime, while the actual content is defined in the Spatial SDK container layer.

Load [references/entry-examples.md](references/entry-examples.md) for Application registration and Activity/container examples. These snippets describe only the Spatial branch; preserve the mobile entry under the chosen compatibility policy.

Use the exact APIs and entry patterns required by the target SDK version.

### 10. Port screens incrementally

Start with the launcher screen, validate entry and rendering behavior, then migrate additional screens one by one.

For each migrated screen:

- confirm it has clear ownership
- confirm explicit exit or back behavior exists
- confirm it works without relying on mobile-only navigation assumptions

### 11. Adapt UI and interaction for Spatial use

After the app renders in a Spatial container, validate that it also behaves correctly.

Review:

- hover behavior
- focus behavior
- click target size and spacing
- visual comfort and layout fit in Spatial presentation
- whether edited Compose UI in the Spatial branch uses SpatialUI built-ins wrapped in `PicoTheme`

For every Compose surface created or edited for Spatial presentation:

- apply the relevant `spatial-design-to-app` implementation checks
- wrap the UI in `PicoTheme`
- replace Material/Material3 components in the edited Spatial surface with SpatialUI built-ins
- use the target SDK's `Modifier.spatialHoverEffect` for custom hover visuals

For example:

```kotlin
Modifier.spatialHoverEffect()
```

If hover visuals do not match the component shape, refine clipping or move to a SpatialUI built-in.
Do not retain or introduce legacy hover modifiers in the Spatial branch; they are outside the
current SpatialUI admission contract.

### 12. Add advanced Spatial capabilities only after the core flow is stable

Potential capability areas include:

- Spatial UI components
- Spatial interaction patterns
- mixed reality features
- Spatial audio or video
- tracking such as hand, head, or body input
- machine learning capabilities exposed by the platform

Some features require Full Space mode, especially MR and tracking-related capabilities. Confirm platform and SDK requirements before enabling them.

### 13. Guard Spatial-only APIs for shared APK deployment

If the APK must run on both standard Android devices and a Spatial platform, guard Spatial-only logic at runtime.

```kotlin
if (SpatialBuild.isSpatialPlatform()) {
    // Call Spatial-only APIs
} else {
    // Keep standard Android behavior
}
```

Only call Spatial APIs after confirming the runtime is a Spatial platform.

## Verification

- [ ] Compare the source diff with the baseline, including existing uncommitted work.
      For new-directory output, verify original source and build configuration are unchanged.
      For flavors or in-place edits, verify every change stays inside the confirmed boundary.
- [ ] Build both the preserved mobile target and the Spatial target with their actual
      Gradle tasks and output paths (`./gradlew` on macOS/Linux, `gradlew.bat` on Windows).
      Separate projects build from their own roots; flavors use their variant tasks.
- [ ] Check merged manifests and APK metadata for mobile `minSdk` and launcher,
      packaged native libraries/dependency resolution for ABI coverage, and absence of
      Spatial-only dependencies or initialization in an isolated mobile target.
- [ ] Check core flows on each supported runtime, including system Back on mobile
      and explicit Back/Close on Spatial. For notes apps, include list, detail, create,
      and starred filtering when present. Reuse existing tests and authorized targets;
      label missing device or interaction checks as unverified.
- [ ] Report build failures, compatibility losses, and unverified runtime behavior.
      A PICO build or launch alone does not establish preserved mobile compatibility.
- [ ] For window-opening flows, run the multi-window placement checks from Step 2a
      for every required state. Keep capture/measurement references and checker reports;
      manual dragging after opening is not evidence of correct automatic placement.

If the diff exposes an unintended original-source or mobile change, stop further
migration edits and restore only the changes introduced by this port against the
recorded baseline. Preserve prior user changes, then repeat the affected checks;
do not treat a backup or a successful Spatial build as recovery completion.

## Final handoff contract

After completing a migration, or when the user requests a complete migration
assessment, the final response MUST preserve the migration decisions below.
Organize them for the user's task; exact headings and a fixed five-section
layout are not the contract, and closely related facts may share a section.

- State the observed pre-port architecture and any blocker or risk that made a
  direct Spatial migration unsafe. If no blocker remains, say that explicitly
  rather than omitting the assessment after implementation succeeds.
- State the container mapping for every major screen or flow. For each one,
  explain why it became an independent container or why it remains navigation
  inside another container. Do not report only the resulting files.
- Summarize the repository, version, dependency, entry, manifest, UI,
  interaction, and navigation changes that were actually made. Separate
  evidence-driven changes from optional recommendations.
- State the runtime compatibility decision, including Spatial-only versus
  shared APK behavior and any guards that preserve standard Android behavior.
  Include separate variants when used, both preservation/output choices, whether
  each is explicitly confirmed or an unconfirmed default, source/output paths,
  before/after `minSdk`, ABI coverage, and mobile Back behavior. A backup alone
  does not establish preserved mobile compatibility.
- Report concrete build or runtime evidence, remaining unverified behavior,
  deferred Spatial capabilities, and the next validation priorities. Never
  collapse a successful build into a claim that interaction or device behavior
  was also verified.
  For detached windows, include the placement strategy, active-window capacity,
  boundary/occlusion reports and any unverified states; a launch alone is insufficient.

For a scoped question or partial assessment, report only the decision facts
relevant to that scope and identify unknown inputs instead of filling them with
guesses. For an implementation request, distinguish completed work from
deferred or blocked work. The required information is semantic; do not add
empty or mechanical headings merely to satisfy this contract.

## Constraints / pitfalls → [references/constraints-pitfalls.md](references/constraints-pitfalls.md)

## Shortcuts to Resist

- "The user let me decide": use the protective defaults for unresolved choices.
- "The backup preserves mobile": keep a buildable mobile target and verify its source.
- "The runtime guard fixes compatibility": verify build-time SDK, dependency, and ABI requirements too.
