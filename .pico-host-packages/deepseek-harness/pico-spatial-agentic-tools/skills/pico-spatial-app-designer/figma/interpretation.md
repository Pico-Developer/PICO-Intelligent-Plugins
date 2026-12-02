# Interpret the extracted source

Read XML/node values together with the source preview. Preserve explicit design facts; use current design knowledge to understand them, fill genuine gaps or perform requested redesign. A design recommendation does not silently override the source. New content should first reuse analogous components, visual style and interactions from the existing design; reference-library defaults do not automatically replace the established style.

| Source information                                      | Shared knowledge to consult                                                                                               |
| ------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Regions, repetition, alignment and spacing ownership    | [2D layout](../design/layout-2d.md) and [general rules](../design/design-reference/general-rules.md)                      |
| Window ownership, attachments and spatial relationships | [Containers](../design/container-selection.md), [mixed layout](../design/layout-mixed.md) and the relevant component page |
| Component identity, variants, slots and defaults        | [Component reference](../design/design-reference/README.md)                                                               |
| Typography, color roles and Vibrant annotations         | The same design reference's role/token and Vibrant materials                                                              |
| Icon reuse, selection and missing-resource drawing      | [Current icon guide](../design/design-reference/assets/icons/README.md)                                                   |

## Source-specific interpretation

- Inspect parents and component instances before assigning an inset to a child. Record which source region already supplies the spacing; distinguish a window-filling background with inset content from a floating card with outer margin.
- Preserve token names, explicit values, alpha and supplied color-space information. A named role or `(Vibrant)` annotation conveys more than a sampled swatch. Do not invent a color space or replace adaptive roles with sampled fixed colors.
- Record visible window/attachment relationships separately from inferred lifecycle. Two rectangles do not establish independent windows; a room backdrop does not establish an app-owned Stage.
- Inspect the whole node tree, including actions below the initially visible crop. Compare differing repeated-item states, such as sender/receiver messages, before treating them as one identical template.
- Preserve meaningful fading edges, alpha-mask truncation and layered image groups such as composite avatars. Record their actual structure/effect rather than reducing them to a hard clip or a colored placeholder.
- Static appearance does not establish unseen pages, callbacks, persistence or physical behavior. Mark such gaps as unknown or as newly designed decisions.

Use supplementary requirements and screenshots according to the task. Honor explicit source/revision priorities, keep compatible facts together and resolve material conflicts. New decisions must be distinguishable from extraction facts. Source extraction needs no separate hybrid-input procedure or mandatory Preview conversion. If the task proceeds to creating or changing 2D interfaces, follow the [Designer entry](../SKILL.md) for component-based Preview, design review, a generated region index and functional notes. Preserve the source style through those representations.

Kotlin/API mappings belong to `spatial-design-to-app/app-reference/`; extraction does not need to choose imports or write application code.
