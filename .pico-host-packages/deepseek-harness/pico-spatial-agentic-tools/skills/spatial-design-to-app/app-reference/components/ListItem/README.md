# ListItem — App restoration

Restore the four named slots directly. The required `headline-content` supplies `headlineContent`; optional `supporting-content`, `leading-content` and `trailing-content` supply their corresponding lambdas. Both side slots have a BoxScope receiver. Let Text and Icon inherit their slot styles unless explicitly overridden.

| Preview | Compose |
| --- | --- |
| `background-color`, `leading-color`, `headline-color`, `supporting-color`, `trailing-color` | `ListItemDefaults.listItemColors(backgroundColor = …, leadingColor = …, headlineColor = …, supportingColor = …, trailingColor = …)`; supply only declared colors. |
| `content-padding` or individual `padding-*` | `padding = PaddingValues(…)`. Preserve the default start/top/bottom 16dp and end 4dp for unspecified edges. The SDK provides the 16dp gap and 40dp minimum trailing area. |
| Parent vertical flex with 8px gap | `Column(verticalArrangement = Arrangement.spacedBy(8.dp))` |
| `action="showNetwork"` | `modifier = Modifier.clickable(onClick = ::showNetwork)`. An actionable row with `disabled` uses `clickable(enabled = false, …)`. Omit clickable on a display row. Keep the SDK’s built-in hover. |
| Switch in `trailing-content` | `trailingContent = { Switch(checked = …, onCheckedChange = …) }`. The control owns its own callback and enabled state. |
| `shape-polygon` with a border | Construct one GenericShape from the percentage points, pass it as `shape`, and reuse it in `Modifier.border`. |
| Image in `leading-content` | Load the referenced artwork and use Image with its declared size. Preserve its original colors. |

[Examples.kt](Examples.kt) shows the independently controlled Switch, the read-only paper stock with a 48dp image and the clickable export preset. Pass Painters loaded for the preview resources using the [resource loading rules](../../common/resource-loading.md).
