# Divider — App restoration

Preview component: `sui-divider`, `sui-horizontal-divider`, `sui-vertical-divider`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `modifier`, `color`, `thickness`, `orientation`.

## Design to native mapping

| Design decision      | Native implementation                   |
| -------------------- | --------------------------------------- |
| `orientation`        | `Horizontal` (default) → HorizontalDivider; `Vertical` → VerticalDivider    |
| `color`              | color when explicitly declared          |
| `thickness / length` | `thickness` in dp; parent width or height sets length |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

Keep a divider as the declared separator; do not add content borders or extra separators to every repeated item.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

Both studio mixer examples use the default thickness and a teal line. The second adds `padding: 0 16px` on the divider, which maps to `Modifier.padding(horizontal = 16.dp)`.
