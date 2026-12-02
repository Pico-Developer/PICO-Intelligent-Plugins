# SideNavigation

A vertical list of page destinations. The component already supplies 24dp horizontal content padding; its internal minimum width is 100dp.

Each SideNavigationItem selects a distinct page in the adjacent content region. Switch that page's TitleBar and body together, including its title, applicable subtitle/actions and content sections, while keeping the navigation visible. These pages share the same window; they do not require separate native windows or duplicated TitleBar implementations. Page-specific sections such as a featured collection belong only to the corresponding page. Use an in-page filter control when the intent is only to filter the current page's collection.

## Details

- Header `displaySmall` (28/34, 700) in `labelSecondary`. Sections have 16 top padding and a `titleSmall` title in `labelQuaternary` (padding 16/2/8/14).
- Items: radius 24, padding 8, gap 8, `bodyLarge`; leading and trailing boxes at least 32x32. Web icon shorthand renders at 24px. The recommended examples explicitly size their icons to 20px. Selected `fillSecondary` with `labelPrimary`; unselected transparent. The built-in 48 minimum applies to width, so bare text-only rows can be 36 high.
- Items show the 12% pressed overlay on the web; on device hover is native.

## When to use

- **Use for:** the main destinations of a large window, three or more.
- **Don't use for:** two or three sibling views (use `SegmentControl`), a bar above the window (use `TabBar`), a list of content (use `ListItem`).
- **Alternatives:** `TabBar` for a handful of top-level destinations.
- **Do:** group related destinations with spacing or a short section title.
- **Don't:** nest items more than one level.

## Web API

- `<sui-side-navigation>` attributes: `items` (comma list), `icons`, `selected-index`, `header`. Or compose `<sui-side-navigation-item>` children in plain containers or titled `<sui-side-navigation-section>` elements.
- Events: `select` (`detail.index`, `detail.value`). `value` uses the item's `value` attribute, falling back to its label. `index` / `selected-index` use a flat, zero-based order across the whole navigation: shorthand items first, then child items in DOM order, including all sections.
- The Web container keeps one selected destination across these items. Use one initial `selected` child, or set `selected-index` on the container. Keep all sections inside that same container; each separate navigation has its own selection scope. A section provides layout/title only.

## Grouped destinations

Compose all groups inside one navigation. For an untitled first group, put the items directly in the navigation or wrap them in a plain column to set the row gap. Give later groups a `<sui-side-navigation-section label="…">` when they have a visible title.

```html
<sui-side-navigation header="Library">
  <div style="display:flex;flex-direction:column;gap:4px">
    <sui-side-navigation-item label="Books" value="books" selected></sui-side-navigation-item>
    <sui-side-navigation-item label="Photos" value="photos"></sui-side-navigation-item>
  </div>
  <sui-side-navigation-section label="Collections">
    <sui-side-navigation-item label="Favorites" value="favorites"></sui-side-navigation-item>
  </sui-side-navigation-section>
</sui-side-navigation>
```

Selecting Favorites clears Books. Use stable destination values and keep all groups in the same navigation. When filtering, hide any titled section whose items are all hidden.

