---
name: pico-project-icon
description: >-
  Prepare launcher image layers and generate local icon/SDF resources with
  pico-cli project icon create across Spatial SDK, Unity Android exports and
  other Android projects. Use when integrating prepared layers, repairing icon
  resources, or preparing artwork without an assigned project design owner.
  NOT for Spatial launcher visual design or review covered by project design
  guidance; follow that guidance. For generic CLI syntax use pico-cli; for
  publishing media use release-to-vibelab.
license: 'Apache-2.0'
---

# PICO Project Icon

For bundled Python scripts, load `pico-env-doctor` and follow its Python script readiness
section before the first invocation. Use verified system or managed uv Python, preserving this
Skill's installation/network policy, pinned dependencies and any prepared interpreter.

Own the layered application-icon subtask across project frameworks. Return
artwork, integration evidence and unresolved checks to the current caller.
The shared command does not require `platform == "spatial"` or a Spatial plugin.
Loading this Skill does not start a Workflow Run or configure a project platform.

## When to Use

- Generate or replace launcher, Dock or app-library resources from prepared artwork.
- Prepare actual background/foreground images for a layered application icon.
- Integrate image layers and local SDF resources with `pico-cli project icon create`.
- Repair icon resource arrays, Manifest integration or layer composition.
- Perform this subtask for Spatial SDK, Unity or another application framework.

## When NOT to Use

- General CLI syntax or help discovery without artwork/integration work: use
  `pico-cli`.
- VibeLab review-icon conversion, upload or other publishing media: use
  `release-to-vibelab`; application artwork remains authoritative.
- In-app button/vector icons, a complete application design, or native engine
  icon settings without layered-resource work: keep the task with the current
  platform's design/implementation guidance. Use `pico-project-setup` only when
  that project needs its platform guidance configured.

## Ownership

Follow the project's existing design owner for launcher visual design and review;
reuse its delivered layers here for resource generation and integration. When no
design owner is assigned, the current application Agent may prepare artwork directly.
Within an existing managed assignment, preserve its writers: the asset producer
delivers ordered images and preparation evidence; the application writer owns
resource and Manifest integration. Do not launch a competing producer or a new
app workflow merely to use this Skill.

An artwork-only assignment returns prepared layers without modifying application
resources, building an application or starting a device. Shared icon tooling
does not transfer the caller's whole application task to this Skill.

## Workflow

### 1. Resolve the task and actual integration target

Use the user's supplied project, current caller facts and project-local guidance.
Preserve an existing application identity unless replacement/redesign is within
the requested scope. Reuse suitable supplied or accepted project artwork.
Proceed with authorized icon changes; ask only for a missing identity, target or
source decision that prevents useful work.

Artwork preparation works independently of the project's framework. For command
integration, the current CLI requires a Gradle root with `settings.gradle(.kts)`
and a target module inside it. Identify the actual Android application module
and its `src/main/AndroidManifest.xml`; do not assume `:app`. Do not reject a
valid target merely because project detection reports Unity or another platform.

For Unity, distinguish the source project from its Android Gradle export. Use
the existing exported Gradle root and its verified application module, such as
`:launcher` when that is the actual module. A Unity root containing `Assets/`
and `ProjectSettings/` alone does not satisfy the command's Gradle input contract.
If no usable integration target exists, continue available artwork preparation
and return the missing target to the application caller. Do not change the saved
platform or configure it as Spatial to bypass that requirement.

Apply `pico-env-doctor` freshness guidance before environment-dependent command
execution and reuse a valid session result. Help discovery and static artwork
or source inspection do not require a fresh full environment check.

### 2. Prepare actual image layers

The command uses local resource/SDF generation. It consumes the supplied image
layers; it does not segment a flat picture into objects.

- **Existing layers:** inspect and reuse their real order, alignment and alpha.
- **One flat image:** use available image-editing or segmentation capabilities
  to prepare actual background and foreground layers while preserving accepted
  artwork. If separation cannot be performed, return the missing capability or
  inputs. Do not label duplicate/full-image copies as separated layers.
