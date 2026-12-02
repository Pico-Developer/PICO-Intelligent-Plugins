# Text

| SDK parameter | Type | Default | Purpose and Web source |
| --- | --- | --- | --- |
| `text` | String or AnnotatedString | Required | `text` supplies plain content. |
| `modifier`, `style` | Modifier, TextStyle | Modifier, LocalTextStyle.current | Width and other layout come from shared rules. `text-style` overrides inherited typography. |
| `color` | Color | Unspecified | `color` overrides the color supplied by the style or enclosing slot. |
| `fontSize`, `lineHeight`, `letterSpacing` | TextUnit | Unspecified | `font-size`, `line-height`, `letter-spacing` map preview pixels to sp. |
| `fontStyle`, `fontWeight`, `fontFamily`, `textDecoration` | Nullable FontStyle, FontWeight, FontFamily, TextDecoration | null | `font-style` (normal/italic), numeric `font-weight`, `font-family` (sans-serif/serif/monospace) and `text-decoration` (none/underline/line-through) override the selected style. |
| `textAlign`, `softWrap`, `overflow` | TextAlign, Boolean, TextOverflow | Unspecified, true, Clip | `text-align`, `soft-wrap`, `overflow`. For a single-line excerpt declare Ellipsis and one line. |
| `maxLines`, `minLines` | Int | Int.MAX_VALUE, 1 | `max-lines` and `min-lines` use the effective line height. |
| `autoSize`, `onTextLayout` | TextAutoSize?, ((TextLayoutResult) → Unit)? | null | Native sizing algorithm and layout observation. |
| `inlineContent` | Map<String, InlineTextContent> | emptyMap() on annotated overload | Native inline composables require the app's annotated string and map. |

Text content with editable typography, color, alignment, wrapping and line limits.

## Web API
- `<sui-text>`: `text`, `text-style`, `color`, `text-align`, `soft-wrap`, `min-lines`, `max-lines`, `overflow`.
- Font and layout overrides reset to the selected typography role.

## Examples

Standalone copy declares its role. Button text inherits its slot. For a reading title with a serif treatment, change the family while keeping the title metrics.

```html
<sui-text text="Choose an album" text-style="bodyMedium"></sui-text>
<sui-button><sui-text text="Save"></sui-text></sui-button>
<sui-text text="After the last train" text-style="titleMedium" font-family="serif"></sui-text>
```

If a Figma card heading specifies 18sp type, 26sp line height and weight 700, preserve those values on the heading itself:

```html
<sui-text text="Paper samples" text-style="titleMedium"
  font-size="18" line-height="26" font-weight="700"></sui-text>
```

Preview accepts the generic families `sans-serif`, `serif` and `monospace`. When substituting one for a named brand font, document the substitution and preserve the requested family, weight and font asset requirement in the native handoff.

[Open the preview](preview.html). Basic usage inherits the slot's text style and color. Night reading uses a serif title and a separate multiline body role, with explicit warm foregrounds. The enclosing Column owns the dark background and padding.

Native auto-sizing, annotated inline content and text layout callbacks require SDK code. Browser line breaking and font metrics may differ.

`text-style` supplies the SDK style. When omitted, inherit the enclosing slot’s style. `min-lines` and `max-lines` use the effective line height. The preview supports Clip, Visible and end Ellipsis. Other native overflow modes require native verification.
