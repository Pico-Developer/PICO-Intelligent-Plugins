---
name: spatial-app-dev-workflow
description: >-
  Guides PICO Spatial SDK app development from a new idea or an existing project
  through design, implementation, verification, and delivery. Use when building
  an app, adding features, repairing behavior, or continuing development; covers
  direct execution and managed development chosen for the task. NOT for
  standalone SDK migration or performance profiling; use spatial-sdk-update or
  spatial-app-performance-workflow for those tasks.
license: 'Apache-2.0'
---

# Spatial App Development Workflow

Use this skill as the development backbone for new and existing PICO Spatial SDK
Android/Kotlin apps. It coordinates the whole requested increment and loads
specialist guidance when needed. Onboarding establishes the project; UI skills
supply design and implementation knowledge; neither changes who owns the overall
request merely because it was read first.

For an authorized app-development request without an established execution choice,
use task judgment and specialist routing to choose direct execution or pico-cli's
built-in `spatial-app-dev-workflow` under the execution policy below. Once that
workflow is selected as suitable, announce and start it without another
mode-confirmation question. Reading this skill for reference alone does not launch a Run.
Both managed and direct execution aim at complete delivery, including review,
repair, and evidence. In a managed role, apply the relevant steps to that role's
assignment; do not launch another dev workflow from inside it or compete with its
current application writer.

Plugin/project `AGENTS.md` supplies project facts, boundaries and capability routing. This
skill organizes complete development for a direct Agent or external workflow caller. A managed
Builder keeps its assigned loop and handoff; use relevant methods here without repeating
execution-mode selection, completed design or setup. Role references may explain task-local
judgment and reuse, but do not override specialist API or tool preconditions. Loading guidance
does not itself require delegation. Do not repeat unchanged guidance merely to enter another loop.

The operating rhythm is:

`understand request and project → design the increment → implement → build → install/launch → observe → review and repair → report evidence → next increment`

This skill coordinates feature work and verification. Read only the specialist
material needed for the current stage:

