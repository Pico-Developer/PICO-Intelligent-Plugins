# SymbolSlider

The symbol stays at the start of the track. Dragging moves the thumb. The thumb fades near the start according to its travel distance and the track height.

| SDK parameter | Type | Default | Web and restoration |
| --- | --- | --- | --- |
| `value` | Float | Required | Current value in domain units. |
| `onValueChange` | (Float) → Unit | Required | The page listens for `value-change`. Restore the named `action` as the callback receiving `detail.value`. |
| `modifier` | Modifier | Modifier | Fixed CSS width maps to `Modifier.width(…)`. Use `width: 100%` for `Modifier.fillMaxWidth()` in a bounded container. Omit for the preset width. |
| `valueRange` | ClosedFloatingPointRange<Float> | 0f..1f | `min` and `max` in domain units. |
| `icon` | @Composable () → Unit | Required | Restore the child in `slot="icon"` inside `icon = { … }`. Preserve the resource, requested size and any explicit tint. |
| `onValueChangeFinished` | (() → Unit)? | null | `value-change-finished` marks completion. The SDK callback takes no argument. |
| `enabled` | Boolean | true | `disabled` sets `enabled = false`. Track and thumb dim. The symbol retains its tint. |
| `interactionSource` | MutableInteractionSource | Remembered instance | Native interaction observation. |
| `sliderSpec` | SliderSpec | SliderDefaults.Regular | `slider-spec` selects `Small`, `Regular` or `Max`. Omit for Regular. |
| `colors` | SliderColors | SliderDefaults.sliderColors() | Map track, progress and thumb colors and their declared highlights. Use `SliderDefaults.sliderColors().copy(symbolColor = …)` for `symbol-color`. |

## Icon and colors

Regular and Max suit a 24dp icon. Their centered icon slots allow up to 24dp and 48dp respectively. Small constrains the slot to 8dp. A child with `size="24"` restores to `Icon(…, modifier = Modifier.size(24.dp))` within those constraints.

The child Icon inherits `symbol-color` (theme default `labelPrimary`). The unfilled track uses `track-color`, the filled part uses `progress-color`, and the thumb uses `thumb-color`. Hover, press and drag use `progress-high-color` and `thumb-high-color`. An omitted thumb highlight uses `labelPrimaryLight` even when the resting thumb color is customized.

## Examples

The Regular and Max volume controls each own their value. Their page handler chooses the mute resource at zero and the speaker resource above zero. The disabled example shows the same slot with a fixed volume.

The darkroom card owns the print and its exposure adjustment. Its slider fills the controls area and sends EV values from −2 to +2 to `setExposure`. The page updates the readout and scales the photo brightness by 2 raised to the EV value.

[Kotlin examples](Examples.kt) · [Layout conversion](../../common/layout.md).
