## Stage 2 - Prepare configuration, assets, and GitHub

### Resolve the publish root

Use the project-detection result from Stage 0 and the bounded marker fallback from
[references/submission-quality.md](submission-quality.md). Map Spatial to
`android_spatial`, Unity to `unity`, an Unreal project marker to `ue`, and a Godot project marker to
`godot`.

- PICO Spatial (`platform = spatial`): keep the source project as the publish root and set
  `build.tech_stack = android_spatial`.
- Unity (`platform = unity`): read [references/unity-android-export.md](unity-android-export.md) and run the
  bundled export scripts under `$SKILL_DIR/scripts/` on Windows or macOS. This export covers only
  PICO projects in PICO XR, Unity OpenXR, or PICO Spatial mode; preserve the SDK and entry point. Use a
  separate approved target Git repository outside the Unity project. Run preflight, obtain
  target-replacement approval, and complete the verified export. Use the target as the publish root
  and set `build.tech_stack = unity`.
- UE or Godot: keep the source project as the publish root, set `build.tech_stack` to `ue` or
  `godot`, and require repository instructions that identify how the reviewed release APK is
  produced. Do not invent an engine export procedure.
- Any other unresolved classification: keep the source project as the publish root, collect one
  truthful custom `build.tech_stack` value of at most 20 characters, and skip platform-specific
  conversion.

For Unity, stop when the host is unsupported, preflight fails, or the export cannot prove its
required result. Do not fall back to publishing the Unity source repository as if it were the
exported Android repository.

Read [references/source-build-readiness.md](source-build-readiness.md) now. Load its source/toolchain standards before building; final APK evidence is completed after configuration and resource preparation below. Before GitHub
publication, require Android Spatial package validation and the Unity APK validation report, then
require every Gradle publish root to pass the reference's repository, toolchain, Editor-artifact,
and isolated-resolution gates, including authorized Agent repair of release signing. Block GitHub publication and Release `add` for private, internal, or
machine-local Maven state, build-time Node or undeclared tools, or build-time Spatial Editor. For
UE, Godot, or a custom stack, apply the gate when Gradle is present; otherwise require
installable-package documentation and a final release APK for the submission-quality checks.

After this point, run every Release, GitHub, and Git operation in the resolved publish root. Store
`vibelab.yaml`, `.vibelab/` state, and publishing assets there. The Unity source project remains
separate and must not receive the target repository's Release state.

Read the `pico-release-cli` provider Skill before the first Release invocation. Keep its JSON, state,
and failure rules authoritative for every later Release call.

### Initialize or import configuration

Do not collect or invent Release configuration keys before initialization. The installed Release
CLI owns the schema and creates the authoritative field inventory.

When `vibelab.yaml` is absent for a new app, run:

```bash
<pico-release-cli> --json init
```

For an existing remote app without local configuration, run:

```bash
<pico-release-cli> --json init --from-app <app_id>
```

Add `--force` only when the user explicitly approves overwriting an existing `vibelab.yaml`.
`init --from-app` also initializes `.vibelab/state.json` and uses `uri:` references for unchanged
remote assets. `init` already appends `.vibelab/` to `.gitignore` (creating the file when absent);
never add a second `.vibelab/` entry by hand. `vibelab.yaml` is release source, not local state:
never add it to `.gitignore`, and always include it in the release commit.
Root `assets/` is local publishing input: require `/assets/` in the publish root's `.gitignore`,
keep it out of the Git index, and preserve its working-tree files.

After initialization, parse the exact config file created by the CLI and use its keys as the
collection checklist. The current `<pico-release-cli>` contract creates
`<project-root>/vibelab.yaml`; do not relocate it to `VibeLab/vibelab.yaml` or create a parallel
manifest. If a future provider version returns a different config path, use that returned path
instead of guessing.

For an existing `vibelab.yaml`, preserve its schema and values, collect only missing or requested
changes, and write every Release field to that authoritative file before validation. Never store
Release field values in notes, sidecar JSON, asset references, or orchestration state.

### Classify existing-app update scenario and strategy

For an existing linked application (all regions: CN, ROW, and US), classify the update scenario and
strategy after `init` / `init --from-app <app_id>` and before preparing assets or running Release
`add` (first releases skip this classification and prepare the full initial metadata and asset set):

