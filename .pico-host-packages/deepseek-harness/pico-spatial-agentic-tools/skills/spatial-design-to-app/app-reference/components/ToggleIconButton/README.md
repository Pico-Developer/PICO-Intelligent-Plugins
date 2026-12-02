# ToggleIconButton — App restoration

Preview component: `sui-toggle-icon-button`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `checked`, `onCheckedChange`, `modifier`, `colors`, `size`, `shape`, `enabled`, `interactionSource`, `content`.

ToggleIconButton defaults to Min (38×32), whereas IconButton defaults to Regular (56×48). Omitted sizes are not equal across families. For a coordinated group, explicitly pass each instance's accepted size using its own Defaults object; rows do not propagate it. Only omit size when the design leaves it unspecified and permits the component default. See [MixedIconActions](../IconButton/Examples.kt) for a Small command/toggle group with 18dp icons. Its size is an example choice, not a replacement default.

## SDK parameters

| SDK parameter | Type | Default | Web and restoration |
| --- | --- | --- | --- |
| `checked` | Boolean | Required | `checked` supplies the initial state. The native caller owns the current state. |
| `onCheckedChange` | (Boolean) -> Unit | Required | `action` names the handler for `checked-change.detail.checked`. Use the supplied next value. |
| `enabled` | Boolean | true | `disabled` maps to `enabled = false`. |
| `colors` | ToggleButtonColors | ToggleIconButtonDefaults.toggleIconButtonColors() | `checked-container-color`, `checked-content-color`, `unchecked-container-color`, `unchecked-content-color` map to the corresponding four color arguments. |
| `size` | ButtonSize | Min | Min 38×32, Small 46×40, Regular 56×48, Max 66×56dp. |
| `shape` | Shape | CircleShape | Read the shared `corner-radius` or `shape-polygon` mapping. |
| `content` | Composable () -> Unit | Required | Default slot holds the Icon, which inherits the foreground. |
| `modifier`, `interactionSource` | Modifier, MutableInteractionSource | Modifier, remembered source | Apply shared layout rules. The SDK owns ordinary press feedback. |

[Examples.kt](Examples.kt) includes four size samples using the same bell, a Min state comparison, and a listening queue. Each activation emits one `checked-change` event. The caller uses its Boolean to select the white outlined or pale pink filled 16dp heart on a transparent button; the accessible name stays “Favorite track”.

Preview IDs and matching Kotlin functions: [Toggle](../../../../pico-spatial-app-designer/design/design-reference/components/ToggleIconButton/preview.html#bell-off) · [ListeningQueue](../../../../pico-spatial-app-designer/design/design-reference/components/ToggleIconButton/preview.html#favorite-track).