- **No source artwork:** prepare the icon within the authorized design scope,
  using available native image generation, image editing or suitable local
  artwork methods. Inspect the results; a prompt does not prove usable layers.

For a requested depth effect, prepare at least two visually meaningful layers.
The command also accepts one image; describe that result as one layer, without
claiming foreground/background separation. Use more layers when the artwork
needs them; do not impose an arbitrary maximum or add layers solely for count.

Prefer a shared `1024 x 1024` canvas and coordinate system. Keep foreground
subjects aligned with transparent pixels outside them. Review isolated layers
and the background-to-foreground composite for identity, alignment, clipping,
halos and unwanted opaque rectangles. A painted checkerboard is not alpha
transparency. Check square/circular previews when those crops are part of the
requested launcher appearance.

Prepare decodable PNG files before integration. `pico-cli project icon create` copies layer
bytes into `.png` resources, scales SDFs to a square, and merges the fallback at
the first layer's dimensions; inconsistent canvases can misalign the result.
This is preparation guidance, not a CLI input-size limit. Rasterize SVG or
adaptive-XML artwork with an available tool before supplying images; pico-cli
provides no adaptive extraction method.

Keep original sources and prepared images at separate controlled paths. Return
absolute paths in background-to-foreground order, canvas/alpha checks,
source/preparation method and a composite preview through the caller's existing
handoff. Do not invent a Workflow receipt or new asset schema.

### Input Alpha preflight

Before calling the generation command, run the bundled
[quality checker](scripts/check_icon_quality.py). Resolve the installed Skill
directory through the Host catalog. Use Python 3.11+ with Pillow; the Skill's
[requirements.txt](requirements.txt) pins the tested dependency. Reuse a verified
prepared interpreter with these dependencies when available: replace the uv
prefix through `python` in the examples below with that interpreter's quoted
absolute path. Verify its Python version and `from PIL import Image, ImageChops,
ImageFilter` before use; an interpreter version probe alone is insufficient.

Otherwise, when installation is allowed, use the resolved uv executable with
`--with-requirements` as shown below. `--no-project` avoids modifying the
application's Python environment; `--managed-python --python 3.11` avoids
unverified system/Windows Store aliases. Keep the same dependency and interpreter
selection for input and output checks. Do not install into global Python.

Preserve the caller's restrictions for dependency preparation and every uv
invocation: add `--offline` for offline work and `--no-python-downloads` when
Python downloads are forbidden. If installation is denied, use an already
prepared environment; do not create a venv or use `--with-requirements` to install
packages. If the permitted interpreter or dependencies are unavailable, retain
the concrete error, mark quality checks unexecuted, and stop generation or
build/delivery at the affected stage. Missing Pillow is a prerequisite failure.

```bash
uv run --no-project --managed-python --python 3.11 \
  --with-requirements "<installed-pico-project-icon-skill>/requirements.txt" \
  python "<installed-pico-project-icon-skill>/scripts/check_icon_quality.py" inputs \
  --image "<absolute-background.png>" \
  --image "<absolute-foreground.png>" \
  --output "<absolute-input-report.json>"
```

The report records transparent/visible ratios, alpha extrema, corner pixels and
visible bounds for every image. For multiple inputs, index 0 is background and
later inputs are foreground layers. A foreground needs both visible pixels and
real transparent pixels; fully transparent placeholders and fully opaque
foregrounds fail. An opaque background alone is valid, and single-image mode
does not require transparency. `hasAlpha: yes` or RGBA encoding is insufficient.
QuickLook thumbnails can flatten SVG transparency; use a rasterizer that
preserves alpha and run the same preflight on its actual PNG output.

`FAIL` (exit 1), `MISSING_PILLOW`, or an unexecuted input check stops generation
until the inputs or prerequisites are repaired. `REVIEW` (exit 2)
requires inspection and a recorded disposition, such as aligned canvas evidence
or corrected exports. `PASS` (exit 0) completes automated checks, not visual
design acceptance. Never infer readiness from the exit code without reading the
report. Recheck after changing any source image.

