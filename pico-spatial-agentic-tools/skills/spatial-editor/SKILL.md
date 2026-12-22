---
name: spatial-editor
description: Run managed Spatial Editor scene authoring, visual review and packaging through spatial-editor-workflow. Use by default for complete scene creation from scratch or an overall scene rebuild, including App Agent environment delegation; also for explicit Editor workflow selection or an active authorized Run. Honor explicit direct execution. NOT for scoped edits, single-asset operations, inspection or standalone packaging — use native Editor tools and pico-cli; existing bundle integration uses spatial-app-dev-workflow.
license: 'Apache-2.0'
---

# Spatial Editor

## When to Use

- The user requests a complete Editor scene from scratch or an overall scene rebuild.
- An upstream app agent delegates complete environment/scene creation and a verified scene handoff.
- The user or upstream app agent explicitly requests a Spatial Editor workflow, including for a small task.
- Continue an already authorized active Run through its current node contract.

Complete scene work owns overall composition, layout and the verified visual result. It
normally coordinates asset generation/import, structure, placement, materials/effects and
scene review, but need not require every stage or packaging. Existing designs and
primitive-only construction still qualify; literal "workflow" wording is not required.
Honor explicit direct execution or a request not to use Editor over this default.
For app delegations, classify the delegated deliverable itself. A scoped asset or edit stays on
the direct path unless the delegation explicitly selects the workflow or an authorized Run owns
the target. App delegation, object count, an empty scene or loading this Skill alone does not
select a Run.
Classify the whole requested deliverable before project setup or individual tool selection.
Creating its initial empty project does not turn complete scene production into a scoped task.
`spatial-editor-workflow` delivers an authored scene package (`.bundle`, `.scenes.json`, and
`.handoff.md`), not a standalone runnable Spatial SDK app or APK. When a short or one-sentence
user prompt (for example, "make a solar system") leaves scene-bundle vs runnable-app scope
ambiguous, clarify deliverable scope before starting a scene-only Run (or state the scene-bundle
scope upfront and route runnable Stage app delivery through `spatial-app-dev-workflow`).
Apply the same rules to new revision Runs; continue Run-owned work through its current Handoff.
For execution choice and direct continuation, read `references/3d-execution.md`.
Before using or delegating Editor AIGC, check `data.region` in `pico-cli tool list --format json`.
In `us`, never use Editor AIGC, even as a fallback. Keep ordinary Editor operations available.

## When NOT to Use

- Scoped material/transform edits, a few added primitives, single-model generation/import,
  inspection, capture or packaging existing content without explicit workflow selection —
  use native Editor tools and `pico-cli` for command discovery.
- Explicit direct execution, including a complete scene — use native Editor tools and `pico-cli`.
- Code-defined Entity scenes — use `spatial-sdk-scene-builder`.
- UI panel layout — use `spatial-design-to-app`.
- Integrating an existing bundle/scenes pair — use `spatial-app-dev-workflow`.

To sync a Kotlin component declaration, use
`pico-cli editor sync component --component <KotlinComponentName>`;
use `--editor-project` or `--file` when multiple projects/files match.
Declaration sync alone does not change an entity or authorize a new Workflow Run.

## Workflow

`spatial-editor-workflow` is the maintained Editor workflow and uses the LangGraph runtime.
It is included in current public and internal CLI builds.
Verify the environment through `pico-env-doctor`, then confirm registration in the
CLI used for this task:

```bash
pico-cli workflow describe spatial-editor-workflow --format json
```

If it is absent, report the unavailable package in the current CLI and retain the requested scope.
Do not substitute an unrelated workflow or assume that installing the plugin registers the package.
If present, read its live input schema and package-provided node Skills before starting:

For managed execution, start the Run before standalone Editor provisioning; the workflow's
initialize node owns setup. `ensure_editor_ready` does not start a Run. Workflow package
versions and Editor application versions are independent; verify each against its own contract.

The workflow defaults to GUI mode; use headless only when explicitly requested.
Both modes allow particle authoring and repairs. Preserve the requested mode
and report playback or capture limitations from the bound Editor.

```bash
pico-cli workflow start spatial-editor-workflow --input <request.json> --format json
pico-cli workflow wait <run-id> --timeout-ms 600000 --format json
pico-cli workflow events read <run-id> --format json
pico-cli workflow result read <run-id> --format json
```

The package owns planner, initialize, assets, scene, materials, particles, reviewer and packaging
rules. Follow the active node's Skill and structured contract. Do not reuse forms from
another workflow, start nested Runs, or execute a failed node yourself.

Preserve the original goal, requested counts, asset identity, project/scene selection,
layout constraints and appearance requirements. Separate generated or imported assets
from structural primitives and app-owned behavior. Do not infer extra content from
routing examples.