- `pico-spatial-app-designer` during design for shared design knowledge, Figma extraction and the flexible six-stage design method. For a complete new or redesigned UI app, follow [Complete UI app design](references/development-procedure.md#complete-ui-app-design) before UI implementation, including direct execution. Every delivered 2D Preview requires review, a generated region index and functional handoff, including custom regions and panels in 3D scenes. 3D appearance requires suitable images with spatial/interaction explanations and asset intent; P arranges production with A.
- `spatial-app-onboarding` after the design handoff for a missing project scaffold and its initial runnable baseline. Return to the current development request with project facts and evidence.
- `spatial-design-to-app` during implementation to restore those design materials and read SDK layout, component, state, resource and container guidance. Read the Preview region index and use the `app-reference/` index to locate native component knowledge. Keep overall app delivery here.
- `spatial-sdk-guideline` for Stage/WindowContainer, ECS, resources, interaction, physics, coordinates, and performance-budget API patterns.
- `scene-inspector` for live Entity/Component (EC) inspection, field changes, and runtime field edits; return its evidence to this development loop.
- Read `../spatial-sdk-guideline/reference/experimental-apis.md` before enabling
  any API marked with an experimental opt-in annotation declared by the
  selected PICO Spatial SDK version; source opt-in and application Manifest
  runtime opt-in are one atomic change.
- Use the SDK version and dependency coordinates already declared by the project; do not hard-code or introduce a fixed Spatial SDK version unless the user explicitly asks for a migration.
- `spatial-design-to-app` app-reference for SpatialUI Compose capabilities and implementation checks.
- `spatial-sdk-guideline` playbooks (e.g. `../spatial-sdk-guideline/playbooks/scene-surface-placement.md`) for wall/table/floor placement.
- `spatial-sdk-scene-builder` for code-owned scene composition and placement, including scoped guidance when integrating existing scene content.
- `spatial-accessibility` for accessible names, roles, state, focus, typed Entity actions, Attachment ownership, current-app queries, semantic audits, and published 2D/spatial actions.
- For Editor-authored content, follow [3D execution choice](../spatial-editor/references/3d-execution.md). Complete scene/environment creation or an overall rebuild defaults to the `spatial-editor` workflow; scoped edits, single-model generation/import and component declaration sync use native Editor tools and `pico-cli` directly. Honor explicit execution preferences. New 3D model generation uses Spatial Editor by default unless the user explicitly requests not to use it. Return reusable authored content, integration handoff paths when needed, component sync results or a clear blocker to this app task.
- `pico-emulator-usage` owns device/emulator preparation, install/launch and logs; `pico-cli-screenshot` owns still capture and `capture-camera` owns viewpoint planning and recording. Retain app-specific implementation and evidence evaluation here.
- In a managed role, coordinate Editor-authored content with the existing asset owner rather than creating a competing producer.
- `spatial-app-performance-workflow` for real-device performance diagnosis with `pico-cli perf` and Perfetto; do not use emulator-only checks as proof of frame-rate quality.

These capability descriptions define routing boundaries, not content defaults. Delegate
only the authored content, runtime behavior, and verification work actually required
by the current request or existing project contract. Do not add asset types, effects,
relationships, or acceptance conditions merely because a routing description mentions
that the delegated skill can support them.

## When to Use

- Develop a PICO Spatial app from an idea, design, or existing project.
- Add or repair UI, behavior, data handling, SDK/ECS integration, or authored-asset integration as part of an app requirement.
- Continue an existing development task, review its results, or supervise a dev Workflow Run.
- Return from onboarding or a specialist UI/asset task to complete app integration and verification.

## When NOT to Use

- Standalone SDK migration — use `spatial-sdk-update`.
- Standalone device performance diagnosis — use `spatial-app-performance-workflow`.
- A design-only deliverable with no application implementation requested — use `pico-spatial-app-designer`.
- An isolated device/emulator operation — use `pico-emulator-usage`.

Direct entry into a specialist skill is valid. When its scoped work becomes part
of full app delivery, use this skill's development guidance without repeating
completed work. A UI-heavy request remains a valid dev request.

## Apply the project budget

For an increment that materially changes concurrent work, resource residency or
scene complexity (such as a new app/3D scene, new 3D assets/VFX/lights/physics,
or noticeably heavier concurrent UI), follow
[Kotlin Performance Profile](../spatial-sdk-guideline/reference/kotlin-performance-profile.md)
within the current Plan.
Restore/update `<project-root>/docs/performance/app-budget.md` and its
project `AGENTS.md` recovery rule before allocating new load, and report unsaved
content explicitly. Small/local UI or logic tweaks skip this budget branch. In
managed execution, perform only the assigned role's part and hand off budget
paths, constraints and evidence without repeating execution selection or
launching capture/diagnosis.

## Choose How to Execute

**Direct execution** means the current Agent does the work, autonomously or with
user input, following this Skill's development guidance. **Start the dev workflow**
means launching pico-cli's built-in `spatial-app-dev-workflow`, an orchestrated
workflow provided by `pico-cli workflow`. It handles similar application
development tasks through managed planning, design, implementation and review
roles, with persisted execution state. The Agent responsible for user updates
follows progress, reviews artifacts, and handles authorized guidance and control.
Both modes aim at complete delivery; the difference is how execution is organized,
not whether review and verification are needed. Use the
[standard explanation](references/execution-choice.md#standard-explanation) when
introducing or recommending the managed mode.

Before preparing managed execution input, review the user's current request,
prior conversation and supplied reference materials for visual direction, color
preferences and established design constraints. Preserve these in the input
along with the user's original goal. The caller
must not preselect unspecified colors, materials, visual style or page layout and
turn those choices into requirements in `request`, handover files or acceptance
criteria. Leave unresolved design choices to the managed planning/design roles;
missing style guidance is not a launch blocker. The development steps below guide
direct execution and the assigned managed roles, not a separate design phase for
the outer caller.

Choosing managed execution does not lock the task into that mode. If it fails,
stalls, or produces poor results, the caller can stop it and take over directly
within the task's authorization; a new Run is optional. Explain the change,
preserve and inspect existing project outputs, and confirm the previous app writer
and device activity stopped before taking over. Resolve independent asset/Editor
tasks separately. Do not keep a failing Run alive merely because it was selected
earlier; honor any current explicit instruction to remain in managed execution.
See [recovery and handover](references/workflow-recovery.md#continue-directly-or-start-a-new-run).

Prefer direct execution for small, well-scoped tasks that the current Agent can
likely edit and verify in a few minutes, or when the user wants to steer the next
changes closely or explicitly asks to do it directly. Workflow setup, repeated
context loading and role handoffs add substantial Token and time overhead and can cost more than the change
itself, without improving its result. This is a recommendation, not a task-size
ban: honor an explicit request to use the workflow. Offer the managed mode for
longer tasks spanning multiple development increments when the user wants to
delegate execution and mostly provide direction, decisions, or feedback. Frequent guidance
is still compatible with a workflow. Complexity, UI changes, a review loop, or a
long-running goal alone do not select one mode over the other.

Respect an explicit choice and an established preference. “go ahead”,
“continue on your own”, absence, and `/goal` alone do not authorize a switch. Keep an existing
execution mode when intent is unclear. For a new authorized task without an established
choice, follow the [execution mode policy](references/execution-modes.md) and choose
from the task context. If pico-cli's built-in `spatial-app-dev-workflow` is selected
as suitable, announce and start it without another mode-confirmation question.
Explain possible increases in Token usage and elapsed time.
Do not promise
better quality, lower cost, or more reliable completion without evidence.

Before a first workflow launch, also explain that dev roles use full tool
permissions without repeated per-tool approval, subject to Host/OS controls.
Cost and limitation warnings are informational, not approval gates. For a workflow
selected within the authorized task, briefly state relevant costs and supported
pause/resume and cancellation, then proceed. Each managed role invocation defaults to two hours. The Run input
`agentTimeoutMs` sets its budget in milliseconds. Guidance within an invocation shares
its deadline. After `pause --now`, a role invoked again on Resume starts a fresh budget,
including when the Host restores its conversation. After a timeout, inspect the recovery Handoff. If it offers `feedback`, use Resume input to tell the retried role to deliver the saved work or continue a specific task. See
[role timing and recovery](references/workflow-limitations.md#long-invocations-timeout-and-incomplete-cleanup).
Missing task inputs and actual tool permissions remain separate. If they block launch, explain the blocker and continue
independent authorized work within the user's scope; reassess the current project
state before launch once the blocker is resolved.
In user-facing introductions, recommendations, launch or switch questions, and
progress/control reports, identify this managed mode as **pico-cli's built-in
`spatial-app-dev-workflow`**. Translate the surrounding words into the user's
language and preserve that exact workflow identifier. Do not identify it only as
"the workflow" or "the dev workflow": the user may have other workflows in their
environment. A generic user mention of "workflow" selects this package only when
the context identifies it; otherwise establish which workflow they mean. Reading
the Skill still does not launch it. Describe direct execution simply as "do it directly".
The English phrases here are examples, not a keyword allowlist. Recognize equivalent
intent in any language, using context and negation, and respond in the user's language.

When the user or task judgment selects pico-cli's built-in `spatial-app-dev-workflow`,
follow the [managed launch procedure](references/managed-workflow.md#start-with-the-actual-package-and-caller).
Check the environment and target directory, prepare the Run input, and execute
`pico-cli workflow start spatial-app-dev-workflow`. An empty target directory is
valid for this route. Project creation belongs to Builder after the design handoff
and implementation planning. If the Run needs follow-up across turns, the Agent
responsible for user updates follows [Scheduled observation](references/workflow-observation.md)
in its own Host. A helper delegated only to start the Run returns the launch facts
to that Agent; it does not need to stay open to monitor.

Load these references only when relevant:

- [Execution choice and interaction](references/execution-choice.md): ambiguous intent, launch/switch suggestions, progress updates, and resuming “the previous workflow (task)”.
- [Managed dev workflow](references/managed-workflow.md): before starting or controlling a Run; input, role-specific Agent selection with `--agent-config`, Web UI, guidance, and independent assets.
- [Recovery and handover](references/workflow-recovery.md): choosing a pause point, resuming a waiting/failed Run, changing goals, switching modes, or continuing in a new Run.
- [Workflow limitations](references/workflow-limitations.md): before a first launch and when a Host/control limitation affects the current task. Disclose the relevant consequence, not a wall of caveats.

## Workflow

Choose the current execution context; load only the matching procedure:

| Context                                    | Guidance to load                                                                                                                                                                                                                                                                                                                          |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Assigned managed P, B or C role            | Keep the assigned role loop, scope and controls. Use the specialist routes above and the role's packaged references. Consult only the relevant section of [development procedure](references/development-procedure.md) for a missing implementation or verification detail. Do not launch another Run or repeat execution-mode selection. |
| Current Agent develops directly            | Follow [development procedure](references/development-procedure.md), steps 0–8, for the requested increment. Reuse completed project/design work and compatible evidence.                                                                                                                                                                 |
| New task or execution-mode change          | Read [execution mode policy](references/execution-modes.md) and [execution choice](references/execution-choice.md) for task judgment, routing, user intent and progress reporting. Once the built-in workflow is selected as suitable for the authorized task, announce and start it without another mode-confirmation question.          |
| Launching or controlling managed execution | Read [Managed dev workflow](references/managed-workflow.md) before launch/control and the relevant [limitations](references/workflow-limitations.md). Keep one application writer; do not also implement against its active project/device.                                                                                               |
| Supervising or recovering an existing Run  | Read [scheduled observation](references/workflow-observation.md) for monitoring, or [recovery and handover](references/workflow-recovery.md) for waiting/failure/continuation. Managed roles do not create their own monitors.                                                                                                            |

Preserve explicit execution choices and an existing Run or direct task. For a new authorized
app-development task without an established choice, assess the request and relevant routes
to choose how to execute. When selecting pico-cli's built-in `spatial-app-dev-workflow`,
briefly explain the choice, possible time/Token costs, and the option to stop and continue
directly; then start without another mode-confirmation question. Keep the managed mode visible
in progress updates; use the linked policy for capability failures and stopping/takeover.

When debugging requires reading or modifying a running app's EC data, load
`scene-inspector` before the build/install/launch or crash-reproduction steps below.
Use it for missing entities/components, unexpected transforms or visibility, and
runtime values that differ from code. Read snapshots/events and verify requested
field edits through readback; lasting fixes still belong in the application source.

Preserve the current process and installed APK throughout inspection. Do not restart,
relaunch, force-stop, reinstall, or redeploy the app, including through another Skill
or build-and-run, without explicit user authorization. If missing prerequisites or
session recovery require such a change, follow `scene-inspector`'s recovery guidance
before continuing. Inspection alone does not require a new build or installation.

## Required Environment and Emulator Handoffs

Apply this gate only before environment-dependent execution; purely static code reading, planning, and edits do not require it.

1. Reuse the latest successful `pico-env-doctor` result within the same Host session when the workspace, target Host, and tooling are unchanged, no environment setup, CLI/plugin/toolchain update, or Host-integration install has run since, no new failure signal exists, and the user has not requested re-verification. Emulator/device/app lifecycle operations such as emulator create/start and APK install/launch do not by themselves invalidate that complete report; on a later turn, refresh only the affected target-specific state.
2. Otherwise activate `pico-env-doctor` before running any `pico-cli` command or querying `pico-dev-knowledge` MCP. Continue only after a healthy result; if it reports a blocker, stop the dependent execution and report that blocker.
   Do not treat a top-level `FAILED` alone as proof that the app cannot build or run: read `data.checks[]` and stop only for an `error` on the path this task needs. An incomplete `project.context.doctor` is a non-blocking project-setup warning.
3. After the gate passes, keep task-specific implementation in this skill. Hand every device/emulator operation—including target discovery, emulator install/start/stop, APK install/launch, file transfer, screenshots/recordings, and device logs—to `pico-emulator-usage`, then resume here with its evidence or blocker.
4. If this workflow creates a temporary AVD, record its exact name and owning Run. At completion or handoff, stop it and verify it is offline unless the user explicitly asks to keep it running or a named successor has already taken it over; in that case keep it running and record who holds it. If cancellation or a crash prevents that stop, the recorded name and owning Run are the cleanup handle the external coordinator or user must stop. Retaining its disk AVD is separate from keeping it running; retain or delete it only under the `pico-emulator-usage` temporary-AVD handoff rules. Never leave a running Agent-created emulator unowned.

## Verification

Acceptance uses the original requirement, adopted design and actual evidence. Before delivery,
apply [the relevant acceptance checks](references/development-procedure.md#5-verification--check-against-the-requirement):
build, experimental API opt-in, necessary deployment, crash evidence, affected behavior and
accessibility. Keep specialist tool preconditions. Local attempts rerun affected checks;
unchanged evidence may be reused only under compatible candidate and observation conditions.

Use `./gradlew assembleDebug` for the app build; build success alone is not runtime acceptance.
Inspect visual evidence against the adopted original concept. Preserve temporal or human
judgments that available tools cannot establish. An accepted role handoff or a completed Run
is not by itself product acceptance. Report actual changes, verification, evidence and remaining
gaps through the current role's handoff or the direct developer's final response.

The Designer's six-stage method is a flexible reference for establishing a complete design. Reuse settled work; every delivered 2D Preview requires coverage review and an automatic region index. Follow the [Designer’s visual direction guidance](../pico-spatial-app-designer/SKILL.md#process) for source-led, task-derived and system appearances. Preserve supplied brand/style guidance and reuse settled decisions; consult relevant design knowledge without imposing reference colors, typography or materials. For actual 2D design, create or update runnable Preview for the main pages, real content and key states/interactions in scope, then open and review it using Designer guidance. Read the relevant component instructions and examples before composing; reuse already-read applicable material. SVG/concept images can guide useful layouts and style, but correct their component errors instead of preserving them as approved requirements. Keep valid custom compositions and supported brand styling.

For 3D appearance, provide suitable existing or newly generated images with spatial/behavior explanations; Web placeholders only illustrate layout or simulated interaction. Use images early to explore 3D shape, materials and spatial composition without requiring final models. Any 2D panels/pages also need Preview and its region index, optionally separately, with their owner and placement explained. Keep the linked design materials consistent or mark superseded sketches. Pure reference extraction and knowledge lookup need no Preview. Link each Preview/index pair, covered pages/states and matching revision from the existing design entry. Missing region coverage, sources or visual evidence remains an explicit design gap. P decides asset reuse, adaptation or production with A; Builder reads the relevant design regions completely, implements the designed UI/interaction and integrates actual assets. Existing Designer review checks the actual design and coverage; Critic compares the runtime with the same design materials after Builder's candidate handoff. These responsibilities do not add workflow nodes.

For a new application or explicit launcher-identity change, follow Designer's [Application icon guide](../pico-spatial-app-designer/design/design-reference/app-icon.md): design delivers suitable original layers, an inspected composite and background-to-foreground order, reusing supplied brand artwork when appropriate. Record them in the design entry. The scaffold default and a suggestion to create an icon later do not complete this work. Keep missing artwork visible and complete it through design. After the design handoff, implementation that does not depend on the artwork can proceed. For unrelated changes to an established app, preserve its existing launcher; pure reference/knowledge work requires no new artwork.

Read [Launcher integration](../spatial-design-to-app/app-reference/operations/app-icon.md) to generate SDFs/Android resources and connect the delivered artwork. In managed execution, Designer owns launcher image delivery, P includes integration and outstanding gaps in its assignments, Builder owns engineering integration, and Critic checks completion within the task scope. Layered launcher artwork does not itself require scene/model production with A.

In managed execution, Designer expresses scene/model asset needs and reusable sources; implementation planner P arranges asset production with A, whose production guidance includes `spatial-editor` when applicable. Builder owns application code, code-owned scene behavior and asset integration. Design concept art or placeholders do not establish final asset delivery. Preserve this ownership when loading specialist Skills.

### Create a missing project at the start of implementation

For a new app, finish the design stage and carry its handoff into implementation.
Use the chosen primary container and the engineering constraints in that handoff
to select a supported project template. Then create the project through
`pico-cli project create` using the scaffold guidance in `spatial-app-onboarding`.
In managed execution, Builder creates the project after implementation planning.
In direct execution, the current Agent moves from the completed design to
project creation and implementation.
