# Slider

A value on a continuous scale: a capsule track with a round thumb.

## Sizes (`SliderSpec`)
| Size | Thumb area | Thumb | Track height | Component size |
|---|---|---|---|---|
| Small | 32 | 18 | 8 | 336x32 |
| Regular (default) | 32 | 18 | 24 | 320x32 |
| Max | 48 | 32 | 48 | 312x48 |

- The default track is 312 long; the component adds `thumbArea - trackHeight` when the thumb area is larger.
- Track `fillTertiary`. Progress `fillSecondary`, which becomes `lightenPressed` (12% white) while hovered, pressed or dragged. Thumb `labelPrimaryLight`; while pressed or dragged a radial glow at 30% alpha appears around it.
- Hover changes the progress color without showing the thumb glow. The glow appears on press/drag and disappears on release, even if the pointer remains over the slider.
- Tapping animates the value over `durationMedium1` (300ms, standard easing); dragging follows the pointer. The native progress region also uses a device spatial hover effect; the Web preview reproduces the color feedback and thumb glow, not that compositor effect. Disabled alpha 0.3.

## When to use
- **Use for:** volume, brightness, size: a value where the exact number does not matter.
- **Don't use for:** picking one of a few named steps (use `SegmentSlider`), an exact number (use `NumberField`), progress that the wearer does not control (use `LinearProgress`).
- **Alternatives:** `SymbolSlider` when an icon explains the value, `SegmentSlider` for steps, `NumberField` for exact numeric entry with increment and decrement buttons.
- **Do:** use Regular in windows, Max for large touch targets in volumes; show the value elsewhere if it matters.
- Give an application slider a visible setting name and a meaningful range/unit. Put any current-value readout beside the slider and update it on `value-change`; these labels belong to the application composition, not the base Slider.
- **Don't:** use Small for a value that needs precision; add tick labels on a continuous slider.

## Web API
- `<sui-slider>` attributes: `value`, `min`, `max` (default 0 to 1), `slider-spec` (`Small`, `Regular`, `Max`, defaults to `Regular`), `disabled`, `track-color`, `progress-color`, `progress-high-color`, `thumb-color`, `thumb-high-color`.
- Events: `value-change` (`detail.value`), `value-change-finished`. Keyboard: arrows, Home, End.

## Preview and shared rules

[Open the Slider preview](preview.html). See [general rules](../../general-rules.md), [local icons](../../assets/icons/README.md), and [browser/native limitations](../../runtime/README.md#browsernative-differences).

The three size examples and the disabled slider start at 0.4. Regular uses the default spec. The reading light card sets a 240px content width. Its slider fills that space with CSS `width: 100%`. See [shared Modifier sizing](../../modifiers.md). The reading light starts at 40 on a 0–100 scale and updates the percentage while dragging.

Set `thumb-color` for the resting thumb. Hover, press and drag use `thumb-high-color`, which defaults independently to the theme’s `labelPrimaryLight`.

## SDK parameters

| Parameter | Type | SDK default | Web and use |
| --- | --- | --- | --- |
| value | Float | required | `value` in domain units. |
| onValueChange | (Float) -> Unit | required | `action` identifies the handler for `value-change`; pass detail.value. |
| valueRange | ClosedFloatingPointRange<Float> | 0f..1f | `min` and `max`, including both ends. |
| onValueChangeFinished | (() -> Unit)? | null | `value-change-finished` completes the interaction; the native callback takes no argument. |
| modifier | Modifier | Modifier | CSS width follows the shared Modifier rules. A fixed width maps to `Modifier.width(…)`. Filling a bounded parent with `width: 100%` maps to `Modifier.fillMaxWidth()`. |
| enabled | Boolean | true | `disabled` sets enabled to false. |
| interactionSource | MutableInteractionSource | remembered instance | Native interaction observation. |
| sliderSpec | SliderSpec | SliderDefaults.Regular | `slider-spec` accepts `Small`, `Regular` or `Max`. Omit for Regular. |
| colors | SliderColors | SliderDefaults.sliderColors() | Map track, progress, thumb and the independent progress and thumb highlight colors. |
