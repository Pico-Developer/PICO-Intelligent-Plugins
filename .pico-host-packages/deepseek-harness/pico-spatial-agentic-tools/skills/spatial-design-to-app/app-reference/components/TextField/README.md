# TextField restoration

| SDK parameter | Type | Default | Purpose and Web source |
| --- | --- | --- | --- |
| `value`, `onValueChange` | String or TextFieldValue, matching callback | Required | `value` and `action` name the displayed text and owner callback. Read `value-change.detail.value`. Native TextFieldValue also preserves selection and IME composition. |
| `modifier`, `cornerRadius` | Modifier, Dp | Modifier, theme RadiusMediumLarge | The field's default minimum is 280×48dp. Read layout overrides and `corner-radius`. |
| `placeholder`, `supportingText` | Nullable composable lambdas | null | `slot="placeholder"` sits inside an empty field; `slot="supporting-text"` sits below it with bodySmall typography. |
| `enabled`, `readOnly`, `isError` | Boolean | true, false, false | `disabled`, `read-only`, `is-error`. Error colors the outline and supporting message. |
| `textStyle`, `colors` | TextStyle, TextFieldColors | bodyLarge, textFieldColors() | `text-style`, `text-color`, `background-color`, `focused-color`, `placeholder-color`, `error-color`. Default theme roles are labelPrimary, fillTertiary, fillSecondary, labelQuaternary and error respectively. |
| `minLines`, `maxLines` | Int | 1, 1 if single-line, otherwise Int.MAX_VALUE | Read `min-lines` and `max-lines`. A multiline field grows up to its visible line limit, then scrolls. |
| `showScrollIndicator` | Boolean | false | `show-scroll-indicator` uses a horizontal ScrollIndicator for overflowing single-line input and the browser scrollbar for multiline input. |
| `visualTransformation`, `keyboardOptions`, `keyboardActions` | VisualTransformation, KeyboardOptions, KeyboardActions | None, Default, Default | App-owned visual transformation and native IME configuration. |
| `interactionSource` | MutableInteractionSource | Remembered instance | Native interaction observation. |
| `singleLine`, `clearable` | Boolean | true, true | `single-line="false"` allows newlines. `clearable` controls the built-in clear action; a trailing slot takes its place. |
| `leadingContent`, `trailingContent` | Nullable composable lambdas | null | `leading-content` and `trailing-content` slots flank the editable text. |

## Examples

The default field grows from a 280dp minimum within the available width, including the leading and trailing slots. An explicit width follows the shared Modifier rules. The 48dp minimum applies to the input surface.

Focus the prefilled name to reveal Clear. A click, Enter or Space on Clear sends an empty string through the same value-change callback. The headset example supplies a leading icon. The diameter example supplies mm in trailing-content, which takes the place of Clear. Shortening the overlong device label clears its error.

Headset setup uses a dark blue panel, a mist-blue field and a lighter focused fill. The page binds edits to updateDeviceName. Check name and keyboard submission validate the trimmed name (1–20 Unicode code points). After submission, edits update the error and its supporting text.

[Native examples](Examples.kt)
