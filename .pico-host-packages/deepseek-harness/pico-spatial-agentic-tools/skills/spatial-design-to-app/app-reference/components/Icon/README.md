# Icon

| Web | Compose |
| --- | --- |
| `name` or `src` | Resolve the catalog resource or load the declared local SVG as a Painter. See [resource loading](../../common/resource-loading.md). |
| `size="32"` | `Modifier.size(32.dp)`. With no size override, allow the painter’s intrinsic size or the SDK’s 24dp fallback. |
| `size="32" style="padding:4px"` | `Modifier.size(32.dp).padding(4.dp)` leaves 24dp for the artwork on each axis. |
| `tint` | Pass the explicit color or inherit `LocalContentColor.current`, including in Button slots. |
| `semantic-label` | Pass the label as `contentDescription`, or pass `null` for a decorative icon. |

[Examples.kt](Examples.kt) covers standalone and slotted icons, inset artwork and the weather card.

For the custom windsock, package the supplied `windsock.svg` under `app/src/main/assets/icons/`. The Kotlin example loads that file with the shared SVG loader and keeps its intrinsic size.
