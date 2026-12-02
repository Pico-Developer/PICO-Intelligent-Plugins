# Timepicker

| SDK parameter | Type | Default | Web and restoration |
| --- | --- | --- | --- |
| `config` | `TimepickerConfig` | Hours, minutes and seconds, seven rows | `fields` selects one to three fields. Use the corresponding `TimepickerElement.hours/minutes/seconds(text)` in `TimepickerConfig.create`. Unit attributes are `hours-text`, `minutes-text`, `seconds-text`. `row-number` must be positive, odd and fit every wheel. |
| `onHoursChanged`, `onMinutesChanged`, `onSecondsChanged` | `(Int) -> Unit` each | Empty callbacks | Each settled wheel supplies its integer value. Web emits `hours-change`, `minutes-change` or `seconds-change` and a combined `time-change`. The combined event includes only visible fields. A single `action` names the page handler. |
| `gap` | `Dp` | 16.dp | `gap` is the space between equal-width wheels. |
| `colors` | `WheelPickerColors` | `wheelPickerColors()` | `item-text-color`, `selected-text-color`, `selected-indicator-color` map to `itemTextColor`, `selectedTextColor`, `selectedIndicatorColor`. |
| `modifier` | `Modifier` | `Modifier` | The SDK row uses a 416dp width. Apply explicit owner sizing through the shared layout mapping. |

With seven visible rows, the middle row initially selects 3 in each wheel. Each visible wheel reports its first settled value and subsequent selections. Hours range from 0 to 23, minutes and seconds from 0 to 59. The columns always follow hour, minute, second order. Each column heading belongs to the surrounding layout.

## Examples

- **Default** uses `<sui-timepicker></sui-timepicker>` for all three wheels.
- **Reminder time** uses `fields="hour,minute" action="showReminder"`. The page listens for `time-change` and formats `detail.hour` and `detail.minute` as a single time, such as `03:04`.
- **Darkroom timer** uses `fields="minute,second"`, units of `min` and `s`, and a 12px gap. The card supplies the burgundy background. The wheel colors set the ordinary text, selected text and amber selection band.

An explicit `fields` list must contain at least one supported field. For a picker with hours, the largest valid odd row count is 23. For minutes or seconds alone or together, it is 59. The optional `hour`, `minute` and `second` attributes capture a Web preview position. SDK restoration uses its own initial wheel position.

[Open the preview](preview.html).

## Fitting the picker into a card

Allow 44dp per visible row: 40dp for the digits and 2dp above and below. Units such as `h` and `min` sit beside the selected number and share its height.

| Visible rows | Wheel height | Rows above and below the selection |
| --- | --- | --- |
| 7 (default) | 308dp | 3 each |
| 5 | 220dp | 2 each |
| 3 | 132dp | 1 each |

Budget for the title, buttons, padding and gaps separately. For example, a 220dp card with 16dp top and bottom padding, a 24dp title and a 12dp gap leaves 152dp for the picker. Three rows fit at 132dp.

The default group width is 416dp. After the 16dp gaps, each of three columns gets 128dp, or each of two columns gets 200dp. Column count affects width allocation only.

Set `row-number="5"` or `row-number="3"` for a compact wheel. The two compact examples use the same hour and minute columns so their heights can be compared directly.
