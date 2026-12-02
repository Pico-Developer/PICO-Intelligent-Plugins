# Spatial App implementation reference

This knowledge base supports restoring existing designs in a prepared PICO Spatial project and answering SDK implementation questions. Design materials include extracted Figma structure/previews/assets, Designer Previews with region indexes and functional notes and established page or interaction descriptions. SDK usage and design-to-API mappings are shared across these materials. Raw Figma extraction and design creation belong to `pico-spatial-app-designer`; end-to-end app creation belongs to `spatial-app-dev-workflow`.

## Find materials by directory

| Need                                                           | Read                                                                                                                 |
| -------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| Layout, hierarchy, dimensions, padding and alignment           | [Layout](common/layout.md)                                                                                           |
| Custom content structure, appearance, state and interaction    | [Custom content restoration](common/custom-content.md)                                                               |
| Typography, token roles, partial overrides and Display-P3      | [Text and colors](common/text-and-colors.md)                                                                         |
| Images, SVG, icons and other resource loading                  | [Resource loading](common/resource-loading.md), [resource examples](common/ResourceExamples.kt)                      |
| State, bindings, actions and hidden content                    | [State and actions](common/state-and-actions.md)                                                                     |
| App structure, ViewModel and data/domain boundaries            | [Architecture](common/architecture.md)                                                                               |
| Component properties, slots and Native API examples            | `components/<Family>/README.md` and `Examples.kt`; [catalog](catalog.json) lists all families and component mappings |
| Window and scene containers                                    | [Planar](containers/planar.md), [Volume](containers/volume.md), [Stage](containers/stage.md)                         |
| World anchors and environment mesh                             | [World anchors](capabilities/world-anchors.md)                                                                       |
| Hover, gestures, depth, transforms, models, material and sound | `capabilities/`; [catalog](catalog.json) indexes every document and example                                          |
| Project foundations                                            | [Scaffold](operations/scaffold.md)                                                                                   |
| Authored content integration                                   | [Editor integration](operations/editor-handoff.md)                                                                   |
| Application launcher artwork                                   | [Launcher integration](operations/app-icon.md)                                                                       |
| Source, build and runtime checks                               | [Verification](operations/verification.md)                                                                           |

For depth measurement, read [DepthLayoutExamples.kt](capabilities/DepthLayoutExamples.kt);
for Vibrant animation, read [VibrantExamples.kt](capabilities/VibrantExamples.kt) together
with [material](capabilities/material.md). Source checker details are in
[style checks](operations/style-checks.md). Load these only for the relevant question.

For implementation, read the relevant [restoration counterexamples](common/restoration-counterexamples.md) before implementing custom regions or resource-bearing compositions. Read relevant common rules and the selected component README/examples. For a focused question, read the material that answers that question. The catalog's `documentIndex` provides descriptions of the files.

## Design facts and native APIs

Component tables map design decisions to native arguments and behavior. Read the owning Preview element and its functional notes, or the equivalent facts from the supplied source. The tables describe the mapping; the component's Designer reference documents exact Preview attributes.

Design recommendations guide choices still to be made. An explicit accepted value is restored as recorded. Native defaults describe what an omitted API argument does; they do not override an explicit design choice. For example, an independent ListItem designed with four 16dp insets passes them explicitly; a bare Native ListItem still has its documented 4dp end inset.

## Select materials for the current region

For original design facts, follow [bounded design-region reading](../references/reading-preview-regions.md). The [Skill's restoration process](../SKILL.md#restore-the-design) explains how to alternate reading and implementation.

Read the current region and use this directory to select only the native references needed for it.

The region reader derives node policies from this catalog. `components` selects the family;
`componentNative` narrows tags sharing a family to their native variant, falling back to the
family's `nativeComponents` candidates. `previewNodes` identifies native container guides and
browser-only wrappers. Keep these mappings in this catalog rather than duplicating them in
reader code. Unknown `sui-*` remains unresolved. Policies apply to individual nodes, including
controls inside custom compositions and native slots. Read the listed README and Kotlin
examples; a family name alone does not establish native parameters or behavior.

## Use the knowledge

- Explicit design values govern. Omitted properties use documented component recommendations, then Native defaults when no recommendation exists. A partial override changes only that property. Examples demonstrate API use, not new dimensions, labels or features.
- Preserve layout ownership, component slots, state/actions, resources, window relationships and actual behavior. In Preview-based work, read these from the Preview and its functional notes; in other work, derive them from the available source and requirements and identify assumptions.
- Preserve the existing style and accepted design requirements. Combine relevant design materials to understand and check the result; resolve conflicting values using the task and source/revision priorities. A browser simulation of glass, scenery or shadow is not automatically a native rendering requirement. Requested redesign belongs to design work.
- Use built-in component feedback; custom interactive targets use spatial hover on their hit target. Additional hover and sound follow the selected capability materials and the actual requirements.
- Preserve meaningful source comments. When traceability helps review, identify the real Preview region beside the actual implementation.
- Preserve actual artwork and models. Browser scenery, wireframes and placeholders are not automatically application assets.

| API lookup situation                                                     | Action                                                                                      |
| ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| The selected example covers the required call                            | Reuse its imports and API pattern.                                                          |
| A compiler reports an unresolved symbol or incompatible call             | Reopen the matching example and common guide; check imports, parameters and receiver scope. |
| The reference lacks the answer or leaves the actual conflict unexplained | Look up the specific missing operation through the SDK guidance.                            |
| Reusing a custom helper                                                  | Read its definition and forward its modifier/state; it is not a base SDK API.               |

Search the exact failing symbol in the current reference before expanding the
lookup. Read the relevant original example, including imports and helper
receivers; recover omitted lines when the actual tool response is truncated.
Reuse already confirmed calls instead of repeating discovery.

| Compiler symptom                               | First reference/check                                                                                                                                 |
| ---------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Unresolved `Sheet`, `TabBar` or `TabBarScope`  | Explicit imports in the [Sheet guide](components/Sheet/README.md) and [TabBar guide](components/TabBar/README.md), with their callable examples.      |
| Unresolved `weight` inside an extracted helper | [Layout scope](common/layout.md) and the [weight counterexample](common/restoration-counterexamples.md#weight-used-outside-its-owning-row-or-column). |
| Unresolved `fillMaxHeight`                     | Check `import androidx.compose.foundation.layout.fillMaxHeight` before replacing the sizing operation.                                                |
| Unknown color or typography name               | [Native member reference](common/text-and-colors.md#native-color-and-typography-members).                                                             |

If the original reference has no answer or a concrete conflict remains, follow
[SDK lookup guidance](../../spatial-sdk-guideline/SKILL.md): relevant documentation
and knowledge first, then targeted source or binary inspection when needed.
Identify the question briefly, such as whether Button supports interactionSource
for press tracking; no separate lookup report is required. Inspect the relevant
symbol/signature and stop when answered. A missing import or receiver is an
implementation error, not a reason to enumerate unrelated SDK members. Dependency
and toolchain faults use [SDK maintenance](../../spatial-sdk-update/SKILL.md).

Do not invent SDK names such as `SpatialButton`, `SpatialText`, `SpatialCard`, `SpatialList`, `XRPanel`, `XRWindow` or `VRView`. The catalog records supported mappings and known unavailable names; absence alone is not proof that another SDK API does not exist.

## Review and material feedback

Use [verification](operations/verification.md) for the checks appropriate to the task and artifacts. Knowledge lookup does not require application checks. Report missing mappings, conflicting guidance, grounded extra API lookups and unresolved requirements in the task result. Include their actual resolution and remaining impact. Do not hide a blocking requirement as a successful placeholder.
