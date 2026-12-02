# SegmentControl

[Preview](preview.html) · [SearchField with a segmented filter](../SearchField/preview.html)

## SDK mapping

| Web | Compose | Scope |
| --- | --- | --- |
| `size="Small / Regular / Rich"` | `size.height`, `containerCornerRadius()`, `itemContentPadding()`, `textStyle()` | Use one preset for all four. Small 40dp / 25dp / 12×8dp / labelMedium, Regular 48 / 24 / 12×11 / labelLarge, Rich 88 / 12 / 12×17 / labelLarge. Padding is horizontal × vertical. |
| Group children | `SegmentControl { SegmentItem(…) }` | SDK supplies an equal-width row. |
| Group `background-color`, `corner-radius` | `backgroundColor`, `cornerRadius` | Track defaults to fillTertiary. Items inherit the track radius. |
| Group `content-padding`, `item-space` | `contentPadding`, `itemSpace` | Inset of the track and space between options, both default to 4dp. |
| Item `selected`, group `action` + `select` | `selected`, `onClick` | Each group owns its selected index. Invoke its handler with the clicked index. |
| Item `slot="title"`, `slot="icon"`, `gap` | `title`, `icon`, `gap` | With an icon, stack icon above title, top-center, gap 4dp. Title alone is centered. |
| Item `text-style`, `content-padding`, `padding-start/end/top/bottom` | `textStyle`, `contentPadding: PaddingValues` | Text inherits the item's style. |
| Group `item-container-color`, `item-content-color`, `selected-item-container-color`, `selected-item-content-color` | `SegmentControlDefaults.colors(itemBackgroundColor, itemContentColor, selectedItemBackgroundColor, selectedItemContentColor)` | Defaults: transparent / labelTertiary and fillSecondary / labelPrimary. Item-local overrides use `container-color`, `content-color`, `selected-container-color`, `selected-content-color`. |

Rich gives a separate icon and title room to stack. For a one-line option, place a horizontal layout inside the title slot and leave the icon slot empty. The postcard uses a 16dp icon, a 4dp Row gap and centered vertical alignment. Neither group changes the other's selection. The card owns the lake image, time tint and weather overlay.

The compact `options` form uses `selected-index` and emits `select` with index and label value, as in the SearchField filter. Explicit item children use each item's `selected` and emit the clicked index. `disabled` is a Web extension. Native callers may supply `interactionSource` to observe interactions.

## Examples

Small and Regular compare the same plain labels. Rich adds separate icon and title slots. Reading edition changes only the palette. Landscape postcard uses two independent Regular groups, horizontal titles and a 10dp radius.
