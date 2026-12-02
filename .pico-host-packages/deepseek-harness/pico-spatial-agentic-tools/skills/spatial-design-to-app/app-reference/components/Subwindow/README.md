# Subwindow — App restoration

| SDK parameter | Type | Default | Purpose and Web source |
| --- | --- | --- | --- |
| `rotation3D` | Rotation3D? | null | Carry the angle, axis and optional normalized pivot in `rotation-3d` for native restoration. The SDK uses the pivot’s x/y coordinates. |
| `followViewpoints` | Set<ViewPoint> | ViewPoint.All | Use `follow-viewpoints="all"` or a comma-separated set of Front, Right, Back and Left. The native window applies it. |
| `placement` | SubwindowPlacement | Default | `Default`, `Left`, `Right`. Default attaches at the physical right in LTR and left in RTL. |
| `offset` | DpOffset3D | (±24, 0, 0)dp | `offset="x y z"` replaces the signed default. The browser positions x/y; restore all three components. |
| `focusable` | Boolean | true | With `focusable="false"` the companion content is inert. |
| `content` | @Composable BoxScope.() → Unit | Required | `slot="content"`. The SDK sets width 360dp, owner height, Regular material and 32dp corners. The caller supplies the layout. Prefer TitleBar for a standard header; a custom title region also fits in content. |

Preview component: `sui-subwindow`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Restore each explicit `offset="x y z"` as `DpOffset3D(x.dp, y.dp, z.dp)`. Omit the argument for the SDK’s placement-dependent gap. Read `rotation-3d` as a JSON object with a degree value, a three-number axis and an optional three-number pivot. Map these to `Rotation3D(degree, RotationAxis3D(x, y, z), pivot)`, using its default center when the pivot is omitted. The browser preserves rotation, Z and viewpoint declarations for the native window.

For a dismissible panel, map the trigger’s open action and the content’s close action to the caller’s visibility state. Outside clicks and Escape leave this persistent companion open.

## Design to native mapping

| Design decision                       | Native implementation                                                            |
| ------------------------------------- | -------------------------------------------------------------------------------- |
| `for` / `ownerSurfaceId`                | declare under the referenced WindowContainer scope                                   |
| `placement / offset`             | placement and offset = DpOffset3D                                                |
| `visible`                             | conditional composition                                                          |
| `regions.titleBarNodeId / bodyNodeId` | restore `sui-title-bar` as TitleBar; restore a custom heading and its children in their declared layout                            |
| `defaultSize / bounds`                | distinguish content bounds from SDK-owned shell geometry; no shell size argument |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

Subwindow owns its shell/material. Do not add another fixed-size glass shell or render the same root inside the main page too. Closing updates visibility and any selected state as specified. Check that each custom heading belongs to the intended surface and preserves the accepted typography.

The component baseline is width 360dp, the owning window's full height and gap 24dp. An inner `Column.size(...)` sizes content, not the native shell. Do not copy a workspace-only rectangle such as 400×768 into the content root to represent the companion window. Fill the available native bounds and report a conflicting shell-size specification instead of simulating it with content dimensions.

`Detail` in [Examples.kt](Examples.kt) is an inspector-specific helper. A presentation card can place its own layout directly in `Subwindow { … }`. The helper demonstrates one [TitleBar](../TitleBar/README.md) followed by a separately padded, scrollable body:

- Put a Small `IconButton` with the accepted close icon in `leadingActions`; provide a localized accessible label and `onClose`. Use a back icon only when the accepted action is back. Do not use `Button { Text("Close") }` or a long visible close/return label. Visibility and any focus restoration remain caller-owned.
- Keep the TitleBar outside body padding and scrolling. It retains its own height and insets; do not pad the whole content root or add compensating title-slot padding. Primary title weight follows the TitleBar recommendation (700 unless explicitly overridden).
- Give ordinary body content the remaining height and its own vertical scroll, with baseline padding start/end/bottom 32dp and top 0. Restore explicit accepted body padding there. If the body is a `LazyColumn` or another vertical scroll owner, replace the example's scrollable body container with that bounded component; do not nest it inside `verticalScroll`.

The default `Detail` example adds no panel-wide background: Subwindow already supplies glass. The photo proof colors the full-size Column inside that glass. Adapt its content and callbacks to the accepted design while preserving these shell, title and body boundaries.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

## Examples

Trip notes demonstrates owner resizing and reopening. The equipment panel stays beside the Volume while its model rotates. The wetland photo proof uses matching sage surfaces, ink-green controls and standard headers. The ridge atlas uses a layered terrain model and a paper map key with a custom heading. Selecting Waterways highlights the river system on the model.

`RidgeAtlas` shares the selected layer between the Volume content and the companion. Supply the scene renderer through `model` and the paper artwork through `paper`. The Web preview illustrates the relief in projection. The paper image fills the companion content behind its heading, scale, selector and legend.
