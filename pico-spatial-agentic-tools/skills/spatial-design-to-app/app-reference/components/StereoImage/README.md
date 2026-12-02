# StereoImage — App restoration

| SDK parameter | Type | Default | Purpose and Web source |
| --- | --- | --- | --- |
| `assetUri` or `bitmap` | String or ImageBitmap | Required by overload | Resolve `src` to the original packed texture. |
| `textureLayout` | TextureLayout | Required | `texture-layout` is None, SideBySide or TopAndBottom. |
| `modifier` | Modifier | Modifier | The SDK measures the incoming minimum width and height. Supply both bounds or a width and aspect ratio. |
| `deviceCrop` | DeviceCrop? | Overloads without crop use null | Native device crop; the flat preview displays the first eye. |

Preview component: `sui-stereo-image`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `assetUri`, `textureLayout`, `deviceCrop`, `modifier`, `bitmap`.

## Design to native mapping

| Design decision  | Native implementation                                    |
| ---------------- | -------------------------------------------------------- |
| `asset / layout` | assetUri / TextureLayout                                 |
| `size / fit`     | accepted Modifier and supported deviceCrop configuration |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

Native API is in design.stereoImage, not directly design. Keep the actual stereo source and texture layout, not a flat placeholder.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

## Calibration preview

Read `src` and `texture-layout` together. Package the original PNG and pass its asset URI or decoded bitmap with the matching TextureLayout. For the 240dp examples the single-eye aspect ratio is 192:112, giving a height of 140dp. The browser canvas shows one eye. DeviceCrop is a native option and must come from a device design requirement.

Both calibration targets have a 192×112 single-eye frame. Restore the 240×140 view with `Modifier.width(240.dp).aspectRatio(12f / 7f)`. The browser draws the first eye into the declared bounds. Width alone in an unconstrained column gives the SDK layout zero height. Map each `semantic-label` to `Modifier.semantics { contentDescription = … }`. For `calibration-pair` package `alignment-grid.png` as a SideBySide asset. For `darkroom-pair` package `amber-grid.png` as TopAndBottom.