For **spacing-only groups**, wrap each list of items in a plain column and use an outer column for the group gap. The [spacing-only preview](preview.html#grouped-example) shows a 32px group gap and 4px row gaps. A titled section has its own 16px top inset. If an outer layout owns the same gap, set the section's `padding-top="0"`.

For a **titled first group**, use `<sui-side-navigation-section label="Media">` around the first group. Use `padding-top` for the group top inset and `title-padding-top` for the title's top inset. The [titled sections example](preview.html#titled-example) sets both to zero for the first group.

If an accepted design calls for a custom group header or separator, compose it in a plain wrapper inside the same `sui-side-navigation`. Keep the destinations as `sui-side-navigation-item` children so they continue to share selection across groups.

### Native SDK mapping

Inside native `SideNavigation`, put untitled items in a `Column` and titled groups in `SideNavigationSection`. Use a shared destination ID for every item's `selected` and update that ID with `Modifier.clickable`. Map the header and group title separately to the `header` and `title` lambdas.

### Leading icon background

Prefer an icon and label for ordinary destinations. Use a consistent icon treatment within a navigation. The standalone Reading list example shows the filled variant. Center its 20dp Icon in a 32dp circular Box in the leading slot. The Box paints the icon background and the item paints the selected row. Both filled and transparent icons keep labels at 68dp. The separate text-only example uses a 40dp start inset.

## Plan recommendation: a full-height sidebar beside the page

Keep the sidebar at full page height. Put the current right page's TitleBar above its own body, not above the sidebar/page pair. Supply the sidebar header through Web `slot="header"` / native `header`. Use a 316dp sidebar for this standard composition. Its title band is 96 high: one 34-high line centered with 31 above/below. Align the header's visible start with the first navigation child's visible start: use an extra 8 inset when the first child starts with an icon slot, or 16 in the text-only composition below. Preserve the reference header type/color. Global SearchField follows with no extra top inset; use a 28 gap below search. Without search, omit that gap. Search fills the component content width (268dp for the 316dp sidebar). The search edge aligns with SideNavigation's content edge, already inset by 24dp, not the inset title text.

The untitled first group follows the header/search region directly. Set a first section's top insets separately when that group has a visible title. Later titled groups use the 16px section top and 2px title top by default.

### Padding ownership

The Web component and native SideNavigation already provide the horizontal 24dp. Apply the extra inset inside the header title container. In icon rows, the header title and the leading slot's start edge align at **24 + 8 = 32dp**. In the [text-only example](preview.html#text-only-example), the header title and item labels align at **24 + 16 = 40dp**.

| Space                            | Owner                        | Application setting                                                                          |
| -------------------------------- | ---------------------------- | -------------------------------------------------------------------------------------------- |
| Navigation horizontal inset      | SideNavigation internals     | Already 24dp on each side; no repeated outer padding                                         |
| Header title's extra start inset | Header title container       | Match the first child's visible start: 8dp with an icon slot; 16dp for the text-only example |
| Item content inset               | SideNavigationItem internals | 8dp on all sides with icons; 16dp start in the text-only example                             |
| Leading slot-to-text gap         | SideNavigationItem internals | 4dp                                                                                          |
| Space between items              | Parent list                  | 4dp gap, outside selected item surfaces                                                      |

For icon rows, use `content-padding="8" gap="4"` in Web and `contentPadding = PaddingValues(8.dp)` with `horizontalArrangement = Arrangement.spacedBy(4.dp)` in native. With a 32dp leading slot, navigation text starts at **24 + 8 + 32 + 4 = 68dp** from the sidebar edge. Use parent `gap:4px` or `Arrangement.spacedBy(4.dp)` for sibling spacing. Apply item insets through `contentPadding` in native.

Keep the header to one identity title, an optional short identity subtitle and optional global search. The primary title inherits `displaySmall`/header color; the optional short subtitle uses `labelMedium` (12/16, 600) and `labelSecondary`. Center the title/subtitle group together within 96dp instead of retaining the single-line 31dp padding. Give the header and optional subtitle stable IDs so their relationship can be read from the Preview. Do not add introductions, counts or status lines just to fill the header; place required information with the content it describes. If both sidebar and page search are present, give them distinct, clear search scopes rather than duplicating the same search. Simple current-page search preferably uses TitleBar; search with multiple filters can use a content-top query region. See [search placement](../../../layout-2d.md#search-and-query-placement).

| Value                      | Reference baseline above         | This Plan's explicit recommendation                                   |
| -------------------------- | -------------------------------- | --------------------------------------------------------------------- |
| Item minimum height        | Text-only can be 36; icon row 48 | Minimum 48 even without icon                                          |
| Item padding               | 8 all around                     | 8 all around with icons; text-only example starts at 16               |
| Icon glyph size            | Web shorthand uses 24px          | Explicitly 20 inside the 32 leading slot                             |
| Leading slot-to-text gap   | 8                                | 4                                                                    |
| Sibling gap                | No guaranteed 4 gap              | Parent list gap 4                                                     |
| Sidebar width              | Caller supplies it               | 316dp                                                                 |
| Header/search organization | Caller supplies it               | 96 title band; optional search; 28 below search                       |
| First group                | Caller supplies its structure    | Untitled in the main example; titled variant sets explicit top insets |

Use child items and explicit leading slots when applying these values; the `items` shorthand does not forward per-item overrides, and `leading-icon` retains the 24px Web shorthand icon default:

```html
<div style="display:flex;flex-direction:column;gap:4px">
  <sui-side-navigation-item
    label="Library"
    default-min-height="48"
    content-padding="8"
    gap="4"
    selected
  >
    <sui-icon slot="leading" name="ic_book" size="20" aria-hidden="true"></sui-icon>
  </sui-side-navigation-item>
  <sui-side-navigation-item
    label="Photos"
    default-min-height="48"
    content-padding="8"
    gap="4"
  >
    <sui-icon slot="leading" name="ic_image_fill" size="20" aria-hidden="true"></sui-icon>
  </sui-side-navigation-item>
</div>
```

Use meaningful local icons with navigation labels in generated pages, following the Preview's icon-and-label compositions. If a real item intentionally has no icon, do not reserve an empty icon slot or synthesize a first-letter icon. The 48 minimum still applies. Parent spacing stays outside each selected surface. Record item insets/minimum, list gap, sidebar width and header/search dimensions in Preview. Native explicitly applies `heightIn(min = 48.dp)`, item content padding and parent `spacedBy(4.dp)`; do not infer them from this reference's defaults.

## Preview and shared rules

Choose the Preview that matches the composition you are designing.

- [Section groups](preview.html#plan-example) shows an untitled first group, a Collections section and searchable destinations beside the spacing-only example.
- [Titled sections](preview.html#titled-example) shows Print studio with a titled first group and two material pages.
- [Spacing-only groups](preview.html#grouped-example) shows row and group gaps with shared selection.
- [Icon with a background](preview.html#icon-background-example) shows Reading list in its own navigation.
- [Text-only destinations](preview.html#text-only-example) shows the shared start inset for the header and labels.

See [general rules](../../general-rules.md), [local icons](../../assets/icons/README.md), and [browser/native limitations](../../runtime/README.md#browsernative-differences).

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
