# SegmentSlider

Four intervals have five selectable positions, numbered 0 through 4. In the basic example, `initial-step="2"` starts the thumb on the middle dot. A tap or drag into another position moves the thumb to that dot and delivers its integer index to the page.

| SDK parameter | Type | Default | Web and restoration |
| --- | --- | --- | --- |
| `initialStep` | Int | Required | Declare `initial-step` in `0..segmentCount`. The SDK clamps the initial index to the range. The attribute keeps its starting value during interaction. |
| `segmentCount` | Int | Required | Declare `segment-count` as a positive integer. With N intervals the track has N + 1 dots. |
| `onStepChange` | (Int) → Unit | Required | Read the name in `action`. The page listens for `step-change` and passes `event.detail.step` to the named handler. |
| `modifier` | Modifier | Modifier | Fixed CSS width maps to `Modifier.width(…)`. CSS `width: 100%` in a bounded parent maps to `Modifier.fillMaxWidth()`. |
| `enabled` | Boolean | true | `disabled` sets `enabled = false`. |
| `interactionSource` | MutableInteractionSource | Remembered instance | Native interaction observation. |
| `sliderSpec` | SliderSpec | SliderDefaults.Regular | `slider-spec` accepts `Small`, `Regular` or `Max`. Omit for Regular and its preferred width of 320dp. |
| `colors` | SliderColors | SliderDefaults.sliderColors() | Restore the declared colors with `SliderDefaults.sliderColors(…)`. |

| Web color | Kotlin argument | SDK default |
| --- | --- | --- |
| `track-color` | `trackColor` | `fillTertiary` |
| `segment-dot-color` | `segmentDotColor` | `fillSecondary` |
| `thumb-color` | `thumbColor` | `labelPrimaryLight` |
| `thumb-high-color` | `thumbHighColor` | `labelPrimaryLight`, independent of the resting color |

## State and examples

Declare both integers on every instance. The Web fallback for omitted inputs is initial position 0 and four intervals. The SDK requires both arguments. Page state records the integer from `onStepChange` for readouts and application effects. The same callback handles tap, drag and keyboard changes in the preview.

The **Reader** card uses three intervals and starts at index 1. The caller maps positions 0–3 to Small, Standard, Large and XL and sets the passage to 15, 18, 22 or 28sp. The card owns the width. The slider fills its content area. The labels below it belong to the caller: center the end labels on the thumb centers (16dp from either edge for Regular), then space the remaining centers evenly.

[Open the preview](preview.html) · [Shared Modifier sizing](../../modifiers.md).
