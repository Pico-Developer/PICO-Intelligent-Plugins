# SideNavigation

A vertical list of page destinations. Each item selects a page in the adjacent content region; update that page's TitleBar and body together while keeping navigation visible. Use an in-page filter when the intent is only to filter the current collection.

## When to use

- **Use for:** the main destinations of a large window, three or more.
- **Don't use for:** two or three sibling views (use `SegmentControl`), a bar above the window (use `TabBar`), a list of content (use `ListItem`).
- **Alternatives:** `TabBar` for a handful of top-level destinations.
- Group related destinations with spacing or a short title; keep secondary navigation to one level.

## Recommended layout and examples

Start with [Simple grouping, no Section Header](preview.html#grouped-example) for the recommended icon item layout. Choose the existing search or text-only example when that composition applies. Read concrete layout values from the existing example markup and styles. When a design omits a layout value, use the corresponding example's recommendation. An explicit design value overrides only that property; retain SDK defaults for properties without a recommendation. Apply recommended values explicitly. SideNavigation already supplies 24dp horizontal padding on each side; avoid adding it again in the host or header.

Example labels, palettes and artwork are sample choices. Use the actual application's content and accepted appearance.

| Example                                                                          | Use it for                                                                       |
| -------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- |
| [Simple grouping, no Section Header](preview.html#grouped-example)               | Recommended icon item layout and spacing-only groups.                            |
| [With search and Section Header](preview.html#plan-example)                      | Global search and a later titled group; the header owns the gap below search.    |
| [No Leading Icon, includes secondary navigation](preview.html#text-only-example) | Aligned text-only destinations, lighter secondary labels and a disclosure arrow. |

The existing [Color only](preview.html#palette-example) and [Print studio](preview.html#titled-example) style examples illustrate explicit appearance overrides. Their palettes, corners and thumbnails are demonstration choices.

## Composition and selection

Keep the sidebar at full page height, with the selected page's TitleBar above its own body. All destinations share one window and one selection scope. Keep the header to an identity title, an optional short identity subtitle and optional global search. For search ownership, follow [search placement](../../../layout-2d.md#search-and-query-placement).

Compose all groups inside the same navigation. Untitled groups use plain columns; titled groups use `sui-side-navigation-section`. Parent lists own sibling/group gaps, items own content padding, and sections own their title insets. Custom group headers or separators belong in wrappers inside that navigation. When filtering, hide any titled group whose destinations are all hidden.

The text-only variant demonstrates one level of secondary destinations beneath a parent. Its arrow controls visibility independently of selection. Use meaningful delivered icons for icon destinations; omit the leading slot when a destination has no icon. A monochrome Icon inherits the active foreground, while a full-color Image retains its artwork.

## Web API

- `<sui-side-navigation>` attributes: `items` (comma list), `icons`, `selected-index`, `header`. Or compose `sui-side-navigation-item` children in plain containers or titled `sui-side-navigation-section` elements. Use child items and explicit leading slots for the recommended per-item overrides; `items` shorthand does not forward them.
- Events: `select` (`detail.index`, `detail.value`). `value` uses the item's `value` attribute, falling back to its label. `index` / `selected-index` follow a flat, zero-based order: shorthand items first, then child items in DOM order, including sections.
- Use stable destination values and one initial `selected` child, or set `selected-index` on the container. Keep all sections in that container; a section provides layout/title only. Separate navigation containers have separate selection scopes.

The Simple grouping example declares its circular background directly on each leading `sui-icon`: `custom-width="32"`, `custom-height="32"`, `content-padding="6"`, `shape-kind="circle"` and `surface-color="var(--sub-denimblue-60)"`, with `size="20"`. The background is 32dp and the artwork is 20dp. Change `surface-color` for the icon background; use `tint` only for an explicit artwork foreground override. See the [native background mapping](../../../../../spatial-design-to-app/app-reference/components/SideNavigation/README.md#leading-icons-and-text-insets).

## Native mapping

Inside native `SideNavigation`, map the header to `header`, untitled groups to a `Column`, and titled groups to `SideNavigationSection` with a `title` lambda. The caller maintains one shared destination ID and uses each item's clickable modifier to update it. Apply the accepted example's overrides through the corresponding item/parent parameters. See [native calls and Examples.kt](../../../../../spatial-design-to-app/app-reference/components/SideNavigation/README.md) for implementation details.

## SDK defaults

These are component defaults, distinct from the example layout recommendations:

- Header: `displaySmall` (28/34, 700), `labelSecondary`. Section title: `titleSmall`, `labelQuaternary`.
- Item: `bodyLarge`, rounded radius 24, selected `fillSecondary` with `labelPrimary`, and a transparent unselected surface. Leading/trailing slots have minimum 32×32 bounds and expand for wider content.
- Web icon shorthand uses 24px. The built-in item minimum of 48 applies to width; bare text-only rows can be 36 high. Explicit example minimum heights remain caller-applied recommendations.
- Web shows a 12% pressed overlay; device hover is native.

## SDK parameters and restoration

| Owner      | Parameter                     | Type                              | Default                                        | Purpose / Web declaration                                                               |
| ---------- | ----------------------------- | --------------------------------- | ---------------------------------------------- | --------------------------------------------------------------------------------------- |
| All        | modifier                      | Modifier                          | Modifier                                       | Layout on the corresponding node. Item navigation uses the caller's clickable modifier. |
| Navigation | scrollState                   | ScrollState                       | rememberScrollState()                          | Body scroll position. The header stays above the scroll area.                           |
| Navigation | contentPadding                | PaddingValues                     | 24dp horizontal                                | Inset for both header and destinations.                                                 |
| Navigation | headerColor                   | Color                             | labelSecondary                                 | `header-color`; header text inherits displaySmall.                                      |
| Navigation | header / content              | BoxScope / ColumnScope composable | null / required                                | `slot="header"` and `slot="content"`.                                                   |
| Section    | contentPadding / titlePadding | PaddingValues                     | top 16dp / start 16, top 2, end 8, bottom 14dp | Section edges / title edges; use `title-padding-*` for title overrides.                 |
| Section    | sectionColor                  | Color                             | labelQuaternary                                | `section-color` on the section; title inherits titleSmall.                              |
| Section    | title / content               | BoxScope / ColumnScope composable | both required                                  | `slot="title"` and `slot="content"`. Untitled groups can use a Column.                  |
| Item       | selected                      | Boolean                           | required                                       | `selected`; caller owns the active destination.                                         |
| Item       | horizontalArrangement         | Arrangement.Horizontal            | spacedBy(8.dp)                                 | `gap` between leading, content and trailing.                                            |
| Item       | shape / contentPadding        | Shape / PaddingValues             | rounded RadiusHuge / 8dp                       | `corner-radius` or `shape-polygon`; `content-padding` and edge overrides.               |
| Item       | colors                        | SideNavigationItemColors          | SideNavigationItemDefaults.colors()            | Selected and unselected content/container colors.                                       |
| Item       | leading / trailing / content  | BoxScope composables              | null / null / required                         | Corresponding named slots. Leading and trailing have 32dp minimum bounds.               |

## Related guidance

Read [general rules](../../general-rules.md), [local icons](../../assets/icons/README.md), [shape mapping](../../modifiers.md) and [browser/native limitations](../../runtime/README.md#browsernative-differences) as applicable.
