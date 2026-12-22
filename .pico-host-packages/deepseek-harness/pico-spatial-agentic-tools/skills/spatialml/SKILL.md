---
name: spatialml
description: 'Create, extend, author, and validate SpatialML features in Kotlin Spatial SDK apps; route Unity implementation to PICO Unity Agentic Tools. Use for SpatialML/SecureMR/OpenMR setup, custom pipelines/packages, Pipeline Zoo, operator selection, LiteRT/TFLite inference and fixed data processing on CPU/GPU/NPU, camera-to-model graphs, tensor synchronization, and protected or readback output implementation. Includes concrete model inspection: input/output names, dtypes, shapes, quantization, and metadata. Also use for spatial input feeding detection, classification, segmentation, pose estimation, recognition, or model-driven tracking. For runtime service logs, zero/stale tensors, global probes, debug flags, or readback permission failures, start with spatialml-debugging; return here for identified graph/package edits. Do not activate for parent-SDK-only camera/VST access or whole-app crash/log collection.'
license: 'Apache-2.0'
---

# SpatialML App Workflow

Add SpatialML to an existing Kotlin Spatial SDK app, then validate the integration. SpatialML is not
a separate project type and this skill must not replace Kotlin SDK setup. Unity
SpatialML is owned by the PICO Unity Agentic Tools plugin, not by this workflow.

For an explicit Native OpenXR request, preserve the existing Native project and verify
the installed CLI's SDK-specific capabilities. The Kotlin implementation guidance below
does not establish Native support or its absence. Use the Native package branch in
`references/pipeline-zoo.md`; do not create a Kotlin project to replace the requested app.

## When to Use

- Creating or extending SpatialML features in a Kotlin Spatial SDK app
- Setting up a SpatialML pipeline, model, or Pipeline Zoo template
- SpatialML onboarding, doctor, or implementation in a Spatial project

## When NOT to Use

- Runtime debugging of an existing SpatialML pipeline — use `spatialml-debugging`
- Unity SpatialML — use the Unity plugin's `spatialml` skill
- Generic SDK API questions — use `spatial-sdk-guideline`

## Recognize SpatialML Intent

Runtime service logs, zero/stale outputs, global tensor probes, debug-flag changes, and readback
permission failures start with `spatialml-debugging`, including requests that also mention tensor
mappings or execution order. Resume this skill when diagnosis identifies a graph or package edit.

Activate this workflow for either explicit SpatialML artifacts or an implicit spatial-inference
feature. An implicit feature normally combines: a PICO/spatial app, sensor or tensor input, an ML
operation, and an app-visible or pipeline-visible result. Examples include detecting objects in VST
camera frames, segmenting the room image, estimating pose from camera input, classifying audio from
the microphone, or running a custom `.tflite` model on device. Explicit SpatialML graph/sample work
also qualifies without learned inference: `SpatialMLHelloApp` isolates protected camera output, and
fixed data-processing models can replace costly JavaScript or operator chains.

Do not activate SpatialML for an adjacent capability by itself:

- camera/VST, spatial mesh, platform hand tracking or microphone access using only parent-SDK
  APIs, without a SpatialML graph;
- ordinary 3D model assets such as `.glb`, `.fbx`, or USD content;
- a cloud LLM, chatbot, or generic "AI assistant" feature that does not use SpatialML pipelines;
- normal parent-SDK project creation, scene work, UI, emulator use, or performance diagnosis.

When the request is ambiguous, identify the intended input, inference task, and output. If it only
uses a platform-provided tracking result, stay with the Kotlin SDK workflow. If it runs a model or
constructs a SpatialML pipeline over that data, use this skill.

## Guide Beginners From Natural Language

When the user is new, let them describe the experience instead of requiring command names or
SpatialML terminology. Read `references/natural-language-quickstart.md` and translate the request into
Kotlin SDK, SpatialML, Pipeline Zoo, application, and verification steps.

