# IconButton

| Preview | Compose |
| --- | --- |
| Default slot with `sui-icon` | Call Icon inside IconButton.content. Resolve the exact name or src. Omit tint to inherit the foreground. Use the button’s semantic label as the icon’s contentDescription once. |
| `size` | IconButtonDefaults.Min, Small, Regular (default) or Max. An explicit child Icon size maps separately to Modifier.size. |
| `container-color`, `content-color` | IconButtonDefaults.iconButtonColors(containerColor, contentColor) |
| `disabled`, `action` | enabled = !disabled. Bind the action name to onClick. |
| `corner-radius`, `shape-kind`, `shape-polygon` | Set IconButton.shape as for Button. Map polygon percentages to GenericShape vertices relative to the measured width and height. |
| `surface-image` | Clip to the button shape and paint the background with sizeToIntrinsics = false. Use Crop for cover, Fit for contain, and painter alpha for image opacity. Use a transparent button fill to expose the artwork. |

[Examples.kt](Examples.kt) shows a colored mixer command, a slanted frame step and a map-backed location command. Load contours.svg using the [shared resource rules](../../common/resource-loading.md).
