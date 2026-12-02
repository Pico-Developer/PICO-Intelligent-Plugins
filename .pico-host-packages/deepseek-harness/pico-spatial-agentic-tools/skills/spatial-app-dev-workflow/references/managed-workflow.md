# Managed Dev Workflow

Use this for the `spatial-app-dev-workflow` 4.0 contract. Inspect the installed
package before acting; historical Runs retain their original package contract.
The shared `pico-cli` skill owns general command discovery and its
Workflow control and takeover reference owns common control semantics. This reference
adds dev-specific roles, inputs, supervision, and handover responsibilities.

## What executes

The workflow coordinates Agent roles and keeps execution/checkpoint facts. Roles
use the same development and specialist guidance as direct execution; a Run is
not a substitute for application verification.

| Node / stage          | Responsibility and expected material                                                                                                                                                                     |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `prepare`             | Initialize execution state using the project root already checked by the command.                                                                |
| `planner`             | Interpret the request and materials; produce the iteration goal and plan.                                                                                                                                |
| `designer`            | Form the design needed for implementation, with references and visual artifacts where relevant. Apply UI design guidance without launching a second app implementation workflow. |
| `impl-planner`        | Arrange the next implementation task, reuse completed work, and dispatch or guide independent asset production when needed.                                                                              |
| `builder`             | Implement the assigned app task, integrate available assets, and perform build, runtime, accessibility and device verification.                                                                          |
| `critic`              | Independently review the implementation and evidence; use the current package's injected pass/rework controls, or replan when offered to return unresolved work to P. Delegate only for a concrete need. |
| `coordinator-handoff` | Ask the caller to handle the saved asset wait or finish request; inspect its actual input schema.                                                                                                        |
| `finalize`            | Produce the Run's final result from the saved completion facts.                                                                                                                                          |

Normal route:

`prepare → planner → designer → impl-planner → builder → critic`

Critic pass returns to impl-planner for the next decision. The first two accepted
reworks return to the same Builder task; the third returns accumulated reports to
impl-planner. Impl-planner can return to Designer, start a build task, or request
coordinator handling. These routes do not guarantee eventual convergence.

## Recommended Designer capabilities

For work that needs a new visual direction, prefer an Agent environment where the
Designer can actually use image-generation tools. Generated concept art is often
better suited than programmatic drawings to exploring overall appearance,
materials, lighting and atmosphere, and can provide a clearer visual benchmark
for later implementation and review. Verify the tools available to the managed
Agent; a model name or tools in the caller's session do not establish availability
inside the Designer invocation. Respect the selected Host/model.

Reuse suitable existing designs and references rather than generating images for
every task. Diagrams, SVG and prototypes remain useful for structure, layout and
interaction. Concept art communicates a target; it does not prove SDK feasibility
or the quality of the implemented application.

This is a capability recommendation, not a launch prerequisite or an extra
confirmation step. If image generation is unavailable, explain the relevant
limitation and continue with existing visual references and suitable methods.
Do not silently change the user's Host/model or install tools to obtain it.

## Start with the actual package and caller

1. Read `pico-cli workflow describe spatial-app-dev-workflow --format json` and the installed command help. Confirm the input contract and available controls.
2. Prefer the user's explicit `--agent-config` file to choose the execution Host/model and optional effort independently of the current caller. Its `default`, `tasks` and `collaborators` entries support complete role overrides; use stable task IDs from `workflow describe`. A complete configuration requires no caller-identity capture Hook. Uniform `--agent-tool` / `--agent-model` selection and intended, reliably captured caller inheritance remain supported. Preserve a fixed selection and keep unknown choices explicit.
3. Review the user's current request, prior conversation and supplied reference materials for visual direction, color preferences and established design constraints. Preserve these in the input JSON alongside the original user goal, explicit constraints and acceptance expectations, verified project location/facts and existing material references. Keep working handover files in the project.
4. Verify that `projectRoot` is an existing Spatial project configured for each selected Host. Configure a missing Host with `pico-cli project configure --platform spatial --project <projectRoot> --agent-tool <host>`. Start returns these errors before allocating a Run.
5. Start the Run once and save its real identifier. If acknowledgment is interrupted, inspect existing execution facts before creating another Run.