1. **Step 1 — Classify the business scenario (`Version Update` vs `Info Update`)**:
   - Evaluate the current project context, git diff, and conversation history:
     - When functional iteration is clear (code, feature, gameplay, or runtime changes relative to
       the previous published version): classify as **Version Update** and proceed to Step 2-1.
     - When it is uncertain whether functional iteration occurred: ask the creator to choose
       between **Version Update** and **Info Update** with complete explanations:
       - **Version Update**: for functional iteration; updates at least `build.commit_sha`,
         `version.name`, and `version.notes`.
       - **Info Update**: updates version/listing information while keeping the online build
         unchanged; **must not modify** `build.repo_url`, `build.commit_sha`, `build.tech_stack`,
         or `version.name`.
2. **Step 2-1 — Select the Version Update strategy (`Full Update` vs `Minimal Update`)**:
   - When Step 1 automatically classified **Version Update**, assess the functional gap against the
     previous version and present the recommended strategy for creator confirmation. When the
     creator manually selected **Version Update**, ask the creator to choose the strategy directly:
     - **Full Update** (recommended when functional changes are substantial): re-audit and
       regenerate all applicable metadata fields and publishing assets from the current project
       according to VibeLab field requirements.
     - **Minimal Update** (recommended when functional changes are minor): update only
       `build.commit_sha`, `version.name`, and `version.notes`; keep all other metadata fields and
       retained `uri:` assets identical to the previous version without generating extra media.
3. **Step 2-2 — Guided field selection for Info Update**:
   - Keep the four locked fields (`build.repo_url`, `build.commit_sha`, `build.tech_stack`, and
     `version.name`) unchanged; do not rebuild the APK or advance `build.commit_sha`.
   - Ask the creator which fields to update. If the creator does not specify them directly, guide
     selection step by step:
     1. Confirm the target module(s) first: **Basic App Info** (`app.name`, `app.slogan`,
        `app.description`, `app.tags`, `app.category`), **Media Assets** (`app.icon`,
        `app.landscape`, `app.detail_images`, `app.videos`), or **Other Info** (`version.notes`,
        `build.features`, `build.ai_tool`, `build.ai_model`, author/team fields, and CN optional
        `version.contact_email` / `version.review_notes`).
     2. Present the editable field list for each chosen module (excluding the four locked fields)
        and let the creator pick the fields to modify.
     3. Ask for the target value of each selected field; when the creator cannot supply exact copy,
        calibrate or polish it from the current field value and project evidence. Only prepare or
        replace media assets explicitly selected for change.
     4. Obtain creator confirmation on the final changes before writing `vibelab.yaml`.
4. **Step 3 — Execute the draft action**:
   - Write the confirmed changes to `vibelab.yaml` (preserving retained `uri:` references and any
     locked fields), then invoke Release `add` and Stage 4 `commit` to create/update the
     corresponding **Version Update** or **Info Update** cloud draft.

### Prepare assets

