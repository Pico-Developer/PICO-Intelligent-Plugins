# Choose a camera placement contract

Use for camera-derived detections, landmarks and app-owned spatial output. Retrieve the detected
SDK/version's camera-anchored-output, camera-to-stage, render-in-full-stage and projection guidance.
The API identifiers below describe Kotlin Spatial SDK 6.2.8; verify them against resolved dependencies.
A class score or audio result has no camera-space position merely because it came from SpatialML.

## Establish the frame before choosing an API

1. Identify whether the input is normalized model coordinates, crop pixels, camera-image pixels,
   optical-camera 3D, graph head space or already registered Stage output.
2. Undo the model crop/resize/normalization before projecting image points. Keep source dimensions,
   eye, intrinsics, timestamp and images from the same capture. For the reviewed
   `uvTo3DInCameraSpace` path, supply pixel coordinates: x is horizontal u and y is vertical v.
   Retrieve its exact tensor contract; normalized UVs and arbitrary depth-map coordinates are not
   interchangeable with these pixels.
3. Treat a projected point as translation. Estimate orientation separately or choose a deliberate
   fixed orientation; a single point does not define a full target pose.
4. Choose one placement contract for the target and apply that transform once.

## Select the rendering owner

| Path                        | Input to placement                        | Owner/API                                                                                               |
| --------------------------- | ----------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| Protected SpatialML scene   | Camera-relative target transform          | `SceneGraphProperty.CameraAnchor.Follow` through `updateSceneGraphProperty`                             |
| App-owned Full Space entity | Camera-relative position and rotation     | `AnchorComponent` with `AnchorTarget.createCameraTarget()`, using `positionOffset` and `rotationOffset` |
| Explicit Stage registration | Capture-time Stage transform and geometry | App-owned hierarchy updated from registered results                                                     |

Secure Mode describes the data path; Full Space describes presentation. Camera-derived numeric
readback still requires normal permission. A portal or disabled SpatialML container does not grant it.

For a following Full Space camera target, retain the anchor/component and update offsets for accepted
fresh results. `AnchorEntity` is a convenience wrapper around the same mechanism. Keep child geometry
local to the target and perform entity/component changes on the Spatial SDK's required thread.
Preserve protected-scene tensor lifetime and producer dependencies on the scene-operator path.

Continuous camera anchoring follows the current camera target with the supplied offset. It does not
promise exposure-time compensation. Define expiry/loss behavior and test head motion, both-eye
alignment and different distances before treating it as equivalent to capture-time registration.

## Preserve the face sample's explicit registration

Inspect the [face sample](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML/tree/main/face-landmarker)
and [face workflow](face-pipeline-workflows.md) for the matching revision. The runner's pose and
vertices are already in Stage. Its graph initializes camera calibration and reconstructs fitted face
geometry; it does not simply back-project all landmarks with `uvTo3DInCameraSpace`.

For the reviewed graph output, preserve:

```text
serviceToStage = H_capture * D * E_app * inverse(E_graph)
stagePose = serviceToStage * graphPose
```

Keep calibration and image mapping paired. Head-relative graph packets require their declared
conversion before they can serve as optical-camera offsets. Do not feed a Stage-registered pose to a
camera anchor or register it again. Convert Stage results to the actual parent frame when rendering.
The face app's camera-target controls/light helpers are not its tracked-face placement mechanism.

If alignment fails, first inspect frame identity, crop inversion, units, axes, transform direction,
parent transforms and capture-time history. Preserve the working placement mechanism until evidence
supports changing it. Source/API review alone does not establish physical alignment.
