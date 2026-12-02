# SearchField

A pill-shaped `TextField` for queries: 280 wide, at least 48 high, radius 100.

## Details

- Leading search glyph (20dp) tinted `labelQuaternary`; clear button while focused with text; Search is the keyboard action.
- Fill `fillTertiary`, `fillSecondary` while focused; text `bodyLarge` in `labelPrimary`; placeholder `labelQuaternary`. No error state. Hover is the native spatial hover effect on a PICO device, not a color; the web build draws the non-spatial fallback, 12% white. Pressed draws `lightenPressed` (12% white).

## When to use

- **Use for:** finding content with a keyword/query, including combined address/search input. On submit, define whether an address navigates or a query searches. State/category filters instead use suitable selection controls.
- **Don't use for:** entering a value into a form (use `TextField`), an in-page find with next and previous buttons.
- **Alternatives:** `TextField` with a leading icon for non-search text.
- **Do:** decide whether the collection needs keyword search, then use TitleBar for simple current-page search, SideNavigation for global search, or a content-top query region when search works with filters. Follow [search and query placement](../../../layout-2d.md#search-and-query-placement). Search on submit and as the wearer types only if results are cheap.
- **Don't:** duplicate the same search task in TitleBar and the body. Default to one entry. Before adding another, apply the necessity and scope decision in [search and query placement](../../../layout-2d.md#search-and-query-placement).

## SearchField mapping

| Web | SDK | Behavior |
| --- | --- | --- |
| `value` | `value: String` | Required in Compose; use an empty string for an empty field. |
| `value-change.detail.value` | `onValueChange(String)` | Update the owner's query on input or clear. Clear supplies an empty string. |
| `search.detail.value` and `action` | `onSearch(String)` | Bind the named handler to committed Enter / IME Search. Confirming an IME candidate is part of editing. |
| `slot="placeholder"` | `placeholder` | Optional composable shown when empty. A simple hint can also use the placeholder attribute. |
| `slot="leading-content"` | `leadingContent` | Defaults to a magnifier tinted labelQuaternary. Set an explicit tint on a replacement Icon when needed. |
| `disabled` | `enabled = false` | Defaults to enabled. |
| `text-style`, `corner-radius` | `textStyle`, `cornerRadius` | Defaults: bodyLarge and 100dp. |
| `text-color`, `placeholder-color` | `searchFieldColors(textColor = …, placeholderColor = …)` | Input and hint. Default labelPrimary and labelQuaternary. |
| `background-color`, `focused-color` | `searchFieldColors(backgroundColor = …, focusedColor = …)` | Idle and focused fill. Default fillTertiary and fillSecondary. |
| Width or parent layout | `modifier` | Default width 280dp, minimum height 48dp. |

## Preview

[Basic usage](preview.html) pairs default and disabled fields. Typing edits the query, Enter submits, and the built-in clear button appears while focused with text. Use a single-line placeholder with ellipsis for long hints.

[Search and filter](preview.html#segmented-filter) combines live keyword filtering on value-change with a Regular SegmentControl. A wide toolbar can show its count above results; a compact toolbar can place it at the trailing edge if space permits. Use flexible spacing and wrap when needed.

The herbarium card owns its paper background. The field supplies both fills, text and hint colors, a 12dp radius and a leaf Icon in leading-content. The findSpecimen handler updates the results on submit.

## Matching heights in a row

At standard typography a single-line SearchField is 48dp high. Pair it with a Regular Button for an equally tall action, or a Regular SegmentControl for equally tall filters. Center the controls vertically. Choose fixed or flexible widths separately according to the available space. A transparent button uses the same size as a filled button.

[TitleBar search and Create](../TitleBar/README.md) · [Search and filter preview](preview.html#segmented-filter).
