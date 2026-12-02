# LinearProgress

Use `sui-linear-progress` for a known fraction. The page supplies the value as the task advances.

| Web | Meaning |
| --- | --- |
| `progress="0.6"` | 60% complete. Supply the fraction explicitly. Values are clamped to 0–1. At 0 only the track is visible. |
| `height` | Small (default, 4dp), Regular (8dp), or a positive dp value such as `height="6"`. |
| `edge-style` | RoundCorner (default) or Flat for both ends of the track and fill. A track as narrow as its height or narrower uses flat ends. |
| `background-color`, `indicator-color` | Track and completed segment. Defaults are fillTertiary and labelPrimaryLight. |
| Layout width | Defaults to 240dp. Use `style="width:100%"` to fill the parent’s content width. |

The [preview](preview.html) compares height and end shape separately at 60%. The film export uses a warm apricot indicator on a plum track at the default width. The offline trail uses a forest-green indicator on a sage track and fills its container. The images belong to the enclosing cards. For a wait of unknown duration, see [CircularProgress](../CircularProgress/README.md).
