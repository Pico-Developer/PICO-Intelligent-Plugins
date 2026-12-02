# Toolbar — App restoration

Restore `<sui-toolbar segmented>` with the configurable native `Toolbar`. Always pass
`contentConfiguration` explicitly for both layouts. Use `ToolbarDefaults.contentConfiguration()`
when the design uses the default main segment style.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

## Design to native mapping

| Preview or design decision    | Native implementation                                                            |
| ----------------------------- | -------------------------------------------------------------------------------- |
| Default slot                  | Put its actions in `content`.                                                    |
| `slot="supporting"`           | Put its actions in `supportingContent`. Omit this argument for a single segment. |
| `container-color`             | Set `backgroundColor` in `ToolbarDefaults.contentConfiguration(...)`.            |
| `supporting-container-color`  | Set `backgroundColor` in `ToolbarDefaults.supportingConfiguration(...)`.         |
| `disable-material-background` | Set `enableMaterial = false` on the main segment.              |
| `corner-radius`               | Set `cornerSize` on the main segment.                          |
| `item-padding`                | Set `contentPadding` on the main segment. |
| Visibility and scope          | Conditional composition at the accepted page/session scope.                      |
| Follow and focus              | `followViewpoints` and `focusable`.                                              |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

Compose Toolbar under the WindowContainer identified by the Preview's `for` attribute. It attaches automatically to the window's bottom edge. Leaving composition removes it. Keep shared-session tools outside page switching when the design requires retention.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

## Standard usage

The [standard usage preview](../../../../pico-spatial-app-designer/design/design-reference/components/Toolbar/preview.html#default-and-usage) compares single and dual segments with the default geometry. Restore the button background and foreground colors specified by the design, including any distinct selected colors. Check text and icon contrast over the toolbar material. Keep separate search inputs, SegmentControl and standalone status in the owning content region.

## Meeting controls

The [meeting example](../../../../pico-spatial-app-designer/design/design-reference/components/Toolbar/preview.html#session-tools) groups session controls in the main segment. End session has its own error-colored supporting segment. Its 56dp Regular button fits the default 72dp segment with 8dp on either side. Leaving hides the toolbar and rejoining restores it.

## Music player colors

The [music player](../../../../pico-spatial-app-designer/design/design-reference/components/Toolbar/preview.html#music-playback) uses the amber album cover as its palette. The warm white window holds an apricot playback segment (`#F3D2A5`) with dark brown icons (`#492F23`). The supporting segment (`#59382B`) holds repeat, queue and favorite. Their icons are white at rest and dark brown on apricot when selected. Set each segment’s `backgroundColor` in its own configuration and each button’s colors on the button. Both segments retain the default material, dimensions and spacing.

## Advanced customization

The [film review preview](../../../../pico-spatial-app-designer/design/design-reference/components/Toolbar/preview.html#advanced) declares separate main and supporting attributes for material, padding and radius. Set `enableMaterial = false`, `cornerSize = 0.dp` and `contentPadding = PaddingValues(0.dp)` in both segment configurations. Set the panels inside `content` and `supportingContent` to the same height. Apply their cut-corner shape, background, border and inner padding to the slot content. The Toolbar supplies the attachment and the gap between segments.

Restore any other explicit padding, minimum width, radius or item gap on the corresponding segment configuration. For custom panels, follow [surface decoration](../../common/surface-styling.md) for modifier order.

## SDK parameters

| SDK parameter | Type | Default | Web and restoration |
| --- | --- | --- | --- |
| `content` | Composable RowScope slot | Required | Main actions in the default slot or `slot="content"`. |
| `contentConfiguration`, `supportingConfiguration` (segmented overload) | ToolbarSegmentConfiguration | Respective ToolbarDefaults configurations | `segmented` selects this overload. Each segment defaults to material on, transparent background, 32dp radius, 8dp padding, 4dp item gap and 72dp minimum width. `item-gap`, `item-padding`, `corner-radius`, `segment-min-width` and `disable-material-background` configure the main segment. The supporting segment has its own defaults and reads the corresponding `supporting-` attributes. `container-color` and `supporting-container-color` set their respective backgrounds. |
| `supportingContent` (segmented overload) | Nullable composable RowScope slot | null | `slot="supporting-content"` or the existing `slot="supporting"` adds the second segment. |
| `followViewpoints`, `focusable` | Set<ViewPoint>, Boolean | ViewPoint.All, true | Preserve explicit `follow-viewpoints` and `focusable` for the native spatial window. With `focusable="false"` the Web controls are inert. The browser demonstrates attachment and positioning in 2D. |
