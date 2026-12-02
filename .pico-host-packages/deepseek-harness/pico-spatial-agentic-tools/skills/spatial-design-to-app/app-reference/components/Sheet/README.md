# Sheet restoration

Use the three public components from `com.pico.spatial.ui.design.windows`. Read the tag first to choose the native component, then restore its assigned slots. [Examples.kt](Examples.kt) includes all four preview instances.

| Web declaration | SDK mapping and default |
| --- | --- |
| `slot="title"`, `slot="content"`, `slot="bottom"` | Sheet and HeadImageSheet accept required `content` and optional `title` and `bottom`. Bottom follows the body. Its slotted layout owns button alignment. |
| `slot="leading-action"`, `slot="trailing-action"` | Ordinary Sheet title bar. Leading defaults to a Small close button, trailing to null. A custom leading action replaces the close button. `closable="false"` omits the default (`leadingAction = null`). |
| `slot="header-image"`, `slot="close-icon"` | HeadImageSheet requires `headerImage`. Its Regular close button overlays the image at top-start, inset 16dp. Supplying `closeIcon` replaces that button. Title is start-aligned below the image. |
| `slot="sheet-content"` | BasicSheet accepts the complete caller-owned `sheetContent`. Declare dimensions and padding on that layout. |
| `content-padding`, `padding-start/end/top/bottom`, `content-space` | Ordinary and image variants: `contentPadding: PaddingValues` and `contentSpace: Dp`. Defaults are 32dp for each edge and 32dp between direct body children, including the bottom slot. With any title-bar content, effective body top padding is zero. A caller-owned nested Column has its own gap. |
| `corner-radius` | Window `cornerRadius`, theme RadiusExtraLarge (20dp). All three use Thick material. |
| `width`, `surface-tint` | Sheet and HeadImageSheet: decorate the whole content root using `modifier`. Keep the desired width explicit with a custom modifier (ordinary default 480dp, bounded to 360–600dp). Preserve the window radius on the background. |
| `surface-image`, `surface-image-fit`, `surface-image-opacity` | On the Sheet content root, clip to the window radius, paint the tint, then `paint(painter, sizeToIntrinsics = false, contentScale = ContentScale.Crop, alpha = …)`. The art covers padding and does not reserve header space. |
| `dismiss-request`, `hidden` | Caller handles `onDismissRequest` and owns conditional composition. Optional for Sheet and HeadImageSheet, required for BasicSheet. Default close requests dismissal; the page decides what to discard or commit. |
| `dismiss-on-click-outside`, `dismiss-on-escape` | `DialogProperties.dismissOnClickOutside` and `dismissOnBackPress`, both false by default. |
| `follow-viewpoints` | Native `Set<ViewPoint>`, default `ViewPoint.All`. Browser retains the declaration; Volume applies the following behavior. |

## Reading the examples

- **Mode selection** keeps a saved and draft mode. Opening copies the saved mode; selecting a row edits the draft. Done commits and closes. The close request discards the draft. Read the bottom Row for its full width and end alignment.
- **Exhibition guide**: restore the actual image resource with `Image`, full width, the declared height and `ContentScale.Crop`. Map the mist-green root tint to the HeadImageSheet modifier and preserve its 480dp width. Read the title, body and button colors from their respective slots. The image close belongs to `closeIcon`.
- **Print proof** puts width and background on the Sheet modifier. Its 24dp content space separates the body from the action; the two lines inside the body have an independent 8dp gap.
- `preview-inline` only arranges the gallery. In the app, show the native modal through caller state. A bottom slot alone does not imply a pinned footer.

[Surface decoration](../../common/surface-styling.md) · [State and actions](../../common/state-and-actions.md) · [Resource loading](../../common/resource-loading.md)
