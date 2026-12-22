---
name: spatial-design-to-app
description: >-
  Use for SpatialUI SDK component, container, and custom content questions
  that need Kotlin/Compose APIs or code examples, including layout3D, Z offsets,
  gestures, Vibrant color animation, spatialHoverEffect, and PicoTheme roles.
  Use to implement an existing design from a Preview, extracted Figma materials,
  or written layout and interaction specifications, or check the implementation
  against that design. NOT for developing an app or feature from requirements —
  use spatial-app-dev-workflow. For design creation, component design guidelines,
  or raw Figma extraction, use pico-spatial-app-designer.
license: 'Apache-2.0'
---

# Spatial App Design Restoration and Implementation Knowledge

For bundled Python scripts, load `pico-env-doctor` and follow its Python script readiness
section before the first invocation. Use verified system or managed uv Python, preserving this
Skill's installation/network policy, pinned dependencies and any prepared interpreter.

Restore an existing design in the target project, or answer a focused SDK implementation question. Both uses share the same implementation knowledge. Design materials may include extracted Figma structure/previews/assets, a Designer Preview handoff, or other established page and interaction descriptions. Existing application code supplies implementation context.

## When to Use

- Implement or update layouts, components, state and interactions from existing design materials.
- Restore an extracted Figma design or a Designer output in a prepared project.
- Look up component APIs, container patterns, resource loading or spatial capabilities, including depth/layout3D, Z offsets, combined gestures, Vibrant animation and hover diagnosis.
- Review source and resources against the actual design requirements.

## When NOT to Use

- Building an application from scratch or coordinating complete application delivery — use `spatial-app-dev-workflow`. It can call this Skill for implementation once design materials and the project foundation are available.
- Creating or reviewing a visual design, or extracting raw Figma sources — use `pico-spatial-app-designer`.
- An independently requested project scaffold — use `spatial-app-onboarding`.
- SDK upgrades — use `spatial-sdk-update`.
- Editor-authored content — use `spatial-editor`.
- Device installation, launch or diagnosis — use `pico-emulator-usage`.

## Budget constraints for restoration

When restoration materially changes concurrent work, resource residency or scene
complexity, follow [Kotlin Performance Profile](../spatial-sdk-guideline/reference/kotlin-performance-profile.md)
within the enclosing Plan.
Reuse/update `<project-root>/docs/performance/app-budget.md` and its
recovery rule, return changed allocations and evidence to the implementation
owner, and report unsaved proposals when writes are unavailable. Small/local UI
tweaks and focused component/API lookups skip this budget branch.

## Read implementation materials

For authored Previews in either Workflow, follow [Read a Preview region](references/reading-preview-regions.md). Use Preview, its generated region index, functional notes and original assets. Choose a sized region and follow its style, behavior and data entries as needed.

Start with [App reference](app-reference/README.md). Its directory index covers SDK usage, design-to-API mappings, components, containers, capabilities and operations. For a focused knowledge query, read the relevant explanation and examples and answer directly, with no input-mode classification. No design package, project or application validation is required for a lookup.

For restoration, read the accepted design materials and target conventions. Select native APIs from the directory index according to the current region.

Choose references for the current region or operation. Read component README and Kotlin examples together, usually for one or two related components, and stop expanding references once the current implementation has enough information. Move to code before reading materials for later regions. Each tool call's total reading scope must stay within that need: loops, parallel calls or concatenation must not gather all candidate materials into one large response. Reuse complete reads that still apply; recover truncated material in smaller sections. Launcher, device and verification instructions are read when their corresponding work is needed.

## Restore the design

Use this process when implementing an existing design; component/API lookups use the reference index directly.

1. Work in the prepared project: the enclosing development task creates a missing scaffold first; incremental work and review repairs reuse the actual project. Use the design overview and index to understand region relationships and arrange shared layout, navigation, state and resources without expanding every page. Choose a coherent region to implement next.
2. Expand the Preview structure as needed to understand the current region, including nested custom content, slots, assets, states and actions. Reuse confirmed common structure for repeated instances and read their data and differences. Inspect the running Preview as needed. Other supplied design sources provide the equivalent facts directly. Use matching revisions and resolve material conflicts through the current handoff. Open the applicable source, component guidance and common guidance for the region's composition, dimensions/spacing, backgrounds/shapes, typography, resources and behavior. Examples and defaults fill only unspecified properties. A local change needs only the affected region and necessary surrounding context.
3. Implement the region's structure, explicit appearance, resources and state/actions together. Check the current region against the design before reading the next one. Preserve shared structure and relationships. A functional increment does not authorize a different layout. When a backend or dataset is unavailable, retain the applicable designed structure and express its unavailable/empty/disabled state honestly. Resolve a missing state design, conflict or SDK limitation explicitly instead of silently dropping the region or inventing a replacement.
4. In a managed Dev Run, Builder performs necessary local development checks, builds the integrated candidate and confirms installation/startup, then hands over the result, known gaps and observation limits. Critic owns systematic runtime/design comparison and acceptance; Builder need not conduct that review first. Screenshots, state inspection and local comparisons remain available when useful for the current implementation or repair; a complete screenshot set or visual acceptance pass is not a default delivery prerequisite. Choose controlled reproduction states for a concrete development need; a requested screenshot alone does not establish a product requirement to change normal startup behavior. In standalone restoration without Critic, complete the applicable verification below within the requested scope.

