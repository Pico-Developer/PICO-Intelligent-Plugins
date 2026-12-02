# IconButton

Place one `sui-icon` in the default slot. The icon inherits the button foreground. Give the button an action label with `semantic-label`.

| Web | SDK |
| --- | --- |
| `size` | Min 38×32, Small 46×40, Regular 56×48 (default), Max 66×56. These are minimum button dimensions in dp. The child icon controls its own size. |
| `container-color`, `content-color` | Button fill and foreground, defaulting to fillPrimary and labelPrimaryLight. |
| `corner-radius`, `shape-kind`, `shape-polygon` | Button shape, default 35dp rounded corners. Reuse the Button shape mappings for round, rectangular, cut or percentage polygon outlines. |
| `surface-image` | Local SVG behind the icon, clipped to the button shape. Fit defaults to cover and image opacity to 1. |
| `disabled` | Maps to enabled = false. |
| `action` | Callback name. The page binds the handler to click-action. |

The [preview](preview.html) shows all four sizes and a disabled command. The mixer changes the two colors, the frame editor also changes the contour, and the map uses a cropped SVG under the location icon. See the [shared surface image mapping](../../modifiers.md).

A back arrow can sit directly on a header. Over a photograph, give it a contrasting fill if the image obscures its outline. See the shared [button background guidance](../../general-rules.md#button-backgrounds-on-the-actual-surface).
