# Timepicker — App restoration

| SDK parameter | Type | Default | Web and restoration |
| --- | --- | --- | --- |
| `config` | `TimepickerConfig` | Hours, minutes and seconds, seven rows | `fields` selects one to three fields. Use the corresponding `TimepickerElement.hours/minutes/seconds(text)` in `TimepickerConfig.create`. Unit attributes are `hours-text`, `minutes-text`, `seconds-text`. `row-number` must be positive, odd and fit every wheel. |
| `onHoursChanged`, `onMinutesChanged`, `onSecondsChanged` | `(Int) -> Unit` each | Empty callbacks | Each settled wheel supplies its integer value. Web emits `hours-change`, `minutes-change` or `seconds-change` and a combined `time-change`. The combined event includes only visible fields. A single `action` names the page handler. |
| `gap` | `Dp` | 16.dp | `gap` is the space between equal-width wheels. |
| `colors` | `WheelPickerColors` | `wheelPickerColors()` | `item-text-color`, `selected-text-color`, `selected-indicator-color` map to `itemTextColor`, `selectedTextColor`, `selectedIndicatorColor`. |
| `modifier` | `Modifier` | `Modifier` | The SDK row uses a 416dp width. Apply explicit owner sizing through the shared layout mapping. |

With seven visible rows, the middle row initially selects 3 in each wheel. Each visible wheel reports its first settled value and subsequent selections. Hours range from 0 to 23, minutes and seconds from 0 to 59. The columns always follow hour, minute, second order. Each column heading belongs to the surrounding layout.

## Restoring the examples

Omit `config` to get the default three columns. When specifying `TimepickerConfig.create(...)`, pass an element for each visible field. The factory itself defaults each element to `null`. Map `row-number` to `rowNumber`. It must be positive, odd and fit the smallest visible dataset.

For `fields="hour,minute" action="showReminder"`, wire `onHoursChanged` and `onMinutesChanged` to their respective state values and format the pair in the caller. For example, when the minute moves from 3 to 4, only `onMinutesChanged(4)` fires and the readout becomes `03:04`. The Web `time-change` event combines the visible values for convenience. The SDK supplies per-wheel callbacks. Its API has no initial-time argument corresponding to the Web snapshot attributes `hour`, `minute` or `second`.

For the darkroom timer, restore the burgundy background on the enclosing `Column`. Pass the three wheel colors to `WheelPickerDefaults.wheelPickerColors(...)` and set `gap = 12.dp` on the picker. Keep the column labels and their matching spacing in the caller.

[Examples.kt](Examples.kt) includes the basic pair and the darkroom timer.

## Fitting the picker into a card

Allow 44dp per visible row: 40dp for the digits and 2dp above and below. Units such as `h` and `min` sit beside the selected number and share its height.

| Visible rows | Wheel height | Rows above and below the selection |
| --- | --- | --- |
| 7 (default) | 308dp | 3 each |
| 5 | 220dp | 2 each |
| 3 | 132dp | 1 each |

Budget for the title, buttons, padding and gaps separately. For example, a 220dp card with 16dp top and bottom padding, a 24dp title and a 12dp gap leaves 152dp for the picker. Three rows fit at 132dp.

The default group width is 416dp. After the 16dp gaps, each of three columns gets 128dp, or each of two columns gets 200dp. Column count affects width allocation only.

Map `row-number="5"` to `rowNumber = 5` in `TimepickerConfig.create(...)`; use 3 for the smaller example. The SDK positions the selection band from the configured row count. Applying only `Modifier.height(220.dp)` to a seven-row picker leaves the selection at the fourth-row offset.
