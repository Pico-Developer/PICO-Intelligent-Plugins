# SideNavigation — App restoration

Preview component: `sui-side-navigation`, `sui-side-navigation-section`, `sui-side-navigation-item`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `modifier`, `scrollState`, `contentPadding`, `headerColor`, `header`, `content`, `titlePadding`, `sectionColor`, `title`, `selected`, `horizontalArrangement`, `shape`, `colors`, `leading`, `trailing`.

## Design to native mapping

| Design decision                                 | Native implementation                                                    |
| ----------------------------------------------- | ------------------------------------------------------------------------ |
| `header children`                               | header lambda                                                            |
| Titled group                                    | `SideNavigationSection` and its `title` lambda                           |
| Untitled group                                  | Items directly in `SideNavigation` or in a plain `Column`                |
| `items`                                         | SideNavigationItem declarations, not CSV native parameters               |
| `leading-icon / trailing-icon` or slot children | `leading` / `trailing` lambdas using the accepted resource               |
| `normal / selected colors`                      | `SideNavigationItemDefaults.colors` with paired container/content colors |
| `selected-index / bindings`                     | shared destination ID mapped to selected                                 |
| `select`                                        | Modifier.clickable on each item                                          |
| `item content insets`                           | SideNavigationItem.contentPadding                                        |
| `header / item dimensions`                      | explicit design values, otherwise the applicable recommendation below    |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Recommended restoration baseline

These are this chain's recommended values, not guaranteed SDK defaults. An explicit design value overrides only that property; use the recommendation for an unspecified property, and retain Native defaults where no recommendation is listed.

The SDK default `horizontalArrangement` is 8dp. The 4dp value below is an explicit restoration recommendation and must be passed by the generated app when the accepted design uses this composition. Likewise, 20dp is an explicit icon size inside the SDK-owned 32dp leading slot; omitting the icon modifier retains the Icon/painter's native sizing behavior.

| Property                    | Recommendation and owner                                                                   |
| --------------------------- | ------------------------------------------------------------------------------------------ |
| Item minimum height         | `Modifier.heightIn(min = 48.dp)`, including text-only items; this is not a fixed height    |
| Item content padding        | `PaddingValues(8.dp)` for icon rows; 16dp start in the text-only example                   |
| Leading icon                | `Modifier.size(20.dp)` inside the 32dp slot                                                |
| Leading slot-to-text gap    | `horizontalArrangement = Arrangement.spacedBy(4.dp)`                                       |
| Space between sibling items | `Arrangement.spacedBy(4.dp)` on the parent list, outside each selected surface             |

A padding-only override does not cancel minimum height 48dp. An explicitly designed height or minimum height takes precedence; do not combine a conflicting 48dp constraint with it. Preserve row width, shape and selected background ownership; item-level `padding` is not a substitute for `contentPadding`.

For the full-height sidebar/page composition, retain the established recommendations when the corresponding design values are unspecified: sidebar width 316dp and header title band 96dp. Inside the component's own horizontal 24dp, match the header title's extra start inset to the first navigation child's visible start: 8dp when that child starts with an icon slot, or 16dp in the text-only composition. With the inherited 34dp title line height, vertical centering leaves 31dp above and below; do not add 31dp padding on top of the 96dp band. Optional global search aligns with the component content edge and has a 28dp gap below it. Without search, omit that gap. Keep the header to one identity title, an optional short identity subtitle and optional global search. The primary title inherits `displaySmall` and header color; the short subtitle uses `PicoTheme.typography.labelMedium` (12/16, 600) and `labelSecondary`. Center that group within 96dp. Global search fills the available 268dp content width at the recommended 316dp sidebar width.

## Grouping

The main [Navigation example](Examples.kt) uses an untitled first group and a titled Collections section. Its header owns the gap below search. A plain `Column` groups the first items and applies their row gap. Later titled sections keep the SDK's 16dp group top and 2dp title top insets when the section owns that spacing.

If the first group has a visible title, restore it as a section and set each top inset to the accepted value. This example uses zero extra space before the group and zero top padding inside the title, keeping the other title insets.

```kotlin
SideNavigationSection(
    title = { Text("Media") },
    contentPadding = PaddingValues(top = 0.dp),
    titlePadding = PaddingValues(start = 16.dp, top = 0.dp, end = 8.dp, bottom = 14.dp),
) {
    // First group's navigation items.
}
```

For spacing-only groups, put this layout inside `SideNavigation`. The outer column controls the group gap. Each inner column controls its row gap. Use `NavigationItemWithIcon` for the 20dp icon rows shown in the spacing-only Preview. When an accepted design includes a custom group header or separator, place it in the wrapper column and keep one shared destination ID for all items.

```kotlin
Column(verticalArrangement = Arrangement.spacedBy(32.dp)) {
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        // First group's navigation items.
    }
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        // Second group's navigation items.
    }
}
```

