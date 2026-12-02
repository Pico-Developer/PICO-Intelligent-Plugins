# StereoImage

| SDK parameter | Type | Default | Purpose and Web source |
| --- | --- | --- | --- |
| `assetUri` or `bitmap` | String or ImageBitmap | Required by overload | Resolve `src` to the original packed texture. |
| `textureLayout` | TextureLayout | Required | `texture-layout` is None, SideBySide or TopAndBottom. |
| `modifier` | Modifier | Modifier | The SDK measures the incoming minimum width and height. Supply both bounds or a width and aspect ratio. |
| `deviceCrop` | DeviceCrop? | Overloads without crop use null | Native device crop; the flat preview displays the first eye. |

[Open the preview](preview.html). Supply a local image with `src` and declare its `texture-layout`. The native texture layout is required. Both calibration textures contain slightly different horizontal positions for the two eyes.

| Texture layout | Source | Browser view |
| --- | --- | --- |
| None | One image shared by both eyes | Whole image |
| SideBySide | Left and right eyes beside each other | Left half |
| TopAndBottom | Left eye above right eye | Top half |

The darkroom example adapts the artwork and the parent background. Preserve the entire source for native playback. Set the image bounds through the ordinary layout rules. Device crop, stereoscopic depth and per-eye output require native verification.

Both calibration targets have a 192×112 single-eye frame. Restore the 240×140 view with `Modifier.width(240.dp).aspectRatio(12f / 7f)`. The browser draws the first eye into the declared bounds. Width alone in an unconstrained column gives the SDK layout zero height. Map each `semantic-label` to `Modifier.semantics { contentDescription = … }`. For `calibration-pair` package `alignment-grid.png` as a SideBySide asset. For `darkroom-pair` package `amber-grid.png` as TopAndBottom.
