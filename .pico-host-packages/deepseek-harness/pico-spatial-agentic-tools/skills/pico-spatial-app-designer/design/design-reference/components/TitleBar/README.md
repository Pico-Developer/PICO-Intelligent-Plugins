# TitleBar

The top bar serving its owning page or content view. At least 96 high, 24dp horizontal padding.

Whether TabBar or SideNavigation changes the page, update the page's TitleBar composition and
body together: its applicable title, introduction, state, local switching, search scope and actions
belong to the selected page. A shared implementation can render these changing values; do not
retain a fixed application header while adding another page header in the body. Keep needed
application/account identity in an appropriate separate region, such as the SideNavigation header.

In a SideNavigation layout, place the selected page's TitleBar above its own body, not above the
sidebar/page pair. A destination without a sidebar can use the full page width. TitleBar is
optional; neither a separate text title nor a TitleBar for every column is required.

## Details

- Title `titleLarge` (20/26, 600) in `labelSecondary`. Leading and trailing actions are rows with 8 gaps in `labelPrimary`.
- `TitleAlignment.Center` (default) puts the title after the leading actions with 8dp padding. `CenterInBar` centers it across the whole bar.

## When to use

- **Use for:** expressing the current page's scope through a suitable combination of title, introduction, state, local navigation, search and a few page actions. Put navigation/exit actions such as back and close in leading actions; prefer trailing actions for page-level commands such as create, add, done and more. Item-specific actions belong with the item or its details; groups of task tools belong in `Toolbar`.
- **Don't use for:** section headings inside content, top-level destination navigation (use `TabBar`), a toolbar of editing tools (use `Toolbar`), or a collection of global application metrics.
- **Alternatives:** `Toolbar` for tools, `Sheet` which has its own title bar.
- **Do:** one or two actions on each side; explicitly use Small for peer icon actions. A page command needing words can use a text Button in trailing actions. Form submissions stay with the form; label length alone does not move a page command into the body.
- Keep a long title readable without colliding with actions. This Plan supports a current-page search field in the title region; use the composed example below.

## Web API

- `<sui-title-bar>` attributes: `title-alignment` (`Center` or `CenterInBar`), `width`, `title-color`, `leading-color`, `trailing-color`. Supply the title, leading controls and trailing controls using `title`, `leading-actions` and `trailing-actions` slots.

## Component-only preview

Basic usage starts with a plain centered title, followed by the four reference layouts below.

## Page compositions

