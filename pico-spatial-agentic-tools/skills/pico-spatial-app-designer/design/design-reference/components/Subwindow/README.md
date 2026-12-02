# Subwindow

| SDK parameter | Type | Default | Purpose and Web source |
| --- | --- | --- | --- |
| `rotation3D` | Rotation3D? | null | Carry the angle, axis and optional normalized pivot in `rotation-3d` for native restoration. The SDK uses the pivot’s x/y coordinates. |
| `followViewpoints` | Set<ViewPoint> | ViewPoint.All | Use `follow-viewpoints="all"` or a comma-separated set of Front, Right, Back and Left. The native window applies it. |
| `placement` | SubwindowPlacement | Default | `Default`, `Left`, `Right`. Default attaches at the physical right in LTR and left in RTL. |
| `offset` | DpOffset3D | (±24, 0, 0)dp | `offset="x y z"` replaces the signed default. The browser positions x/y; restore all three components. |
| `focusable` | Boolean | true | With `focusable="false"` the companion content is inert. |
| `content` | @Composable BoxScope.() → Unit | Required | `slot="content"`. The SDK sets width 360dp, owner height, Regular material and 32dp corners. The caller supplies the layout. Prefer TitleBar for a standard header; a custom title region also fits in content. |

A persistent companion attached to the left or right of its owning main window. The Web default follows the current SDK: fixed width 360, the owner's full height, gap 24, corner radius 32, Regular material, and no menu-style surface padding. Web px represent dp in this preview; width is not a percentage of the main window.

## Owner and visibility

Set `for` to the owning window’s ID and put both elements in the same positioned parent. The caller opens and closes the companion through `hidden`. Clicking outside it or pressing Escape keeps it open.

Use `Default`, `Left` or `Right` for placement. For a standard side-by-side layout, omit `offset` to keep the 24dp gap and align the tops of both windows. Keep Z at 0 when adjusting horizontal or vertical placement. A signed `offset="32 8 0"` places a right-hand companion 32dp away and 8dp lower. The third number is the native Z offset. For native rotation, `rotation-3d` carries a JSON object such as `{"degree":15,"axis":[0,1,0]}`, with an optional normalized `pivot` triple. The flat preview applies X and Y only.

Place a full-size layout in `slot="content"` for padding, tint, borders or artwork. The SDK supplies the shell geometry and material.

The companion follows owner movement and resizing. Hiding or removing the owner closes the companion; showing the owner again does not reopen it automatically. Missing owners do not produce inline fallback cards. Companions retain their attachment geometry rather than clamping over the owner at viewport edges. Reserve room for the pair in a scrollable preview stage on narrow screens.

## Beside a Volume window

A Subwindow can accompany a **Volumetric WindowContainer**, not only a flat Planar page. Use it when equipment status, pet care actions, object properties or a selection inspector should form a separate companion beside the window. Ordinary text and controls may also remain directly in the window content; using Volume does not require Subwindow. Its owner is the Volume window; it does not follow an independently rotating model or a selected model part.

Use AttachmentPanel instead when the accepted design explicitly puts the UI in the `SpatialView` scene and binds it to a scene group, object or part. “Beside a 3D model” alone is not such a requirement. For controls placed directly in Stage, use a scene attachment; a separate WindowContainer hosted within Stage may still have its own Subwindow.

Subwindow already provides its Regular glass surface. Do not duplicate its glass material. A declared content-root tint, border or image is supported; see the photo proof example. AttachmentPanel supplies no automatic glass, so a backed scene panel needs that explicit choice. See [AttachmentPanel's comparison and examples](../AttachmentPanel/README.md).

The Volume example below uses a transparent, explicitly sized DOM region to represent the owning volume's front projection. It has no Planar glass shell. The outlined bounds and simplified rotating object are presentation aids, not App UI or a real 3D renderer. The Subwindow keeps the current width, owner-height, gap and material defaults.

Native basis: the local SDK's `spatialui/design/src/main/kotlin/com/pico/spatial/ui/design/windows/Subwindow.kt` (`d16142477`) attaches through `AugmentImpl` to a window container, provides `Material.Regular` and matches container height. Choosing a Subwindow is a layout decision, not a requirement imposed by Volume. The example shows one optional composition.

## Plan rules: a complete companion surface

Use a Subwindow when content stays alongside its owning window. A model and a presentation card can have equal visual prominence. An inspector, queue or detail view can also accompany the primary task. Use Sheet for an interrupting short task, Menu for a command list, and AlertDialog for a decision.

Record the owning window, which action opens it, whether it persists across page changes, and what closes it. For a dismissible panel, identify its close action and how to reopen it. A persistent presentation card can share the owner’s lifetime.

Prefer TitleBar when the header uses standard title and navigation positions. Build a custom title region inside content when artwork, type or a map scale needs a different layout. Match the companion to its owning scene through surface colors, typography or shared artwork.

For a standard inspector, compose a TitleBar, body and optional footer. In that header, put close/back in the leading position; familiar auxiliary IconButtons can go trailing. Put a substantial text action at bottom-right, or full-width within a narrow region. Use recommended primary title weight 700 explicitly. Body normally has start/end/bottom 32 and top 0 below TitleBar. Let long content scroll inside the available height.

For a long title, the body can hold the complete text while the title bar retains a concise title or just necessary controls. Do not repeat the identical full title twice or delete the only close/back region. No global modal scrim is added to a persistent companion.

## Preview and shared rules

[Open the preview](preview.html). All four examples initially show the owner and its companion. The details example demonstrates height following; the photo inspector changes the displayed image and resets brightness. The Volume example rotates a simplified subject independently and updates its inspection status from the side panel. All examples use the component defaults for geometry and material. The previous ownerless placement example and content-sized inspector have been replaced because they did not represent Subwindow behavior.

See [general rules](../../general-rules.md), [local icons](../../assets/icons/README.md), and [browser/native limitations](../../runtime/README.md#browsernative-differences). Spatial focus, rotation, viewpoint following and actual system attachment still require native validation.

## Validation

Maintainer runtime regression checks live in the repository test suite. Browser review and native validation remain separate.

## Examples

Trip notes demonstrates owner resizing and reopening. The equipment panel stays beside the Volume while its model rotates. The wetland photo proof uses matching sage surfaces, ink-green controls and standard headers. The ridge atlas uses a layered terrain model and a paper map key with a custom heading. Selecting Waterways highlights the river system on the model.
