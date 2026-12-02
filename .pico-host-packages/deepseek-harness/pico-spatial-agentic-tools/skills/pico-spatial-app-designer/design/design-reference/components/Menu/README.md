# Menu

Place a trigger and its Menu in the same layout. In Preview, `for` points to the trigger ID. For a SubMenu it points to the owning MenuItem. The main panel aligns to the start edge and opens 8dp below the trigger. A submenu opens at the end edge of its item with zero gap and their top edges aligned. Explicit offsets adjust this placement.

Menu and SubMenu take a `content` slot and arrange its children in a column. Each panel uses Thick material, 8dp padding, 20dp corners, width 160–480dp and maximum height 480dp. Overflow scrolls; use `has-scroll-indicator` to show a browser scroll indicator.

MenuItem takes `slot="title"` and optional `subtitle`, `leading-icon` and `trailing-icon`. The default minimum height is 48dp, with a 12dp corner radius and 16dp start / 8dp other insets. The trailing content occupies at least 32dp of width after an 8dp gap. Use `container-color`, `title-color` and `subtitle-color` on the item. BasicMenuItem supplies a full-width Row for its `content` slot.

Bind an item's `action` to its onClick handler. Omit the action for passive items. Each popup emits `dismiss-request` on outside click or Escape by default; the owner closes the appropriate level. The owner also decides whether selecting a command closes the menu. Use `dismiss-on-click-outside="false"` or `dismiss-on-escape="false"` to disable the corresponding request.

The [preview](preview.html) separates commands, subtitles and nested menus. Change day opens a single warm-colored menu; choosing a day updates the appointment.

For default placement, restore the composition anchor and omit `positionProvider`. For an explicit main-menu `offset-y="12"`, pass `positionProvider = rememberMenuPositionProvider(verticalPlacement = VerticalPlacement.below(offset = 12.dp))`. The 12dp replaces the default 8dp gap. SubMenu uses its own default provider at the owning item's end edge with aligned tops. Both File actions submenus set `offset-x="8"` to span the parent panel’s 8dp end padding, so the panel edges meet when space permits. Restore this explicit offset with `rememberSubMenuPositionProvider(horizontalPlacement = HorizontalPlacement.toEndOf(offset = 8.dp))`. Omitting it keeps the SDK default of 0dp.

Field atlas paints the contour SVG once on the panel, with cover sizing and 0.44 image opacity. Restore the panel modifier with clip, background and paint (sizeToIntrinsics = false). Items scroll over the fixed artwork. Caller state supplies the current row’s subtle fill, trailing check and initial menu focus.

Darkroom uses three toned versions of the same boardwalk photograph. Each 48×32 image occupies the leading icon slot. Selecting a tone updates the large proof and moves the checkmark. Restore the thumbnails as Image content with the corresponding painter.

## Two submenus in File actions

| Parent MenuItem ID | Its aria-controls | Matching SubMenu for | Choices |
| --- | --- | --- | --- |
| `folders` (Move to) | `folder-menu` | `folders` | Inbox, Archive |
| `labels` (Label as) | `label-menu` | `labels` | Draft, Final |

When starting from a SubMenu, follow its `for` back to the owning item and place it in that item's `subMenu` lambda. Starting from an item, follow its `aria-controls` to the corresponding popup. Both popups start hidden; opening one closes its sibling.
