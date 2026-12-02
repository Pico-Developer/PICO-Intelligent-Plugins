# Sheet

[Open the preview](preview.html). Each example starts open in an independent inline display. After dismissing one, use its Reopen button. In an app these surfaces are modal.

## Basic usage

- Sheet: choose Reading, Cinema or Relax. Done commits the draft; the leading close discards it.

## Style adaptation

- Print proof: paper-colored root, ink-colored body and vermilion approval action at bottom-end.
- Trail map: the Sheet root paints the contours image behind its title, body and action.

## HeadImageSheet

The exhibition guide uses a 180dp cyanotype in the header image slot above a mist-green surface. Set the surface tint on the sheet, the ink-green text colors on the title and body, and the dark slate fill on the tour button. The image close uses a light glyph on a translucent dark fill.

## Parameters and slots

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

[Shared surface rules](../../surface-styling.md)