### 3. Generate and integrate resources

The application writer checks current help when the command is not yet known:

```bash
pico-cli project icon create --help
```

Invoke it with explicit inputs:

```bash
pico-cli project icon create \
  --dir "<absolute-gradle-project-root>" \
  --target-module :app \
  --image "<absolute-background.png>" \
  --image "<absolute-foreground.png>" \
  --format json
```

`:app` is an example; use the verified application module. Add repeated `--image`
arguments in background-to-foreground order. Use quoted absolute image paths:
relative images resolve from the caller's working directory, independently of
`--dir`. `--type split` is optional and is the only supported type.

For non-interactive icon generation in Agent sandboxes that restrict desktop
graphics services, or environments without desktop graphics services, explicitly
enable JVM headless mode for this invocation. Headless image processing still
supports PNG decoding, Graphics2D and SDF generation; it is independent of CLI
text prompts. A filesystem restriction alone does not establish which graphics
service is available or blocked.

In a POSIX shell, preserve existing JVM options and append the property:

```bash
JAVA_TOOL_OPTIONS="${JAVA_TOOL_OPTIONS:+$JAVA_TOOL_OPTIONS }-Djava.awt.headless=true" \
pico-cli project icon create \
  --dir "<absolute-gradle-project-root>" \
  --target-module :app \
  --image "<absolute-background.png>" \
  --image "<absolute-foreground.png>" \
  --format json
```

Set the environment only for the command process; do not change global Java
configuration. On Windows, use the Host's per-process environment support or
save/restore `JAVA_TOOL_OPTIONS` around the invocation in PowerShell. Preserve
existing proxy, trust-store, agent and memory options. Apply the same explicit
module, absolute image paths and result checks as the ordinary invocation.

Do not pass `--method`, `--channel` or arguments after `--`. Use `pico-cli project icon create` for generation; do not switch to AI/adaptive
methods. The method is fixed to local. Image preparation is a separate capability choice. Local image
processing does not promise that runtime provisioning is offline.

The command replaces generated icon resources and updates the target module's
Manifest. Preserve unrelated changes and the prepared sources. In an exported
build, preserve source artwork and report that re-export can replace generated
changes. Coordinate any requested persistent export integration with the existing
application writer; this command does not update native engine icon settings.

Read the single JSON result on stdout; progress is on stderr. Inspect `tool_name`,
`tool_status`, `data` and `errors`, alongside the process outcome:

- `SUCCESS`: verify resources and references before reporting integration.
- `PARTIAL`: inspect `data.warnings` and `errors`, repair the relevant cause and
  repeat affected checks. Missing required fallback/Manifest changes prevent a
  complete integration claim.
- `FAILED`, cancellation or interruption: retain diagnostics and inspect actual
  files. Writes can be partial; file existence does not establish completion.

When failure reports `exit code unknown`, inspect the available process signal
and operating-system crash report before assuming an image or path defect. On
macOS, match a `java*.ips` report to this invocation's process ID and time window.
Require both `SIGABRT` and AWT/AppKit application-registration frames, such as
`JRSAppKitAWT`, `NSApplicationAWT` or `_RegisterApplication`; an unrelated old
report, `SIGABRT` alone or a generic `NSApplication` frame is insufficient.
When that match identifies graphics initialization and headless was not set,
inspect partial outputs and directly retry once with the scoped headless
invocation above, preserving the same verified inputs and module.
If it still fails, preserve the new diagnostics and return the actual blocker;
do not repeatedly move unchanged inputs or label the SDF algorithm faulty
without evidence.

### 4. Verify the assigned result

Compare `data.projectPath`, `data.targetModule`, `data.type == "split"`,
`data.method == "local"` and `data.resourcesPath` with the intended target.
For the command's current Android resource integration, verify:

- `src/main/res/drawable/icon_3d_layer_<index>.png` and
  `icon_3d_sdf_<index>.png` exist and decode for each input.
