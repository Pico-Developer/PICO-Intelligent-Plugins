# TabBar restoration

| SDK parameter | Type | Default | Purpose and Web source |
| --- | --- | --- | --- |
| `followViewpoints`, `focusable` | Set<ViewPoint>, Boolean | All, true | Preserve `follow-viewpoints` for native placement. With `focusable="false"` the Web bar is inert. |
| `extraContentHeight` | Dp | 56dp | `extra-content-height` sets the selected item's extra row height. It is revealed on hover. |
| `content` | TabBarScope.() → Unit | Required | Each direct `sui-tab-bar-item` declares one native `item(...)`. The bar's `for` identifies its owning window. |
| `item.selected`, `item.onClick` | Boolean, () → Unit | Required | The preview selects the clicked item and emits `select` with its `action`. In Kotlin, bind that action to the item’s zero-argument `onClick`; the caller’s current destination drives both `selected` and the page. |
| `item.mainContent` | Composable lambda | Required | `slot="main-content"` holds the always-visible text or icon. |
| `item.modifier` | Modifier | Modifier | Read the item's width and selected-state decoration from its matching styles. |
| `item.badge`, `item.supportContent`, `item.extraContent` | Nullable composable lambdas | null | Slots `badge`, `support-content` and `extra-content` hold a badge, the expanding label and a separate panel below the row. |

The text example uses only `main-content` and stays 64dp high on hover. The separate icon example puts a 24dp icon and a support label in each item and sets an explicit 84dp minimum. The SDK measures the widest item and gives all peers that width, with a 64dp minimum. Library also supplies a number badge. The selected support label inherits labelMedium and the others inherit bodySmall. The SDK accepts the first seven items in declaration order.

In the basic filter example, select Specimens and hover over the bar to reveal the 40dp habitat filter. Riverbank shows the two riverside entries; All restores the full list. The owner retains the filter when switching pages.

The Cyanotype exhibition uses forest green for the owning window and the selected item, with warm ivory text and icons. The inactive item has a transparent background and forest-green content. Apply the background modifier only to the selected item and use the same foreground for its icon and label. The outer rim keeps its system material. Exhibition displays the photograph. Catalogue shows the print record. Both are destinations in the owning window.

The Cyanotype example leaves item widths unset so the SDK measures equal-width items from the widest icon/label content and its padding, with a 64dp minimum. Each item has a centered 20dp Icon in `mainContent` and its label in `supportContent`. The SDK reveals the label below the icon after the hover delay, expanding the bar from 64dp to 88dp. Override only the label's foreground color so its selected labelMedium or unselected bodySmall typography stays inherited. Use the destination label as the Icon's `contentDescription` so the collapsed item remains named.

TabBar has no public container background color or container modifier. The SDK draws the bar surface. Style an individual item with its modifier, and style content inside the extra row through that content’s own layout or controls. The page background belongs to the owning window.

Compose TabBar inside the owner identified by `for`. Native attaches it at top center, with a 24dp gap when collapsed. The Web attachment wrapper represents this placement. Use a single selected destination to drive both the items and page content. Keep retained pages or their state when switching. Read each action and its actual handler.

[Native examples](Examples.kt) · [Shared layout conversions](../../common/layout.md)