For image-to-3D scene creation, the calling Agent prepares `<workspace>/imageTo3D`
before starting the Run. Provide the scene reference and a separate source image
for each model/component in a composed scene; pair every image with a Markdown
file of the same stem (`scene.png` / `scene.md`, `chair.png` / `chair.md`).
Each Markdown names the image, subject, purpose, required count, shape/appearance,
scale and placement relationships, and any preservation constraints.
Mark the overall image as either a layout reference or a source for one whole
model. A layout reference is not also a model-generation task; a whole-model
source must not trigger duplicate component generation.
The caller views available images and describes their roles in the prompt.
When images cannot be supplied, provide a text-to-3D prompt through the existing
generation path. This preparation is guidance, not an image-completeness gate.

Include the absolute `imageTo3D` directory and its purpose in the original
`request` string, together with the model requirements. No extra top-level
image field is required. Through the unified `spatial-3d-generation` entry,
choose `backendPreference: "editor"` and put the same directory in `goal`;
the root skips asset production and passes the request to this Editor workflow.
Nodes read filenames, matching Markdown and images only inside that declared
directory. Planner performs read-only planning; assets generates/imports models,
scene composes from the overall reference, and reviewer independently views the
references and current scene. Reference images never enter output `screenshotPaths`.
Inject the directory, filenames and explanations through the node prompts.
Do not add required image fields, file-validation steps or failure conditions
for missing images/Markdown. Nodes use available references and the supplied
text requirements, recording reference limitations without blocking the Run.

For direction-sensitive primitives or connected joints, read
`references/primitive-geometry.md` within the scene task. For a transparent Shader
Graph material, read `references/transparent-preview-surface.md` within the materials
task; use live native API capabilities and the node's budget.

## Guidance

The parent/calling Agent may send task-scoped guidance to an open node invocation
in the authorized Editor Run, including user corrections and observed defects.
Select the current target and query the request's authoritative delivery receipt:

```bash
pico-cli workflow guidance targets <run-id> --format json
pico-cli workflow guidance submit <run-id> --input <guidance.json> --format json
pico-cli workflow guidance read <run-id> --request-id <request-id> --format json
```

The input contains `requestId`, the exact target `invocationId`, and `message`.
Accepted or pending is not delivered; delivered is not proof of adoption. Do not
automatically resend unknown delivery. Refresh targets after a sealed-target rejection.

The Runtime attempts active steering first. If that is unsupported or the current
turn has ended, it queues guidance and adds a fresh Agent invocation within the
same node execution, passing the original input, previous result and guidance.
The node retains its Editor binding and completed work; guidance does not authorize
caller takeover or repeating production. Wait for the final node result.

Guidance leaves the original Run request and plan intact. When Scene adopts
a change to the request, its final report carries the amendment to Reviewer.
Reviewer checks the live scene against the resulting scope and routes any repairs
through the declared workflow.

## Ownership And Recovery

The active workflow owns Editor setup, its native MCP binding, scene writes and
packaging. Use the binding for the current Run and invocation. Do not change another
Run's scene, bypass the active node, or scan historical evidence to extend review scope.
App workflows own Kotlin integration, loading and device validation.

Read the same Run's events and result after a timeout or interruption before attempting
recovery. Preserve task identity and recorded failures. Follow package retry and
correction rules; restarting the whole task does not reset its budget. A failed Agent
startup does not authorize caller takeover.

## Verification

Actually inspect every image in the current review evidence. Bounds, successful tool
calls and package existence alone do not prove visual acceptance. Use multiple useful
views for orientation, contact, penetration, support and scale findings.
For formal visual review and acceptance evidence, call `get_viewport_screenshot` with
`capture_mode="offscreen"`, explicit integer `width` and `height` (for example `1280x720`
or `1024x1024` matching the framing aspect ratio — never tied to live GUI window size),
and explicit camera pose/framing parameters so captures have reproducible dimensions
without GUI selection gizmos, orientation widgets or light helper icons; preserve the
returned raw image files unmodified without cropping, resizing or overwriting.
Window-sized `capture_mode="viewport"` (or GUI `"auto"` window captures containing editor
gizmos/overlays) is strictly for interactive debugging and must never be submitted as
formal requirement-satisfaction or pass proof.

Check delivery receipts for submitted guidance and verify adoption in the final
node result and current scene evidence; report rejected or unconfirmed guidance.
Confirm the actual session matches the planned mode. For particle tasks, verify
authored components and report any playback or visual checks the instance could
not provide.
Completion requires a passing independent reviewer and a successful packaging result.
Return the verified project and scene, co-located `.bundle` and `.scenes.json` paths,
and the Run's actual warnings or limitations. Preserve the exact scene identifiers
returned by the package; do not guess them from display names. Never report skipped or
unconfirmed authoring, saving or capture as success.

For runnable Spatial SDK app integration, hand the completed `.bundle`, `.scenes.json`, and
`.handoff.md` delivery to `spatial-app-dev-workflow`, clearly stating the concrete Stage
integration steps: copy `.bundle` and `.scenes.json` under `app/src/main/assets/`, load the
scene in a `Stage` project using the verified `runtimeSceneKey`, explicitly start authored
Timeline playback or runtime animation scheduling in Kotlin when Timeline entries exist, and
verify the packaged APK with `pico-cli app bundle verify`.
