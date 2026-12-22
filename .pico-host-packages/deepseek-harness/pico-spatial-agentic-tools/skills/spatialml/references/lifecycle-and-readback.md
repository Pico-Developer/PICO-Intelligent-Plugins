# Own readback and feature recovery

Use for numeric output, window/Stage closure, reconnects, stale callbacks or cleanup errors. Retrieve
read-back-results, lifecycle-and-recovery, execution-model and exact readback APIs for the project's
resolved SDK. The 6.2.8 high-level graph handles are cleaner-managed; sample JNI wrappers can expose
separate explicit cleanup APIs. Keep those ownership models distinct.

## Keep a snapshot's views inside its lifetime

1. Identify the producing global tensor, declared dtype/layout/channels, expected byte count and
   sequence/validity contract. Bind and submit its producer; readback does not schedule it.
2. Establish normal permission for camera-derived numeric output, including poses and landmarks.
   A smaller packet is still derived from the camera. Keep diagnostic bypass in `spatialml-debugging`.
3. Use `readbackContentSuspend()` and `TensorContent.use` for the supported CPU snapshot path.
   Validate byte count with overflow-safe arithmetic and use the declared scalar type and byte order.
   A typed view does not convert quantization or layout.
4. Copy the needed values into app-owned storage before closing the snapshot. A duplicated or typed
   `ByteBuffer` view still shares its backing storage; it cannot escape the snapshot lifetime.
   Do not call `applyChange()` during inspection: it writes back to the tensor.
5. Validate schema, capture/sequence, configuration, finite values and age before consuming the copy.
   A successful read can return an old value when a producer was skipped. Keep no detection,
   duplicate, stale and failed results distinct. An all-zero tensor is not a universal no-target code.
6. Hand the owned copy to the rendering owner on its required thread. A suspend readback API does
   not make downstream Entity operations thread-safe. Retain texture resources according to the
   parent SDK; a resource ID or upload acknowledgement does not establish zero-copy or presentation.

Read [temporal-output.md](temporal-output.md) for dedicated early/terminal storage and writer-task
ownership. Same-pipeline submissions are ordered in the reviewed SDK; use `waitFor` for dependencies
between pipelines. Awaiting a `Deferred<RunTask>` obtains a submission handle, not native completion.
Arbitrary delays and coroutine cancellation are not native-work fences.

## Give each feature generation one owner

Wait for readiness with timeout and cancellation, then check nullable session creation. Retain graph,
package and tensor owners for the feature lifetime. Build once per feature generation and scope its
submission/readback workers to the owning window or Stage. Preserve `CancellationException` rather
than treating owner cancellation as a retryable service error.

When stopping or rebuilding:

1. Stop admitting new runs and scheduled callbacks.
2. Cancel and join app workers before replacing the resources they access. Tag callbacks and uploads
   with a generation so late results cannot update the next session's entities.
3. If appropriate, submit a scene-hide update after the latest accepted producer and report failure
   if disconnected. Accepted submission does not prove that the scene disappeared.
4. Close snapshots and caller-owned shared memory, unmap buffers and release app rendering resources
   through their owners, after native consumers have finished according to the actual API contract.
   Follow a native sample wrapper's explicit cleanup contract only when used.
5. Drop high-level graph references when no app consumer needs them. Do not invent
   `SpatialMLSession.close()` or `RunTask.await()`, call `BaseHandle.destructor.destroy()` manually,
   use reflection, or force garbage collection as a completion mechanism.

Bound retries/backoff and preserve the original failure and last valid identity. Valid no-target
frames remain within a running feature. A service error can leave the previous valid tensor intact;
rebuilding must not create two active generations. Restarting the service or clearing app data is not
routine per-frame recovery. Coordinate any authorized shared-service operation and verify advancing
fresh captures afterward; a new PID establishes only a process transition.

## Verify the lifecycle boundary

Exercise startup timeout, permission denial, loss/return, duplicate exposure, close during readback
or upload, reopen and a controlled service interruption. Check stale-generation rejection, resource
release, visible state and fresh capture identities. Keep source/build checks separate from device
acceptance and physical rendering evidence.
