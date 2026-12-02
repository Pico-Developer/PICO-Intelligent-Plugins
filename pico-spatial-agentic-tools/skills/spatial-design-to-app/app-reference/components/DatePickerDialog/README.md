# DatePickerDialog

Wrap the dialog in caller-owned visibility state. Map `dismiss-request` to `onDismissRequest`. Both `dismiss-on-click-outside` and `dismiss-on-escape` default to false; map the latter to `dismissOnBackPress`. A request lets the caller decide whether to close.

| Web | SDK |
| --- | --- |
| `slot="title"`, `slot="content"` | Optional title and required content lambdas |
| `slot="negative-button"`, `slot="positive-button"` | Optional negativeButton and positiveButton lambdas. Button actions cancel or save the draft. |
| `corner-radius` | Window cornerRadius, default theme RadiusLarge |
| `surface-tint` | Apply background(color, shape) to the dialog content root |
| `surface-image` | Clip the root to the window shape, then paint the supplied local image with Crop and sizeToIntrinsics = false. Map contain to Fit and image opacity to painter alpha. |
| `follow-viewpoints` | Set of ViewPoint, default ViewPoint.All. Following occurs in a native Volume. |

[Examples.kt](Examples.kt) shows the default, tinted birthday and illustrated departure dialogs. Open with the saved date. Only the positive button commits a new value. Prepare departure-map.svg using the [resource loading guidance](../../common/resource-loading.md).