Input preparation does not authorize the caller to choose a default visual design.
Carry through user-specified style and established design decisions, but do not
invent missing colors, materials, visual style or page layout and write them into
`request`, handover files or acceptance criteria as binding requirements. A brief
request may remain brief: do not create a product/design brief merely to populate
`materials`. Planner and Designer resolve the missing choices within their roles;
start without an extra style-selection question when no style was supplied.

Minimal input, replacing the example project path and request:

```json
{
  "request": "Implement the agreed app increment and verify its acceptance criteria.",
  "projectRoot": "/absolute/path/to/project",
  "materials": ["handover/development-context.md"]
}
```

Create the referenced handover before starting, or omit the optional `materials`
entry when there are no existing materials. Input fields:

| Field                              | Meaning                                                                                                                                                                 |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `request`                          | Required nonempty task, including constraints and expected result.                                                                                                      |
| `projectRoot`                      | Required absolute path to an existing, configured Spatial project. The Run records its canonical path.                   |
| `materials`                        | Optional references to existing decisions, designs, code/evidence notes and handovers. They are inputs for Agents to read, not an automatic copy of previous Run state. |
| `startAt`                          | Defaults to `planner`; `impl-planner` is the supported continuation entry when a usable design already exists. It is not an arbitrary node selector.                    |
| `existingDesign`                   | Nonempty design context required when starting at `impl-planner`. Describe the accepted design and where its source artifacts are.                                      |
| `assetDirectory`, `assetGuidePath` | Optional project asset location and free-form progress/brief Markdown; defaults are `assets-production` and `assets-production/ASSETS.md`.                              |

```sh
pico-cli workflow start spatial-app-dev-workflow --input dev-input.json --agent-config dev-agents.json --format json
```

Use `pico-cli workflow run read <run-id> --project-root` to recover the recorded project path. Resume checks the selected Hosts against that project, including changes made with `--agent-config`. If the Run lacks that binding, inspect its existing records and locate the original project before starting a new Run.

## Choose Agents for the managed Run

Before launching, check whether the user wants the same Agent for every role or
role-specific assignments. Use `--agent-config` when the user supplies or chooses
different assignments. The installed Workflow declares the supported format:

```sh
pico-cli workflow describe spatial-app-dev-workflow --format json
pico-cli workflow start --help
```

Read `agentConfig.schema` and `agentConfig.examples` from the description. Use
`agentConfig.taskIds` and `agentConfig.collaborators` to confirm the keys
accepted by that installed package. Copy a compatible example into a local
`agent-config.json`, then replace its Host and model values with options available
to the user. The structure below uses placeholders to show where selections go:

```json
{
  "default": { "host": "<available-host>", "model": "<default-model>" },
  "tasks": {
    "designer": { "host": "<available-host>", "model": "<design-model>" },
    "impl-planner": { "host": "<available-host>", "model": "<planning-model>" },
    "builder": { "host": "<available-host>", "model": "<coding-model>" },
    "critic": { "host": "<available-host>", "model": "<review-model>" }
  },
  "collaborators": {
    "asset": { "host": "<available-host>", "model": "<asset-model>" }
  }
}
```

`default` covers roles without an override. Each explicit override supplies a
complete Host and model selection. Add `reasoningEffort` only when appropriate
for that selection. If the asset collaborator has no override, it inherits the
Implementation Planner selection.

| Role                              | A starting point for choosing capabilities                                                                                                         |
| --------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| Designer                          | Strong design and visual reasoning, with image generation available when the task needs visual exploration or mockups.                             |
| Implementation Planner and Critic | Strong reasoning for turning requirements into actionable work, following through on blockers, and independently judging results against evidence. |
| Builder                           | A balanced coding model that can implement, debug, and verify changes reliably in the project.                                                     |
| Asset collaborator                | Strong 3D authoring and visual judgment, with access to the tools needed to produce and inspect the intended assets.                               |

Use the choices available in the user's environment. Several roles can use the
same selection when it fits the task.

