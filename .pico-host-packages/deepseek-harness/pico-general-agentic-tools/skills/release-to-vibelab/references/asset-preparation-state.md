# Asset Preparation State and Recovery

Read this reference after the required-image and optional-video choices are known and before any
runtime source is captured or accepted. It owns the local recovery boundary between source intake
and final publishing-asset validation; it does not add Release Provider fields.

## Role-scoped acquisition

Record acquisition per publishing role:

- `image_acquisition_mode`: `user-captured` or `agent-captured` for the landscape poster and 4-6
  detail images. A `video_for_stills` captured only to derive these images belongs to this mode.
- `publish_video_acquisition_mode`: `user-captured`, `agent-captured`, or `skip` for the optional
  `publish_video` and its `publish_video_cover`.

The choices are independent. Authorize device discovery, launch, screenshots, or recording only
for the role whose mode is `agent-captured`; one role never grants capture permission for the
other. The application icon remains outside both modes and keeps its separate decision gate.

## Controlled local state

Use only these ignored paths under the resolved publish root:

- `.vibelab/asset-preparation.json` — the atomic recovery checkpoint;
- `.vibelab/asset-preparation/` — controlled source copies, Agent-captured originals, conversion
  intermediates, and temporary outputs.

`init` owns the existing `.vibelab/` ignore rule. Verify these paths are ignored and untracked, but
do not add a duplicate ignore entry. This orchestration state must not modify `.vibelab/state.json`
or `.vibelab/cache.json`, and must not be copied into `vibelab.yaml`. Only validated final files go
under `<publish-root>/assets/` and into Release fields.

For each image or video role, persist:

- a top-level checkpoint `schema_version` supported by this workflow;
- the role and its `image_acquisition_mode` or `publish_video_acquisition_mode`;
- one non-sensitive source alias, source content hash, detected format, and byte size;
- the project-relative checkpoint path of its controlled source copy;
- status: `pending_source`, `source_ready`, `processing`, or `final_validated`;
- completed transformations with their input and output hashes;
- pending outputs and their required specifications;
- project-relative paths and hashes for final validated files.

Never write a user absolute path, URL, device path, credential, device identifier, or unrelated
Release metadata into the checkpoint. A source alias is a review label, not a recoverable path.
For a local user source, copy a user-supplied source instead of moving or overwriting it, then use
the controlled copy for all later work. Write Agent-captured originals directly into the controlled
directory when the capture provider supports that destination; otherwise copy the verified host
file there before ending device cooperation.

## Lightweight capture readiness

Readiness is a preparation optimization. Use it in direct
Stage 2 preparation when new Agent capture is needed.
User-captured and retained verified sources do not require device probes. A skipped or user-captured
publish video does not authorize a trial recording; an image-only choice authorizes recording only
when the approved still plan already includes `video_for_stills`. Do not ask for capture approval
again. Preserve the chosen device, acquisition modes, icon authorization and application identity.

### Plan the pending slots

Reuse the approved media plan; fill in execution details from the application evidence without
requesting another full-plan approval. Record four to six detail-image slots, defaulting to five,
and the poster's role. Each slot names its intended runtime state or valid viewpoint, planned
visible outcome, and expected readable subject. Window applications use front-facing distinct
states; Stage content keeps the existing bounded-view rules. Keep these as capture-plan fields,
not Provider metadata. Plan the video's beginning, one safe meaningful transition or passive
progression, and end before starting its recorder. The final video remains one continuous 30-60
second segment; the plan must show the core experience in its first three seconds.

### Check framing once

For an Agent-captured image set, inspect the first pending slot's fresh screenshot, or the existing
capture provider's already-produced fresh grounding frame. Open it once and verify the intended
application, complete important panes, readable content, edge margins and correct capture mode.
Reuse the first accepted framing image for its matching planned slot after normal source intake
and final conversion; do not capture a duplicate initial image or use it to fill multiple slots.
Correct only the affected framing before collecting the remaining set. Other final views still
receive their ordinary quality checks.

### Trial the video once

Use a reversible, non-destructive part of the approved scenario or genuine passive progression.
Never repeat an irreversible operation merely for a trial, clear application data, uninstall an
application or change publishing identity. After stopping the trial, restore the planned beginning
through already-authorized actions/camera cleanup before final recording. If it cannot be restored
safely, revise the execution details within the approved scenario rather than resetting user data.

After video delegation and the existing recorder/tool checks, use one session-owned short trial
of approximately five seconds of meaningful runtime content. Schedule start, the selected safe
action/progression and stop in one preplanned Host execution batch where supported. Wait for
recording-ready before the selected action. A recorder maximum includes observed startup and
control latency; do not impose a five-second auto-stop that expires before the action. Stop as
soon as the short meaningful span is available rather than waiting for the whole maximum.
Use the installed capture provider and the same workspace-local camera evidence root as final
recording. Never move a real-device camera while its recorder is active when the provider forbids it.

