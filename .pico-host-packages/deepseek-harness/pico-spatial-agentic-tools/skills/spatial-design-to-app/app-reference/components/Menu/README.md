# Menu — App restoration

| Preview declaration | Native implementation |
| --- | --- |
| Menu `for` pointing to its trigger, `hidden` | Place Menu beside the trigger in a Box and compose it while the caller’s open state is true. |
| SubMenu `for` pointing to a MenuItem | Compose SubMenu inside that item's `subMenu` lambda while the child state is true. Its default position is at the end edge with aligned tops. |
| `dismiss-request` | Update caller state in `onDismissRequest`. Dismissing the child can leave the parent open. When closing the parent, reset child state as well. |
| Menu/SubMenu children in `slot="content"` | Supply the panel’s ColumnScope content directly. BasicMenuItem supplies RowScope instead. |
| MenuItem `title`, `subtitle`, `leading-icon`, `trailing-icon` slots | Fill the matching composable lambdas. Omitted slots use their SDK defaults. |
| Item `action` | Bind the named handler to nullable `MenuItem.onClick`. Supply null for a passive item. The handler chooses when to close or open another level. |
| Item `container-color`, `title-color`, `subtitle-color` | `MenuItemDefaults.menuItemColors(…)` on this item. |
| Panel / row `content-padding` and `corner-radius` | Panel `padding` / `cornerRadius`; item `paddings` / `cornerSize`. |
| Panel fill in the matched surface CSS | Apply `Modifier.background(color, shape)` on the corresponding Menu or SubMenu. |
| `has-scroll-indicator` | Set `hasScrollIndicator = true`; the SDK owns drawing and scroll state. |

[Examples.kt](Examples.kt) shows sorting, an independently anchored folder submenu, day selection, the atlas panel and print tone choices.

For default placement, restore the composition anchor and omit `positionProvider`. For an explicit main-menu `offset-y="12"`, pass `positionProvider = rememberMenuPositionProvider(verticalPlacement = VerticalPlacement.below(offset = 12.dp))`. The 12dp replaces the default 8dp gap. SubMenu uses its own default provider at the owning item's end edge with aligned tops. Both File actions submenus set `offset-x="8"` to span the parent panel’s 8dp end padding, so the panel edges meet when space permits. Restore this explicit offset with `rememberSubMenuPositionProvider(horizontalPlacement = HorizontalPlacement.toEndOf(offset = 8.dp))`. Omitting it keeps the SDK default of 0dp.

Field atlas paints the contour SVG once on the panel, with cover sizing and 0.44 image opacity. Restore the panel modifier with clip, background and paint (sizeToIntrinsics = false). Items scroll over the fixed artwork. Caller state supplies the current row’s subtle fill, trailing check and initial menu focus.

Darkroom uses three toned versions of the same boardwalk photograph. Each 48×32 image occupies the leading icon slot. Selecting a tone updates the large proof and moves the checkmark. Restore the thumbnails as Image content with the corresponding painter.

Use the SDK default PopupProperties for these examples (focusable, outside click and Back dismissal enabled, clippingEnabled false).

## Two submenus in File actions

The Web Preview declares each submenu alongside the main menu. From a parent menu item, use `aria-controls` to find the submenu by ID, verify that its `for` matches the parent item's ID, and place the Compose `SubMenu` in that item's `subMenu` slot.

| Parent MenuItem ID | Its aria-controls | Matching SubMenu for | Choices |
| --- | --- | --- | --- |
| `folders` (Move to) | `folder-menu` | `folders` | Inbox, Archive |
| `labels` (Label as) | `label-menu` | `labels` | Draft, Final |

Both submenus start hidden. Opening one closes its sibling.
