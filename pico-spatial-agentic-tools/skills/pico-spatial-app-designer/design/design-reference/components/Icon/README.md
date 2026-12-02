# Icon

Use `name` for a catalog icon (use its stable ID for ambiguous names) or `src` for a local monochrome SVG. The SVG mask follows the icon tint. See the [icon catalog](../../assets/icons/README.md).

| Web | Behavior |
| --- | --- |
| `size="32"` | A 32 × 32 layout box. Without a size, catalog icons use their 24 × 24 canvas. A custom SVG uses its explicit intrinsic width and height, falling back to 24 × 24 when unavailable. |
| `style="padding:4px"` | Insets the drawing on all sides. A 32 × 32 box has a 24 × 24 drawing area. |
| `tint` | Overrides the foreground. An independent icon defaults to primary foreground. In a Button slot, the icon inherits the button foreground. |
| `semantic-label` | Names a meaningful icon for assistive technology. Omit it for a decorative icon next to equivalent text. |

The [preview](preview.html) compares an independent icon with a Button slot, shows padding at a fixed size, and uses a warm sun tint on a dark weather card.

The custom windsock uses `src="./windsock.svg"` and keeps the SVG’s intrinsic 36 × 24 size.