Stop and reconcile the same probe session after success, action failure, cancellation or timeout.
Do not leave a probe recorder live when starting the final recording. Inspect its actual host
file and a small set of beginning, transition and end frames through the current processing
boundary. Agent visual review checks real visible change, readable composition, clipping and black
frames; successful action receipts alone do not prove visible change. This version adds no motion
classifier or new image threshold. Keep the probe video outside `assets/` and `app.videos[]`, under
`.vibelab/asset-preparation/`, and never use it as the final video or cover. The image choice cannot
be inferred from the video choice, and the inverse is also true.

If a probe exposes a recoverable problem, adjust the already-authorized view or action and allow
one corrective readiness retry. Persist the attempt count so interruption does not reset that
budget. After that budget, follow existing bounded capture recovery and report the actual issue;
do not create a separate rehearsal-blocked outcome, silently skip video or demand a new permission.
Never publish a known-invalid final file. Only genuinely new user input or a change to the approved
scope uses the existing user/caller cooperation boundary.

### Reuse readiness during recovery

Use an optional `capture_readiness` record in the existing ignored checkpoint. Store the pending
slot/video plan, a combined context digest, check status, actual probe paths/hashes, brief visual
findings and the consumed retry count. Compute the digest from the current preview APK identity,
selected target, acquisition modes, runtime language and camera/scenario plan in memory; persist
only that combined digest, never the device identifier, absolute path or credentials. Reopen probe
files and verify hashes before reuse. Matching context and verified evidence skip another rehearsal.
Changes invalidate only the affected pending capture checks, not unrelated completed asset roles.
Preserve verified existing source and final files when old checkpoints lack readiness records;
prepare readiness only for remaining new captures. A probe does not set the role to `source_ready`
or `final_validated`. All actual sources and final outputs still pass the existing intake and
quality gates. Collect the complete final candidate before publishing review; validate all image slots and the final video together.

Record observed framing, trial startup/motion/finalization/inspection and total wall time, plus
actual tool-call and retry counts when the Host provides them. Unknown metrics stay unknown; the
five-second content target is not the total readiness cost. This permits comparison of recapture
and re-recording costs without inventing a latency or success-rate improvement.

## Source intake gate

For every captured or supplied local source:

1. Normalize the source path without persisting an absolute path. Resolve its execution boundary
   and reject a URL, device-only path, directory, broken link, or special file. A valid symbolic
   link may be followed only to read and copy its current bytes; the checkpoint records neither
   the link nor its absolute target.
2. Open and inspect the source through the same host, container, or remote execution boundary that
   will run post-processing. Merely seeing a path in capture output or the conversation is not
   evidence that the processing tool can read it.
3. Require a readable regular file, detect its format, record byte size and content hash, and apply
   the role's minimum decode or media-probe check. Reject empty, truncated, mismatched, or
   unsupported content before copying it into controlled state.
4. Copy or write the verified bytes to a collision-safe project-relative path under
   `.vibelab/asset-preparation/`, reopen that controlled copy through the processing boundary, and
   confirm its hash matches the intake hash.
5. Update the role to `source_ready` and write the checkpoint atomically by replacing it from a
   temporary file in the same directory. Persist `source_ready` before releasing device or headset
   cooperation.

If any intake check or checkpoint write fails for an Agent-captured role, keep device or headset
cooperation active while retrying or report the exact blocker. Do not claim capture is complete.
For a user-captured role, request a readable replacement or an explicitly accessible local copy;
never switch its mode or start a device implicitly.

## Processing and resume

Before each transformation, set the role to `processing`, record the pending output, and write the
checkpoint atomically. After the transformation, validate the output, add its transformation and
hash record, remove it from pending outputs, and write again. Set `final_validated` only after the
exact final file under `<publish-root>/assets/` passes the role-specific asset checks.

On restart, Resume from the last verified role state in `.vibelab/asset-preparation.json`:

1. Reject an unsupported checkpoint version, malformed role, absolute path, path escaping the
   publish root, tracked state file, or mode that conflicts with the approved choices.
2. Reopen every referenced controlled source, intermediate, and final file through the current
   processing boundary and verify its recorded hash and format.
3. Reuse a completed transformation only when its input and output hashes still match. Otherwise
   remove its completion record, retain any valid earlier source state, and regenerate the pending
   output.
4. Continue independently per role. A `final_validated` image set does not authorize or complete a
   pending publish video, and the inverse is also true.

Keep the recovery state and controlled originals through Release `add` and draft save so a failed
validation or upload can be resumed. Cleanup may remove only Agent-owned controlled copies and
intermediates after the release reaches the requested end state; it never deletes or changes the
user's original source.
