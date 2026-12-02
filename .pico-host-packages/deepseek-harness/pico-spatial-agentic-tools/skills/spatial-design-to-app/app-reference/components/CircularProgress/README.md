# CircularProgress — App restoration

Read the instance tag and its attributes. For `sui-circular-progress`, omitted progress calls `CircularProgressIndicator()`. Explicit `progress="0"` calls `CircularProgressIndicator(progress = { 0f })`. Use the SDK waiting animation directly. For `sui-symbolic-circular-progress`, pass the progress lambda and the centered `progress-symbol` child to `SymbolicCircularProgressIndicator`.

Map `progress-size` to CircularProgressDefaults.Small, Regular, Max or circleProgressSize(value.dp). Map explicit stroke width to dp and edge-style to ProgressIndicatorEdgeStyle.RoundCorner or Flat. Edge style applies to the determinate overloads.

In the offline map, background-color paints the ring track, indicator-color paints the completed arc and supplies the centered symbol’s default foreground. Pass both to CircularProgressDefaults.circleProgressColors. The card paints its own background. For a waiting ring, pass its single color to the waiting overload.

[Examples.kt](Examples.kt) shows a preview value, a symbol and a saving task with nullable progress. The caller supplies current state and removes the ring when saving ends.

For `aurora-wait`, use the waiting overload with `color = Color(0xFF5CF5D3)`, `progressSize = CircularProgressDefaults.Regular` and the default stroke width (3dp). The horizontal gradient belongs to the parent. For `audio-export`, restore progress 0.68, a Regular ring with its default 3dp stroke, and the two ring colors via circleProgressColors. In progressSymbol, give the 12dp waveform its own tint `Color(0xFFFFDE8A)`.
