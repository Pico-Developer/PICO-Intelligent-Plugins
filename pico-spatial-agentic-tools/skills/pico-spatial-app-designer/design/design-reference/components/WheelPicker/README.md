# WheelPicker

A list that snaps one row to the center. Rows 40 high with 4 margin (44 per row), 7 rows by default (308 high), horizontal padding equal to the item margin, clipped to a radius-12 shape.

## Details
- The selected row sits on a `fillSecondary` indicator (radius 12, 40 high, offset 2 in the row) and is drawn in `headlineLarge` (24/30, 700) in `labelPrimary`; other rows are `titleMedium` in `labelTertiary`, faded toward the edges (alpha 0, .5, 1 at 0%, 14%, 44% and the mirror). The rows under the indicator are hidden, and the indicator moves its own three texts with the scroll.
- Left and right text (`labelLarge`) sit outside the selected text, 8 from it.
- Snapping uses spring `instant`; a release with speed coasts first. Mouse wheel, arrow keys and dragging all work. The controller gives a haptic tick per row on device.
- Needs an odd number of rows and at least as many items as rows.

## When to use
- **Use for:** picking one value from an ordered list of 5 to 60: hours, minutes, a unit, a year.
- **Don't use for:** a short list of named choices (use `Option` or `SegmentControl`), a long unordered list (use a list and `SearchField`).
- **Alternatives:** `Menu`, `SegmentControl`, `NumberField`.
- **Do:** name the field, keep the items short and about equal in width, pair numeric values with appropriate units, and show the current selection nearby.
- **Don't:** use it for unordered choices or put two next to each other without a label.

## Sizing the wheel

Choose the width using the widest displayed value and its units in the selected typography. The number stays centered. On **each** side of it, allow 8dp to the adjacent unit plus the unit’s full width, inside the wheel’s horizontal padding (4dp per side by default). Check the widest combination on one line, including the first and last values. The examples use 128dp for “90 kg” and 160dp for “ISO 1600”. Set the Web layout width and restore it through `Modifier.width(…)`.

Budget the wheel height as `rowNumber × (itemHeight + itemMargin)`. With the SDK defaults of 40dp and 4dp, seven rows need 308dp, five need 220dp and three need 132dp. Subtract surrounding titles, readouts, gaps and card padding before choosing the largest odd row count that fits both the space and the item count. For example, 150dp of available wheel space fits `row-number="3"` (`rowNumber = 3`). Keep this height available through the first and last values so the selected row stays centered.

## SDK parameters

| SDK parameter | Type | Default | Web and restoration |
| --- | --- | --- | --- |
| `count`, `getItemText` | Int, (Int) -> String | Required | Use the length and indexed text of `items`, or numeric `count` and `start`. |
| `initialSelectedIndex` | Int | rowNumber / 2 | `initial-selected-index` is zero-based. `index` is the current Web selection. |
| `itemHeight`, `itemMargin`, `rowNumber` | Dp, Dp, Int | 40.dp, 4.dp, 7 | `item-height`, `item-margin`, `row-number`. Choose a positive odd row count no greater than the number of items. |
| `onSelectedChange` | ((Int) -> Unit)? | null | `action` names the handler for `select`. The callback receives the initial settled index and subsequent settled selections. Native receives the index. Look up the corresponding item to display its value. |
| `semanticsContent` | String? | null | `semantic-label` names the wheel. |
| `colors` | WheelPickerColors | wheelPickerColors() | `selected-text-color` sets selected text, `selected-indicator-color` its background and `item-text-color` the other rows. |
| `indicatorBackgroundShape`, `indicatorCenterTextStyle` | Shape, TextStyle | RoundedCornerShape(12.dp), headlineLarge | `indicator-radius` or `shape-polygon` on both the center indicator and the outer wheel clip. `indicator-center-text-style` names its typography role. |
| `leftText`, `rightText` | Nullable composable slots | null | Named `left-text` and `right-text` slots or unit strings. |
| `isInfinite` | Boolean | false | `is-infinite` repeats the list beyond the last item. Scrolling back stops at the first physical row. |
| `modifier`, `state` | Modifier, LazyListState | Modifier, remembered wheel state | Apply the width authored on the element or supplied by its parent. Retain SDK state for programmatic scrolling. |

[Open the preview](preview.html) compares independent seven-row and three-row weight wheels, both starting at 62 kg (index 22) in the 40–90 kg range, and five film speeds with index 2 selecting ISO 400.
