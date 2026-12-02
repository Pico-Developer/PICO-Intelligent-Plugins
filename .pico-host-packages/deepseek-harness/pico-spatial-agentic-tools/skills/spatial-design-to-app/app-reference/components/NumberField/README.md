# NumberField — App restoration

| Web | SDK | Default or behavior |
| --- | --- | --- |
| `value`, `action` | `value`, `onValueChange` | Both required in Compose. Bind the named action to Web’s `value-change` event and pass `detail.value`. |
| `min`, `max`, `step-length` | `valueRange`, `stepLength` | Full range of the native numeric type, step 1. Buttons stop at the limits. |
| `fraction-digits` | `fractionDigits` | Float/Double default to one decimal place, truncated toward zero. Omit for Int. Use the app’s numeric type when restoring. |
| `size="small"`, `corner-size`, `text-style` | `size`, `cornerSize`, `textStyle` | Default 40dp / 12dp / bodyLarge. Small 32dp / 8dp / bodySmall. |
| `gap`, `unit`, `spacer-width` | `gap`, `unit`, `spacerWidth` | 4dp between buttons and value area. Optional unit follows the value by 2dp and hides during editing. |
| `background-color`, `focused-color`, `content-color` | `backgroundColor / focusedColor / contentColor` in `numberFieldColors(...)` | Idle fill, focused fill, and foreground respectively. Defaults are fillTertiary, fillSecondary and labelPrimary. |
| `disabled`, `editable="false"` | `enabled = false`, `editable = false` | Both SDK flags default to true. Turning off editing still allows button steps. |
| `slot="increase-icon"`, `slot="decrease-icon"` | `increaseIcon`, `decreaseIcon` | Defaults are plus and minus. |

Use the [Kotlin examples](Examples.kt) for integer and decimal state. Width and other external constraints use the [shared layout rules](../../common/layout.md). Custom SDK heights and keyboard options require native configuration.

The default (40dp) and Small (32dp) fields both start at 3. Weight starts at 4.5 kg. One increase reaches 5.0 kg and disables increase. The recording track uses a dark outer row and a lighter indigo field. The two button tiles use the SDK theme’s fillLight. Restore the track background and padding on its Row and the three field colors on NumberField.
