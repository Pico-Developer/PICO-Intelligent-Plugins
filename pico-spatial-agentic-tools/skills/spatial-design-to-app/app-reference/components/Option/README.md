# Option — App restoration

| Preview | SDK |
| --- | --- |
| `selected="true/false"` | Required Boolean state, owned by the caller. |
| `action` and `checked-change.detail.checked` | Bind the named handler to `onSelectChange(Boolean)`. The Boolean is the proposed selection. |
| `disabled` | `enabled = false`. Default enabled. |
| `slot="icon"`, ordinary child content | Optional `icon` and required `content`. The SDK centers both in its Row and provides bodyLarge to the label. |
| `checked-container-color`, `checked-content-color` | `optionColors(checkedContainerColor = …, checkedContentColor = …)`. Defaults: fillSecondary / labelPrimary. |
| `container-color`, `content-color` | `unCheckedContainerColor`, `unCheckedContentColor`. Defaults: fillTertiary / labelPrimary. |
| `gap`, `content-padding` or `padding-start/end/top/bottom` | Internal icon gap (4dp) and contentPadding (horizontal 16dp, vertical 8dp). Minimum size 120 × 48dp. |
| `corner-radius`, `shape-polygon` | `shape`, default 12dp rounded corners. Percentage vertices map to a GenericShape scaled to the option. |
| `surface-image`, `surface-image-fit`, `surface-image-opacity` | Decorative image on this Option. Clip to its shape, paint the state fill, then the image behind the content. Preserve the Option’s measured size. |

Read the containing group’s handler to recover selection policy. Playback, ink finish and race format bind one selected ID per group. Export maintains a set of IDs. For single selection that can be cleared, store a nullable ID. Keep interactionSource at its SDK default unless the app observes interactions.

[Examples.kt](Examples.kt) shows selection state and both palettes. Supply the poster artwork as a painter for banked-track.svg. The outer Modifier draws the state background and image; both SDK container colors are transparent so that the image remains visible. The SDK still draws and tints the foreground. See [layout conversion](../../common/layout.md) and [resource loading](../../common/resource-loading.md).
