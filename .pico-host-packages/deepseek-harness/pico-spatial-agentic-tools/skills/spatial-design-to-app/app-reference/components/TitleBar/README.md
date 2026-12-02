# TitleBar — App restoration

Preview component: `sui-title-bar`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `title`, `modifier`, `leadingActions`, `trailingActions`, `contentPadding`, `leadingGap`, `trailingGap`, `titleAlignment`, `colors`.

## Design to native mapping

| Design decision                                  | Native implementation                                              |
| ------------------------------------------------ | ------------------------------------------------------------------ |
| `title / title-node-id`                          | title lambda; locate the referenced primary title descendant       |
| `leading / trailing children`                    | leadingActions / trailingActions; each can emit multiple controls  |
| `props.alignment: "center"`                      | `titleAlignment = TitleAlignment.Center`                           |
| `props.alignment: "center-in-bar"`               | `titleAlignment = TitleAlignment.CenterInBar`                      |
| `title-font-weight / textStyle.overrides.weight` | only primary Text.fontWeight                                       |
| `colors`                                         | TitleBarDefaults.titleBarColors or explicit accepted slot override |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

Read `title-alignment` on the Web element and pass the matching `TitleAlignment` enum to `titleAlignment`. Earlier previews may use the `alignment` alias. Restore the alignment established by the accepted design.

## Recommended restoration baseline

These are this chain's recommended values, not SDK defaults. Use an explicit design value first; otherwise apply the recommendation below. Properties without a recommendation keep their Native defaults. Each override changes only its own property.

- Primary title: explicitly use `fontWeight = FontWeight.Bold` (700). Keep its font family, size, line height and content color inherited unless the design overrides them. Do not apply the weight to the whole title slot or SearchField.
- Alignment: restore the accepted design's alignment; when unspecified keep the Native default. Do not choose alignment again from the composition.

For example, the design weight 500 replaces the primary-title recommendation; a color-only or spacing-only override leaves weight 700 intact. These documented baseline values do not require invented user/Figma override evidence.

The examples show the four reference layouts and a title with search. Supply only content present in the accepted design. The established sidebar/page composition recommends page-body padding top 0 and start/end/bottom 32dp; that padding belongs to the body, never to the TitleBar or the whole window. Preserve explicit design padding.

## Action and layout examples

`HeadingWithLeadingAction` shows the close/back composition. Use a Small `IconButton` (`size = IconButtonDefaults.Small`) with an 18dp icon in `leadingActions`; supply the accepted icon resource, a localized `contentDescription` and the real callback. Use the same control form for familiar trailing icon actions. Do not substitute a text `Button` or a long visible label for close/back. A description such as "Close and return to diagnostics" belongs in accessibility semantics; focus restoration belongs in the callback. Page commands such as create/add may use a text Button in trailingActions; form submissions stay with their task. Label length alone does not determine placement.

Keep the component's baseline minimum height of 96dp and horizontal content insets of 24dp. Do not force a shorter height such as 88dp or wrap the TitleBar and body in shared padding. `contentPadding` controls the bar's own insets; body padding is separate. Restore a supported, explicit accepted override on the corresponding region only; report conflicts with component constraints rather than silently compressing the bar.

## Restoration notes and comments

The sample assumes this title/search relationship and fixed search width were accepted; use the accepted values. Preserve the Spacer explanation when this pattern applies. Do not reselect alignment, flatten title content, or add title-slot padding to balance it. Keep page body padding on the body rather than the page chrome.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

## SDK parameters

The SDK declares three content slots: required `title` and optional `leadingActions` and `trailingActions`. Navigation and search are supplied by the caller inside these slots.

| SDK parameter | Type | Default | Web and restoration |
| --- | --- | --- | --- |
| `title` | `@Composable BoxScope.() -> Unit` | Required | `slot="title"`. A custom title group supplies its own Row or Column. |
| `leadingActions`, `trailingActions` | Nullable composable RowScope slots | null | Direct children in `leading-actions` and `trailing-actions`. |
| `contentPadding` | `PaddingValues` | 24dp horizontal, 0dp vertical | `content-padding` or `padding-start/end/top/bottom` on the bar. |
| `leadingGap`, `trailingGap` | `Dp` | 8.dp each | `leading-gap` and `trailing-gap`. Each controls its action row and the corresponding title inset in Center mode. |
| `titleAlignment` | `TitleAlignment` | Center | Center places the title at the start of the remaining space. CenterInBar centers it in the padded bar. |
| `colors` | `TitleBarColors` | `titleBarColors()` | `title-color`, `leading-color`, `trailing-color` supply the respective slot colors. Buttons can specify their own colors. |
| `modifier` | `Modifier` | Modifier | Shared layout rules. Default minimum height is 96dp. |

The separate library example groups the primary title and secondary text inside the caller’s title slot. The search field and transparent Regular Create button are both 48dp high. Create belongs to the trailing action slot. The caller paints the dark teal background around the bar.

Preview page titles use the recommended weight 700 and inherit the remaining title typography. Destination labels keep their own weight.

Preview IDs and matching Kotlin functions: [CenteredSettingsTitle](../../../../pico-spatial-app-designer/design/design-reference/components/TitleBar/preview.html#titlebar-default) · [LibrarySearchBar](../../../../pico-spatial-app-designer/design/design-reference/components/TitleBar/preview.html#titlebar-search).

## Four basic layouts

| Preview | Title slot | Action slots |
| --- | --- | --- |
| Centered title | Short title with `CenterInBar` | Back, Favorite and Share |
| Centered navigation | Six selectable text destinations with `CenterInBar` | Back and Add |
| Title with grouped actions | Short title at the start of the remaining space with `Center` | Back, with zoom controls and Share separated by a vertical divider |
| Browse and search | Four selectable text destinations with `Center` | A SearchField in the trailing slot |

The caller owns the selected destination and the search query. Each row is a separate example.

When search and a peer action should have equal height, use a Regular Button alongside the default SearchField (48dp at standard typography) and center them vertically. [SearchField row sizing](../SearchField/README.md#matching-heights-in-a-row).
