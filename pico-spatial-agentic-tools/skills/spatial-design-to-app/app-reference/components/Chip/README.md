# Chip — App restoration

Preview component: `sui-chip`, `sui-button-chip`, `sui-removable-chip`, `sui-toggleable-chip`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `label`, `onClick`, `modifier`, `leadingIcon`, `trailingIcon`, `enabled`, `colors`, `chipSize`, `contentPadding`, `contentGap`, `shape`, `interactionSource`, `onLeadingClick`, `onTrailingRemoveClick`, `visible`, `isToggleOn`.

## Design to native mapping

| Design decision         | Native implementation                            |
| ----------------------- | ------------------------------------------------ |
| `text / label`          | label lambda                                     |
| `selected`              | ToggleableChip.isToggleOn                        |
| `visible`               | RemovableChip.visible                            |
| `click-action / remove` | onClick or onLeadingClick; onTrailingRemoveClick |
| `size`                  | chipSize = ChipsDefaults size                    |
| `slot="leading-icon" / slot="trailing-icon"`    | leadingIcon / trailingIcon                       |
| `container-color` / `content-color` | Basic Chip: `ChipsDefaults.chipColors(backgroundColor = …, contentColor = …)` |
| Omitted `action` / `disabled` | `onClick = null` / `enabled = false` |
| `content-gap` / `content-padding` / `corner-radius` | `contentGap` / `contentPadding` / rounded `shape` (dp) |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

For basic Chip, a declared action supplies `onClick`; plain labels pass null. Optional `content-padding-start/end/top/bottom` override individual PaddingValues edges, using the specified uniform padding or the size/leading-icon defaults for omitted edges. Keep start/end logical in RTL. For `shape-polygon`, build a GenericShape from the listed percentages of measured width/height and pass it as Chip.shape. See StudioLabel in [Examples.kt](Examples.kt).

## Restoration notes and comments

Keep display-only, command, toggle and remove semantics distinct. Removal updates app state. Do not flatten icon-bearing chip slots to text. No selected-state foreground is inferred.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.
