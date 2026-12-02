# Application icon readiness for direct publication

Complete this subtask after resolving the actual publish root and before final APK/media review,
GitHub source publication and Release `add`. A Unity source project needs its verified Android
Gradle export first. An export's first APK becomes provisional when later resource repair changes
its inputs. The calling Agent owns preparation, source repair, rebuild and validation.

## Keep the three icon decisions separate

| Requirement                    | Owner and action                                                                                                                                                                                 | Completion evidence                                                                          |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------- |
| Application-specific artwork   | The caller applies the [template-icon decision gate](vibelab-asset-guidelines.md#icon-decision-gate); a template match requires the user to choose supplied artwork or authorized Agent creation | Actual Manifest-referenced launcher/round-icon content differs from every installed template |
| Layer/SDF resource integration | Load [`pico-project-icon`](../../pico-project-icon/SKILL.md), restricted to accepted artwork and approved application resources                                                                  | Its input/output checks, paired arrays, fallback and packaged references pass                |
| VibeLab upload icon            | The caller applies the JPEG and conversion-authorization rules in [publishing metadata](publishing-metadata.md)                                                                                  | The separate upload file decodes as JPEG and passes dimensions, size and identity checks     |

Check the authoritative launcher/round-icon content before generating resources or converting the
upload icon. Follow aliases and applicable source-set overrides; a convenient unused PNG is not
the application's icon. Missing resolvable evidence blocks acceptance. A template match cannot be
waived by SDF generation, JPEG conversion or rejection-risk acceptance. Resolve the explicit artwork choice below; an icon subtask never generates replacement artwork by default.

## Template artwork choice

When actual template content is identified, pause before Release `add`/`commit` and ask exactly
whether the user provides an application-specific icon or authorizes the Agent to create it.
Keep this decision independent from runtime-image/video acquisition; neither mode selects artwork.
Do not choose Agent creation by default or infer an answer from elapsed time.

Before presenting the two choices, explain in the user's language that the current application
uses a PICO template icon and must replace it with application-specific artwork representing this
app before publication. State that format conversion or SDF generation alone does not replace the
artwork. Include this explanation in the artwork-choice question itself, not only in a separate
status message; do not ask a generic "Which icon method?" question without the reason.

Example wording to translate into the user's language:

> The current application uses a PICO template icon. Before publication, replace it with an
> application-specific icon that represents this app. Format conversion or SDF generation alone
> does not replace the artwork. Choose to provide your icon or authorize me to create one.

Use this explanation only after a confirmed template match. When resource resolution or template
comparison is unverified, report the missing evidence instead of claiming that the icon is a
template.

- **User-provided:** accept the user's intended application artwork, preserve the source and continue
  resource/format checks. A needed JPEG conversion follows the separate explicit permission gate.
- **Agent-created:** route the icon subtask to `pico-project-icon` with explicit creation authorization,
  the existing application identity/style, ordered PNG layers, resource/Manifest scope and separate
  JPEG publishing-file preparation. Follow its available artwork methods. Inspect the composite and
  present it in the consolidated pre-add review; publishing still requires approval of the new art.

The choice can cover creation, resource integration and JPEG preparation when those operations were
stated in the option. Reuse that authorization; ask only about missing identity/style/target inputs
or a genuinely new scope. Preserve original files, use separate controlled outputs and rebuild the
actual application. Merely re-encoding a template or adding SDF declarations does not replace its
artwork. Missing tools keep the selected subtask pending; do not silently change the user's choice.

## Route layer/SDF preparation to its owner

Use `pico-project-icon` for the resource subtask in the current session. Pass the verified Gradle
root, actual application module, accepted artwork and permitted resource/Manifest scope. The
shared command supports Spatial, Unity Android exports and other Android Gradle projects without
changing the saved platform or configuring a Spatial plugin. For UE, Godot or a custom stack,
follow the project's maintained Android export/build instructions. A missing usable resource target
returns to platform preparation; it is not permission to skip readiness or invent an exporter.

Reuse existing real PNG layers. For a flat accepted icon, follow the owner's preparation guidance
while preserving its composition and identity. Do not pass duplicate full-image copies as separated
layers. Single-image mode is valid; report it as one layer. A requested depth effect needs meaningful
layer separation. Missing source/target decisions return to the caller before resource writes.

The owner resolves its installed Skill directory and uses its existing script:

```text
<pico-project-icon-skill>/scripts/check_icon_quality.py inputs ...
pico-cli project icon create --dir <gradle-root> --target-module <application-module> --image <layer.png> ... --format json
<pico-project-icon-skill>/scripts/check_icon_quality.py outputs ...
```

Read that Skill for complete arguments, image order, scoped headless JVM options and checker
interpretation. Its checker needs Python 3.11+ and Pillow from its `requirements.txt`; the Unity
exporter separately supports Python 3.9+. Reuse or prepare a local environment within existing
installation/network authorization. Missing prerequisites stop this subtask; never silently skip
checks or install into global Python. Input `FAIL` stops generation. Output `FAIL` stops further
build/publication. `REVIEW` needs actual inspection and a recorded disposition. Command success or
file existence alone does not approve the result.

Preserve user originals at their exact paths. If the generator's fixed output names would overwrite
an original, generate in a controlled application-module copy under `.vibelab/asset-preparation/`
and integrate only approved new resources. Use a distinct reviewed launcher fallback and adjust its
references when necessary. Inspect partial writes before retrying; temporary overwrite followed by
restoration does not establish preservation. Resource integration alone does not authorize new artwork,
publishing-JPEG conversion, SDK replacement, keystore mutation or unrelated source changes.

## Rebuild and inspect the delivered APK

The effective application Manifest must declare distinct `icon.3d.list` and `icon.sdf.list` resource
arrays. They must be nonempty, equally sized and reference matching decodable layer/SDF PNGs.
Preserve the SDK's foreground-to-background array order; the generator reverses both arrays
together. Inspect each effective pair under the same configuration. Ordinary raster bytes do not
stand in for an SDF. Apply the owner's output checks; opaque backgrounds and equal silhouettes may
legitimately produce solid or equal SDFs. The generated fallback must preserve the accepted artwork.

After resource or Manifest changes, return to source-build readiness and rebuild the release
APK from the changed publish root. For a processed Unity export, follow its independent
build-copy procedure with the verified Unity Gradle launcher/module. Pass the clean target and
external APK/log to bundled validation, preserving the publication source tree. Resource-only repair
does not require repeating IL2CPP export; a change covered by the Unity rebuild triggers does.
After a necessary full export, recheck/reapply approved icon integration because export replaces
generated resources. Never accept the earlier export APK as evidence for changed resources.

Follow [submission quality](submission-quality.md) for final Manifest inspection. Inspect packaged
resource IDs, arrays, aliases and PNG configurations with the selected Android SDK's tools:

```bash
aapt2 dump resources <release.apk>
```

Read the arrays and referenced PNGs from that actual APK, including release/flavor and qualified
overrides. A valid `src/main` definition cannot approve an empty or invalid delivered override.
Read-only extraction belongs in ignored controlled verification state, without modifying the APK
or originals. Missing tools, unresolved references or configurations that cannot be inspected leave
readiness unverified and block publishing; record the concrete missing evidence instead of treating
source inspection as a pass.

Recheck template identity, package/version/features and affected publishing assets against the new
candidate. Reuse verified unchanged runtime sources; a user-captured role returns missing/changed
coverage to the user without device access. Record resource, APK and upload-icon evidence separately.
PNG/SDF checks do not establish pixel-exact mathematical distance or device-visible launcher depth.
An optional launcher observation follows existing device authorization and does not broaden the
runtime-media acquisition choices.
