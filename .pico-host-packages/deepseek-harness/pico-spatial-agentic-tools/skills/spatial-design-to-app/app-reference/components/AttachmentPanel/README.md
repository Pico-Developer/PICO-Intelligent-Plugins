# AttachmentPanel — App restoration

Preview component: `sui-attachment-panel`.

## Native calls and required context

In [Examples.kt](Examples.kt), `ScenePanel()` demonstrates attaching a panel to a scene entity and applying Regular glass. `WetlandGuideContent()` shows styling on the content root. Supply the owning container, `PicoTheme`, and the App's own content, state and actions.

## Design to native mapping

| Design decision                    | Native implementation                                       |
| ---------------------------------- | ----------------------------------------------------------- |
| `id`                               | Use the same stable ID in the SpatialView builder and `attachments.entity(id)`. |
| `size`                             | Pass `size = null` for two content-sized axes. Compute `panelSize(...)` before the builder for explicitly sized axes. |
| `alignment`                        | Pass the corresponding `AttachmentPanelComponent.Alignment` value. Omitted is `UNSPECIFIED`, which uses the panel center. |
| `content`                          | Build the panel UI in the content lambda, including nested layouts, state and child actions. |
| Content root `surface-material="regular"` and `surface-clip-radius` | Apply each declared operation independently on the content layout, with clipping before material. See [Modifier mappings](../../../../pico-spatial-app-designer/design/design-reference/modifiers.md). |
| Legacy host `background=material`              | clipped content-root backgroundMaterial(Material.Regular)   |
| No material selected on the content root or legacy host | no material modifier                                        |
| `relationship / followBehavior`    | entity parenting and updates preserving the stated behavior |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

The SDK `size` argument is an `IntSize` in pixels. For a design width expressed in dp, use `panelSize(328.dp, Dp.Unspecified)` to fix the width and measure the height from content, as in `ScenePanel()`. Use the Float overload for a separately authored physical size in meters and `Float.NaN` for a content-sized axis. The panel anchor is the point on the panel aligned to the entity origin. The entity transform places that origin in the scene.

## Restoration notes and comments

AttachmentPanel has no top-level composable import and supplies no automatic glass. Use the accepted design's parent entity, local transform and following behavior. Scene transforms are not Web row offsets. Use lifecycle ownership and cleanup from the spatial capability material in production.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

## Specified style: AttachmentPanel

`AttachmentPanel` has no automatic backing or radius. Decorate its content root. With wrap-content sizing, background precedes padding and follows measured content. For a fixed panel, calculate `panelSize(widthDp, heightDp)` in composition outside `attachments`, pass it as `size`, and use `fillMaxSize()` on the root. An explicitly glass-backed root can retain `clip(shape).backgroundMaterial(...)` and add a translucent tint. Do not fill an unconstrained scene or add glass to every descendant.

The [wetland guide Preview](../../../../pico-spatial-app-designer/design/design-reference/components/AttachmentPanel/preview.html#warm-style)
uses a transparent attachment with a dark green gradient, rounded border and light text on its
content root. `WetlandGuideContent()` demonstrates those styling choices. Use the reviewed design's
own background, shape, foreground and state colors. Follow the
[surface decoration guidance](../../common/surface-styling.md) for tint, border and image modifier order.
Preserve the authored colors when the reviewed design also uses glass.

## Advanced style customization

[ArtworkPlaquePanel()](Examples.kt) restores both [artwork examples](../../../../pico-spatial-app-designer/design/design-reference/components/AttachmentPanel/preview.html#layered-artwork) as a transparent attachment with a board image and a centered caption image.

| Preview ID | Panel size (dp) | Caption size (dp) | Board and caption assets |
| --- | --- | --- | --- |
| `artwork-plaque` | 720 × 254 | 460 × 180 | `plaque-board.png`, `caption-follow.png` |
| `lily-plaque` | 720 × 273 | 621 × 217 | `lily-board.png`, `lily-caption.png` |

`panelSize()` converts the full rectangular design bounds to pixels. The board fills those bounds, including areas where its PNG alpha is zero. Load the artwork as `ImageBitmap`, pass the intended scene position, and supply the caption and accessible description from app state if the message changes.