- Inspect the current project to distinguish Kotlin Spatial SDK from Unity before asking.
- For Unity, hand the complete request to PICO Unity Agentic Tools' `spatialml` skill. Do not continue
  with this workflow's setup, package, implementation, or runtime instructions.
- If the workspace is empty and the SDK is unspecified, use Kotlin Spatial SDK. Do not route
  SpatialML to WebSpatial.
- Treat a requested SpatialML behavior as an app feature. For a new Kotlin app, use
  `spatial-app-dev-workflow` for overall development, `spatial-app-onboarding` for a missing
  scaffold, and design/UI guidance as needed. Return here for SpatialML setup and implementation;
  do not automatically start a UI workflow from the presence of an inference feature.
- Explain confirmations, manual steps, and unavailable capabilities when they occur. Do not
  make beginners copy internal command sequences merely to advance the workflow.
- End with build/run evidence from the Kotlin SDK. Camera/VST input, protected runtime behavior,
  hardware acceleration, and headset rendering require a physical PICO device; emulator and host
  results are preflight evidence only. State exactly what remains unverified and why.

### Mandatory Preflight

Before any setup, build, install, file mutation, delegated execution (`pyspatialml`, `pico-cli`), or
SpatialML package work, emit exactly one user-visible progress message in the following compact
template. This preflight is the first output you produce after minimal read-only project inspection
(classification: Kotlin vs Unity, SDK version from project files). You must not begin implementation,
mutation, or delegated commands before this message is complete.

**Allowed before the preflight:** read-only project inspection needed solely to classify the platform
(Kotlin Spatial SDK vs Unity) and detect the project root. Do not inspect model files, write files,
or call pyspatialml/pico-cli/subprocesses during this classification step.

**Template:**

```text
[SpatialML Preflight]
  Request: <one-line summary of what the user wants>
  Platform: <Kotlin Spatial SDK | Native OpenXR | Unity | empty workspace>
  Input -> Inference -> Output:
    Input:   <VST camera | microphone | depth | mesh | custom tensor | other>
    Model:   <model file name or "unresolved — will search Pipeline Zoo | will adapt | TBD">
    Output:  <bounding box | class label | mask | pose | depth map | custom>
  Model status: <found in project | from Pipeline Zoo | needs adaptation | not yet selected>
  Privacy/Readback: <inference-only | readback needed — tensor capture enabled | readback undecided>
```

Fill every slot with concrete values from the request. Use `TBD` or `undecided` only when the request
truly does not supply the information; never leave a slot blank. If a model file is specified in the
project, confirm it exists. If privacy/readback is undecided, flag it as a decision the user must make
before production deployment. For an explicit graph with no model, use `none required` for model
and model status; do not invent a neural model or make package discovery a blocker.

After the preflight, proceed through `Route The Request` below to choose the correct sub-workflow.

## Route The Request

- For service logging, global tensor probes, zero/stale output, or readback permission failures,
  use this plugin's `spatialml-debugging` skill. It owns the debug flag, capture, value inspection,
  and cleanup workflow; resume this skill for broader graph or package changes.

- A Unity project or explicit Unity request leaves this plugin immediately: hand the complete request
  to PICO Unity Agentic Tools' `spatialml` skill. If it is unavailable, report `BLOCKED`, name the
  missing plugin, and continue `pico-project-setup` for the intended Unity engineering and resource
  roots. Read the returned continuation in the same session. Verify native Unity tools before
  dependent work and follow the reported Host activation actions.
- For Native OpenXR package work, read `references/pipeline-zoo.md` and follow the installed
  CLI's Native detection, setup and install result. If the Native project or package source is
  missing, report that prerequisite; do not infer an unsupported installer from Kotlin-only examples.
- For a new Kotlin SpatialML app, apply its project-creation route before resuming this skill. A
  feature-bearing Kotlin app uses `spatial-app-dev-workflow`, with onboarding as its scaffold
  subtask and UI/design skills as needed. Do not make SpatialML a separate project type.
