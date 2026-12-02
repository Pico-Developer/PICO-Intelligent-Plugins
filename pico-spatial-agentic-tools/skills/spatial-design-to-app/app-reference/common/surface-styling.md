# Restore authored surface decoration

Read the owning component README before selecting the styling entry. A root content modifier,
a component modifier and a color parameter have different coverage. Keep the chosen material
configuration when adding translucent tint; do not silently fall back to untinted glass.

For declared Preview `surface-*` attributes, use the [shared Modifier mappings](../../../pico-spatial-app-designer/design/design-reference/modifiers.md).

## Modifier order

For a component that accepts a content-root modifier, use the accepted values and shape:

```kotlin
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.paint
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp

// painter is the delivered application artwork, not a flattened UI screenshot.
fun decoratedSurface(painter: Painter, tint: Color, stroke: Color): Modifier {
    val shape = RoundedCornerShape(20.dp)
    return Modifier.background(tint, shape)
        .clip(shape)
        .paint(painter, sizeToIntrinsics = false, contentScale = ContentScale.Crop, alpha = 0.15f)
        .border(1.dp, stroke, shape)
}
```

For tint without an image, `background(tint, shape)` is sufficient; clip when the image or children
also need clipping. Image alpha must not reduce foreground/control opacity. Border follows paint.
Add layout sizing appropriate to the owner and put decoration before padding/insets when it must
cover those insets. Window corners and application content corners are separate controls.

Box, Column and Row remain ordinary layout choices. Reuse an appropriate existing root or add a
wrapper only when composition needs it. Retain `windowConstraints()` on the first window-content
layer if restructuring. Main-window examples and glass switches live in
[window background implementation](../containers/planar.md).

The component warm examples use cream `#f7e3c4d6` (CSS RGBA) → `Color(0xD6F7E3C4)` (ARGB),
stroke `#71463166` → `Color(0x66714631)`, and foreground `#48251b` → `Color(0xFF48251B)`.
They are sRGB demonstration values, not global ColorScheme defaults. Preserve the actual design's
color space, alpha and resource crop using [color conversion](text-and-colors.md).
Compare the native main page with each opened secondary surface. Glass/environment mixing can
differ from Web; the declared content tint, border and artwork still need implementation.
