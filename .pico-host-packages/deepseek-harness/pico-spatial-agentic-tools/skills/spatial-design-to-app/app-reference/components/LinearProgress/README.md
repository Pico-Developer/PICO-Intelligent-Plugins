# LinearProgress

| Web | LinearProgressIndicator |
| --- | --- |
| `progress="0.6"` | Snapshot: `progress = { 0.6f }`. For a real transfer read the current task fraction in this lambda. |
| `height="Small / Regular"` | `LinearProgressDefaults.Small` (default) or `Regular`. A numeric height maps to `linearProgressHeight(value.dp)` on LinearProgressDefaults. |
| `edge-style="RoundCorner / Flat"` | `ProgressIndicatorEdgeStyle.RoundCorner` (default) or `.Flat`. |
| `background-color`, `indicator-color` | Named arguments of `LinearProgressDefaults.linearProgressColors(...)`. |
| `style="width:100%"` | `Modifier.fillMaxWidth()`. Omit to keep the 240dp default within parent constraints. |

[Examples.kt](Examples.kt) shows default progress, flat ends and a default-width film export and a full-width offline map download.
