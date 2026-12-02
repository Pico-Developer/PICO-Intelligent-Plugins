# ToggleButton

A `Button` that keeps a checked state. Checked uses `fillSecondary`, unchecked `fillTertiary`, content `labelPrimary` in both.

## Sizes
- Same steps as `Button` (Max 104x56, Small 69x40, Min 57x32). **The default is Min**, and `Regular` is the same as Min, not the Regular button size.
- Icons and gaps follow `Button`.

## States
- Checked and unchecked differ only by container color; no animation between them.
- Disabled: alpha 0.3. Hover is the native spatial hover effect on a PICO device (gaze or ray), not a color; the web build draws the non-spatial fallback, 12% white. Pressed draws `lightenPressed` (12% white) under the content.

## When to use
- **Use for:** a small filter or mode that stays on after the press: Bold, Mute, Grid view.
- **Don't use for:** an immediate system setting (use `Switch`), choosing one of several (use `SegmentControl` or `Option`), a one-shot action (use `Button`).
- **Alternatives:** `ToggleableChip` for tag-like filters, `ToggleIconButton` for an icon, `Checkbox` when a list of choices is submitted together.
- **Do:** keep labels short; show the checked state through the fill, not only the label.
- **Don't:** use the dark `Button` fill for a toggle; mix toggle buttons and action buttons in one group.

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

[Open the preview](preview.html).

Compare the enabled off state with the disabled state on the actual card background. See the shared [button background guidance](../../general-rules.md#button-backgrounds-on-the-actual-surface).
