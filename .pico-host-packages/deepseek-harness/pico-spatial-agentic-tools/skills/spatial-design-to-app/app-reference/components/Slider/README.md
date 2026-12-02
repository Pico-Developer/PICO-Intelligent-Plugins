# Slider — App restoration

Preview component: `sui-slider`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `value`, `onValueChange`, `modifier`, `valueRange`, `onValueChangeFinished`, `enabled`, `interactionSource`, `sliderSpec`, `colors`.

## Design to native mapping

| Design decision                  | Native implementation                 |
| -------------------------------- | ------------------------------------- |
| `value`                          | Float bound state                     |
| `min / max`                      | valueRange                            |
| `value-change / value-change-finished` | onValueChange / onValueChangeFinished |
| `disabled`                       | enabled = !disabled                   |
| `slider-spec="Small"` or `"Max"` | `sliderSpec = SliderDefaults.Small` or `SliderDefaults.Max`. Omit for Regular. |
| `track-color`, `progress-color`, `progress-high-color` | `SliderDefaults.sliderColors(trackColor = …, progressColor = …, progressHighColor = …)` |
| `thumb-color`, `thumb-high-color` | `thumbColor` and `thumbHighColor` in the same colors call. Set each only when specified. |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

Preserve range and completion behavior. The callback value is the new slider value. Convert domain units explicitly, not by changing the accepted range.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

In the reading light example, keep the 240dp content width on the card and apply `Modifier.fillMaxWidth()` to its slider. With no width declared, use the SDK preset width subject to parent constraints. The brightness control maps 0–100 directly to valueRange. Its value-change handler updates the readout in percent; value-change-finished corresponds to onValueChangeFinished. With only `thumb-color` specified, pass only `thumbColor`. The SDK uses its theme’s `labelPrimaryLight` for the highlighted thumb.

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
