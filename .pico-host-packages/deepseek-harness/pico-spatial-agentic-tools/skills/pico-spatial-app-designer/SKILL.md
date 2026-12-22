---
name: pico-spatial-app-designer
description: >-
  Turn user requirements into a reviewed PICO spatial app design, or consult
  design guidelines and examples for spatial layouts, containers, component
  usage and composition, custom content, and 2D/3D scenes. Use for design
  revisions, design review, Figma extraction, and standalone launcher artwork.
  NOT for developing an app or feature from requirements — use spatial-app-dev-workflow.
  For native implementation of an existing design or SpatialUI SDK code questions,
  use spatial-design-to-app. For project scaffolding, use spatial-app-onboarding.
license: 'Apache-2.0'
---

# PICO Spatial App Designer

For bundled Python scripts, load `pico-env-doctor` and follow its Python script readiness
section before the first invocation. Use verified system or managed uv Python, preserving this
Skill's installation/network policy, pinned dependencies and any prepared interpreter.

Use the user's task and available sources to choose design knowledge, necessary work and useful artifacts. Combine text, documents, screenshots, Figma and existing designs as needed. Existing design decisions constrain the work; a reference method does not authorize redesigning them.

## When to Use

- Generating, designing, reviewing or changing application launcher icons, including icon-only requests
- Designing a PICO spatial app from requirements or partial design materials
- Adding to, reviewing or repairing an existing design while preserving its established style
- Extracting or interpreting Figma designs, including combined input sources
- Looking up spatial design, component, layout and resource knowledge
- Creating or updating runnable 2D Preview and its generated region index

## When NOT to Use

- Kotlin/Compose implementation or implementation knowledge — use `spatial-design-to-app`.
- Project creation — use `spatial-app-onboarding`.
- Device installation, launch or runtime diagnosis — use `pico-emulator-usage`.

## Process

For app/scene design that materially changes concurrent load, resource residency
or scene complexity (such as a new app/3D scene or adding 3D assets, effects, or
runtime lights), follow [Kotlin Performance Profile](../spatial-sdk-guideline/reference/kotlin-performance-profile.md)
within the current design Plan.
Reuse/update `<project-root>/docs/performance/app-budget.md` (with its
project `AGENTS.md` recovery rule when writable; with no writable app root, hand
off complete content as unsaved without creating a scaffold), label design
estimates separately from device evidence, and return constraints to the current
design or development owner. Standalone icons, small/local UI tweaks (e.g., a
single control or AttachmentPanel edit), and focused knowledge lookups skip this
budget branch.

Use the [complete design method](references/complete-design.md) to develop a complete app design or consult individual guides and examples for the task at hand. For example, when adding a small AttachmentPanel to an existing 3D scene, reuse the project's visual and interaction conventions and consult the relevant component examples while implementing the change directly. Focused knowledge lookups and small/local direct edits do not require a separate Preview or design package. A complete new or redesigned UI app follows the complete design method and [Results](#results), even when developed directly.

