# Badge — App restoration

Preview component: `sui-badge`, `sui-dot-badge`, `sui-number-badge`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

## Design to native mapping

The [Badge Preview](../../../../pico-spatial-app-designer/design/design-reference/components/Badge/preview.html) separates ordinary labels, counts and dots.

| Preview | Native |
| --- | --- |
| `sui-badge` with `badge-size` | `Badge(badgeSize = BadgeDefaults.Regular)` for Regular; default Small |
| `background-color`, `content-color` | Pass the supplied colors to `BadgeDefaults.badgeColors` |
| `radius`, content padding, `text-style` | Badge's `radius`, `contentPadding`, `textStyle`; preserve size defaults on unspecified sides |
| Children in the content slot | Emit them in order in the existing Badge RowScope. Text and decorative Icon inherit the badge foreground. |
| Empty nonshrinking 4px span between Icon and Text | `Spacer(Modifier.width(4.dp))`; both the icon and text stay at intrinsic width. |
| `sui-number-badge` | Pass the actual integer, threshold, overflow style and numeric badge size to NumberBadge |
| `sui-dot-badge` | DotBadge with the authored color or the SDK default |

## Restoration notes and comments

A threshold changes count display, not the underlying count. Do not replace the indicator with a custom painted circle when the design declares this component.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

The NumberBadge diameter is the larger of its size tier and the measured width of “9” plus start/end padding. Preserve authored typography and padding.
