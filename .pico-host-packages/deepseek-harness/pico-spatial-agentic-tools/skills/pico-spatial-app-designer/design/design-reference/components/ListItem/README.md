# ListItem

Use a ListItem for a named entry with an optional description, image or independent control. The row arranges and vertically centers the slots.

| Web | SDK | Default |
| --- | --- | --- |
| `slot="headline-content"` | `headlineContent` | Required. Text inherits bodyLarge and labelPrimary. |
| `slot="supporting-content"` | `supportingContent` | Absent. Text inherits bodyMedium and labelTertiary, 4dp below the headline. |
| `slot="leading-content"` | `leadingContent` (BoxScope) | Absent. Centered content followed by 12dp. |
| `slot="trailing-content"` | `trailingContent` (BoxScope) | Absent. A 16dp gap precedes a centered area of at least 40×40dp. |
| `background-color`, `leading-color`, `headline-color`, `supporting-color`, `trailing-color` | Corresponding fields of `ListItemDefaults.listItemColors(…)` | fillLight, unspecified, labelPrimary, labelTertiary, unspecified |
| `content-padding`, `padding-start/top/end/bottom` | `padding = PaddingValues(…)` | Start, top and bottom 16dp, end 4dp |
| `corner-radius`, `shape-kind`, `shape-polygon` | `shape` | 16dp rounded corners |
| `surface-border-width` and `surface-border-color` | `Modifier.border(width, color, shape)` | No border. Use the row shape for both. |
| `action` | Caller’s `Modifier.clickable(onClick = …)` | Read-only. Bind the named handler to the row’s own `click-action` event. |

The reference minimum is 360×60dp. Settings rows can use an explicit 16dp end inset around a trailing control. To separate rows by 8dp, set the gap on the parent Column.

The row supplies spatial hover. An actionable row supports pointer, Enter and Space. Adding `disabled` to an actionable row disables that action. A trailing Switch owns its checked state, callback and enabled setting.

The [preview](preview.html) groups text-only entries separately from Wi-Fi and Bluetooth rows with leading icons. Within each list, keep the headline start aligned. Print studio puts a paper sample in the leading slot. Editing suite uses a slanted row with a matching border and an export action. See the [shared Modifier rules](../../modifiers.md).
