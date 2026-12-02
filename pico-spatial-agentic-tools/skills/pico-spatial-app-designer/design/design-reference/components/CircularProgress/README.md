# CircularProgress

[Open the preview](preview.html). Basic usage compares Small, Regular and Max at 60%, then shows arc ends, a waiting ring and a centered symbol. The offline map adapts the two ring colors to a dark surface. Aurora receiver sets a mint waiting arc, Regular diameter (30dp) and its default 3dp stroke against a blue-to-violet panel. The SDK supplies the fading tail and rotation. Audio export uses a plum track, pink progress arc and an explicitly gold waveform. Set `tint` on the child icon to override the inherited indicator color.

| Web | SDK | Behavior |
| --- | --- | --- |
| `progress` | `progress = { value }` | 0–1. An ordinary ring without this attribute spins. Explicit zero shows the empty track. |
| `progress-size` | `progressSize` | Small (default), Regular and Max are 20, 30 and 40dp. A positive number maps to `circleProgressSize(n.dp)`. |
| `stroke-width` | `strokeWidth` | Defaults to 10% of diameter with a 2dp minimum. |
| `edge-style` | `edgeStyle` | RoundCorner (default) or Flat controls both ends of the determinate arc. A waiting ring has round ends. |
| `background-color` | `colors.backgroundColor` | Full circular track under the determinate arc, visible in the unfinished portion. Default fillTertiary. The parent owns the card background. |
| `indicator-color` | `colors.indicatorColor` | Completed portion of the ring. The symbol inherits this foreground. Default interaction. |
| `color` | waiting overload’s `color` | Spinning arc, default labelPrimaryLight. The example uses a darker arc on a light page. |
| `slot="progress-symbol"` | `progressSymbol` | Centered content on sui-symbolic-circular-progress. Supply progress and put the icon name and size on the child. |

The app owns visibility and current progress. At 100% the full ring stays visible while composed. See the [native example](../../../../../spatial-design-to-app/app-reference/components/CircularProgress/Examples.kt).
