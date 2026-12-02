# Badge

Three small status elements.

## Elements
- `DotBadge`: a 12dp circle in `error`.
- `NumberBadge`: a pill 16 high (Small, padding 4) or 20 high (Regular, padding 6) in `error` with `labelPrimaryLight` text, 10/14 weight 600. Its minimum width equals its height. Above 99 it shows `99+`, or an ellipsis glyph (16x4) with `overflow="ellipsis"`.
- `Badge` (text): `bodySmall` (12/16) on `fillPrimary` with `labelPrimaryLight`. ExtraSmall min 12 high (radius 2, padding 3), Small 18 (radius 4, padding 4, default), Regular 24 (radius 4, padding 8). The height is the larger of the minimum and the text line, so ExtraSmall only fits a smaller text style.
- Badges have no interaction.

## When to use
- **Use for:** an unread or pending count on an icon or tab (`NumberBadge`), a quiet "something changed" mark (`DotBadge`), a short label such as New or Beta (`Badge`).
- **Don't use for:** status that needs reading (use text in a `ListItem`), long labels (use `Chip`), progress (use `LinearProgress`).
- **Alternatives:** `Chip` for a labelled tag the wearer can act on, `Snackbar` for transient feedback.
- **Do:** anchor a badge to the top end of its host icon; cap counts at 99.
- **Don't:** show a badge for zero; stack a dot and a number.

## Web API

| Badge parameter | Web | Default |
| --- | --- | --- |
| badgeSize | `badge-size` | Small |
| badgeColor | `background-color` and `content-color`, independently | Theme badge colors |
| radius | `radius` in dp | From badgeSize |
| contentPadding | `content-padding` sets all sides; optional `padding-start/end/top/bottom` attributes override individual sides | From badgeSize |
| textStyle | `text-style` typography role inherited by Text in the slot | bodySmall |
| content | Direct children with `slot="content"` | Optional centered row |

The [basic label](preview.html#basic) inherits the Badge typography and foreground. The [wetland guide profile](preview.html#advanced) shows how to adapt a Badge to its scene. The designer explicitly chooses a pale leaf-green fill for contrast with the dark green card, and a deep green foreground for the checkmark and label. The badge places Icon, spacer and Text in the same slot. The empty, fixed-width 4px span reserves horizontal space; restore it as `Spacer(Modifier.width(4.dp))`. The badge wraps its content. Check the text and icon against the badge fill, and the badge against its surrounding surface.

NumberBadge accepts `number`, `threshold` (99), `overflow` (plus or ellipsis), `badge-size` (NumberSmall by default or NumberRegular), `text-style`, content padding and both colors. The [NumberBadge examples](preview.html#number-badge) compare sizes with the same count, compare overflow styles at the same size, and change only the count colors in a field notebook. DotBadge accepts `color`. Visibility is caller-owned, including hiding a zero count.

To show an unread count on an avatar, place the avatar and NumberBadge in the same Box, clip the avatar to a circle, and position the count at the top end.

## Preview and shared rules

[Open this family’s preview](preview.html). The first two sections show ordinary Badge usage; numeric and dot indicators follow. See [general rules](../../general-rules.md), [local icons](../../assets/icons/README.md), and [browser/native limitations](../../runtime/README.md#browsernative-differences).