## Leading icons and text insets

`NavigationItemWithIcon` in [Examples.kt](Examples.kt) centers a 20dp glyph in the SDK-owned 32dp slot in the recommended composition. The standalone `FilledIconNavigation` example applies the optional `iconBackground` to a circular `Box` in `leading`. An omitted color gives a transparent slot. Restore the slot's fill separately from the row's state colors.

For icon rows, use `PaddingValues(8.dp)` and `Arrangement.spacedBy(4.dp)` inside the item. The leading slot and header title start at 32dp. The text starts at **24 + 8 + 32 + 4 = 68dp** from the sidebar edge. `TextOnlyNavigation` applies 16dp inside each item and the header, so all labels start at **24 + 16 = 40dp**.

Resolve Preview icon names to their delivered files using [Resource loading](../../common/resource-loading.md). Pass the loaded Painters, accepted size and color, and actual app state and search callbacks. Restore each declared leading and trailing slot. For a text-only item, omit the leading slot.

## Restoration notes and comments

`ColoredNavigationItem` in [Examples.kt](Examples.kt) uses `SideNavigationItemDefaults.colors(unselectedContainerColor, unselectedContentColor, selectedContainerColor, selectedContentColor)` with named arguments. Pass the design's actual state palette and keep child Text/Icon colors inherited. Its `selected` value must match the navigation state; setting `selected` alone does not implement a custom palette. See [Text and colors](../../common/text-and-colors.md#from-design-values-to-component-calls).

Native navigation does not manage selection. Selection drives the accepted page TitleBar and body together. Preserve global-search ownership. SideNavigation already owns horizontal 24dp; do not double it in the host/header. Parent item gap and item contentPadding are separate. Use the recommendations above for unspecified item/header values; explicit design values take precedence. Keep inherited header typography and colors unless explicitly overridden.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

Each studio item declares its selected and unselected colors. A monochrome Icon inherits the item foreground. A full-color Image retains its artwork.

The header belongs to SideNavigation. Each item carries its selected state; item content, leading and trailing children inherit that state’s foreground. Wire navigation on the caller’s item modifier.

## SDK parameters and restoration

| Owner | Parameter | Type | Default | Purpose / Web declaration |
| --- | --- | --- | --- | --- |
| All | modifier | Modifier | Modifier | Layout on the corresponding node. Item navigation uses the caller's clickable modifier. |
| Navigation | scrollState | ScrollState | rememberScrollState() | Body scroll position. The header stays above the scroll area. |
| Navigation | contentPadding | PaddingValues | 24dp horizontal | Inset for both header and destinations. |
| Navigation | headerColor | Color | labelSecondary | `header-color`; header text inherits displaySmall. |
| Navigation | header / content | BoxScope / ColumnScope composable | null / required | `slot="header"` and `slot="content"`. |
| Section | contentPadding / titlePadding | PaddingValues | top 16dp / start 16, top 2, end 8, bottom 14dp | Section edges / title edges; use `title-padding-*` for title overrides. |
| Section | sectionColor | Color | labelQuaternary | `section-color` on the section; title inherits titleSmall. |
| Section | title / content | BoxScope / ColumnScope composable | both required | `slot="title"` and `slot="content"`. Untitled groups can use a Column. |
| Item | selected | Boolean | required | `selected`; caller owns the active destination. |
| Item | horizontalArrangement | Arrangement.Horizontal | spacedBy(8.dp) | `gap` between leading, content and trailing. |
| Item | shape / contentPadding | Shape / PaddingValues | rounded RadiusHuge / 8dp | `corner-radius` or `shape-polygon`; `content-padding` and edge overrides. |
| Item | colors | SideNavigationItemColors | SideNavigationItemDefaults.colors() | Selected and unselected content/container colors. |
| Item | leading / trailing / content | BoxScope composables | null / null / required | Corresponding named slots. Leading and trailing have 32dp minimum bounds. |

## Style examples

- **Color only** (`palette-nav`, `ColorOnlyLibrary`) uses the default item shape. Its 20dp monochrome Icons and labels inherit the active or inactive foreground. Selection changes the row fill and foreground together.
- **Print studio** (`studio-nav`, `PrintStudio`) uses 8dp item corners and a titled first Section. Each item links to its page through `aria-controls`. The leading slot reads `../ListItem/paper-stock.svg` or `ink-swatches.svg` as a full-color Image at 32×32dp. The matching detail card reuses the same painter at 64×64dp.

Both examples have a 316dp sidebar and a 96dp header. The 24dp sidebar inset, 8dp row padding, 32dp leading slot and 4dp gap put labels at 68dp. The SDK leading and trailing boxes accept composable content and have a minimum size of 32dp. A wider thumbnail expands the slot. An explicit item radius maps to `SideNavigationItem(shape = RoundedCornerShape(...))`. Percentage polygons follow the shared GenericShape mapping.
