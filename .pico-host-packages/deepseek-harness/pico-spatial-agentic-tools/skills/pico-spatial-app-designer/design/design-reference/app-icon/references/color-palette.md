# Optional Palette

Choose the subject and background colors against the selected R01–R33 examples on the [Display P3 style board](style-board.png). Use [the original palette](color-reference.png) as an optional starting point. Other hues, tints, shades and gradients remain available for identity, contrast and material. Backgrounds follow [the icon guide's numerical hue-matching and direction rules](../../app-icon.md#background-choice-and-palette-size): prefer the closest eligible reference when main and chromatic-stop OKLCH hue differences are at most 8°; differences over 8° through 20° may retain a justified content-led hue, and over 20° are clearly distinct. Compare all reference backgrounds, not color-name categories. Colors with `C < 0.03` follow tonal/material matching rather than hue angles. Preserve brand colors and use the smallest coherent selection. One hue family, a main hue with white or a neutral, and meaningful multicolor designs are all valid; there is no minimum color count and no requirement for a different color per layer. Shadows, highlights and gradient shades do not add identity hue families. Dark colors suit details and structure; choose pale, neutral, vivid or dark backgrounds by identity, the reference's tonal relationship and foreground separation.

The values below are **Display P3 RGB8**, not sRGB hex colors. Set the drawing color space to Display P3 before using them. For CSS, use `color(display-p3 r g b)` with each component divided by 255; exact recorded CSS values are in [the sample data](palette-samples.json).

| Basic  | Display P3 RGB8   | Basic | Display P3 RGB8   |
| ------ | ----------------- | ----- | ----------------- |
| Blue   | `(60, 95, 254)`   | Red   | `(255, 51, 96)`   |
| Sky    | `(106, 194, 255)` | Pink  | `(255, 82, 163)`  |
| Green  | `(0, 183, 58)`    | Light | `(255, 255, 255)` |
| Yellow | `(255, 211, 15)`  | Dark  | `(61, 61, 61)`    |
| Orange | `(255, 147, 106)` | Ink   | `(30, 30, 30)`    |

| Auxiliary | Display P3 RGB8   | Auxiliary | Display P3 RGB8   |
| --------- | ----------------- | --------- | ----------------- |
| Water     | `(213, 245, 255)` | Lilac     | `(198, 145, 255)` |
| Mint      | `(206, 250, 207)` | Cement    | `(170, 178, 186)` |
| Dune      | `(206, 180, 169)` | Pale      | `(222, 229, 238)` |

Both profiled source PNGs use Display P3. The sample data preserves sampling locations and historical converted sRGB values for provenance; use its `source_display_p3_rgb8` or `css_display_p3` fields for this skill. These samples are starting colors, not official tokens. Record color source (sampled or content-led), main colors, dark/light anchors, gradient stops/positions and angle/endpoints separately for the background and each foreground. A close-match background reuses exact source P3 colors and its gradient direction, including reference-specific tilt; do not replace it with a similar RGB palette or a generic vertical gradient. A permitted new hue may borrow another reference's gradient treatment without copying that reference's hue. Match the selected reference's corresponding saturation strength and keep dark/light separation at least as distinct: dark regions deepen, light regions brighten, and saturated main faces retain their hue. Permitted custom hues need not use the reference's exact RGB values, but must retain comparable strength for the same tonal/material role. The optional palette does not replace reference comparison. Keep pale tints and highlights within the material regions that need them. Creation, compositing, crops and final PNGs must retain Display P3 with correct color management.