For `content` nodes and application-owned custom compositions, read [Custom content restoration](app-reference/common/custom-content.md) before choosing Native components or layouts.

Before implementing an affected composition, read the relevant [restoration counterexamples](app-reference/common/restoration-counterexamples.md), especially for custom visuals, nested content and resource slots.

- Preserve explicit layout, component, style, state, resource and behavior requirements. Keep established visual style and limit changes to the requested scope. Distinguish source facts, implementation choices and requested design changes.
- Inherit the current theme, or system theme/component defaults where no theme requirement exists. Preserve declared brand/content colors on their owning regions and states using named app values; do not replace native theme roles or invent a palette during restoration.
- Implement design-specified colors, typography tokens, dimensions, spacing, shapes (including declared corner radii and clipping), resources and state appearance through the actual native APIs. Defaults and examples fill only unspecified properties; override only the declared properties and preserve other inheritance. Check the applicable design-system rules and source-backed exceptions. If design materials conflict with those rules or an SDK capability, resolve the conflict through the current handoff instead of blindly copying unsupported values or silently reverting to defaults. A value in an agent-authored draft alone does not establish an exception. Read [Text and colors](app-reference/common/text-and-colors.md) for token mapping and component customization examples.
- Apply the reader's implementation policy to each node, including descendants inside custom layouts and native slots. For mapped `sui-*` nodes, read the referenced README and Kotlin examples and use the mapped SpatialUI component. Resolve a concrete SDK/design conflict explicitly before substituting it; a custom parent or unfamiliar API does not authorize replacement. Implement custom content with the relevant layout and interaction patterns. Examples supply APIs, not new features or unrequested visual defaults. Before leaving a region, trace its native calls, each resource use and required state/actions into the actual code as described in the region-reading reference.
- Implement actual state, callbacks and action targets, including relevant initially hidden content. Reuse supplied assets and preserve artwork formats. Empty callbacks, disabled future actions or read-only samples do not fulfill required operations. Implement save/cancel and reopen behavior only when required by the task/design; Critic verifies those journeys in managed execution. A partial increment must identify its unfinished obligations.
- Read Preview's icon/image references alongside the design's resource record and actual files, including dynamic and hidden states. Follow [Resource loading](app-reference/common/resource-loading.md) to resolve named/inline artwork and wire it into native component slots. A text-only API example does not authorize omitting design icons. Report missing or unloadable resources explicitly and resolve the gap rather than silently dropping or replacing them.
- Preserve the common visual direction across 2D panels and 3D content. Use the design's established 3D references for new 2D styling and its established 2D references for new 3D content, subject to explicit user/source priorities. Surface conflicting references; do not independently restyle either side with library defaults.
- When the design includes a new application identity or launcher replacement, read [Launcher integration](app-reference/operations/app-icon.md), consume the delivered layers and complete resource/Manifest integration. Missing required artwork is a design gap to resolve through the current process; a scaffold default is not a final application icon. Preserve the existing launcher for unrelated changes to an established app.
- Use the prepared project's conventions and foundations. For foundation details, consult [scaffold](app-reference/operations/scaffold.md); for authored assets, consult [Editor integration](app-reference/operations/editor-handoff.md). If the task needs end-to-end creation instead, route it to `spatial-app-dev-workflow`.

## Verification

For restoration, choose source review, build/tests and runtime or visual evidence appropriate to the changes and the project's requirements. [Verification](app-reference/operations/verification.md) describes the available tools and their scope; the combined validator is not mandatory for every restoration. Knowledge queries need no application checks.

In a managed Dev Run, the systematic comparisons and optional acceptance checks below belong to Critic and its reviewers. Builder uses this Skill to read and implement the design, perform necessary local development checks and deliver the candidate; a full journey, visual sweep, combined validator, implementation map or formal review report is not its Workflow handoff prerequisite. Runtime access remains available for concrete diagnosis and repair. Standalone restoration retains responsibility for its applicable verification.

For changed UI, compare the reviewed pages and states with actual runtime evidence, using matching design revisions. Spatial App Development may use runtime structure, properties and targeted visual inspection. For 3D, also compare appearance and spatial/behavior requirements with the integrated scene, not just the producer render. Check icon/image presence, artwork and slots, main layout and content hierarchy, including declared content size bounds and alignment; inspect 2D panels with the 3D content when judging their shared style. In managed execution, Critic reports unintended omissions, substitutions and layout/style drift for Builder to repair; in standalone restoration, fix them within scope. Compilation and source/style checks do not establish visual correspondence; unavailable runtime evidence remains an explicit verification gap.

Independently trace the reader's node requirements into the owning implementation, including wrapped native calls, slot arguments and resource/state bindings. PicoTheme, imports, no Material usage, copied artwork and compilation do not prove that mapped controls are used. A custom table still needs its mapped native buttons; a search-shaped Box without input does not satisfy SearchField. Explain unresolved replacements and missing resource uses as restoration findings.

Use the Preview and index paths from the design handoff. In a managed Dev Run, use the pairs registered by Designer.

Report the changed files or requested explanation, actual checks, material gaps and remaining limitations. Source checks do not establish physical rendering or complete runtime behavior. Preserve grounded findings about missing mappings and additional SDK lookups so the knowledge base can be improved.