- `src/main/res/values/drawables_3d.xml` contains `icon_3d_list` and
  `icon_sdf_list` with the expected count and resolvable references.
- Layer index 0 is the first input. The command reverses both XML arrays; check
  corresponding layer/SDF pairs and do not reverse them again by hand.
- `src/main/res/mipmap-xxxhdpi/ic_spatial_launcher.png` exists, decodes and
  matches the expected composite. Its resource name is command-defined and does
  not restrict the application framework.
- The effective application Manifest references `icon.3d.list`, `icon.sdf.list`,
  `android:icon` and `android:roundIcon` through the generated arrays/fallback.
  Include relevant flavor/source-set or engine-generated overrides.

Run output quality checks with one SDF for each image in input-index order,
independently of the reversed XML arrays:

```bash
uv run --no-project --managed-python --python 3.11 \
  --with-requirements "<installed-pico-project-icon-skill>/requirements.txt" \
  python "<installed-pico-project-icon-skill>/scripts/check_icon_quality.py" outputs \
  --image "<absolute-background.png>" \
  --image "<absolute-foreground.png>" \
  --sdf "<absolute-layer-0-sdf.png>" \
  --sdf "<absolute-layer-1-sdf.png>" \
  --fallback "<absolute-ic-spatial-launcher.png>" \
  --output "<absolute-output-report.json>"
```

The checker records file/decoded-alpha hashes, coverage, source/SDF bounds and
fallback composite differences. Empty SDFs from visible sources, solid-square
SDFs from shaped inputs, or identical SDF pixels for materially different
normalized silhouettes fail. Different colors with the same silhouette may
produce identical SDFs; hash equality alone is not a defect. Opaque backgrounds
may legitimately produce solid SDFs.

Coverage and compositing use conservative heuristics: the generation command's
1024-square fit and alpha ceiling 200, a two-pixel edge margin, and 5% material
drift. These are review tolerances, not SDK limits or pixel-exact distance-field
validation. Review flagged overlays/composites and each layer's visible
contribution; record intentional differences rather than hiding warnings.
When the command's image/SDF encoding changes, revisit this checker and its tests.

Output checks run after the command has written resources. A failed check stops
further build/delivery and retains the candidate files and diagnostics; it does
not promise rollback or prevent the first write. Require output `PASS`, or an
evidenced disposition of `REVIEW`, before continuing. `pico-cli project icon create`
generates icon resources and updates the target module's Manifest. Its `SUCCESS`
result reports successful command completion with no reported warnings; it does
not certify foreground alpha or visual quality. Run this Skill's input alpha
and output quality checks separately before accepting the artwork. Recheck the
affected outputs after repairs.

For an application implementation assignment, use the verified build target
and wrapper (`./gradlew :app:assembleDebug` on macOS, or
`gradlew.bat :app:assembleDebug` on Windows, when applicable). Keep engine-specific
build/export work with the application caller. Inspect effective APK resources
and Manifest when merging or overrides affect integration.

For an assigned device-visible result, use `pico-emulator-usage` for installation
and launcher access, and `pico-cli-screenshot` for supported evidence. Inspect
the installed app-library/Dock icon; an in-app screenshot does not verify it.
If the target cannot expose depth/parallax, report that effect as unverified.

## Verification

- Artwork-only: ordered PNG layers and a reviewed composite exist; source identity,
  alignment, actual Alpha preflight and any review dispositions are recorded.
- Resource integration: the result and target match; required layers, SDFs,
  arrays, fallback, output quality and effective Manifest references have been checked.
- Application delivery: the owning build passes and packaged references resolve;
  exported-build changes are distinguished from persistent source configuration.
- Device-visible delivery: evidence shows the installed candidate's launcher icon;
  depth/parallax is verified only when the observation demonstrates it.

Return input order, source/output paths, command result, applicable build/launcher
evidence and remaining gaps to the actual caller. Report verified stages separately;
a resource-generation receipt alone does not prove visual depth.
