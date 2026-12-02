# AttachmentPanel

A 2D Compose attachment placed in a `SpatialView` scene as an entity. Use it for information or controls attached to a scene group, an object or a part. It does not create a window or supply a glass background automatically.

The SDK default is transparent. Use a transparent label when explicitly called for, Regular glass for an ordinary information panel, or a custom content root that matches the existing scene. [See the examples](preview.html).

## Choose the panel

- **Ordinary layout:** place text and controls directly in the window content when they belong to the same layout as the model region. No additional panel or window is required.
- **Subwindow:** optionally put supplementary information or controls in a companion attached beside a Planar or Volume window. Volume does not require this arrangement. See [Subwindow](../Subwindow/README.md#beside-a-volume-window).
- **AttachmentPanel:** place 2D information or controls at a specified location in the `SpatialView` scene, such as a label above a sensor. Specify the scene group/object/part, placement and response to movement, rotation or scaling. It is positioned through the scene's entities, not automatically attached to a Volume window edge.
- A panel placed directly in Stage uses a scene attachment. An independent WindowContainer within Stage can still use its own Subwindow; the owner is that window, not Stage itself.

“Above the object” describes a location, not following behavior. A name label may move with the object; a control panel can belong to the display group and remain stable while the model rotates independently. Neither arrangement automatically faces the viewer.

## Transparent default and recommended background

Set material and clipping independently on the content root. The [glass example](preview.html#standard-usage) chooses Regular material and a 32dp clip. The transparent label needs neither. Follow the [shared Modifier mappings](../../modifiers.md) for these attributes, width and padding.

## Composition

- Combine real `sui-icon`, Text, Button and other reference components inside the attachment. Icons describe the object, task or action; do not flatten controls into the scene drawing.
- Choose dimensions and internal padding explicitly. The helper supplies neither a fixed size nor content padding; the examples use their own values.
- Short labels need no TitleBar. A substantial task panel can use a TitleBar and body. Add a leading close/back IconButton only when the panel has that exit; a permanently visible label does not need one.
- Keep frequent controls reachable without obscuring the subject. Use actual action icons and meaningful text. Do not add hover to an informational attachment as if the entire region were clickable; its actionable controls provide their own feedback.

## Web API and usage

`<sui-attachment-panel>` is a Preview helper for the attachment's **2D appearance**. It is not a new native SDK API or a 3D engine.

| SDK parameter | Web interface | Default |
| --- | --- | --- |
| `id` | Use a stable HTML `id`, unique in the preview. Use the same ID in `AttachmentPanel(id = ...)` and `attachments.entity(id)`. | Required for handoff |
| `size` | `size="240 120"` sets the preview width and height in CSS px. Use `auto` on either axis, for example `size="240 auto"`. | Omit it to leave both axes content-sized in the preview layout. |
| `alignment` | Select the point on the panel that meets the entity origin. Write the SDK enum name as an attribute, for example `alignment="BOTTOM_CENTER"`. The App uses the selected anchor. The preview page positions its panel in the scene illustration. | `UNSPECIFIED` (center in the App) |
| `content` | Put `slot="content"` on the root text or layout. Existing children in the default slot also work. | Supply the UI. |

For example, the glass panel takes its width from `size` and its height from the content. The Column fills that width and adds its own padding:

```html
<sui-attachment-panel id="inspection-panel" size="328 auto" alignment="CENTER_LEFT">
  <div slot="content" surface-material="regular" surface-clip-radius="32"
       style="display: flex; flex-direction: column; gap: 14px; width: 100%; box-sizing: border-box; padding: 24px">
    <sui-text text="Inspect module" text-style="titleMedium"></sui-text>
  </div>
</sui-attachment-panel>
```

For custom slot layouts, declare direction, spacing and any chosen alignment on the layout element. See the [Preview counterexample](../../../counterexamples.md#ce-016-slot-layout-hidden-in-a-class).

## Advanced style customization

The [artwork examples](preview.html#layered-artwork) use separate full-color board and transparent caption PNGs. Stack the images in the content slot and center the caption over the board. To change the message in the App, select a different caption image from the app's state.

The design size is the outer rectangular panel, including the board's transparent edges. Ginkgo uses 720 × 254 and Lily uses 720 × 273. The comparative Preview scales both down to fit their columns. Record the panel size, board and caption assets, and the caption's own display bounds for native handoff. [Native example](../../../../../spatial-design-to-app/app-reference/components/AttachmentPanel/README.md#advanced-style-customization)

## Native correspondence

Declare the panel's ID and Compose content in the SpatialView attachments builder. Then look up that ID with `attachments.entity("inspection-panel")` to get the scene object that can be positioned or parented. Attach a label to the equipment to make it move with the equipment. Attach the inspection panel to the display group to keep it in place while the equipment moves. See the [native example](../../../../../spatial-design-to-app/app-reference/components/AttachmentPanel/Examples.kt).

`alignment` chooses which point of the panel meets the entity origin. For example, `CENTER_LEFT` anchors the middle of the left edge. The parent entity controls following. The 2D examples keep the alignment value for native restoration.

## What to record for App

When handing off a panel design, record its stable ID, scene/object attachment target, 2D dimensions, panel anchor and content, actual background and content-root styling, radius and padding, spatial placement and units, orientation and move/rotate/scale-following behavior, plus relevant actions and visibility. Distinguish material backing from application color or artwork on the content root.

For example, the Preview records that the inspection panel belongs to the display group and stays in place when Module A moves. “Beside Module A” specifies its placement. The panel uses Regular glass, and Mark inspected updates its status.

## Preview examples

- [Standard usage](preview.html#standard-usage) shows a transparent label for Module A and a Regular glass inspection panel. Mark inspected updates the panel status.
- [Theme adaptation](preview.html#warm-style) shows a wetland viewpoint guide with a dark green background, warm accents and viewpoint cards. The panel uses a transparent helper shell and draws its background on the content root. Choosing a card updates the selected viewpoint shown in the guide.
- [Advanced style customization](preview.html#layered-artwork) compares the Ginkgo and Lily artwork compositions side by side.

The browser shows the 2D content and interaction states. Verify ECS parenting, physical size, occlusion, ray input and viewpoint behavior in the App.

## Source basis

Checked against the user's local SpatialSDK checkout at `d16142477`:

- `spatialui/foundation/src/main/kotlin/com/pico/spatial/ui/foundation/content/SpatialView.kt`: `AttachmentPanelBuilder` declaration.
- `spatialui/foundation/src/main/kotlin/com/pico/spatial/ui/foundation/content/SpatialUIAttachmentPanel.kt`: caller-provided Compose content.
- `SpatialAppSample/stagerendering/src/main/java/com/pico/spatial/sample/stage/rendering/content/MainScene.kt`: explicit material on attachment content and entity placement.
- `spatialui/integration-tests/demos/src/main/kotlin/com/pico/spatial/ui/demos/modules/attachmentpanelcomponent/SpatialViewAttachment.kt`: attachment as a child of an object entity.

The examples here are small adaptations, not copied SDK demo screens. Native snippets were checked against source, not built or device-tested.

## Recording the design in Preview

Use [3D Preview authoring](../../3d-preview.md) to record the owning scene/object, placement and whether the panel follows model movement. Keep these notes under the panel's stable ID. A panel to the right of a model may remain stationary or follow it; choose explicitly.

Existing previews using host `background="material"` retain their glass and 32px radius. For new panels, put the chosen material and clipping on the content root.

## Specified style: AttachmentPanel

`AttachmentPanel` has no automatic backing or radius. Decorate its content root. With wrap-content sizing, background precedes padding and follows measured content. For a fixed panel, calculate `panelSize(widthDp, heightDp)` in composition outside `attachments`, pass it as `size`, and use `fillMaxSize()` on the root. An explicitly glass-backed root can retain `clip(shape).backgroundMaterial(...)` and add a translucent tint. Do not fill an unconstrained scene or add glass to every descendant.

The [wetland guide](preview.html#warm-style) uses a rounded content root with a dark green gradient
and border. Its foreground and selected-card colors carry the same scene palette into the content.
Use the [surface styling guidance](../../surface-styling.md) to apply the accepted design's
background, borders, images and foreground states to the Compose content.
