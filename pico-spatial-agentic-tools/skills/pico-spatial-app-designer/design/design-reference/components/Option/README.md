# Option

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

[Preview](preview.html) compares individual states, required single selection for playback output, and multiple selection for export. The Web control toggles before dispatch. A required group restores the current item on a false proposal; an optional single group may clear it. A multiple group changes only the activated item.

The print studio changes state colors and corner radius against warm paper. The velodrome poster adds track markings to each option and clips the texture to its slanted outline. Both scenes show the two states side by side.
