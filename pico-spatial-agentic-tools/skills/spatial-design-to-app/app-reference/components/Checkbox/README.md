# Checkbox — App restoration

Preview component: `sui-checkbox`, `sui-tri-state-checkbox`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `checked`, `onCheckedChange`, `modifier`, `enabled`, `contentSize`, `colors`, `interactionSource`, `state`, `onClick`.

## Design to native mapping

| Design decision                 | Native implementation                                      |
| ------------------------------- | ---------------------------------------------------------- |
| `checked / state`               | Boolean for Checkbox; ToggleableState for TriStateCheckbox |
| `checked-change` (both Web elements) | onCheckedChange / onClick                                  |
| `disabled`                      | enabled = !disabled                                        |
| `content-size`                  | contentSize = CheckBoxDefaults size                        |
| `background-color / content-color / border-color` | checkboxColors: selected disc / symbol / unchecked ring                                                     |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

For a Boolean Checkbox, read `action="setIncludeCaptions"` as the callback for `onCheckedChange`. Forward the new Boolean directly. See `AlbumCaptions` in [Examples.kt](Examples.kt). Inspect the bound page function when restoring what changes after selection. For a custom checkmark, map `content-color` to `CheckBoxDefaults.checkboxColors(contentColor = …)`.

## Restoration notes and comments

Indeterminate is not false. Parent/child selection relationships come from design actions. A clickable parent row must not dispatch the same toggle a second time.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

Map `action="toggleAllTracks"` to `TriStateCheckbox(onClick = ::toggleAllTracks, …)`. The callback takes no arguments. Its `aria-controls="vocals drums"` identifies the two track checkboxes. Derive the parent state from their selected count. Activating an all-selected parent clears its children; activating an empty or mixed parent selects them all.
