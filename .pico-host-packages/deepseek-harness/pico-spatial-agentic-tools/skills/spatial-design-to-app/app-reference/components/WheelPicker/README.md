# WheelPicker — App restoration

Preview component: `sui-wheel-picker`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `count`, `getItemText`, `modifier`, `itemHeight`, `itemMargin`, `rowNumber`, `onSelectedChange`, `semanticsContent`, `colors`, `initialSelectedIndex`, `indicatorBackgroundShape`, `indicatorCenterTextStyle`, `isInfinite`, `leftText`, `rightText`, `state`.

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

[Examples.kt](Examples.kt) compares independent seven-row and three-row weight wheels, both starting at 62 kg (index 22) in the 40–90 kg range, and five film speeds with index 2 selecting ISO 400.
