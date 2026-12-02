# ToggleIconButton

A round icon button with a checked state. Colors are the `ToggleButton` ones (`fillSecondary` checked, `fillTertiary` unchecked, `labelPrimary` content); the default CircleShape has rounded ends on the standard rectangular sizes.

## Sizes

- Min 38x32 (default), Small 46x40, Regular 56x48, Max 66x56. Icon sizes as `IconButton`.

Min (38×32) is the default, unlike IconButton's Regular (56×48). It is not a recommendation to make toggles smaller than adjacent commands. For a coordinated group, choose a tier and explicitly pass it to each instance; neither a row nor the neighboring control propagates size. Follow [size selection](../../general-rules.md#choose-sizes-for-an-operation-group).

## States

- Checked and unchecked by container color. Disabled alpha 0.3. Hover is the native spatial hover effect on a PICO device (gaze or ray), not a color; the web build draws the non-spatial fallback, 12% white. Pressed draws `lightenPressed` (12% white) under the content.

## When to use

- **Use for:** an icon that is on or off: favorite, mute, bookmark.
- **Don't use for:** a one-shot action (use `IconButton`) or a setting with a label (use `Switch`).
- **Alternatives:** `ToggleButton` when a label is needed, `Checkbox` for list selection.
- **Do:** change the icon (outlined to filled) as well as the fill when the state flips.
- **Don't:** rely on the faint fill difference alone; add a tooltip or label for unfamiliar icons.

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

[Open the preview](preview.html) includes four size samples using the same bell, a Min state comparison, and a listening queue. Each activation emits one `checked-change` event. The caller uses its Boolean to select the white outlined or pale pink filled 16dp heart on a transparent button; the accessible name stays “Favorite track”.

Preview IDs and matching Kotlin functions: [Toggle](preview.html#bell-off) · [ListeningQueue](preview.html#favorite-track).

In the listening queue, the outlined and filled hearts identify both states on a transparent button. See the shared [button background guidance](../../general-rules.md#button-backgrounds-on-the-actual-surface).
