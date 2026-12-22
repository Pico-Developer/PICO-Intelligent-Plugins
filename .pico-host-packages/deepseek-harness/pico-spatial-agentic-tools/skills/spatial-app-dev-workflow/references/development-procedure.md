# Development Procedure

Direct developers follow this procedure for the requested increment. Assigned managed roles
keep their role loop and load only the relevant section when its detail is needed.
The shared environment gate remains in [the skill entry](../SKILL.md#required-environment-and-emulator-handoffs).

- [Project and existing content](#0-establish-or-read-the-project-context)
- [Scope and design](#1-work-one-requirement-at-a-time)
- [Build and packaging](#2-build-before-runtime-verification)
- [Target readiness](#3-establish-simulator-or-device-readiness)
- [Deployment and evidence selection](#4-install-launch-and-observe)
- [Acceptance and accessibility](#5-verification--check-against-the-requirement)
- [Runtime failure repair](#6-crash-and-runtime-failure-repair-loop)
- [Handoff](#7-keep-documentation-and-handoff-current)
- [Final response](#8-final-response-format)

## 0. Establish or Read the Project Context

Before changing code:

1. Read the project root `AGENTS.md`.
2. Inspect the current project structure, current branch/diff, and build files.
3. Identify package name, main launch activity, generated template/container type, and existing run commands from `AGENTS.md` or Gradle/manifest files.
4. If no suitable project exists, use `spatial-app-onboarding` for scaffolding and initial verification, then continue this request with its handoff. For an existing project, reuse it. Design and scaffolding can occur in either order when their prerequisites allow; do not recreate a project just to match a sequence.
5. Preserve existing conventions and behavior outside the requested change. Use the current build/runtime evidence rather than assuming an earlier handoff is still runnable.
6. If editor-authored content already exists as co-located `.bundle` and `.scenes.json` files, inspect and reuse that handoff. For related UI/container changes, read the appropriate UI guidance below; bundle presence does not decide task ownership.
   Keep both files under `app/src/main/assets/` for a Spatial app. Configure Gradle `androidResources.noCompress` to include `bundle`; the built APK still needs the check below.
7. Detect new 3D model asset generation before classifying runtime ownership. Use Spatial Editor by default for these assets; select the managed workflow for complete scene creation and native tools for single-asset operations under [3D execution choice](../../spatial-editor/references/3d-execution.md). Override the Editor capability default only when the user explicitly says not to use it; Kotlin integration, an empty asset directory or an eventual runtime-controlled Entity is not an implicit opt-out.
8. Classify 3D work by the deliverable: Kotlin scene implementation, Editor-authored content, or both. Keep changes to existing runtime behavior in the current app task even when they use Entity or transform APIs.
9. Use Scene Builder for the code-owned scene step and keep app build and runtime verification here. Follow [3D execution choice](../../spatial-editor/references/3d-execution.md); specialist guidance is usable directly within the current task.
10. Delegate complete Editor scene/environment creation to `spatial-editor` by default; delegate scoped operations for direct execution. Preserve explicit execution preferences and describe the scene deliverable in the delegation. Integrate the verified authored content or requested handoff. A managed delivery needs its completed Result; a direct delivery uses the actual saved or packaged outputs. Independent app work may continue while assets are produced if ownership does not conflict.
11. For mixed work, use Spatial Editor for authored content and Scene Builder for Kotlin Entity integration and placement. For bundle integration or Kotlin ECS component declaration sync, load [Editor handoffs](editor-handoffs.md); keep runtime registration, build and verification in this dev loop.

Handoff rule:

- Treat `AGENTS.md` as the local navigation source, not as a substitute for verification.
- If `AGENTS.md` is missing or stale, reconstruct the minimum facts from the repo and update it after the change.
- Do not restart project creation for follow-up requirements.

## 1. Work One Requirement at a Time

Convert the user's request into a small, observable increment.

Include repairs to application code or configuration that block implementing or verifying that increment, even when the defect predates the request. Scope controls limit unrelated features and rewrites; a known startup failure is necessary repair work. Resolve it and continue the original requirement.

For each requirement, write down internally:

- **Goal**: what user-visible behavior should change.
- **Touch points**: files/components likely affected.
- **Acceptance check**: what proves the goal works in the simulator/device.
- **Risk**: likely crash/build/runtime failure modes.

Ask at most one clarifying question only when the answer changes the architecture or visible behavior. Otherwise choose the smallest stable path, state the assumption, and proceed.

Prefer incremental edits over rewrites:

- Keep generated project conventions.
- Keep package names, activity names, asset paths, Gradle config, and template container shape stable unless the requirement demands otherwise.
- Use App/ECS for runtime state, behavior, interaction, sensing, simulation, and high-frequency updates. Do not treat runtime behavior as a reason to move the underlying supported 3D content-production work out of Spatial Editor.
- When Spatial Editor supports only part of the requirement, integrate its authored output and implement only the remaining unsupported or runtime portions in App/ECS.
- Use `spatial-sdk-guideline` references before writing nontrivial ECS, resource loading, interaction, physics, animation, or coordinate conversion code.
- Keep snippets idiomatic for the existing Kotlin/Compose style.
- When the requirement adds or changes a user-perceivable or user-operable control, Entity, or
  Attachment, apply `spatial-accessibility` before declaring the increment complete. Publish
  semantics in app code even when the ROM interaction backend is unavailable.

### Plan UI and structural changes with specialist guidance

Compare the requested change with the current controls, Entity hierarchy and placement, layout, panel hierarchy,
attachment/lifecycle relationships, and container/window declarations. Use the Designer's
[container selection guide](../../pico-spatial-app-designer/design/container-selection.md)
and [2D layout guide](../../pico-spatial-app-designer/design/layout-2d.md#6-supporting-information-and-temporary-content)
to decide where a new window belongs and whether it shares its parent's lifecycle.
Use `spatial-design-to-app` to implement the agreed structure.

Keep app-wide scope, implementation coordination, and delivery in this dev loop.
Use UI design guidance during design, UI implementation guidance during coding,
and fidelity/visual checks during verification. A specialist handoff should return
the decisions, artifacts, code changes if assigned, evidence, and remaining gaps
needed by the caller. Do not restart a completed design or onboarding phase.

A full managed UI workflow currently includes application writing and runtime
verification. Do not start it inside the dev workflow's design stage as if it
were design-only. Use stage-specific guidance instead. A standalone UI workflow
may own its own app task; two active workflows must not write the same app or
operate its device concurrently. Separate worktrees alone do not isolate the
installed package or emulator.

### Complete UI app design

For a complete new or redesigned UI app, complete or reuse a compatible design handoff before
UI implementation. In direct execution, the developer follows the Designer's
[complete design method](../../pico-spatial-app-designer/references/complete-design.md) and
[Results](../../pico-spatial-app-designer/SKILL.md#results). In managed execution, Builder consumes
the current Designer handoff without repeating completed design or starting another Run.
Scaffolding a runnable baseline does not complete this design responsibility.

Use [Preview region handoff](../../pico-spatial-app-designer/references/preview-region-handoff.md)
for the reviewed app Preview, current region index and functional notes covering the delivered
pages and key states. Link these materials and actual review results from the existing design
entry for `spatial-design-to-app`. If a required artifact or observation is unavailable, report
design as incomplete and continue authorized work that does not depend on it.

Focused knowledge lookups, small/local direct edits and behavior-only repairs retain the
Designer’s scoped exceptions; update an affected existing handoff when applicable.

## 2. Build Before Runtime Verification

After each implemented increment, run the bundled experimental API consistency
check from the installed `spatial-sdk-guideline` skill before Gradle. Resolve
the script relative to that loaded skill; do not copy it into the user's
project:

```bash
python3 <spatial-sdk-guideline-skill-dir>/scripts/check_experimental_api_opt_in.py \
  --target <project-root>
```

An active experimental source opt-in with a missing, disabled, duplicate,
conflicting, malformed, or ambiguously targeted application Manifest entry
blocks the build and delivery flow. After it passes, run the host-side checks:

```bash
./gradlew assembleDebug
```

When this increment consumes an Editor `.bundle`, check the actual APK before install with `pico-cli app bundle verify app/build/outputs/apk/debug/app-debug.apk --expected-bundle assets/<required-handoff>.bundle`, after the required `pico-env-doctor` gate. Resolve the exact APK asset path from the delivered handoff; generic compression verification or a skipped check cannot establish that the required bundle is present.

The command must find at least one `assets/*.bundle` entry and every such entry must use ZIP method 0 (stored). If it fails, fix the app Gradle packaging configuration, rebuild, and rerun the check. Do not claim bundle integration is complete from `assembleDebug` or the Gradle setting alone. Record the verified APK path and bundle count in the final result.

If the project has relevant tests, run the narrowest meaningful checks first, then broader checks when affordable:

```bash
./gradlew testDebugUnitTest
```

For device-scoped instrumentation or liveness validation, hand the project root, selected target, and requested Gradle task to `pico-emulator-usage`. It owns `connectedAndroidTest` execution and target diagnostics; resume this workflow with its test evidence or blocker.

Handle failures yourself:

1. Read the first actionable compiler/test error.
2. Fix the code or configuration.
3. Re-run the failed command.
4. Repeat until it passes or an external prerequisite blocks progress.

Do not ask the user to run Gradle, install, launch, or log commands unless an interactive/local prerequisite is outside agent control.

## 3. Establish Simulator or Device Readiness

When target readiness is unknown or changed, use `pico-emulator-usage` to inspect target state and prepare a usable simulator or device. Reuse an applicable online target and valid preparation; a local implementation loop does not itself require setup again. Give it the intended project, target SDK line when relevant, and any known device/AVD preference. It owns environment/connectivity checks, target selection, and emulator lifecycle commands.

Continue runtime work only with an online target, established by applicable preparation or a refreshed check; otherwise retain the concrete blocker. Preserve the returned target identifier for every later runtime operation, and report blockers such as missing Android SDK, no device, unauthorized/offline device, or emulator setup failure without claiming runtime verification.

## 4. Install, Launch, and Observe

For a changed APK, use `pico-emulator-usage` for installation and launch on the ready target.
Reuse the deployed candidate when only the observation script changed. The same skill owns
recording and device/app/crash logs. Use `pico-cli-screenshot` for still capture; when a different
viewpoint or trajectory is needed, use `capture-camera` for that part and return to the capture
owner. Preserve the APK/package, target, acceptance question and output location across these
operations. This is capability routing, not a requirement to spawn another Agent or repeat setup.

Choose runtime evidence for the question being decided:

- Business actions, object identity and state transitions: scoped runtime assertions and event logs; inspect images for their visible feedback.
- Layout, material, occlusion or a stable result: a screenshot at the relevant state and a compatible design view.
- Shape at a transient event: an event-linked sample or development-only hold/slowdown of the actual effect, with effective controls restored afterward. This does not establish normal-speed pacing.
- Continuous motion, rhythm or a temporal defect: a short normal-speed recording that the available viewer can actually consume temporally. Locate a remaining defect before extracting its relevant frames; do not turn every recording into a dense contact sheet.
- Runtime failure: scoped app/error logs.

Inspect a fresh Android crash-buffer observation during each launch/verification window so native or framework crashes are not missed.

An interaction does not automatically require video: verify its actual action and outcome with
suitable evidence. Conversely, static frames and successful playback commands cannot prove
motion quality or sound. Preserve the original question when a viewing capability is unavailable;
record what remains unknown and the next viable check rather than repeating equivalent captures.
Verify capture files exist and inspect the relevant content before claiming visual verification.

For a requested code-quality review, delivery review or parity refactor, use `spatial-quality-review`
as application-level specialist guidance. Review the current increment and return confirmed findings,
missing evidence and separate existing debt. Its static candidate report is not a delivery verdict;
retain this workflow's runtime/accessibility checks and current managed review contract.

## 5. Verification — Check Against the Requirement

For each completed increment, compare evidence against the acceptance check. A completed
increment is the assigned deliverable, not every internal implementation or observation attempt.
During local repair, rerun affected checks and scenarios. A script-only change does not require
rebuilding an unchanged app. Reuse earlier results only while their candidate, relevant code,
configuration and observation conditions remain applicable; expand checks for changed shared
state, interfaces or persistence. The delivery requirements below remain in force and need not
all be repeated after every internal loop.

For a complete UI app, keep the [design handoff](#complete-ui-app-design) current and follow
[`spatial-design-to-app` verification](../../spatial-design-to-app/SKILL.md#verification).
The direct developer compares the reviewed pages and key states with actual runtime evidence.
In managed execution, Builder performs necessary local development checks; Critic owns systematic
runtime/design comparison and acceptance. A full visual review is not a Builder handoff prerequisite.
Update the affected design materials for intentional changes; report unavailable evidence as incomplete.

Use a concrete checklist:

- Build passed: `./gradlew assembleDebug` succeeded.
- Experimental API check passed, and any active experimental path has exactly one effective application-level `pico.spatial.use_experimental_api=1` entry.
- Install passed: APK installed to the selected target.
- Launch passed: the app process/activity started successfully.
- No immediate crash: the returned crash-buffer and app/error evidence show no new fatal exception for the package during the verification window.
- Visible/behavioral goal met: screenshot, recording, log, or test confirms the requested change.
- Regression guard: the previous onboarding baseline still works unless the requirement intentionally changed it.
- Accessibility guard: changed controls and spatial Entities expose names, roles, current state and
  supported actions. Probe and audit the current package through the ROM UiAutomator extension;
  never install a helper APK or silently enable an Accessibility Service.

Accessibility is a completion gate, not an optional follow-up. For every changed user-perceivable
or user-operable surface:

1. Apply `spatial-accessibility`. Keep affected 2D controls on native View/Compose semantics and
   validate them with Android Accessibility tooling.
2. Run `accessibility inventory` for affected Entity and Attachment owners, edit their current
   SpatialSDK declarations directly, and refresh the A11Y Contract. Do not generate 2D proxy
   declarations or use a Contract source-apply step.
3. Run `pico-cli accessibility project-audit --project <project-root> --format json` before install.
4. Resolve all source-audit errors and explicitly disposition warnings.
5. After launch, run `pico-cli accessibility runtime-audit --project <project-root> --package
<application-id> --format json` and require a non-empty, non-truncated package snapshot with
   zero errors.
6. Use `spatial-accessibility` for action selection and dispatch. A known scenario may be
   orchestrated in one reusable script, but not every sequence is admissible as one CLI batch:
   preserve its navigation, 2D-action, target-stability and concurrency restrictions. For a
   single natural-language runtime action, use one `interact act` call. Accessibility has no MCP surface. Read the relevant app source and pass the stable public
   selector/action key; reuse only a node/action pair returned in the current Agent context. The CLI
   resolves when absent and retries once after an explicit stale failure. Do not add a screenshot or
   follow-up query unless the result requires it.

For visible outcomes, inspect the appropriate image or temporal evidence as described above;
logs alone do not prove appearance. If a required judgment exceeds the available observation
capability, preserve the artifact and unresolved requirement. In managed execution, report the
capability dependency through the current role's handoff; the caller or P arranges the next
useful action. In direct execution, request a specific human observation when it is needed to
continue. Do not add human confirmation to every healthy local increment.

## 6. Crash and Runtime-Failure Repair Loop

If the app crashes, freezes, fails to launch, or shows a blank/incorrect spatial scene, debug it yourself before handing back.

Crash loop:

1. Hand clean stop/launch reproduction and bounded crash/log collection to `pico-emulator-usage`, using the same explicit target identifier and package/activity facts as the first run.
2. Ask for a freshly cleared crash buffer plus filtered app/runtime errors only when an isolated log window is required. Treat clearing as a device mutation, record that older logs were discarded, and request a bounded watcher rather than an unbounded log stream for timing-dependent failures.
3. Identify the first relevant exception for the package from the returned crash-buffer evidence first, then from app/error logs if needed. Capture the exception type, process/package, top app frame, and resource/API that failed.
4. Map the failure to a likely fix:
   - missing asset or bad `asset://` path → verify asset location and Gradle `noCompress`/packaging config.
   - Spatial SDK API misuse → read the relevant `spatial-sdk-guideline` reference and correct the API/thread/container usage.
   - entity not visible/interactive → check container, transform units, lighting/IBL, `CollisionComponent`, `InteractableComponent`, and scene attachment.
   - main-thread blocking or lifecycle issue → move loading/work to the recommended async/lifecycle location.
   - launch/activity issue → verify manifest package/activity and retry explicit `--activity`.
5. Fix the application source or packaged configuration responsible for the failure. Record device-data edits, resets, and other temporary workarounds as diagnostic experiments; they do not establish that the delivered app is repaired.
6. Rebuild locally, then hand reinstall verification to `pico-emulator-usage`. Confirm the installed APK contains the source/configuration repair before changing diagnostic device data again; an in-place APK reinstall may preserve app data.
7. On that newly installed repaired build, cover the triggering persisted-data state and the missing/invalid values relevant to the diagnosis. Use an isolated test package or explicitly recoverable test data; this failure-state coverage must finish before baseline restoration.
8. Restore every diagnostic device-data mutation to the agreed baseline (the captured pre-test value, or a user-approved clean state). If restoration fails, report the exact residual state and recovery command and do **not** claim completion. Do not clear unrelated user data or add clean-data checks to every healthy increment.
9. Only after successful restoration, relaunch the newly installed repaired build and repeat the final launch/crash/log check in the restored baseline state, without relying on the workaround.
10. Resume the original increment and verify its requested behavior. Writing only SharedPreferences/device data, or restoring startup without completing the requested feature, is an incomplete result.

Do at least one self-repair attempt for actionable code/config crashes before asking the user. Stop and report clearly only when blocked by missing external prerequisites, missing private assets, nondeterministic device failure, or lack of enough error evidence.

If the correct repair requires a business decision that the project does not establish, ask for that specific decision. A defect being pre-existing is not itself a blocker.

## 7. Keep Documentation and Handoff Current

Keep Agent-readable design, progress and handover files in the project. Runtime-owned Run records remain managed by pico-cli; do not edit them as a handover mechanism.

After a requirement is verified, update project-local handoff docs when the change affects future work:

- `AGENTS.md`: current behavior, key files, build/install/run commands, verification notes, and next likely tasks.
- Any project-specific artifact/readme path for screenshots, recordings, crash dumps, or debug logs.

Do not turn `AGENTS.md` into a tutorial. Keep it a concise navigation guide for the next agent.

## 8. Final Response Format

For each requirement, report the actual result in this order:

1. **Changed**: files and behavior implemented.
2. **Verified**: exact commands that passed.
3. **Design and runtime evidence**: target device/emulator, launch result, screenshot/recording/log paths; for complete UI app delivery, link the design handoff and name incomplete artifacts or observations.
4. **Crash/log status**: whether any fatal errors were observed; if fixed, summarize root cause and fix.
5. **Blocked or remaining**: only if something could not be completed, with the exact blocker and next command/action.
6. **Next suggestions**: 1–3 state-aware follow-up options.

For progress reports, include completed deliverables, current preview/evidence links, verified effects, remaining work and decisions needed. In managed mode include the real Run identity and Web UI link when available; a node name alone is insufficient. A completed Run does not itself prove application acceptance.

Never claim success for build, install, launch, screenshot, recording, test, or crash-free status unless the command output or captured artifact confirms it.

## Per-Requirement Verification Handoff

1. Run `./gradlew assembleDebug` and any relevant local tests in this workflow.
2. Use `pico-emulator-usage` for necessary deployment, recordings and logs; use `pico-cli-screenshot` for stills and `capture-camera` for required pose/trajectory changes. Preserve the APK, package/activity, target and acceptance question; reuse valid preparation.
3. Inspect the actual runtime evidence, diagnose the product or observation failure, and repeat the affected operations. Redeploy changed builds; an observation-only repair can reuse the deployed candidate.

Select the evidence for the remaining question using section 4. Reuse compatible results; capture more only when it can support a concrete repair or acceptance decision. Preserve required temporal or human judgments that the available tools cannot establish.
