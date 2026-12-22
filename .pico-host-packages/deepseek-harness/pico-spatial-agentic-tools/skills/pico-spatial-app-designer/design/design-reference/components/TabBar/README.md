---
name: tab-bar
description: Design, write, or review PICO SpatialUI Tab Bar guidelines, covering navigation hierarchy, anatomy, dimensions, styles, spatial placement, labels, and delivery checks. Use for top-level in-app destinations, not browser tabs or action toolbars.
---

# Tab Bar

Tab Bar is a navigation component for switching between multiple primary, peer-level content areas within the same application. It helps users identify their current location and preserves each area's browsing context when they switch between areas. A navigation group has one currently selected item at a time. Tabs represent destinations, not actions such as adding, deleting, or submitting.

If the navigation meets the Tab Bar requirements, prefer Tab Bar for primary navigation.

## Anatomy

- Use either Label only or Icon + Label. Label-only items do not have an expanded state. For Icon + Label items, only the icon is shown by default; hovering expands the item to show both the icon and label.
- Badge: a Badge may indicate noteworthy new content or updates. It must not serve as a selection indicator or promotional decoration. Use badges sparingly to emphasize important information.

## Size

- The default height is 64dp. Icon + Label items have an expanded height of 88dp.
- Allow 2-7 navigation items, with a 4dp gap between items.
- Keep navigation items within the same Tab Bar equal in width. The default design minimum is 64dp for Icon content and 84dp for Icon + Label content. Use an explicitly specified design value when provided.
- Container corner radius: fully rounded in the default state (32dp at the default height); 32dp in the expanded state.
- Navigation item corner radius: fully rounded in the default state (24dp at the default height); 24dp in the expanded state.
- The spacing between navigation items and the container is 8dp.

## Style

These colors describe the default theme. Follow [default and custom colors](../../README.md#default-and-custom-colors) when applying a custom style, on the item modifier or its content slots.

- The window uses the SDK Tabbar window type with Material.None and built-in spatial hover rendering.
- Default item: transparent background with `labelPrimary` as the foreground color.
- Selected item: `fillPrimary` as the background color and `labelPrimaryLight` as the foreground color.
- Label-only text uses `titleMedium`.
- Expanded Icon + Label text uses `labelMedium` on the selected item and `bodySmall` on unselected items. Use an explicitly specified design text style when provided.
- Use outline icons in the default state and filled icons in the selected state. Keep the basic icon shape consistent between the two states of the same navigation item.

## Placement

- Planar: place the Tab Bar at the top of the parent window.
- Volumetric: place it at the top of the Front face, with viewpoint following.
- By default, the Tab Bar shares the parent window's Z-axis position. When expanded on hover, it moves 16dp forward along the Z axis relative to the parent window.
- Center the Tab Bar horizontally relative to the parent window. The default spacing between the Tab Bar and the parent window is 24dp. When expanded, the Tab Bar keeps its top edge fixed and expands downward, reducing the gap between it and the parent window.

In an application Web Preview, place `sui-tab-bar` outside `sui-planar-window` in a shared
attachment wrapper, following the [example](preview.html). The window shell clips its contents;
an internal navigation row does not represent this attachment. The `for` attribute identifies
the owning window but does not position the Web component. Reserve space above the window in
the wrapper, not inside the page. Native placement remains WindowContainer-owned.

## Use cases

1. **Primary module navigation:** keep navigation items at the same hierarchy level, with clearly differentiated purposes and a stable order. Prioritize frequently visited primary areas, such as switching between stable, peer-level destinations like Home, Library, and Favorites.
2. **Frequent switching with context preservation:** for example, leave the Library to view another area, then return with the original browsing position and selection preserved.
3. **Persistent navigation in spatial windows:** provide clear, stable navigation entry points for the same Planar or Volumetric window.
4. **Primary areas containing secondary content:** after a primary destination is selected, show its secondary navigation or content. Secondary selections always remain subordinate to the current primary destination. Secondary navigation can use `SideNavigation` or a `TitleBar` variant that includes tab switching.
5. When there are more than three navigation items, Icon + Label is recommended.

## Not suitable for

- Turning every filter on a single page into primary navigation.
- Tasks that require users to compare content from different navigation items simultaneously.
- Temporarily removing, disabling, or reordering destinations when their content is empty.
- More than seven items: prioritize regrouping the destinations or using `SideNavigation`.
- Switching between different views of the same content: use `SegmentControl` instead.
- Lists with many destinations, or navigation levels containing multiple or nested destinations: use `SideNavigation` instead.

## Label writing guidelines

- Use short nouns or phrases that describe the destination, such as "Favorites" or "Library". Do not use action instructions such as "Click here".
- Navigation labels must not exceed 48 characters. This is an upper limit, not a recommended target length. Use simple phrases to describe the function, and avoid large differences in label length between navigation items.

## Pre-delivery checks

- Verify that each tab represents a peer-level destination and that no actions are mixed into the navigation.
- Verify that the component has 2-7 items, labels no longer than 48 characters, and the specified placement and movement behavior.
- In a Planar Preview, verify placement against the entire window shell, not an inset page frame: the collapsed bar is outside and above the window, horizontally centered, with a 24px gap. Static preflight rejects a TabBar nested inside `sui-planar-window`; it does not verify rendered alignment or spacing.
- Verify that context is preserved when users return to an area.
- Badges are defined by Spatial UI and must not be changed unless explicitly specified.
- Use the documented roles and tokens for default styling. For a custom style, use the supported component settings and check foreground contrast and selection visibility against the actual background.
- Review any requested material change with the parent window visible, and check the supported styling scope below before promising a native whole-bar customization.
- Do not add meaningless destinations merely to reach three items.
- Check label length, expanded width, and recognizability.
- When a navigation item is temporarily unavailable, do not temporarily disable or hide it. Instead, explain the empty state, loading state, error, or access requirements after the user enters the destination.
- If content fails to load, continue to clearly identify the current destination and provide an appropriate recovery method. Avoid making users mistake a loading failure for an incomplete navigation switch.
- Organize secondary navigation clearly within the current primary content area. Avoid making primary and secondary entry points appear to belong to the same group of destinations.
- Tab Bar expansion may temporarily obscure content in the parent window. This is intentional and does not need to be raised as an issue during review.
- Check whether expansion, scaling, movement, or viewpoint changes cause obstruction, target drift, or controls to become inoperable.
- Do not modify the Tab Bar component's built-in animations or expansion direction.

## SDK parameters and restoration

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

The Cyanotype example leaves item widths unset, using the SDK's 64dp minimum and equal-width measurement from the widest icon/label content and its padding. Each item has a centered 20dp icon in `main-content`. Its label uses `slot="support-content"`, appears below the icon after the hover delay, and inherits the selected labelMedium or unselected bodySmall typography. The bar is 64dp high when collapsed and 88dp when expanded. Keep the destination's accessible name available while its visible label is hidden.

TabBar has no public container background color or container modifier. The SDK draws the bar surface. Style an individual item with its modifier, and style content inside the extra row through that content’s own layout or controls. The page background belongs to the owning window.

[Open the preview](preview.html).
