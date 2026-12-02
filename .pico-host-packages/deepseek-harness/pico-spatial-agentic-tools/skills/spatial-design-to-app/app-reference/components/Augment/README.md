# Augment — App restoration

Preview component: [sui-augment](../../../../pico-spatial-app-designer/design/design-reference/components/Augment/README.md). The Web guide lists the authored attributes and SDK defaults.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

## Design to native mapping

| Design decision      | Native implementation                       |
| -------------------- | ------------------------------------------- |
| `anchor / alignment` | NormalizedPoint3D / AugmentContentAlignment |
| `offset`             | DpOffset3D with declared units              |
| `material / focus`   | enableMaterialBackground / focusable        |
| `corner-radius` | Window `cornerRadius`, default 16dp. |
| `window-size-behaviors` | Adaptive, MatchContainerHeight or MatchContainerWidth. |
| Rotation and viewpoints | Pass the authored angle, axis, pivot and following set to the window. |
| `slot="content"`           | content lambda                              |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

This is a window-attached ornament, not an ECS model attachment. Use only beneath WindowContainer. Offset values are example choices; never create one window per repeated list item.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

## Specified style: Augment

Decorate the content root inside `Augment` and coordinate its shape with `cornerRadius`. The default wraps content; use `fillMaxHeight()` for `MatchContainerHeight` or `fillMaxWidth()` for `MatchContainerWidth`. Preserve existing material, anchor, alignment and offset. This is a window attachment, not an ECS attachment.

The [night observatory](../../../../pico-spatial-app-designer/design/design-reference/components/Augment/preview.html#advanced) uses named SDK points. NightVisionStrip matches owner width, keeps the Regular material and tints the content. OrionPanel matches owner height, disables material and paints the supplied SVG behind its content. Load the local artwork as a Painter using the [resource guide](../../common/resource-loading.md). See [Examples.kt](Examples.kt) for both modifier chains.
