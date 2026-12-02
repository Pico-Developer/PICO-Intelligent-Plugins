# SearchField — App restoration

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

Read [Examples.kt](Examples.kt) for single-line placeholder text, editable query state, a disabled field and the styled specimen lookup. Use the existing interactionSource default. SearchField exposes a single-line String API with a built-in clear affordance. Keyboard options and clear behavior are configured by the SDK.

Place the background and padding of the herbarium card on its outer Column. Supply botanical-leaf.svg as a Painter for leadingContent. In the segmented composition, update filter results from onValueChange and category selection. For toolbar sizing see the [SegmentControl composition](../SegmentControl/README.md#search-field-beside-segments).

## Matching heights in a row

At standard typography a single-line SearchField is 48dp high. Pair it with a Regular Button for an equally tall action, or a Regular SegmentControl for equally tall filters. Center the controls vertically. Choose fixed or flexible widths separately according to the available space. A transparent button uses the same size as a filled button.

[TitleBar search and Create](../TitleBar/README.md) · [SegmentControl composition](../SegmentControl/README.md#search-field-beside-segments).
