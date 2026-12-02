# Switch restoration

| SDK parameter | Type | Default | Purpose and Web source |
| --- | --- | --- | --- |
| `checked` | Boolean | Required | `checked` sets the switch position. Omitting it previews off. |
| `onCheckedChange` | ((Boolean) → Unit)? | Required, nullable | `action` names the handler for `checked-change.detail.checked`. The same handler receives both on and off. Use `readonly` for a null callback. |
| `enabled` | Boolean | true | `disabled` dims the switch and suppresses input. A read-only enabled switch retains its normal colors. |
| `modifier` | Modifier | Modifier | Layout of the 40×36dp hit area. |
| `colors` | SwitchColors | SwitchDefaults.switchColors() | `checked-track-color` defaults to interaction, `unchecked-track-color` to fillTertiary. Both thumb colors default to labelPrimaryLight. |
| `interactionSource` | MutableInteractionSource | Remembered instance | Native interaction observation. |

The track measures 32×20dp and the thumb is 16dp across. The preview updates `checked` before emitting `checked-change`. A named `action` identifies the callback; listen for the event and read the new Boolean from `event.detail.checked`. In Kotlin the caller stores that Boolean and supplies it to `checked` on the next composition.

## Examples

- **States** shows the initially off/on switches above the two disabled states. Restore each visible label and the standalone switch’s accessible name.
- **Whole row** makes “Snap to grid” the single focusable switch. The row handles activation and passes its state to a read-only indicator. In Kotlin use `Modifier.toggleable(role = Role.Switch, …)` on the ListItem and `Switch(checked = snap, onCheckedChange = null)` inside it.
- **Trail map** lets the switch alone control the contour overlay. Map `action="setContours"` to `onCheckedChange = { showContours = it }`. Restore the four `checked-/unchecked-track-color` and `checked-/unchecked-thumb-color` attributes with their matching named arguments in `SwitchDefaults.switchColors(...)`.

[Examples.kt](Examples.kt) contains `SwitchStates`, `SnapToGridSetting` and `TrailMap`. Pass painters for `trail-map.svg` and `trail-contours.svg` to `TrailMap`; both assets share the same bounds.