For the Designer role in the managed Spatial App Development Workflow, follow [Managed Dev Designer](references/complete-design.md#managed-dev-designer).

Determine what the user wants changed and what the available materials already establish. Reuse established content, brand style, layouts, assets and interactions. A local change should update the affected regions and dependencies, without reopening unrelated container, navigation or visual decisions. This does not require a separate checklist artifact or routine user confirmation.

Distinguish source facts, assumptions and new design decisions. Honor explicit source/revision priorities, keep compatible facts together, and resolve conflicts that affect the result. Ask only when a critical ambiguity prevents a reasonable decision. Spatial adaptation does not by itself authorize replacing the application's visual identity.

For missing decisions, first look for an established pattern in the existing design, then consult the relevant knowledge below. New content should use the existing component language, typography, colors, spacing and interaction conventions where applicable. Preserve supplied artwork and icons; when an icon is missing, follow the current icon guide to search existing resources before drawing.

Honor the requested style and adapt the affected surfaces to relevant Figma designs, brand guidance, existing UI or the surrounding scene. When no style is established, the task and its content can supply a coherent direction. Use SpatialUI defaults when the user requests a system look or the available evidence offers little visual direction. Follow [Backgrounds and colors](design/design-reference/general-rules.md#backgrounds-and-colors) for composition, semantic roles and named application colors.

Before composing or revising a design, read the [design counterexamples](design/counterexamples.md) index and applicable cases. Use their corrections during generation and their review evidence when inspecting Preview. Apply the recorded source conditions; an agent-generated draft does not establish a user-accepted exception.

Keep the application's 2D pages/panels and 3D content in one visual direction. When an established 3D style exists, derive new 2D styling from it; when an established 2D style exists, use it to guide new 3D content. When both are new, establish their shared palette, shape language, material character and level of detail/stylization together. Honor explicit user and source/revision priorities, resolving conflicting references rather than silently falling back to SpatialUI defaults. Record the shared direction and relevant visual references in the existing design entry. Preserve readable controls and native interaction semantics; coherence does not require turning every control into a textured 3D object.

Read Figma acquisition and interpretation rules when Figma is involved. Other source combinations need no fixed input mode or separate mixed-input procedure. For knowledge questions, read and answer directly. For design changes, choose only the work needed to express and review the requested result.

Use the relevant sections of the [complete design method](references/complete-design.md). Preserve existing brand/style guidance and accepted designs without imposing the reference appearance. Reuse settled decisions for local edits.

## Read the relevant materials

For Plan or direct design authoring, start with [Design reference](design/design-reference/README.md). It is the navigation entry for general rules, components, visual resources, runtime guidance and examples. Select the material needed for the current work.

When component guidance is needed, read one or two related components' README and Preview at a time, using both as references for how to use and compose them. Do not concatenate many component documents and Preview files into one read. If output is truncated, read smaller sections to recover the missing material. Reuse already-read material that still applies.

| Need                                               | Material                                                                                                         |
| -------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Figma tools, source extraction and interpretation  | [Figma reference](figma/README.md), [extraction](figma/extraction.md), [interpretation](figma/interpretation.md) |
| Content form and container knowledge               | [Container selection](design/container-selection.md)                                                             |
| Window/model dimensions and spatial units          | [Sizing decisions and container/model guides](design/sizing-decision-workflow.md)                                |
| Page and spatial relationships                     | [2D layout](design/layout-2d.md), [mixed layout](design/layout-mixed.md), [Stage layout](design/layout-stage.md) |
| Components, colors, typography and examples        | [Design reference](design/design-reference/README.md)                                                            |
| Icon reuse, selection and drawing                  | [Icon guide](design/design-reference/assets/icons/README.md)                                                     |
| Establishing a complete design                     | [Complete design method](references/complete-design.md)                                                          |
| Reviewing 2D, 3D or mixed design materials         | [Preview review](design/preview-review.md)                                                                       |
| Recognizing and avoiding recurring design mistakes | [Design counterexamples](design/counterexamples.md)                                                              |
| Hand off an authored Preview                       | [Preview region handoff](references/preview-region-handoff.md)                                                   |

## Applying design knowledge

Use general knowledge such as clear content ownership, unambiguous spacing, readable content and usable resource references wherever relevant. The library also contains conventions specific to its Spatial components, system window materials and Preview method. Apply those conventions within their stated context; do not turn them into universal appearance requirements for every source design.

The user's requested changes define the scope. Existing decisions outside that scope remain constraints. Recommendations, example appearances and default values fill gaps; they do not override explicit design requirements. In particular, transparent page backgrounds over system material and standard component typography do not authorize removing an established brand background or substituting default fonts.

When selecting a standard component, respect its actual supported capabilities. If a platform or representation limit conflicts with the design, identify the specific conflict and the least disruptive suitable adaptation. Do not silently restyle the whole application or flatten live content into artwork to conceal a limitation. Keep source facts and newly chosen adaptations distinguishable.

## Application visual resources

For actual design delivery, include the project-local files for application icons, SVGs and images used by Preview. Author new project deliveries directly in `design/`. Keep the reviewed Preview, generated region index, functional notes and their dependencies together. Use `assets/` for artwork, `runtime/` for the matching Preview dependencies and `screenshots/` for the referenced key-state views within the delivery. Follow an established project delivery directory when one is supplied. An inline SVG or a catalog icon rendered inside the shared Preview runtime still needs its corresponding standalone file; use the [Icon guide](design/design-reference/assets/icons/README.md) to resolve the exact selected catalog artwork. Deliver only the resources actually used, including relevant dynamic/hidden states. Native component-internal glyphs, such as a switch knob or built-in checkmark, do not require separate artwork delivery.

Record each resource's page/component or state of use and actual file path, with dimensions/tint when needed to preserve its appearance.

## Application launcher identity

For standalone launcher artwork, read [Application icon](design/design-reference/app-icon.md) before choosing references, drawing or requesting generated images. Follow its composition, material, layering, export and verification guidance, including the unified P3 references, color-managed output and antialiased circular contour. Deliver only the requested icon materials; no app scaffold or pages are needed. For multiple apps, use separate artwork folders with the guide's layer filenames. After export, run its file checker for each target, review the artwork under the existing design-review procedure below, and report pending checks.

For a new application design or a requested launcher-identity change, read [Application icon](design/design-reference/app-icon.md) and complete its artwork delivery. Reuse suitable supplied brand artwork when available. A scaffold's default launcher icon does not establish an accepted application identity. Page symbols and IconButton artwork do not fulfill this requirement.

Deliver the actual background/foreground layer files, a viewed composite preview and the background-to-foreground order through the existing design entry. Record the files and order in the design notes. Deliver the generated region index for any 2D pages. Do not replace the artwork with an optional suggestion or defer its design to the implementation planner/Builder. If artwork creation or inspection is unavailable, name the missing deliverable and retain it as incomplete.

Reuse the existing launcher for unrelated changes to an established app. Pure Figma extraction, reference organization and knowledge lookup do not require new launcher artwork. Design supplies the images; implementation generates SDFs and Android resources and connects the launcher using the existing App reference.

## Compose Preview from component knowledge

Build each window Preview at its selected default size only. Record size bounds, resize mode, viewing-distance scale and necessary content adaptation in the existing design notes or `data-design-note` on the window. These are native implementation requirements, not a request for additional Preview sizes or evidence of verified resize behavior.

SVG sketches and concept images can explore complex layouts, content hierarchy and visual direction before Preview. They are optional references, not verified component specifications. Do not treat an AI-generated drawing's details as approved requirements merely because they already exist.

Before creating or changing Preview, use the selected components' README and Preview together to understand their use and composition. View the relevant examples and consult their markup as needed; try an interaction when necessary to understand the usage. Component defaults and internal layout remain component-owned. Use the shared component runtime and the [Plan authoring guidance](references/complete-design.md#3-plan).

Use existing SUI capabilities before choosing a custom implementation. Select components by the actual requirement and supported configuration, slots and compositions. A region without a single matching component can still contain standard controls:

| Situation                                            | Implementation                                                                      |
| ---------------------------------------------------- | ----------------------------------------------------------------------------------- |
| An existing SUI component meets the requirement      | Use its corresponding `sui-*` component and supported settings.                     |
| Several components can meet the requirement together | Organize them with HTML/CSS layout and compose SUI components.                      |
| Standard components cover part of a region           | Use SUI for those parts and custom HTML/CSS for the rest.                           |
| Existing components are unsuitable                   | Use custom HTML/CSS and identify the specific capability or source-design conflict. |

Retain useful custom layouts and supported brand styling. Do not redraw standard controls first and then use that draft's appearance as the reason to avoid SUI; apply [CE-010](design/counterexamples.md#ce-010-redrawing-controls-before-component-selection) during component selection. Correct provisional sketch details that conflict with documented composition rules, such as Subwindow close placement, rather than recreating the error. Identify custom compositions without claiming they are standard components. Preserve explicit user requirements and established design constraints; explain specific capability conflicts and choose a suitable supported approach.

## Results

Use the following guidance when preparing a design deliverable for review or handoff. For authored 2D design, use the [Preview region handoff](references/preview-region-handoff.md) after reviewing the current Preview and functional notes.

| Work                                          | Required result                                                                                                                                                                                                                       |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Create or redesign 2D pages or panels         | Runnable component-based Preview covering all delivered pages, actual content, custom subregions and key states/interactions in scope, its generated region index, and supplementary functional notes.                                |
| Locally change an existing 2D design          | Update the affected Preview and generated region index, including dependent states; reuse settled decisions and still-valid evidence.                                                                                                 |
| Design 3D appearance or a scene               | Provide viewable image references/previews expressing the intended appearance, with necessary spatial and behavior explanations. Reuse adequate existing images; generate new concept images when the intended appearance is missing. |
| Include 2D pages or panels in a 3D experience | Also provide their component-based Preview and generated region index, optionally as separate pages, and identify their owner, placement and follow behavior in the overall design.                                                   |

For Figma extraction, reference organization or knowledge questions, return the requested source information, resources or grounded answer.

A Web/SVG placeholder can illustrate a 3D region's layout or simulated interaction; link its appearance images and identify the simplifications. It does not establish the final model's appearance, geometry or native behavior. Follow [3D Preview guidance](design/design-reference/3d-preview.md) for scene notes when authoring these representations. Concept images and placeholders are design evidence, not delivered production assets. If a required representation cannot be produced or inspected with available tools, preserve partial work and identify the missing evidence rather than claiming the design is complete.

Generate the index for every authored Preview using the shared handoff procedure. Link actual resources, regions, hidden destinations, and key actions. Verify the index against the final Preview and notes after changing any input.

Hand off one usable reading entry linking the current Preview/index pairs, covered pages/states, appearance images, useful diagrams, assets and relevant design decisions. Identify matching revisions and shared resources without imposing new filenames or a second manifest. Update retained sketches to agree with corrected component details, or clearly label their limited/superseded reference scope so downstream work does not reintroduce errors. Report sources, actual review results and unresolved limitations. Local changes need not regenerate unrelated artifacts.

## Verification

Check the work and artifacts actually produced. For local changes, review the affected regions and states against the request and the existing design. Confirm that source content and style outside the requested changes remain preserved.

When preparing a design deliverable, launch an independent design-review
subagent using [Preview review dispatch](design/preview-review-dispatch.md). Have the reviewer
inspect the current materials and apply [Preview review](design/preview-review.md) and the applicable
[design counterexamples](design/counterexamples.md). Apply the review's verdict boundary.
Resolve findings material to the design or its handoff and obtain an independent recheck of the
affected materials. Report review as incomplete if delegation fails. Apply this to new or revised designs,
including 3D-only and artwork-only designs. For extraction-only, reference organization or
knowledge work, verify the requested result using its applicable guidance. When using references
for a direct project edit, check the affected result in the project.

For authored 2D design, the author supplies current screenshots for the relevant pages and
states following [Plan deliverables](references/complete-design.md#plan-deliverables). The
independent reviewer uses those views and the relevant materials according to
[Preview review dispatch](design/preview-review-dispatch.md). Verify the final region index and
its inputs after critique.

For new application design or a launcher-identity change, inspect the delivered launcher composite and confirm its original layers and order are included. A template icon or a future-work suggestion does not complete this design responsibility.

Confirm that Preview's application icons/images, including catalog and dynamic references, have usable delivered files and recorded uses. A Preview resource check only establishes the properties it checks; catalog resolution alone does not establish standalone delivery.

Fix broken references, missing assets and recording mistakes. Distinguish these from a style rule or format restriction that does not fit the task. Do not alter an approved design merely to satisfy an inapplicable convention, suppress a failed check or claim an incomplete record passed. Report the actual result, applicability limits and unresolved issues. Web checks do not establish native rendering fidelity.