```sh
pico-cli workflow start spatial-app-dev-workflow --input dev-input.json --agent-config agent-config.json --format json
```

Use `--agent-config` on its own for Agent selection. It is mutually exclusive
with `--agent-tool`, `--agent-model`, `--agent-reasoning-effort`, and `--no-agent`.
Dev roles default to full tool permissions within the requested task and the
applicable project and Host boundaries.

## Observe and show the work

Read the Run with `pico-cli workflow run read <run-id> --format json`. `run read`
is a current observation; `events read` provides recorded event history. Neither
is a waiting loop. Use a finite observation budget and a delay between reads when
following progress. A `waiting` Run needs handoff handling, not an indefinite
terminal-state waiter. A quiet Run is not proof of failure.

After launch, obtain the local viewer link with:

```sh
pico-cli workflow web <run-id>
```

The command returns a real URL after starting or reusing a background viewer.
Give that URL to the user; opening a browser is optional. The viewer observes the
Run. Closing the viewer does not cancel execution, and the workflow viewer is not
an application preview. Do not invent a port or append unsupported JSON flags.

Inspect actual reports and visual/runtime artifacts when reporting progress or
completion. A successful Run status alone is insufficient evidence of app quality.
When a handoff appears, read its current task, input schema and revision, handle
the requested operation, then resume that exact handoff.

For follow-up across turns, the Agent responsible for user updates establishes
[scheduled observation](workflow-observation.md) in its own Host. If a helper only
launched the Run, use the returned Run ID and project to take over observation.
The viewer does not wake an Agent, and no schedule is needed for start-only or
in-turn work. If scheduling fails, keep observing within the remaining budget
when useful, or give the user the Run ID and how to re-enter.

## Guide the right Agent

Read the Run and `pico-cli workflow guidance targets <run-id> --format json`.
Use a valid target's actual node/task identity with the role table above to
understand its responsibility. A missing optional summary does not prevent this;
an old node name does not prove an Agent is still active. Never manufacture an
invocation ID from a role name.

Submit once through the shared CLI guidance contract and retain its request ID.
Advice may be delivered through active Host steering or a follow-up in the managed
task/session. The runtime chooses according to available capability and delivery
outcome; the caller does not launch a duplicate follow-up itself. It is not a
promise to interrupt an active tool call.

Read the receipt: accepted means persisted; delivered means accepted by the Host
or that managed continuation started. Check later outputs for actual adoption.
On unknown delivery, read the same request instead of resending. On definite
target rejection, refresh targets and decide whether another live role can use
the advice. Explain a retargeting decision; do not silently send it elsewhere.

For a change of goal, Builder may understand the feedback, but do not promise a
specific reroute from natural-language guidance. If the current role cannot act
on it, use public pause/cancel and a deliberate handover. There is no durable
Run-wide feedback inbox that guarantees delivery to a future role.

## Independent asset work

Impl-planner can dispatch an asset Agent without stopping the main app workflow
for ordinary start/guide operations. It records the actual task/control references
in Run state and supplies them to subsequent roles. Asset progress and meaning
live in project Markdown; the asset Agent may itself use an Editor workflow.

Use only the task's returned controls and runtime-supplied instructions. A saved
ACP session ID by itself is not a reconnect or guidance API. Independent asset
sessions are not recipients in the public dev guidance targets list. Do not turn
a private node command into a user-facing dev entry point.

Wait for the required asset output before integrating it; other non-conflicting
app work can proceed. At a finish/wait handoff, inspect the saved asset task and
known Editor Runs. Root pause/cancel does not automatically stop them: explicitly
stop or transfer ownership and keep that result in the handover. An uncertain
cleanup result does not permit starting a competing producer.

## Scoped quality review

For application code review, Critic can apply `spatial-quality-review` to the assigned increment.
Confirmed defects request rework; missing evidence is NOT_VERIFIED, not a defect or a pass. Return
these facts through the installed Critic contract. The existing route above remains authoritative:
first two reworks return to the same Builder, the third to impl-planner. The specialist neither
creates a parallel review loop nor changes the managed result schema.
