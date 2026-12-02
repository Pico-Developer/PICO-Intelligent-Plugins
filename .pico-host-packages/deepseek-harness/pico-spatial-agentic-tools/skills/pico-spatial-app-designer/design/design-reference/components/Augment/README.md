# Augment

Augment attaches Compose content to a WindowContainer. The [playback and observatory examples](preview.html) attach controls above, below and beside a planar window. Place the Web owner and augment in the same positioned parent. Set `for` to the owner ID; on native the enclosing WindowContainer supplies the owner.

| SDK | Preview | Meaning / default |
| --- | --- | --- |
| `anchor` | `anchor="TopFront"` | Required normalized x y z on the owner. This example is TopFront. |
| `alignment` | `alignment="BottomCenter"` | Required normalized x y on the augment. This example is BottomCenter. |
| `offset` | `offset="0 -16 0"` | x y z in dp, default zero. Positive x moves right and positive y moves down in front view. |
| `cornerRadius` | `corner-radius="20"` | Window corners, default 16dp. |
| `enableMaterialBackground` | `enable-material-background="false"` | Regular glass by default. False makes the window backing transparent. |
| `windowSizeBehaviors` | `window-size-behaviors` | Adaptive wraps content. MatchContainerWidth or MatchContainerHeight matches the named owner axis. |
| `rotation3D` | `rotation-degrees`, `rotation-axis`, `rotation-pivot` | Optional angle, axis vector and normalized pivot. Omit for no rotation. |
| `followViewpoints` | `follow-viewpoints` | Native handoff, default All. |
| `focusable` | `focusable="false"` | Default true. False makes Preview content inert. |
| `content` | Direct child with `slot="content"` | Supply Text or a caller-owned layout. |

Prefer SDK names. Numeric tuples remain available for custom points (for example, `TopFront` = `0.5 0 1` and `BottomCenter` = `0.5 1`). Align the selected points first, then apply the offset. The basic example uses the bottom center of the bar and the top center of the window. The front view shows x/y placement and projects rotation about the x/y pivot. The z placement, physical depth and viewpoint following require native verification.

The [observatory](preview.html#advanced) uses BottomFront / TopCenter for a 12dp-radius tinted Regular glass strip and RightFront / CenterLeft for a 28dp-radius artwork sidebar. Their size policies match owner width and height respectively. Put the local SVG on the content root using `surface-image`; `cover` crops, `contain` fits, and `surface-image-opacity` affects the artwork alone. The sidebar disables window glass. See [Modifier mappings](../../modifiers.md) and [App restoration](../../../../../spatial-design-to-app/app-reference/components/Augment/README.md).
