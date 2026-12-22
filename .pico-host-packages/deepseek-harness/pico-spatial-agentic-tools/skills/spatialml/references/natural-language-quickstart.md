# Create a SpatialML App with an AI Assistant

This guide is for someone who knows the experience they want but does not yet know SpatialML, SDK,
or `pico-cli` terminology. The user describes the outcome; the assistant selects the installed skills,
runs supported commands, edits the app, and explains any confirmation or manual step.

## Contents

- [One-Time Preparation](#one-time-preparation)
- [What to Tell the Assistant](#what-to-tell-the-assistant)
- [What the Assistant Should Do](#what-the-assistant-should-do)
- [Parent SDK Boundaries](#parent-sdk-boundaries)
- [Choose the smallest complete reference](#choose-the-smallest-complete-reference)
- [Terms a Beginner May See](#terms-a-beginner-may-see)

## One-Time Preparation

1. Install Node.js 20 or newer and an AI coding assistant supported by `pico-cli`, such as Claude
   Code, Codex, Cursor, GitHub Copilot, or Trae CLI.
2. If `pico-cli --version` succeeds, keep that installation. For an internal installation, use your
   team's distribution channel. For a new public installation, run
   `npm install -g @picoxr/pico-cli --registry=https://registry.npmjs.org/`.
   If your network blocks npmjs, use an approved mirror that serves the package and its dependencies.
3. Run `pico-cli setup` once, from outside any project directory. It installs the user-level PICO
   tools, skills, knowledge, and the global MCP servers (`pico-dev-knowledge`,
   `pico-spatial-editor`, `unity-mcp`) for the assistant you selected; it does not choose a platform
   plugin. For non-interactive setup (`--yes`), omit `--region` to reuse a saved region.
   If none is saved, ask the user to choose `cn` (Chinese mainland), `us` (United States), or
   `row` (rest of the world) and pass their choice with `--region`.
4. Open or create the project directory in that assistant and describe what you want to build. The
   assistant configures the project for the Kotlin Spatial SDK platform itself (`project configure`);
   you do not need to run another setup command.
5. Project configuration does not add project-level MCP servers. Check that the assistant can see
   the required user-level MCP tools and project Skills. If it still has the previous configuration,
   reconnect the Host or reopen the session and check again.

After that, the user should normally speak to the assistant rather than manually reproduce the
commands in this guide. A useful first request is:

```text
Check that pico-cli, the PICO plugin, and the SpatialML development knowledge are ready for this
project. Explain anything I need to install or confirm.
```

## What to Tell the Assistant

A good request names four things in ordinary language:

1. **Parent SDK**: Kotlin Spatial SDK. Unity requests belong to PICO Unity Agentic Tools' `spatialml`
   skill.
2. **Input**: VST/passthrough camera, an image, depth, microphone/audio, or another tensor source.
3. **Inference goal**: detect, classify, segment, recognize, estimate pose, or run a particular
   LiteRT/TFLite model.
4. **Output**: boxes, labels, a mask, an overlay, an animation, audio, or data returned to app code.

The user can also ask the assistant to build, run, inspect logs, and show evidence in the same prompt.
For example:

```text
Build a Kotlin Spatial SDK app that uses the passthrough camera to detect faces and draws a box around
each face. Start with the closest reusable Pipeline Zoo package. Set up the project, run it on a
connected physical PICO device, fix crashes from the logs, and show me device evidence. Explain any
choice or confirmation in beginner-friendly language.
```

If the SDK is unknown, the user can say:

```text
I am new to PICO development. I want an app that recognizes household objects from the passthrough
camera and labels them. Use Kotlin Spatial SDK, then create the first
runnable version and explain what you are doing as we go.
```

## What the Assistant Should Do

The assistant translates the natural-language request into this workflow:

1. Inspect the Kotlin Spatial SDK workspace and environment.
2. Reduce the feature to `input -> inference -> output` and surface only decisions that materially
   affect the app, such as SDK choice, model choice, or whether results must be read back to app code.
3. Use `spatial-app-dev-workflow` for a new Kotlin app's overall delivery, with
   `spatial-app-onboarding` for a missing scaffold and design/UI guidance as needed.
   Return to SpatialML setup and inference integration after project prerequisites are ready.
4. Run SpatialML doctor, follow its structured first action, run setup when requested, and rerun
   doctor, keeping project readiness separate from pySpatialML tool
   availability. Install `pyspatialml-pico` when package validation, model inspection, visualization,
   authoring, or package-scoped execution is needed and doctor reports that it is missing.
5. Select the smallest compatible package or maintained sample below before considering custom
   work. Search Pipeline Zoo when a reusable package fits the feature. An explicit SpatialML camera
   graph can demonstrate service/display integration without a neural model.
6. Load compatible packages through the Kotlin package loader. For sample-library reuse, preserve
   its verified graph adapter when required operators are not represented by the resolved loader.
   Do not drop camera initialization or reconstruct package JSON to force that conversion.
7. Add the minimum application code and scene/UI needed to present the result.
8. Build, install, launch, inspect logs, and capture runtime evidence. Camera/VST, sensor, protected
   runtime, hardware acceleration, permissions, and headset rendering need physical-device evidence;
   a host or emulator test is preflight only.

The assistant should keep going through safe, in-scope steps. It should pause only for a meaningful
choice, authorization, unavailable dependency, or manual SDK/editor action.

## Parent SDK Boundaries

- **Kotlin Spatial SDK:** use `spatial-app-dev-workflow` for app delivery, with
  `spatial-app-onboarding` for scaffolding and scoped design/UI guidance. Standalone
  onboarding supports a scaffold-only request. Pipeline packages load with
  `SpatialMLSession.loadPipelinePackageFromAssets(...)`.
- **Unity:** hand the complete request to PICO Unity Agentic Tools' `spatialml` skill. If that plugin is
  unavailable, report `BLOCKED` and continue `pico-project-setup` for the intended Unity engineering
  and resource roots. Read the returned continuation in the same session and verify native Unity
  tools before dependent work; follow the reported Host activation actions.
  SpatialML is not a standalone project type, and WebSpatial is not its parent SDK.

## Choose the smallest complete reference

Use the [SpatialML samples](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML)
and match their revision/dependencies with the consuming project. The reviewed Kotlin examples use
SDK BOM 6.2.8; retrieve current version-scoped guidance before copying APIs.

| Goal                                                             | Starting point                                                                                                                                                                                                                                                  | Integration boundary                                                                                                                                                                 |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Open a protected camera panel without a model                    | [SpatialMLHelloApp](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/SpatialMLHelloApp)                                                                                                                                            | Minimal Kotlin graph; helper call probes establish compilation, not headset behavior                                                                                                 |
| Compare Kotlin-built inference with a packaged equivalent        | [SuperResolutionApp](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/SuperResolutionApp) / [SuperResolutionPipelineApp](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/SuperResolutionPipelineApp) | Real-ESRGAN camera zoom; protected display or permitted image readback; optional VQA is separate                                                                                     |
| Combine style prediction and transfer                            | [StylizedApp](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/StylizedApp) / [StylizedPipelineApp](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/StylizedPipelineApp)                             | Kotlin graph or package; preserve dependencies between style prediction, affine preprocessing, transfer and protected output                                                         |
| Detect a face and draw a frame in a protected portal             | [FaceMediaPipePipelineApp](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/FaceMediaPipePipelineApp)                                                                                                                              | Packaged detection/display and Kotlin camera anchoring; the sample selects one best face, not multi-face tracking or a mesh                                                          |
| Draw face pose, mesh or expressions in Full Space                | [FaceLandmarkerApp](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/FaceLandmarkerApp)                                                                                                                                            | Reuse the [face and perception libraries](face-pipeline-workflows.md#select-the-owner) for capture-time registration and typed numeric outputs; the app owns rendering and lifecycle |
| Draw a view-locked body stick figure                             | [PosePipelineApp](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/PosePipelineApp)                                                                                                                                                | Packaged pose inference with numeric readback into app-owned Stage entities; not a calibrated overlay on the physical person                                                         |
| Recognize digits and place crop, class and confidence in the app | [MnistWildPipelineApp](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/MnistWildPipelineApp)                                                                                                                                      | Small packaged classifier with image and numeric readback; compare with the protected routes when the app does not need the data                                                     |

An ordinary camera feature using only parent-SDK APIs stays with the parent SDK workflow. Use the
first row for an explicit SpatialML graph/sample request. Existing sample reuse does not require a
separate documentation checkout or a new project-generation workflow.

## Terms a Beginner May See

- **Pipeline:** the ordered input, preprocessing, inference, post-processing, and output work.
- **Pipeline Zoo:** reusable packages that provide a proven pipeline as a starting point.
- **LiteRT/TFLite model:** portable computation used at runtime with JIT compilation. It can encode
  learned inference or fixed data processing on a supported CPU, GPU or NPU target.
- **Secure Mode:** keeps sensitive data inside the protected SpatialML path when app code does not
  need the raw result.
- **Readback Mode:** lets app code receive approved pipeline results when the feature needs them; the
  assistant must account for the corresponding permissions and privacy boundary.
- **Doctor status:** `FAILED` means a required project, parent-SDK, integration, or mode check is
  blocked. `SUCCESS` can include explicit warnings for optional delegated tools. `PARTIAL` remains a
  general CLI status for incomplete non-doctor operations.
