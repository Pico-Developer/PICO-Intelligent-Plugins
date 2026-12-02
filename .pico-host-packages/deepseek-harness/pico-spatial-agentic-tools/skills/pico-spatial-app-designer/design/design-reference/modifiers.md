# Modifier handoff

For `surface-*` attributes, use the mappings supported by the component. The component's guide
identifies the target surface, supported operations, defaults, and native Modifier entry.
Keep component parameters, such as AlertDialog's `cornerRadius` and `padding`, in the component guide.

## Layout size

Apply the size modifier to the node that owns the dimension. Fixed preview lengths in CSS pixels map to the same numeric values in dp.

| Web declaration                                               | Compose modifier                                                                         |
| ------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Fixed `width` or `height`                                     | `width(…)` or `height(…)`. For two fixed dimensions, use `size(width, height)`.          |
| `min-width` / `max-width`, `min-height` / `max-height`        | Pass the declared bounds to `widthIn(min = …, max = …)` or `heightIn(min = …, max = …)`. |
| `width: 100%` or `height: 100%` filling a bounded parent axis | `fillMaxWidth()` or `fillMaxHeight()`. Use `fillMaxSize()` when both axes fill.          |

The ListItem paper sample declares `<img slot="leading-content" src="paper-stock.svg" width="48" height="48" alt="">`. Restore it as an `Image` with `Modifier.size(48.dp)` in the leading slot. See the [native layout conversion rules](../../../spatial-design-to-app/app-reference/common/layout.md).

## Web attributes and Compose mapping

| Operation                 | Web attributes                                                                                                                                         | Extracted fields in `surface`                                                                                        | Compose                                                                                                                                                                    |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Panel width               | `surface-width`, a positive number in dp                                                                                                               | `widthDp`                                                                                                            | `Modifier.width(widthDp.dp)`, subject to parent constraints                                                                                                                |
| Panel maximum height      | `surface-max-height`, a positive number in dp                                                                                                          | `maxHeightDp`                                                                                                        | `Modifier.heightIn(max = maxHeightDp.dp)`, subject to parent constraints                                                                                                   |
| Solid or translucent fill | `surface-tint`, a hex color                                                                                                                            | `tint`                                                                                                               | `.background(color, shape)`                                                                                                                                                |
| Linear gradient           | `surface-gradient`, e.g. `linear-gradient(to bottom, #F7E3C4D6 0%, #D9B08866 100%)`                                                                    | `gradient.direction` (`down` or `right`) and `gradient.stops` (`[position, color]` pairs with positions from 0 to 1) | `.background(brush, shape)` using `Brush.verticalGradient` for top to bottom or `Brush.horizontalGradient` for left to right. Pass the extracted positions as color stops. |
| Background image          | `surface-image` (local SVG path relative to Preview), `surface-image-fit` (`cover` by default, or `contain`), `surface-image-opacity` (0–1, default 1) | `image.src` (project-relative path), `image.fit` (`crop` or `fit`), `image.alpha`                                    | `.clip(shape).paint(painter, sizeToIntrinsics = false, contentScale = scale, alpha = image.alpha)`. Use `ContentScale.Crop` for `crop`, `ContentScale.Fit` for `fit`.      |
| Solid border              | `surface-border-width` (positive dp) and `surface-border-color` (hex). Supply both.                                                                    | `border.widthDp`, `border.color`                                                                                     | `.border(width.dp, color, shape)`. The outline follows the surface shape at its final size.                                                                                |

Use `#RRGGBB` or `#RRGGBBAA` for Web colors. For Compose, put the alpha byte first, using
`FF` for opaque colors. For example, `#31535C80` becomes `Color(0x8031535C)`. Choose one fill, tint or gradient. A gradient takes at
least two hex color stops at increasing percentages between 0 and 100, with direction
`to bottom` or `to right`.

Place sizing before decoration. Apply the optional fill, then the clipped image, then the
border. Use the surface's shape for the fill, clip, and border. Pass image opacity to
`.paint` so the foreground keeps its own opacity. Load the source artwork as a `Painter`
from the delivered asset. Preserve the component's underlying glass when styling a glass panel.

## AttachmentPanel content root

Apply these mappings to the direct child with `slot="content"`. The panel's `size` and `alignment` remain component parameters. Material and clipping are independent; omitting both leaves an undecorated root.

| Web declaration on the content root                   | Compose Modifier                                              |
| ----------------------------------------------------- | ------------------------------------------------------------- |
| CSS `width: 100%` inside a panel of known width       | `fillMaxWidth()`                                              |
| `surface-clip-radius="32"` (nonnegative radius in dp) | `clip(RoundedCornerShape(32.dp))`                             |
| `surface-material="regular"`                          | `backgroundMaterial(enable = true, style = Material.Regular)` |
| CSS `padding: 24px`                                   | `padding(24.dp)`                                              |

For a full-width glass panel, apply the four operations in table order. Use CSS `box-sizing: border-box` so padding fits inside the declared width. A flex column maps to a Compose Column carrying that chain.

## Pressed outline

Button supports a positive `surface-border-width` in dp and a `surface-border-color` in #RRGGBB or #RRGGBBAA. Add `surface-border-pressed-color` to change the color while enabled and pressed. Release or cancellation restores the idle color. The outline follows the Button's default, rounded, rectangular, capsule or percentage-polygon shape. For straight cut corners in this border mapping, supply their polygon vertices.

Use the same Shape for the component and `Modifier.border(width, color, shape)`. Keep the width constant when resizing or pressing. Observe the component's own interaction source. When the SDK fades the button inside its supplied modifier, multiply the outer border's idle alpha by `LocalDisableAlpha.current` for disabled state. See [RecordButton](../../../spatial-design-to-app/app-reference/components/Button/Examples.kt).

## Read surface overrides by HTML ID

After scanning the Preview, run `node <path-to-preview-regions.mjs> read '#element-id' --index <index>`
from the project root. The selected alert dialog node includes its declared
surface overrides, resolving the artwork path relative to the project root. Leave omitted
overrides at the component default. The same record includes authored attributes, ordered children with slot names, inline styles and matching CSS rules. These rules describe authored CSS; use a browser for computed or dynamic styles.

For example, this Web declaration uses an image and a border at the dialog's default size:

```html
<sui-alert-dialog
  id="trail-dialog"
  surface-image="./assets/lake-scene.svg"
  surface-image-fit="cover"
  surface-image-opacity="0.35"
  surface-border-width="1"
  surface-border-color="#31535C80"
>
</sui-alert-dialog>
```

With the Preview at the project root, its node includes these fields:

```json
{
  "tag": "sui-alert-dialog",
  "surface": {
    "image": { "src": "assets/lake-scene.svg", "fit": "crop", "alpha": 0.35 },
    "border": { "widthDp": 1, "color": "#31535C80" }
  }
}
```

Supply the artwork painter and panel shape to this chain:

```kotlin
Modifier
    .clip(shape)
    .paint(painter, sizeToIntrinsics = false, contentScale = ContentScale.Crop, alpha = 0.35f)
    .border(1.dp, Color(0x8031535C), shape)
```

See the [AlertDialog guide](components/AlertDialog/README.md#advanced-style-adaptation) for
the component's supported operations and the native example links.