- When choosing or reusing a Kotlin sample, start with the
  [sample selector](references/natural-language-quickstart.md#choose-the-smallest-complete-reference).
  Match the input, graph construction and output owner before comparing model names. Inspect the
  selected sample's revision, dependencies and output/lifecycle contract. Match protected display,
  permitted readback, view-locked visualization or physical Stage registration explicitly.
  Package discovery is not a gate for an explicit model-free sample or a verified library whose
  required graph is unsupported by the loader.
- For Pipeline Zoo discovery, selection, installation, adaptation, import, Kotlin package loading
  (including sample assets), or package verification, read `references/pipeline-zoo.md` before acting.
- A full app request continues from its selected graph/package workflow into Kotlin application integration,
  build, and runtime verification. A package-only request may stop after verification and SDK-owned
  placement.
- For project readiness, use `spatialml doctor` → the returned first required action →
  `spatialml setup` when requested → `spatialml doctor`. `spatialml onboard` is a deprecated alias.
- For custom package validation or model inspection, use the registered `spatialml pipeline verify`,
  `spatialml model inspect`, and `spatialml model visualize` commands.
- For inspecting a concrete `.tflite`/LiteRT model — including requesting input/output tensor names,
  dtypes, shapes, quantization, or metadata — use the registered CLI command `pico-cli spatialml model
inspect model.tflite --format json` as the first path. Do not inspect the model file directly via
  pip-installed ad hoc Python scripts, handwritten FlatBuffer parsers, or direct
  `tflite_runtime`/`ai_edge_litert` library imports. pySpatialML (resolved through pico-cli) owns
  LiteRT metadata reading; if `PSM_TOOL_UNAVAILABLE` is returned, install or update
  `pyspatialml-pico` via `uv tool install` and retry. This rule applies even when the user does not
  mention `pico-cli` or `spatialml` and only asks about model TIO details.
- For implementing, reviewing, or debugging an SDK graph—including camera-to-model flow, operator
  selection, LiteRT inference, 2D-to-3D projection, Spatial output, pipeline ordering, and
  readback—read `references/implementation-workflows.md` before changing code.
- Use the Kotlin SDK's app-development workflow for application code, build, install, launch, and
  runtime validation. This skill owns the SpatialML integration steps, not Kotlin project setup.
- Use pySpatialML directly for authoring or isolated package execution that does not yet have a
  first-class pico-cli command. For example, use `pyspatialml package create`, `pyspatialml run host`,
  or `pyspatialml run device` for one identified package. Use pico-cli's app/device diagnostics for the
  complete built application, including crashes and SpatialML/OpenMR runtime evidence, regardless of
  whether its pipelines came from the Zoo or were created in code.
- If no package is an exact match, adapt the closest structurally compatible package instead of
  starting from nothing. Preserve its proven input plumbing, operator graph, shape handling, and
  rendering path; replace only the components required by the new use case.
- If no package offers a reusable topology and the resolved loader supports the complete graph,
  author the pipeline and package with the installed pySpatialML CLI. If a maintained Kotlin
  sample-library graph supplies required operators that the loader cannot express, preserve its
  verified adapter and record package loading as inapplicable. Do not infer package fields from
  existing Zoo packages or duplicate pySpatialML's validation rules in application code.

## Implement Or Debug An SDK Graph

Read `references/implementation-workflows.md` for code-level SpatialML work. Retrieve current Kotlin
operator and core-API facts from `pico-dev-knowledge` for the detected SDK version and mode. Never
assume the SDK documentation Markdown files exist in the consuming project, and do not infer Kotlin
APIs mechanically from another SDK.

Project-local manifests, dependencies, imports, code, and build output remain the implementation
authority. If the knowledge graph is unavailable, proceed from verified project evidence and the
stable reference workflow, but identify any API spelling or mode support that remains unconfirmed.

## Reuse Camera And Temporal Output Patterns

- For camera-relative anchors versus explicit Stage registration, read
  [Camera placement](references/camera-placement.md) before choosing a transform or rendering API.
- For snapshot lifetime, feature shutdown, reconnects or stale callbacks, read
  [Lifecycle and readback](references/lifecycle-and-readback.md).
- For face/perception reuse, exposure-time Stage registration, Full Space readback, retained mesh or
  accessory rendering, read [Camera inference and retained output](references/face-pipeline-workflows.md).
- Before changing early publication, frame scheduling, stale/partial output or upload lifetime, read
  [Coherent publication](references/temporal-output.md). Service probes remain owned by `spatialml-debugging`.
- For weightless processing models or replacing costly JavaScript/operator chains, read
  [Models for fixed data processing](references/implementation-workflows.md#models-for-fixed-data-processing).
  Compare CPU, GPU and NPU candidates using numerical parity and complete-path measurements.
- For optimization or saved performance reports, read [Measurement evidence](references/measurement-evidence.md)
  and retain the existing `spatial-app-performance-workflow` workflow for whole-app diagnosis.

Retrieve current SDK/mode guidance separately from dated APK observations. The face sample is a
reference implementation; its ROM calibration, native adapter and packet schema are not universal SDK APIs.

## Set Up In The Correct Order

Start with a Kotlin Spatial SDK project. If the request begins with an empty workspace, complete the
Kotlin SDK's creation workflow before step 1:

1. Run `pico-cli spatialml doctor --project <project> --format json`.
2. Follow `firstAction`, `handoff`, and `setupSteps` in order. If no project is detected, the doctor
   routes an empty unspecified workspace to Kotlin Spatial SDK project creation. If the Kotlin parent
   SDK is missing, complete its setup first.
   - Feature-bearing new Kotlin Spatial SDK apps: use `spatial-app-dev-workflow` for development
     and `spatial-app-onboarding` for the missing scaffold. Use specialist design guidance where
     the request needs it, then return to this SpatialML task. Standalone onboarding remains valid
     for a scaffold-only request.
     For an existing Android/Kotlin application without the Spatial SDK, follow the returned
     `porting-android-app` handoff to integrate the parent SDK while preserving the app.
3. Run `pico-cli spatialml setup --project <project> --format json` only when the doctor requests the
   supported SpatialML mutation.
4. Rerun `pico-cli spatialml doctor --project <project> --format json` and address its next action.

`doctor` assesses and explains; `setup` is the explicit SpatialML mutation step and only runs after
the Kotlin SDK is present. Checks are ordered as project, parent SDK, SpatialML integration/mode, and
optional tooling. A blocked prerequisite skips downstream checks. Read the capability matrix
separately from required project checks: a required project, parent-SDK, integration, or mode failure
returns `FAILED` with exit code `3`, while a ready project can return `SUCCESS` with warning checks
when only optional pySpatialML capabilities are unavailable. Invoking an unavailable delegated command
also returns `FAILED` with exit code `3`.

Install or update the supported public tool with:

```bash
uv tool install --upgrade --python 3.13 --system-certs 'pyspatialml-pico>=0.5.3'
pyspatialml --version
```

pico-cli supports pySpatialML 0.5.3 or newer and normally resolves `pyspatialml` from `PATH`. Set
`PICO_CLI_PYSPATIALML` to an explicit executable path when the command is installed elsewhere.
Before handing package authoring or isolated host/device execution directly to pySpatialML, verify
the selected executable reports at least 0.5.3. This minimum includes the JavaScript tensor/error,
corrupt-model diagnostic, and visualization validation/readiness fixes. Upgrade older managed
installs through `spatialml setup`; repair an explicit executable override in its owning environment.

## Prefer Pipeline Zoo Packages

Read `references/pipeline-zoo.md` before working with a reusable package. It owns the complete Kotlin
package sub-workflow: trusted search and acquisition, structural selection, bounded
model adaptation, tensor-contract comparison, verification, Kotlin placement, and mandatory runtime
loading through the Kotlin SDK. Use it for package-only requests and as a sub-workflow of full
app creation.

## Validate Or Inspect Custom Work

Use the stable pico-cli surface:

```bash
pico-cli spatialml pipeline verify --package <package-dir> --format json
pico-cli spatialml model inspect <model.tflite> --format json
pico-cli spatialml model visualize <model.tflite> --format json
```

These commands delegate to the installed `pyspatialml` executable and preserve its structured
`PSM_*` error code inside pico-cli's tool-result envelope. `PSM_TOOL_UNAVAILABLE` means the executable
is missing or incompatible; install or update `pyspatialml-pico`, confirm `pyspatialml --version`, or
set `PICO_CLI_PYSPATIALML`, then retry. Do not claim validation or inspection succeeded when an error
is returned.

pico-cli remains the SDK-aware orchestrator while pySpatialML owns package validation, authoring, model
metadata inspection, visualization, and execution/debugging of an identified pipeline. Do not route
general application debugging through pySpatialML: whole-app logs, crash
monitoring, process/service state, screenshots, and traces belong to pico-cli's app/device diagnostic
workflow. LiteRT-CLI is resolved by pySpatialML; agents must not invoke `litert` directly as a
substitute.

## Model And Package Rules

- Deploy portable LiteRT/TFLite (`.tflite`) models and rely on runtime JIT compilation.
- Do not generate QNN `.serialized.bin`/`.serialized.json` context binaries.
- Do not use Docker conversion scripts or choose between QNN 2.29 and 2.37.
- Do not expose `litert compile` or add an NPU AOT path.
- For model metadata inspection (tensor names, dtypes, shapes, quantization), always start with
  `pico-cli spatialml model inspect <model.tflite> --format json`. Never inspect a `.tflite` file
  by writing an ad hoc Python script (`pip install ... && python -c ...`), opening the FlatBuffer
  with a handwritten parser, or directly importing `tflite_runtime`/`ai_edge_litert` as a substitute
  for the delegated command.
- Treat pySpatialML's in-Python TFLite pipeline runtime as portable across supported Mac, Windows, and
  Linux hosts.
- Do not use a successful host run as proof of device-only behavior such as hardware-delegate
  performance, PICO runtime services, permissions, or camera/VST input.
- Keep package paths relative; reject leading `/` and `..`.
- Keep Kotlin binding and installation details in its adapter; do not fork the shared package
  validation rules by SDK.
- Treat a Pipeline Zoo search with `catalog.truncated=true` as non-exhaustive, and report its
  `continuationUrl` instead of claiming that no matching package exists.
- Always pass an explicit package directory or ZIP to `spatialml pipeline verify --package <path>`;
  verification never defaults to the current directory.
- Always load a package through the Kotlin SDK's package loader instead of reconstructing its graph
  from JSON.
- Recover from the first failing layer. Project/SDK failures use the doctor's structured handoff;
  package verification failures preserve the package and pySpatialML error; runtime failures begin
  with package-load markers, scoped app/OpenMR logs, permissions, and tensor/binding evidence. Do not
  reinstall a working SDK in response to a model or runtime failure.

## Verification Checklist

- Parent SDK setup completed before `spatialml setup`.
- `spatialml doctor` reports the expected SDK and mode.
- When selecting a package, check Pipeline Zoo for exact matches and structurally reusable bases
  before reporting that no suitable package exists. For direct sample/library reuse, record the
  matched revision and compatibility without treating a Zoo search as mandatory.
- Any model replacement has an explicit old-versus-new tensor contract and updates all affected
  preprocessing, post-processing, bindings, and branches.
- When delivering a package, load it through the Kotlin SDK package loader, not app-side JSON graph
  reconstruction. For a verified Kotlin sample-library graph with no complete compatible package,
  preserve its graph adapter and record package-loading checks as inapplicable; do not omit required
  operators to force packaging.
- Model and package use LiteRT/TFLite, not QNN context binaries.
- No Docker, bash-only conversion, direct `litert`, or AOT step was introduced.
- pySpatialML is at least version 0.5.3, or its availability error is reported with the install/update
  action.
- Camera/VST inference and headset-visible output are verified on a physical PICO device. Emulator or
  host-only evidence is explicitly labeled preflight and never reported as functional acceptance.
