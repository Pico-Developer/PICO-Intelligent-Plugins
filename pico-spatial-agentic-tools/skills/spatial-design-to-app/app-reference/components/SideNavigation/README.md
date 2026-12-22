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

### Simple grouping, no Section Header

The [Simple grouping, no Section Header example](../../../../pico-spatial-app-designer/design/design-reference/components/SideNavigation/preview.html#grouped-example), `Navigation`, is the first example in [Examples.kt](Examples.kt). It uses two untitled groups inside `SideNavigation`. The outer column controls the 32dp group gap. Each inner column controls its 4dp row gap. Use `NavigationItemWithIcon` for its 20dp icons inside 32dp leading slots. When an accepted design includes a custom group header or separator, place it in the wrapper column and keep one shared destination ID for all items.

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

### With search and Section Header

The [With search and Section Header example](Examples.kt), `WithSearchAndSectionHeader`, uses an untitled first group and a titled Collections section, with global search and shared query state. The header owns the 28dp gap below search. A plain `Column` groups the first items and applies their row gap. Later titled sections keep the SDK's 16dp group top and 2dp title top insets when the section owns that spacing.

For this search example, load the delivered [ic_search.svg](../../../../pico-spatial-app-designer/design/design-reference/assets/icons/svg/interaction/ic_search.svg) and pass its Painter as `searchIcon`. `WithSearchAndSectionHeader` uses it in `SearchField.leadingContent` at 20dp with `PicoTheme.colorScheme.labelQuaternary`. The SDK's omitted leadingContent uses a different internal resource. The search icon is decorative, without its own click handler. Filtering is case-insensitive after trimming the query, and hides a titled section when none of its destinations match. Filtering does not change the caller's selected destination.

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

## Leading icons and text insets

`Navigation` uses a 20dp icon inside a 32dp circular background for all four items. The sample fill `#c0d1ff99` maps to native ARGB `Color(0x99C0D1FF)`. `NavigationItemWithIcon` in [Examples.kt](Examples.kt) restores this appearance directly on the Icon with `Modifier.size(32.dp).background(color, CircleShape).padding(6.dp)`. When the background is omitted, the Icon uses its accepted artwork size and the SDK's leading slot centers it, as in the search example. Restore the icon background separately from the row's state colors; it is not an SDK default.

The Simple grouping Preview declares its icon background directly on each `sui-icon` with the supported Modifier attributes. `surface-color="var(--sub-denimblue-60)"` uses the sample `#c0d1ff99` token; supply a different color on the Icon when the accepted design requires it:

```html
<sui-icon slot="leading" name="ic_image_fill" size="20"
  custom-width="32" custom-height="32" content-padding="6"
  shape-kind="circle" surface-color="var(--sub-denimblue-60)"></sui-icon>
```

The 32dp outer bounds, circular fill and 6dp inset map to `Modifier.size(32.dp).background(Color(0x99C0D1FF), CircleShape).padding(6.dp)` on the native Icon, leaving 20dp for the artwork. `surface-color` describes a Modifier background; `tint` controls the artwork's foreground. The Preview runtime applies these attributes to the Icon surface, so this declaration needs no separate background wrapper or CSS class. See [Modifier mappings](../../../../pico-spatial-app-designer/design/design-reference/modifiers.md).

For icon rows, use `PaddingValues(8.dp)` and `Arrangement.spacedBy(4.dp)` inside the item. The leading slot and header title start at 32dp. The text starts at **24 + 8 + 32 + 4 = 68dp** from the sidebar edge. `NoLeadingIconWithSecondaryNavigation` applies 16dp inside each item and the header, so all labels start at **24 + 16 = 40dp**.

`NoLeadingIconWithSecondaryNavigation` includes Recent photos and Shared photos beneath Photos. Pass
the delivered down/right arrow Painters. Its trailing Min `IconButton` has a
transparent container and inherits the item's current foreground. The button
toggles only the child group's visibility, announces expanded/collapsed state and
switches its arrow and accessible label. Collapsing preserves the caller's selected
destination. Secondary labels change only `fontWeight` to 400; typography and state
foreground remain inherited. Parent and child lists each own their 4dp row gaps,
and secondary labels keep the same start inset as the primary labels.

Resolve Preview icon names to their delivered files using [Resource loading](../../common/resource-loading.md). Pass the loaded Painters, accepted size and color, and actual app state and search callbacks. Restore each declared leading and trailing slot. For a text-only item, omit the leading slot.

## Restoration notes and comments

`ColorOnly` and `PrintStudio` in [Examples.kt](Examples.kt) use `SideNavigationItemDefaults.colors(unselectedContainerColor, unselectedContentColor, selectedContainerColor, selectedContentColor)` with named arguments. Pass the design's actual state palette and keep child Text/Icon colors inherited. Each item's `selected` value must match the navigation state; setting `selected` alone does not implement a custom palette. See [Text and colors](../../common/text-and-colors.md#from-design-values-to-component-calls).

Native navigation does not manage selection. Selection drives the accepted page TitleBar and body together. Preserve global-search ownership. SideNavigation already owns horizontal 24dp; do not double it in the host/header. Parent item gap and item contentPadding are separate. Use the recommendations above for unspecified item/header values; explicit design values take precedence. Keep inherited header typography and colors unless explicitly overridden.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

`PrintStudio` places its two items directly in a plain column, matching the current Preview without a Materials section title or title insets. Each studio item declares its selected and unselected colors. A monochrome Icon inherits the item foreground. A full-color Image retains its artwork.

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

- **Style adaptation · Color only** (`palette-nav`, `ColorOnly`) uses the default item shape. Its 20dp monochrome Icons and labels inherit the active or inactive foreground. Selection changes the row fill and foreground together.
- **Style adaptation · Print studio** (`studio-nav`, `PrintStudio`) uses 8dp item corners and an untitled item group. Each item links to its page through `aria-controls`. The leading slot reads `../ListItem/paper-stock.svg` or `ink-swatches.svg` as a full-color Image at 32×32dp. The matching detail card reuses the same painter at 64×64dp.

`PrintStudio` takes the owning window's `windowWidth` in dp, corresponding to the Preview's viewport media query. At widths up to and including 740dp, it places navigation above the detail page, adds 16dp bottom padding to the navigation, and uses 16dp horizontal detail padding. Above 740dp, it uses a horizontal Row, full-height navigation and 32dp horizontal detail padding. Detail bottom padding stays 32dp in both layouts. The destination state belongs to `PrintStudio` above the layout branches, so resizing preserves the selection. Shared navigation and page helpers keep both layouts' artwork, colors and actions consistent.

Read `windowWidth` from the owning window's constraints before applying its outer content insets; do not use the width remaining beside the sidebar or the headset display width. For example, in the window content root:

```kotlin
BoxWithConstraints(Modifier.fillMaxWidth()) {
    // Import androidx.compose.foundation.layout.BoxWithConstraints.
    PrintStudio(inkSample, paperSample, windowWidth = maxWidth)
}
```

Both examples have a 316dp sidebar and a 96dp header. The 24dp sidebar inset, 8dp row padding, 32dp leading slot and 4dp gap put labels at 68dp. The SDK leading and trailing boxes accept composable content and have a minimum size of 32dp. A wider thumbnail expands the slot. An explicit item radius maps to `SideNavigationItem(shape = RoundedCornerShape(...))`. Percentage polygons follow the shared GenericShape mapping.
