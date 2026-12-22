# Camera inference, registration and retained face output

Use this reference for outward-camera perception, face-feature reuse, Full Stage placement or
retained mesh/accessory rendering. Detect the project's SDK version and inspect its actual sample
first. The Kotlin face design is a sample implementation, not an SDK API or a portable calibration
profile. Retrieve current Kotlin knowledge for that version and reconcile it with project source.

Sample repository: [Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML](https://github.com/Pico-Developer/PICO-Spatial-SDK-Sample-SpatialML).
Use repository-relative modules `FaceLandmarkerApp` → `face-landmarker` → `perception`. This reference
covers the SDK BOM 6.2.8 sample contract. Match both the sample revision and resolved SDK version
before applying packet dimensions, model bindings or timeout policies.

For camera anchors as an alternative to the face sample's placement mechanism, first read
[Camera placement](camera-placement.md). Do not apply a camera anchor to the runner's Stage output.

## Select the owner

Reuse the smallest complete layer:

| Need                       | Reference owner                              | Consumer responsibilities                                  |
| -------------------------- | -------------------------------------------- | ---------------------------------------------------------- |
| Complete face demo         | App Stage, controller, controls and effects  | Identity, permission and authored assets                   |
| New renderer               | Face runner and typed frames                 | Lifecycle, selection, stale/lost policy and rendering      |
| Graph changes              | Face graph and preprocessing                 | Model ports, image geometry, initialization and completion |
| Another perception feature | Pose history, registration and graph session | Feature-specific dimensions, calibration and outputs       |

Keep the app, face library and generic perception utilities separate. Own rendering and controls
in the consuming app; reuse inference and tracking through the library. Do not compile one app's
source set into another. Compile-only platform signatures must remain
absent from APK DEX definitions. Sample native wrappers do not establish public SDK close/await APIs.

## Establish capture and initialization contracts

1. Wait for the owning Stage/scene, ordinary camera permission and public head-pose readiness.
2. Establish the SpatialML connection and initialize the graph before recurring inference.
3. In the current face sample, submit one 128-square scratch VST capture followed by
   CameraSpaceToWorld and a completion marker. Wait, read and validate a finite rigid homogeneous
   camera-to-head matrix before submitting face frames. Recurring producers never overwrite it.
4. Treat that Spatial camera operator as extrinsic calibration for the inspected service. Its XR
   tracked-pose behavior is a separate build-mode contract. Obtain app Stage motion from pose history.
5. Read the initialized matrix through the graph API and keep it paired with the image/calibration
   profile. Verify graph constructor and initialization methods against the selected sample revision.

Record source dimensions, timestamp clock, image affine, model crop, channel/dtype/range and inverse
mapping. For the reviewed face graph, square 336 service output is remapped to logical 336×256 and a
256-square crop on the tested ROM; model input is RGB float32 `[1,256,256,3]` in `[0,1]`. These are
sample-specific contracts. Changing the destination to a rectangle needs provider validation.

## Register using the exposure

Keep source, working-image, model, optical camera, graph head, Stage and entity-local frames distinct.
Use row-major matrices multiplying column vectors in meters for the Kotlin sample:

```text
K_work = A * K_source
serviceToStage = H_capture * D * E_app * inverse(E_graph)
stagePose = serviceToStage * graphPose
```

Express all terms in compatible coordinate bases, including the shared head-local basis; perform
required handedness conversions before composition. Apply image affine and unit conversion once.
E_graph is already applied inside the graph; when
E_app equals E_graph and D is identity, registration reduces to H_capture. Apply a measured D in
capture-head axes before H, together with its matching intrinsics/image profile. Do not add guessed
height/ray-scale corrections or copy one ROM's constants to generic perception. Do not add a Unity
Z reflection to this Kotlin path.

Use the exposure timestamp to look up public HMD callback history. Callback-arrival timestamps are
an approximation, not sensor timestamps. Withhold spatial output on missing history; do not use the
current head pose as a substitute. Historical names such as captureCameraPose do not prove a tracked
world/Stage frame. Separate rigid optical inverses from fitted similarity inverses containing scale.

## Publish and render selected results

Read `temporal-output.md` before changing publication or scheduling. Select final app outputs rather
than exporting images/intermediates used only inside the graph. The current face sample exposes pose,
pose/mesh and pose/mesh/blendshape masks 1/3/7 with 78/1531/1583 float packets. Verify the actual ABI
and use runner pause controls rather than inventing a mask-zero enum.

The runner publishes Stage-space pose/vertices. Convert vertices to face-local shape before parenting
under the fitted pose, then convert Stage pose into the actual entity parent. Otherwise the pose is
applied twice. Retain topology and materials. Apply measured pose on the display clock and serialize
shape upload through one conflated worker, preserving tracking generation, output selection and
resource lifetime. Late upload completion must not restore expired visibility or free in-use data.

Preserve depth material, oral fill and draw ordering when adding accessories. Authored neutral
clearance or asset scale checks do not prove occlusion against a measured/deformed face. Preserve
asset units, pivot hierarchy and any scale already baked into geometry. Expression expiry is distinct
from pose expiry: the reference uses a 250 ms expression timeout and a 350 ms measured-pose hold;
duplicate exposures renew neither. These policies are sample choices, not SDK guarantees.

Keep tracking Stage-owned and controls window-owned. Closing the options window leaves tracking
active; closing the Stage cancels its consumers and closes inference, history and render resources.
A disabled zero-size SpatialML rendering container does not authorize numeric camera readback.

## Package and validation gate

Prefer the supported package loader only when it represents the entire graph. The current face
sample's camera initialization is a loader gap; do not omit it or reconstruct package JSON in app
code to force compatibility. A Kotlin sample library is not a validated Pipeline Zoo package.

Verify graph construction/submission, model ports/shapes/hashes, numerical decode parity, selected
output, bad initialization, duplicates, missing pose history, loss/return and close during upload.
Verify every packaged model is reachable and compile-only signatures are absent from APK DEX. Build checks,
APK checks and advancing fresh-frame logs establish different boundaries; require wearer checks for
both-eye alignment and measured-face occlusion. Use `measurement-evidence.md` for performance claims.

Useful version-scoped knowledge topics: reuse-face-feature, render-in-full-stage, camera-to-stage,
coherent-results and validation. Retrieve them through the configured knowledge workflow;
do not require a documentation checkout in the consuming app.
