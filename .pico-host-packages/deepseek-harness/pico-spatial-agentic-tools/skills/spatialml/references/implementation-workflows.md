# SpatialML Implementation Workflows

Use this reference after the parent `spatialml` skill has identified an implementation, review, or
debugging task inside a Kotlin Spatial SDK project. Unity work belongs to PICO Unity Agentic Tools'
`spatialml` skill. This reference adapts the reusable
workflow knowledge from the SDK documentation without assuming that any documentation repository or
Markdown path exists in the user's workspace.

## Contents

- [Ground Every SDK Detail In The Knowledge Graph](#ground-every-sdk-detail-in-the-knowledge-graph)
- [Confirm The Kotlin Spatial Mode](#confirm-the-kotlin-spatial-mode)
- [Build The Graph By Stages](#build-the-graph-by-stages)
- [Camera-To-Model And LiteRT/TFLite Inference](#camera-to-model-and-literttflite-inference)
- [Models For Fixed Data Processing](#models-for-fixed-data-processing)
- [Operator Selection](#operator-selection)
- [2D-To-3D Placement](#2d-to-3d-placement)
- [Choose The Visible Output Path](#choose-the-visible-output-path)
- [Readback And Debugging](#readback-and-debugging)
- [Apply The Face Project's Reusable Contracts](#apply-the-face-projects-reusable-contracts)
- [Completion Checklist](#completion-checklist)
- [Service Debug Channel](#service-debug-channel)

## Ground Every SDK Detail In The Knowledge Graph

The workflow stages in this file are stable routing guidance. Exact classes, methods, operator names,
tensor encodings, permissions, and lifecycle rules are versioned SDK facts. Retrieve those facts from
`pico-dev-knowledge` before writing or changing non-trivial SDK code.

1. Inspect project-local manifests, dependencies, imports, and existing SpatialML code. Project-local
   evidence determines the SDK version and existing conventions.
2. Use `spatialml doctor` to confirm the Kotlin SDK and Spatial runtime mode when live CLI execution is in
   scope. Do not infer mode only from the requested output.
3. Use the general plugin's `knowledge-query` Skill, passing the engineering `--project <target-dir>`
   and distinct resource `--workspace-root <session-root>`. Follow its live activation, query, and
   restore protocol; disk selection alone does not identify the connected graph. Query with the SDK, mode, workflow goal, and named concept. Start broad enough
   to retrieve the workflow page, then query the relevant operator or API card for exact bindings.
4. Reconcile the result with project-local code. Prefer public documented APIs and preserve a working
   local pattern when it matches the installed SDK.
5. If the knowledge graph is unavailable, continue from project evidence and stable guidance here,
   but mark unverified API spelling or mode support instead of guessing.

Do not search for or require paths such as `docs/securemr/...` or `docs/spatialml/...` in the consuming
project. Those source documents are inputs to the knowledge graph, not runtime skill dependencies.

### Query Recipes

Adapt these as natural-language `query_graph` requests. Include the installed SDK version when known.

| Goal                     | Initial knowledge query                                                                        | Follow-up evidence                                                                         |
| ------------------------ | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| Core app graph           | `Kotlin SpatialML Spatial session pipeline tensor execution lifecycle cleanup`                 | Core API and execution-model results                                                       |
| Camera to model          | `Kotlin SpatialML Spatial VST camera preprocessing model inference workflow`                   | Camera, affine/resize, color, normalization, layout, and inference operator cards          |
| Select an operator       | `Kotlin SpatialML Spatial operator catalog <task>`                                             | The exact operator card, including operands, results, tensor contract, and mode support    |
| LiteRT/TFLite inference  | `Kotlin SpatialML Spatial LiteRT TFLite model node bindings input output encoding`             | Model inference card plus model/tensor troubleshooting                                     |
| Fixed data processing    | `Kotlin SpatialML models for data processing weightless CPU versus JavaScript GPU NPU`         | Processing-model workflow, target support, numerical parity and complete-path measurements |
| Camera anchoring         | `Kotlin SpatialML camera-anchored-output camera target versus capture-time Stage registration` | Camera anchor API, camera pixel mapping, readback and parent-frame contracts               |
| Lifecycle and recovery   | `Kotlin SpatialML lifecycle-and-recovery snapshot lifetime cancel reopen cleaner`              | Resolved cleanup APIs, generation ownership and readback content lifetime                  |
| 2D to 3D placement       | `Kotlin SpatialML Spatial project image UV detection to camera and world space`                | VST metadata, projection, coordinate-transform, and output API results                     |
| Visible output           | `Kotlin SpatialML Spatial visible output rendering owner scene graph component texture text`   | Spatial output operators and container/rendering rules                                     |
| Pipeline ordering        | `Kotlin SpatialML Spatial pipeline synchronization dependency run handle global tensor`        | Submit/execute ordering and placeholder/global binding APIs                                |
| Readback or tensor debug | `Kotlin SpatialML Spatial readback global tensor privacy permission debug`                     | Readback API, resource cleanup, and privacy boundary                                       |

One broad query is not enough when code depends on exact operand names, shapes, enum values, or cleanup
semantics. Retrieve the specific API/operator result before coding those details.

## Confirm The Kotlin Spatial Mode

The runtime mode and privacy mode are different decisions. The Kotlin workflow uses Spatial mode and
SpatialEngine as the rendering owner. Secure Mode versus Readback Mode selects whether protected
results remain inside SpatialML or cross into application memory.

| Parent SDK         | Runtime mode | Rendering/output owner | Implementation boundary                                                                                   |
| ------------------ | ------------ | ---------------------- | --------------------------------------------------------------------------------------------------------- |
| Kotlin Spatial SDK | Spatial      | SpatialEngine          | Use Kotlin fluent `Pipeline` APIs and SpatialML session/scene output retrieved from the Kotlin docs graph |

## Build The Graph By Stages

Express the feature as explicit stages before selecting APIs:

```text
acquire -> preprocess -> infer -> postprocess -> synchronize -> spatial transform -> output
                                                                    \-> optional readback
```

For each boundary, record the producer, consumer, shape, channels, data type, value range, coordinate
space, lifetime, and whether the tensor is local, a placeholder/reference, or global. This table is
also the fastest way to isolate most model and rendering bugs.

For a new inference feature, check Pipeline Zoo for an exact package or reusable topology before
designing a graph from scratch. Direct reuse of an explicit model-free sample or a verified
sample-library graph with a loader gap does not require package discovery or creation. Record its
source revision and compatibility instead. When a package supplies acquisition, projection,
scheduling or display, preserve those stages and shared bindings; use the Kotlin loader described
in `pipeline-zoo.md`, without reconstructing package JSON.

Shared construction rules:

- Build sessions, pipelines, operators, models, and durable tensors once; submit or execute the graph
  repeatedly. Do not rebuild the graph in a frame/update loop.
- Keep intermediate signals pipeline-local unless another pipeline or explicit readback needs them.
- Use compatible global tensors and the SDK's documented binding mechanism for cross-pipeline data.
- Carry dependency/run handles between stages whose data must be ordered. Do not rely on incidental
  submission timing.
- Tie asynchronous work and resource cleanup to the Kotlin SDK lifecycle and release readback
  resources promptly. For native sample wrappers with explicit cleanup, close children before their
  session owner. High-level Kotlin graph handles may use cleaner-managed disposal: verify the
  resolved API and do not invent `SpatialMLSession.close()` or `RunTask.await()` methods.

## Camera-To-Model And LiteRT/TFLite Inference

1. Acquire only the VST outputs needed by the graph. Keep image, timestamp, camera intrinsics, and
   stereo data from one coherent capture when projection uses them.
2. Match image tensors to the configured session/provider dimensions unless a deliberate resize is
   part of preprocessing.
3. Establish the model contract before wiring inference: input/output names, counts, shapes, data
   types, quantization, HWC/CHW layout, color order, numeric range, resize/crop, and normalization.
4. Preprocess explicitly. Raw camera bytes are rarely a model-ready tensor.
5. Use portable `.tflite` model bytes and the documented LiteRT inference path. Select a supported
   CPU/GPU/NPU target only through the installed SDK's public API.
6. Allocate outputs to the real model contract, then apply task-specific postprocessing such as
   argmax, detection decoding, NMS, coordinate restoration, or normalization reversal.
7. Route results to protected output when app code only needs to show them. Add readback only when the
   application genuinely needs the data.

Do not copy model node names or preprocessing formulas from another sample unless inspection proves
the target model has the same contract. Do not revive QNN context binaries, Docker conversion, direct
LiteRT CLI fallback, or NPU AOT compilation.

## Models For Fixed Data Processing

Treat portable TFLite execution as an option for fixed tensor computation without learned weights,
including crop math, gathers, feature preparation, control calculations and result packing. Retrieve
`models-for-data-processing` and `efficient-pipelines` guidance for the resolved SDK and mode.

1. Compare the existing JavaScript/operator path with an equivalent model. A CPU model can be faster
   than JavaScript by using native tensor kernels and reducing array conversion; establish the benefit
   with measurements for the actual workload.
2. Consider CPU, GPU and NPU independently. Select supported operations, shapes and precision using
   the installed SDK API; inspect delegate coverage and fallback. Backend names are not a speed ranking.
3. Preserve tensor contracts, image sampling, threshold ties, invalid-value behavior and state
   transitions. Require exact identifiers/completion metadata and appropriate numerical tolerances.
4. Keep models and graphs outside the frame loop. Preserve pipeline dependencies, output permissions
   and publication/storage ownership when fusing work.
5. Compare matched complete paths, including invocation, copies, synchronization and consumer cost.
   Separate startup cost from steady-state timing; host parity does not prove device performance.

For a concrete example, inspect the [face sample](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/face-landmarker)
and match its revision and dependencies. Its CPU packet-packing models are `face_pose_pack`,
`face_pose_mesh_pack` and `face_pose_mesh_blendshapes_pack`; they use FP32 concatenation without
JavaScript array marshaling. `face_detector_image_preprocessing` and
`face_landmark_image_preprocessing` use GPU. The runner backend selects the trained-model target,
NPU by default; it does not move all processing stages to that target. These assignments do not
establish performance of a new weightless NPU model. Use [measurement evidence](measurement-evidence.md)
for performance claims.

## Operator Selection

Choose operators from the task, not from remembered class names:

- acquisition: VST, depth, microphone, or another protected input;
- preprocessing: affine crop/resize, color conversion, type conversion, normalization, layout change;
- inference and postprocessing: LiteRT inference, comparison/reduction, argmax, NMS, tensor math;
- spatial transforms: image/UV to camera space, camera to world/local space, transform construction;
- output: SpatialEngine scene graph/component changes;
- diagnostics: explicit global-tensor readback or protected in-runtime debug output.

For each selected operator, retrieve its Kotlin SDK card and verify constructor/configuration,
operands, results, tensor attributes, mode support, and lifecycle. Package declarations remain subject
to the same constraints; JSON does not bypass the operator contract.

## 2D-To-3D Placement

Read [Camera placement](camera-placement.md) before choosing a transform chain. Establish model/crop,
camera-pixel, optical-camera, graph-head and Stage frames. Use matching capture metadata for
projection; preserve package or sample initialization and producer dependencies.

Choose a protected-scene camera anchor, an app-owned Full Space camera anchor, or explicit
capture-time Stage registration according to the output owner and temporal contract. Convert
Stage output to the actual parent frame; never use an already registered pose as a camera offset.
Do not assume continuous anchoring compensates for capture latency.

## Choose The Visible Output Path

- **Kotlin Spatial SDK:** use SpatialML scene-graph output for protected display, or explicit readback
  followed by app-owned SpatialEngine entities. There is no Kotlin XR-mode adapter in this workflow.

Bind durable scene assets, textures, or visibility once when possible. Per-frame pipelines should
update only values that actually change.

## Readback And Debugging

Read [Lifecycle and readback](lifecycle-and-readback.md) for snapshot copying, cancellation and
feature-generation ownership. Do not retain buffer views after closing their snapshot.

Debug from the smallest failing stage outward:

1. Confirm graph topology, tensor ownership, placeholder/global mappings, and dependency handles.
2. Compare every boundary tensor against its expected contract. All-zero output commonly means an
   uninitialized tensor, wrong mapping, or execution-order problem. Semantically wrong but
   shape-compatible output commonly means preprocessing, encoding, or coordinate mismatch.
3. Use protected text/texture/scene output for inspection when it can answer the question without
   exporting data.
4. If app-side inspection is necessary, route only the selected signal into a compatible global
   tensor and use the SDK's documented asynchronous readback API. Local tensors are not readback
   targets.
5. Treat readback as a privacy boundary. Check mode, permissions, threading, and resource release;
   remove or gate diagnostic exports before production.
6. For a Pipeline Zoo graph, inspect generated shared tensors, submit bindings, pipeline IDs, and
   wrapper execution before adding custom mappings. Do not bypass the SDK/package wrapper while
   debugging.

Use pySpatialML for package-scoped execution, tensor tracing, and model comparison. Use pico-cli's
delegated commands for package validation and model inspection/visualization, and use pico-cli
app/device diagnostics for crashes, process state, complete app logs, screenshots, and system traces.

## Apply The Face Project's Reusable Contracts

For camera registration and retained output, follow [the face/perception workflow](face-pipeline-workflows.md).
For early results and repeated captures, follow [publication ownership](temporal-output.md). Keep
work, early and terminal storage separate; only terminal completion permits capture reuse. For
optimization, follow [measurement boundaries](measurement-evidence.md) before comparing timings.
Select final consumer outputs before partitioning the graph; preserve internally consumed tracking,
image and ordering dependencies. Keep app rendering and controls outside the inference library.

## Completion Checklist

- SDK and runtime mode were detected from project/doctor evidence.
- Exact SDK APIs and operator contracts were retrieved from `pico-dev-knowledge` or explicitly marked
  unverified when the graph was unavailable.
- New inference/package selection checked Pipeline Zoo before designing a graph from scratch.
  Direct sample/library reuse records its matching revision and any loader limitation instead.
- Each stage has an explicit tensor and coordinate contract.
- Cross-pipeline values use compatible global bindings and explicit dependency ordering.
- The model is portable LiteRT/TFLite and its real node/shape/preprocessing contract is respected.
- Visible output uses the Kotlin Spatial rendering owner and compatible Spatial output operators.
- Readback exists only when app-side data is required and its privacy/permission/cleanup obligations
  are handled.
- Graph resources are built once per feature generation; app workers and readback resources have
  explicit owners, and native cleanup follows the resolved API rather than invented close methods.
- Build/runtime evidence covers the target SDK and device-dependent behavior.

## Service Debug Channel

For verbose service events or an explicit global tensor probe, use this plugin's
`spatialml-debugging` skill. It covers the device-wide readback permission bypass, mode-specific
log coverage, SDK snapshot lifetimes, and setting `debug.pico.spatialml.debug` to `0` afterward.
Completion markers alone do not establish correct output; correlate ordinary errors and values.
