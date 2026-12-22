# Coherent publication and retained output

Use for early results, blocking readback, partial packets, stale mesh, duplicate exposure, or close
during upload. Record the actual SDK/mode and inspect the service's writer/readback contract.

## Map storage and writer lifetime

For each boundary record shape, dtype/channels/bytes, producer/consumer, tensor scope, coordinate
frame, capture/sequence/configuration identity, writer tasks and lifetime. Distinguish work storage
from app publication. A service read can wait for every executing pipeline that writes its tensor;
an early operator in a long task is not necessarily readable early.

Publish an early result through a short task into dedicated packet/marker storage after its work
inputs complete. Keep terminal output and work globals distinct. A second handle or alias does not
separate allocation or writer ownership. Preserve the stable source until every consumer finishes.

## Enforce one capture through terminal completion

1. Snapshot output selection and configuration at submission.
2. Admit early output only after its marker and packet agree on requested sequence, schema, length,
   finite values and capture identity. Copy into immutable app-owned storage while readback is open.
3. Keep the capture in flight while optional shape/expressions and terminal publication continue.
4. Require terminal completion and matching packet identity before resetting buffers or capturing
   again. Submit return, a Deferred wrapper, readback return and an early marker do not prove this.
5. Treat timeout as a failed run requiring owner-safe cancellation/cleanup. It is not permission to
   overwrite storage still used by native work.

A current prefix with an old tail can pass a weak sequence-only check. Reject mismatched configuration
and validate the complete packet, including a terminal identity or checksum where the protocol needs
one. An all-zero result is not proof of no detection without a defined no-result encoding.

## Separate capture, pose, shape and display clocks

Duplicate exposures are not fresh measurements and do not renew pose/expression age. Apply the pose
filter once per exposure even when shape arrives later. Distinguish invalid, duplicate, no-detection,
missing-history, stale, expired and disabled states. Preserve raw measurements separately from held
or filtered output. Do not call measured-pose retention prediction.

Use a display-frame pose path and one conflated shape uploader. Tag pending uploads with tracking and
session generations plus output selection. Recheck those tags at completion and before visibility.
On close, cancel/join consumers, finish/release uploads safely, then close owned graph/history/scene
resources according to the API actually used. A borrowed diagnostic callback must finish reads before
returning and must not close the graph or detach a reader across capture reuse.

## Probe the failure boundary

Use the smallest synthetic sequence: early marker then delayed tail, repeated exposure, old terminal
snapshot, missing capture pose, selection change during upload, loss/reacquisition, timeout and close.
Assert no next capture before terminal completion, no duplicate age refresh, and no stale-generation
visibility. Route service capture/probes through `spatialml-debugging` and obey normal readback
permission. Advancing capture identities establish liveness; PID presence or command acknowledgement
alone does not. Keep recorded APK/ROM and host-versus-device scope with the result.