Use the composition chosen in the [page layout](../../../layout-2d.md#3-common-page-layout-patterns).
TitleBar serves the current page, not an application-title template. Select only the elements
that help users understand or act within that page; no fixed combination of title and actions
is required:

| Page task | Suitable top composition |
| --------- | ------------------------ |
| Browse a collection | Local categories and search, with no extra text title when these express the scope. |
| Manage applications selected from SideNavigation | App Management title and relevant status/actions; Installed / Not Installed can sit immediately below as a local content switch. |
| Inspect an object | Object name, useful introduction or state, and object-related actions. |
| Monitor a selected scope | Scope, relevant changing state, time/view selection and page actions. |

Use appropriate selection/search controls for local navigation; do not embed a second top-level
TabBar. Compose supported slots and layout with the relevant components, without changing their
APIs or forcing every control onto one row. Keep detailed metrics, resource cards and records in
the body. When a text title is useful, name the page, object, task or content scope.

An optional introduction explains this page's purpose or scope. Keep it in the page header,
with the title when present, rather than as a standalone body row. Section descriptions, empty
states and operation instructions stay with their own content or controls. Omit unnecessary
introductions and do not displace one into the body just to make room for search. See
[content ownership and expression](../../general-rules.md#content-ownership-and-expression).

Keep a single page header composition. When a text title is present, the primary page title is recommended at weight **700**; the reference default `titleLarge` remains **600**. Apply 700 only to the title, not the whole component or its search field. Keep family, size and line height inherited for the primary title.

Use the alignment specified by the design. The default `Center` places title content at the start of the space between the actions. `CenterInBar` centers the title across the padded bar independently of either action group. Check that long titles and large action groups fit together.

For a centered icon/title composition, size the title group to its content. `center-in-bar` positions the group within the bar; `align-items:center` only aligns the icon and text vertically inside this row. A full-width group with start-aligned children still leaves the visible title at the start. Use the following composition; see [CE-009](../../../counterexamples.md#ce-009-centered-title-container-with-start-aligned-content) for the two independent failure modes.

```html
<sui-title-bar title-alignment="CenterInBar">
  <div slot="title" class="title-copy">
    <img src="calendar.svg" alt="" />
    <sui-text text="Calendar" font-weight="700"></sui-text>
  </div>
</sui-title-bar>
```

```css
.title-copy {
  display: flex;
  align-items: center;
  gap: 12px;
  width: max-content;
  max-width: 100%;
}
.title-copy img {
  width: 28px;
  height: 28px;
}
```

Supply the actual delivered icon path. Full-width groups remain valid for search layouts or when their children are explicitly centered; `width:100%` alone is not a defect.

A CenterInBar title can overlap asymmetric actions. Use the remaining title region for a search field. Keep the title group and interactive current-page search in the normal title slot with `title-alignment="Center"`. Global search across destinations belongs in SideNavigation. Search combined with multiple filters may form a content-top query region; see [search placement](../../../layout-2d.md#search-and-query-placement).

```html
<div style="background:#192E33;border-radius:16px">
        <sui-title-bar id="titlebar-search" title-alignment="Center" title-color="#FFFFFF" trailing-gap="12">
          <div slot="title" class="title-search-layout" style="display:flex;align-items:center;width:100%;gap:16px">
            <div style="flex:1;display:flex;flex-direction:column">
              <sui-text font-weight="700" text="Library"></sui-text>
              <sui-text text="Personal collection" text-style="bodyMedium" color="#BDCFD0"></sui-text>
            </div>
            <sui-search-field id="title-search" action="searchLibrary" width="280" background-color="#DEE9E8" focused-color="#FFFFFF" text-color="#192E33" placeholder-color="#485F63" semantic-label="Search library"><sui-text slot="placeholder" text="Search library"></sui-text></sui-search-field>
          </div>
          <sui-button id="title-create" action="createLibraryItem" slot="trailing-actions" size="regular" container-color="transparent" content-color="#FFFFFF"><sui-icon slot="leading-icon" name="ic_plus" size="16"></sui-icon><sui-text text="Create"></sui-text></sui-button>
        </sui-title-bar>
      </div>
```

The `title` slot owns the title and fixed-width search; the title group flexes into remaining space. The trailing slot owns Create, a command for this page. The preview uses a transparent Regular Create button to match the search field height. Preserve enough width for these regions; the Preview uses a labelled 720px minimum example width and horizontal scrolling on narrower reference viewports.

Below this bar, normal page content starts with top padding 0 and start/end/bottom 32. Do not apply that body padding to the whole window or sidebar.

## Preview and shared rules

[Open this family’s preview](preview.html) and inspect the composition matching the page you are designing, including its icon actions and slots. For page switching, also open the [SideNavigation Preview](../SideNavigation/preview.html) and exercise **Plan recommendation · sidebar and page**: each selection changes the adjacent page title and content together. Read the example markup/styles as well as this README. See [general rules](../../general-rules.md), [local icons](../../assets/icons/README.md), and [browser/native limitations](../../runtime/README.md#browsernative-differences).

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

Preview IDs and matching Kotlin functions: [CenteredSettingsTitle](preview.html#titlebar-default) · [LibrarySearchBar](preview.html#titlebar-search).

## Four basic layouts

| Preview | Title slot | Action slots |
| --- | --- | --- |
| Centered title | Short title with `CenterInBar` | Back, Favorite and Share |
| Centered navigation | Six selectable text destinations with `CenterInBar` | Back and Add |
| Title with grouped actions | Short title at the start of the remaining space with `Center` | Back, with zoom controls and Share separated by a vertical divider |
| Browse and search | Four selectable text destinations with `Center` | A SearchField in the trailing slot |

The caller owns the selected destination and the search query. Each row is a separate example.

When search and a peer action should have equal height, use a Regular Button alongside the default SearchField (48dp at standard typography) and center them vertically. [SearchField row sizing](../SearchField/README.md#matching-heights-in-a-row).

In the dark Library example, the white plus and Create label identify the transparent trailing action. See the shared [button background guidance](../../general-rules.md#button-backgrounds-on-the-actual-surface).