Before the first isolated release build, read [version alignment](submission-quality.md#version-alignment), resolve the proposed release version, and align the application's version within the authorized source scope.
Finish known APK-input changes, including icon preparation, before validating one release candidate; build a separate same-source debug variant only when device capture needs it.
Apply [source build evidence reuse](source-build-readiness.md#build-evidence-reuse-and-invalidation) to later release/debug builds. Keep proposed Release fields in caller context until the existing consolidated approval.

Follow [application-icon-readiness.md](application-icon-readiness.md) for template identity and layer/SDF resource preparation before final APK/media review. A source/resource repair returns to this source-build gate and rebuild; earlier export APKs then remain provisional.

- Read [asset-preparation-state.md](asset-preparation-state.md) before accepting or capturing a source. Run the lightweight capture readiness for pending Agent captures.
  For an authorized video trial, wait for recording-ready before the selected action. Keep `image_acquisition_mode` independent from `publish_video_acquisition_mode`.
- Present the required runtime-image question before device discovery, launch, or capture and record
  its answer as `image_acquisition_mode`:
  - `user-captured` (recommended): user captures source media and the Agent finishes or validates it;
    do not discover, check, start, or require a device, and preserve every source.
  - `agent-captured`: Agent captures and finishes the required poster and 4-6 detail images —
    capturing the raw images can take a long time; requires device or headset cooperation, may
    retry, and uses more model and tool calls. Every user-visible `agent-captured` choice must carry
    this warning in its own option description.
  - For missing coverage or an invalid user-captured source, report the exact runtime state, action,
    or replacement needed; perform image device checks only after an explicit switch of
    `image_acquisition_mode` to `agent-captured`.
- Complete independent processing-tool, output-path, format, and specification preflight before
  requesting capture. Once source capture finishes, verify every source in the actual
  post-processing execution context, create and recheck its controlled copy, and persist
  `source_ready` before releasing device or headset cooperation. Only then tell the user that device
  or headset cooperation is complete.
- Report progress and wall-clock duration separately for `preflight`, `waiting_for_source_capture`,
  `source_capture`, `post_processing`, and `asset_validation`; later report `release_upload`,
  `web_confirmation`, and `submission`. Never attribute aggregate release time to upload or invent
  unmeasured token usage.
- Use `<publish-root>/assets/` as the only local publishing-asset directory. For Unity this is in
  the exported Android repository. Only final validated inputs belong there. Raw user-captured
  sources remain at explicit paths and are never overwritten or deleted; keep intermediates outside
  `assets/`.
- Treat root publishing `assets/` as local-only upload input. Never stage it. This does not apply to
  source-controlled application resources such as `app/src/main/assets/`.
- Require 4-6 entries in `app.detail_images[]`, defaulting to five. Retained `uri:` references count
  toward the selected total; prepare or request the remaining distinct runtime images instead of
  duplicating an existing image.
- Never discover, select, copy, or convert a publishing asset from `.scratch/`, hidden design
  directories, previews, mockups, design evidence, or intermediate outputs; never configure those
  paths in `vibelab.yaml`.
- Treat the application icon as user-controlled and follow the asset guidance's icon decision gate.
  Use a compliant launcher icon unchanged. A machine-invalid source requires either a user-provided
  compliant review file or explicit icon-specific conversion authorization. Never overwrite or
  redesign the source; only decoded JPEG with `.jpg`/`.jpeg` can pass. Block the current candidate; conversion authorization is repair, not a waiver.
- The product view in `app.landscape`, `app.detail_images[]`, `app.videos[].file`, and
  `app.videos[].cover` must originate from the actual running application on a selected online
  emulator or physical device. Final local landscape, detail, video, and cover files are accepted
  only under `assets/` with explicit runtime-origin confirmation; raw sources follow the asset
  guidance and remain outside. Apply the same gates to `other`.

Only when `image_acquisition_mode` is `agent-captured`, launch the application on the selected target
and route missing-image capture to the matching installed platform screenshot provider. If none can validate
the correct mode, report a blocker. Preserve every source, select one view only from a confirmed
stereo or multi-view layout, never synthesize app content, and record source, frame, transformation,
output, and hash. Runtime-media
permission never authorizes icon conversion.

For `platform = spatial`, generate Agent-captured multi-angle detail screenshots as follows:

1. Classify the running content before moving the camera:
   - For a Stage or volumetric experience with one stable focal subject, load the user-level
     general plugin's `capture-camera` Skill. It owns fresh-frame subject grounding, bounded lateral
     and vertical probes, typed camera plans, composition refinement, screenshot validation, and
     camera reset.
   - For a window application, keep the window directly in front of the viewer and use the platform
     screenshot provider to capture distinct meaningful runtime states. Do not create variety by
     showing a planar window edge-on or from behind.
   - For passthrough or mixed-reality content whose physical-camera view would not follow injected
     virtual Pose, do not use target-relative multi-angle capture. Use validated current-view runtime
     screenshots or keep the delegated asset blocked.
2. Capture the approved 4-6 distinct detail images. For Stage or volumetric content, use the
   viewpoints named in the approved plan. When none were specified, use this ordered five-image
   default: prepared front, front-left at 35 degrees, front-right at 35 degrees, elevated front, and
   lowered front. This is a bounded set, not an automatic six-face or 360-degree set. Window
   applications and passthrough or mixed-reality content must instead provide the approved number
   of distinct meaningful runtime states or current-view moments under the classification above.
3. Ground either the named focal subject or "the whole App" from fresh frames according to
   `capture-camera`; never derive the target from the package name or guess world coordinates.
   Keep probe frames, plans, and targeting evidence outside `assets/`. Write accepted source
   screenshots to collision-safe paths under `.vibelab/asset-preparation/`, not directly to final
   publishing paths.
4. Inspect every captured view before conversion. Require the same intended subject, complete
   visible content, readable scale, stable framing, and a material viewpoint or runtime-state
   difference from the other selected images. Follow `capture-camera` refinement and retry rules
   when composition is recoverable. If a requested slot still fails or duplicates another view,
   report that file as missing; do not fill it with a copied, cropped, or near-duplicate image.
5. Reset the camera and verify cleanup after success, cancellation, or failure. Complete the source
   intake gate and persist `source_ready` before ending device cooperation. Then convert only the
   controlled accepted screenshots to distinct `2560 x 1440` files under `<publish-root>/assets/`
   without synthesizing content, and record final runtime provenance outside the checkpoint.

Resolve video in a separate optional question. Use these orchestration-only roles, not
`vibelab.yaml` keys:

- `video_for_stills`: an accepted user- or Agent-captured runtime recording used only to extract
  approved poster or detail frames. Keep it outside `<publish-root>/assets/`; never map it to
  `app.videos[]`.
- `raw_publish_recording`: the accepted source recording for a requested published video,
  session-owned when the Agent captured it. It may include setup, cleanup, or pauses. Keep it outside
  `<publish-root>/assets/`; never map it directly to `app.videos[]`.
- `publish_video`: the validated continuous 30-60 second output derived from an accepted
  `raw_publish_recording`, or the exact accepted user-supplied publish file. Place it under
  `<publish-root>/assets/`. Only `publish_video` may map to `app.videos[].file`.
- `publish_video_cover`: a validated frame that occurs inside the exact corresponding
  `publish_video` segment. Place it under `<publish-root>/assets/`. Only `publish_video_cover` may
  map to `app.videos[].cover`.

- Ask only after the required icon, landscape poster, and 4-6 detail images are confirmed. Recommend
  including at least one video, then offer exactly three choices: the user supplies a raw or
  already-compliant runtime video and the Agent finishes or validates it; Agent captures and
  finishes one 30-60 second runtime-experience video — capturing the raw video can take a long time;
  requires device or headset cooperation, may retry, and uses more model and tool calls; or skip.
  Record `publish_video_acquisition_mode` without changing `image_acquisition_mode`.
- If the user chooses skip, record that decision and set `app.videos` to `[]`. A separately approved
  `video_for_stills` may still produce static assets, but it must not change that skip decision or
  enter `app.videos[]`. If temporary recording was not part of the approved still-capture plan, do
  not infer permission to record it. Also skip publication when a capability check proves that the
  selected device cannot record the required demonstration.
- When `publish_video_acquisition_mode` is `user-captured`, accept either a final runtime video and
  cover or one raw recording that authorizes both. Preserve every source, require a 30-60 second
  final segment, do not launch a device for video, and request missing action coverage.
- When `publish_video_acquisition_mode` is `agent-captured`, execute the scenario and ordered visible
  action sequence from the approved video choice with a target duration of 30-60 seconds. Do not
  seek another confirmation unless that choice must change. Set the recording maximum from the
  approved action sequence plus a bounded setup and cleanup allowance; do not multiply the requested
  demonstration duration without an explained and approved reason. Before changing application
  state, validate the executable selected by `PICO_CLI_FFMPEG`, or `ffmpeg` from `PATH`, with
  `ffmpeg -version`. If unavailable, stop and present only these choices: configure an existing
  executable through `PICO_CLI_FFMPEG`;
  use a verified temporary binary outside the project; approve a persistent platform install
  (`brew install ffmpeg` on macOS or `winget install --id Gyan.FFmpeg --exact` on Windows); provide
  a runtime video and cover; or change the video choice to skip. Never install automatically. A
  persistent install must appear in the approved plan and receive explicit confirmation. Re-run the
  version check before any application action or `record start`; if it still fails, do not record.

  For interactive Spatial, load `spatial-accessibility` and require its inventory, Contract, build,
  and zero-error audits; approve any required source/Contract repair before operation. Use meaningful
  declared actions when available, without invented selectors. Fewer than two declared actions does
  not cancel an approved Agent-captured video. Otherwise record actual demo/attract/autoplay,
  natural progression, an already-reached state, or non-interactive camera motion. Do not edit the
  Contract merely for marketing coverage. Other platforms use their declared interaction workflow;
  passive scenarios must show material progression rather than fabricated actions.

  Start one session-owned recorder before the first action or passive progression.
  After the recorder reports ready, load `pico-app-interaction` and hand off the approved interactive
  Spatial sequence with the same device/package/project, scene evidence and Contract/JEV bindings.
  That Skill owns execution, original receipts/operation IDs, business outcomes and friction decisions.
  Preserve unknown/pending outcomes and do not replay accepted or uncertain effects.
  Resume application actions only as that Skill permits; accepted dispatch does not prove a checkpoint.
  The release flow owns recorder cleanup and media validation.
  Passive scenarios observe genuine progression without application-action delegation.
  Stop the same recording session:

  ```bash
  pico-cli capture record start --session <recording-session-id> --device <id> \
    --out <temporary-recording-path>/raw-publish-recording.mp4 --time <maximum-seconds> \
    --format json
  pico-cli capture record stop --session <recording-session-id> --format json
  ```

  `record start` must report that recording is ready before any action. Always attempt `record stop`
  for the same session after success, action failure, cancellation, or timeout; a failed action or
  stop rejects that recording instead of silently publishing a partial flow. Never substitute the
  blocking `pico-cli capture record --time` form when the approved scenario requires interaction.

  Apply the source intake gate to `raw_publish_recording` and persist `source_ready` before ending
  device cooperation. Inspect the beginning, every planned action result or passive progression
  milestone, and the end. Require at least two materially different meaningful moments. Reject
  recordings with no meaningful change, near-identical idle frames, only timer movement, or
  Contract mismatches. Select one continuous bounded publishing segment lasting 30-60 seconds
  without reordering events or synthesizing application content, then write it as a separate
  `publish_video` under `<publish-root>/assets/`; never overwrite a user-supplied file. Verify the
  final file independently. Capture or extract `publish_video_cover` from a frame inside that exact
  accepted segment and write it under `<publish-root>/assets/`; do not use a frame outside the final
  segment or a design image. Record the source path, selected time range, output paths, and hashes.

- When either role is `agent-captured`, if no emulator or physical device can run the application,
  report a blocker for that role. Never fall back to `.scratch/` or another intermediate source.
- If the selected device can run the application but a checked device capability cannot record the
  required demonstration, report that evidence and skip video publication. Missing FFmpeg, an
  unavailable provider, or a failed recording/action is not proof that the device lacks capability
  and must not silently remove video from the approved plan.
- Clean session-owned intermediate recordings after their derived assets pass validation, unless an
  approved evidence policy requires retention outside the publish root. Never delete or overwrite a
  user-supplied source video. On failure or cancellation, report and clean only Agent-owned temporary
  files; no intermediate file becomes a publishing asset by fallback.

Read the asset-guidance reference, review selected assets against it, then populate `vibelab.yaml`
only from project evidence, user-provided facts, imported remote values, or the approved plan.

Before reporting readiness, derive the exact asset set from `vibelab.yaml` and the approved plan.
Require 4-6 configured detail images, then require every path and command result, exact counts,
dimensions, sizes, and runtime provenance from the selected target or explicit user confirmation.
Review the publishing icon against its authoritative application source and the built/installed app
identity, then apply the icon decision gate in the asset guidance, including the non-overridable
PICO_HOME template-icon comparison; reject exact or visual
near-duplicate images. Do not infer completion from a
glob, subset, or intended output path. Report blockers and only the verified subset. Release `add`
remains the authoritative validation before upload.

### Configure publishing metadata

After `init` or `init --from-app`, collect and generate the keys present in the generated
`vibelab.yaml`, before GitHub publication. Read
[references/publishing-metadata.md](publishing-metadata.md) for the field sources by
path, the precedence and generation rules, and the region-language alignment constraint.

Keep proposed values in caller context until the existing single consolidated approval of metadata and selected assets. Use the already established source/APK, icon and media checks; do not add another review round.
Write every collected or generated value back to the one authoritative `vibelab.yaml` after approval. Do not write AI-generated copy or run a mutating Release command until the user approves the single consolidated review.
The later Release `add` command owns authoritative length, format, asset, Git, and cross-field checks. When `add` fails, present the structured issue and regenerate or edit only the affected field before returning to the review.

### Validate submission quality and the final APK

Read [references/submission-quality.md](submission-quality.md). Parse the final release APK from the selected build-input tree (the approved working tree before the first source commit), require `version.name` to equal its `android:versionName`, and reconcile `build.features` with the APK Manifest mapping.
Before approval, compare proposed metadata with those facts; afterwards verify the authoritative YAML. A missing, stale, ambiguous, or unparseable APK blocks GitHub publication and Release `add`.

Keep subjective copy compliance, repository originality, teammate identity, and AI-model truthfulness outside this automated gate. Present generated metadata, parsed APK facts, selected feature tags, and media together for user review without claiming that the Agent replaces VibeLab manual review.

### Validate region-language alignment

Use the top-level `region` from the catalog query and apply the
[required language by region](publishing-metadata.md#required-language-by-region).

Require the application's default or primary user-facing runtime UI and all publishing copy written
to `vibelab.yaml` to use that language. For a role set to `agent-captured`, inspect the running
application on its selected target. For a role set to `user-captured`, require explicit user
confirmation and matching runtime-media evidence; a mixed choice does not authorize extra capture.
A language switcher is acceptable only when the mapped language is the default or primary.

Unknown or mismatched application language blocks GitHub publication and Release `add`. Do not
translate metadata alone to mask a runtime mismatch. Localize the application, or switch to the
intended region through `pico-cli setup --region`, then repeat runtime and publishing-copy
validation.
