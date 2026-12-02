# SpatialPopup restoration

| SDK parameter | Type | Default | Purpose and Web source |
| --- | --- | --- | --- |
| `onDismissRequest` | `(() -> Unit)?` | Required, may be null | Outside click or Escape emits `dismiss-request`. The owner decides whether to hide the popup. |
| `modifier` | `Modifier` | `Modifier` | Layout and decoration of the popup root Box. |
| `popupPositionProvider` | `PopupPositionProvider` | `rememberSpatialPopupPositionProvider()` | Read the anchor ID from `for`, then the horizontal and vertical placements and signed offsets. |
| `cornerRadius` | `Dp` | Theme RadiusExtraLarge (20dp) | `corner-radius` sets the window corners. |
| `defaultMinWidth`, `defaultMinHeight` | `Dp` | 360dp, 184dp | `default-min-width` and `default-min-height` set lower bounds. A Web override of 0 removes that minimum, corresponding to `Dp.Unspecified`. |
| `disableMaterialBackground` | `Boolean` | false | `disable-material-background` removes the native Thick material. |
| `content` | `@Composable BoxScope.() -> Unit` | Required | Read the child in `slot="content"`. Its layout owns padding and spacing. |

## Native window properties

Omit `properties` in these examples. The SDK default makes the popup focusable, enables outside-click and back-press dismissal requests, and sets `clippingEnabled = false`. Set visibility in `onDismissRequest`.

## Anchor and position

Place the native trigger and conditional popup in the same anchor-sized Box. With no placement attributes, the SDK aligns start and places the popup above with a signed +8dp vertical offset. Above with `offset-y="-8"` leaves an 8dp gap. An explicit placement without an offset uses that placement's zero-offset factory. Below with `offset-y="8"` maps to `VerticalPlacement.below(offset = 8.dp)`. Horizontal offsets follow layout direction. The browser may flip or clamp at the viewport edge. Native uses its position provider.

## Examples

Volume opens 8dp above its speaker button. File details opens 8dp below its own button, aligned to the end. The two triggers are independently accessible. Both examples use 24dp of content padding.

Print proof shows a solid cream paper specification. Theatre ticket uses `surface-image="dress-circle.svg"` to paint a seating plan behind the row and seat number. Restore the full-color artwork on the root with `Modifier.clip(RoundedCornerShape(16.dp)).paint(seatingPlan, sizeToIntrinsics = false, contentScale = ContentScale.Crop)`. The slot determines the popup size. Both examples disable the system material.

[Native examples](Examples.kt) · [Shared layout conversions](../../common/layout.md)
