# ToggleButton — App restoration

Preview component: `sui-toggle-button`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `checked`, `onCheckedChange`, `modifier`, `colors`, `size`, `enabled`, `interactionSource`, `leadingIcon`, `trailingIcon`, `contentPadding`, `shape`, `gap`, `content`.

## SDK parameters

| SDK parameter | Type | Default | Web and restoration |
| --- | --- | --- | --- |
| `checked` | Boolean | Required | `checked` supplies the initial state. The native caller owns the current state. |
| `onCheckedChange` | (Boolean) -> Unit | Required | `action` names the handler for `checked-change.detail.checked`. Use the supplied next value. |
| `enabled` | Boolean | true | `disabled` maps to `enabled = false`. |
| `colors` | ToggleButtonColors | ToggleButtonDefaults.toggleButtonColors() | `checked-container-color`, `checked-content-color`, `unchecked-container-color`, `unchecked-content-color` map to the corresponding four color arguments. |
| `size` | ButtonSize | Min | Regular aliases Min. Small and Max use their respective Button sizes. |
| `shape` | Shape | ButtonDefaults.shapeForButtonSize(size) | Read the shared `corner-radius` or `shape-polygon` mapping. |
| `content` | Composable RowScope.() -> Unit | Required | Default slot holds the label. |
| `modifier`, `interactionSource` | Modifier, MutableInteractionSource | Modifier, remembered source | Apply shared layout rules. The SDK owns ordinary press feedback. |
| `leadingIcon`, `trailingIcon` | Nullable composable slots | null | `slot="leading-icon"` and `slot="trailing-icon"`. |
| `contentPadding`, `gap` | PaddingValues, Dp | Button size and icon presence | Read `content-padding`, per-edge padding and `gap` on the button. |

## Examples

The Bold examples use explicit slate fills for visibility. Bold uses the default shape for its size. Mixer mute uses 6dp cut corners and Reader highlight uses 8dp rounded corners in both states. Disabling Bold changes its opacity. Muting the microphone switches its fill from green to burgundy.

The size row starts with all three buttons off. The state row shows two independently editable values and a disabled button. Regular shares the 32dp Min size.

Mixer mute uses the same checked value for the button colors, microphone status and leading icon: `ic_microphone` when live, `ic_microphone_off` when muted. Reader highlight uses its checked value to mark or clear the passage. Both labels stay fixed. Handle `checked-change` once, passing its Boolean to the named action.

[Examples.kt](Examples.kt) contains BasicToggles, MixerMuteRow and ReaderHighlight. Pass the live and muted microphone painters in that order.
