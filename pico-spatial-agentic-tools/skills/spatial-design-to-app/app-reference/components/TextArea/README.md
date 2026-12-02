# TextArea restoration

| SDK parameter | Type | Default | Purpose and Web source |
| --- | --- | --- | --- |
| `value`, `onValueChange` | String or TextFieldValue, matching callback | Required | `value` and `action` name the displayed text and owner callback. Read `value-change.detail.value`. Native TextFieldValue also preserves selection and IME composition. |
| `modifier`, `cornerRadius` | Modifier, Dp | Modifier, theme RadiusMediumLarge | The field's default minimum is 280×48dp. Read layout overrides and `corner-radius`. |
| `placeholder`, `supportingText` | Nullable composable lambdas | null | `slot="placeholder"` sits inside an empty field; `slot="supporting-text"` sits below it with bodySmall typography. |
| `enabled`, `readOnly`, `isError` | Boolean | true, false, false | `disabled`, `read-only`, `is-error`. Error colors the outline and supporting message. |
| `textStyle`, `colors` | TextStyle, TextFieldColors | bodyLarge, textFieldColors() | `text-style`, `text-color`, `background-color`, `focused-color`, `placeholder-color`, `error-color`. Default theme roles are labelPrimary, fillTertiary, fillSecondary, labelQuaternary and error respectively. |
| `minLines`, `maxLines` | Int | 1, Int.MAX_VALUE | Read `min-lines` and `max-lines`. A multiline field grows up to its visible line limit, then scrolls. |
| `showScrollIndicator` | Boolean | false | `show-scroll-indicator` requests a scrollbar in the preview and the SDK scroll indicator in native. |
| `visualTransformation`, `keyboardOptions`, `keyboardActions` | VisualTransformation, KeyboardOptions, KeyboardActions | None, Default, Default | App-owned visual transformation and native IME configuration. |
| `interactionSource` | MutableInteractionSource | Remembered instance | Native interaction observation. |

## Examples

Leave width unspecified for the default 280dp minimum. Longer unbroken text can widen the field up to the available width. An explicit CSS width maps to Modifier.width, and width: 100% maps to Modifier.fillMaxWidth. With a fixed height, reserve space for supporting text and its 4dp gap before sizing the editable area.

The basic examples show the default field, a three-to-six-line note, a scrollable agenda and a required handoff note. The caller checks the handoff text on each edit and supplies isError and supportingText. The field journal uses the default bodyLarge with separate editing, focus, text and placeholder colors. Its callback stores the text in caller state.

[Native examples](Examples.kt)
