# Chip

A compact label for a short tag or a property of an item. This reference page focuses on the basic SDK `Chip`, with a Small/Regular size comparison and one leading-icon example.

## Sizes
- Small: min height 32, radius 16 (`radiusLarge`), `labelMedium` (12/16, 600), padding 16 (12 with a leading icon), gap 2.
- Regular: min height 40, radius 38, `labelLarge` (14/18, 600), padding 20 (16 with a leading icon), gap 4.
- Icons in the SDK samples are 12dp.

## Appearance
- Background `fillSecondary`, foreground `labelPrimary`.
- Disabled alpha 0.3.
- An optional leading or trailing icon belongs to the label; it is not a separate click target. A trailing icon does not automatically create a remove action.

## When to use
- **Use for:** short content tags or item properties, such as Landscape, Music or Travel. Keep tags near the content they describe.
- **Don't use for:** a primary action (use `Button`), an icon-only action (use `IconButton`), or a group of large selectable choices (use `Option`).
- **Do:** use meaningful labels, keep them short, and let the parent layout wrap or space adjacent chips.
- **Don't:** use size or variant names as application content, or imply selection/removal behavior for a read-only label.

## Basic usage and style adaptation

[Compare Small and Regular, one leading icon, and the two style examples](preview.html). The album label adapts the foreground and fill. The equipment label adds a slanted contour using the same percentage polygon as Button. Both are read-only.

| Web declaration | SDK parameter |
| --- | --- |
| Default slot, typically `<sui-text>` | `label` |
| `slot="leading-icon"`, `slot="trailing-icon"` | `leadingIcon`, `trailingIcon` |
| `size="small"` (default) or `regular` | `chipSize` |
| `container-color`, `content-color` | `colors.backgroundColor`, `colors.contentColor` |
| `content-gap` | `contentGap` between the label and icons |
| `content-padding`, `content-padding-start/end/top/bottom` | `contentPadding` in dp. Each explicit edge overrides the uniform value or the size/icon default. Start and end follow reading direction. |
| `corner-radius`, `shape-kind` or `shape-polygon` | `shape`. Choose one contour. See the [Button polygon mapping](../Button/README.md) and the [Chip restoration example](../../../../../spatial-design-to-app/app-reference/components/Chip/Examples.kt). |
| `disabled` | `enabled = false` |
| Omitted action or `action="openAlbum"` | `onClick = null` or the caller's callback |

For example, the page can bind a named action once:

```html
<sui-chip id="album-chip" action="openAlbum">
  <sui-text text="Open album"></sui-text>
</sui-chip>
<script>
  const albumChip = document.getElementById('album-chip');
  albumChip.addEventListener('click-action', openAlbum); // Page supplies openAlbum.
</script>
```

A disabled Chip suppresses activation. Native spatial hover, haptics and interactionSource belong to the SDK. Custom SDK chip heights and arbitrary paths beyond the shared shape formats require native code.
