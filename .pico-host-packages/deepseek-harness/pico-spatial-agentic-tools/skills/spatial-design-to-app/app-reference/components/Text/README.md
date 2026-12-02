# Text — App restoration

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

Preview component: `sui-text`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `text`, `modifier`, `color`, `autoSize`, `fontSize`, `fontStyle`, `fontWeight`, `fontFamily`, `letterSpacing`, `textDecoration`, `textAlign`, `lineHeight`, `overflow`, `softWrap`, `maxLines`, `minLines`, `onTextLayout`, `style`, `inlineContent`.

## Design to native mapping

| Design decision        | Native implementation                                   |
| ---------------------- | ------------------------------------------------------- |
| `content / text`       | text                                                    |
| `textStyle.typography` | PicoTheme.typography.<exact token>                      |
| `textStyle.color`      | PicoTheme.colorScheme.<role> or named app color         |
| `textStyle.overrides`  | only corresponding fontWeight/fontSize/lineHeight/etc.  |
| `textBehavior`         | maxLines, softWrap, overflow; preserve omitted defaults |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

The Night reading preview declares `text-style` and `color` on each Text. Restore `reading-title` with `PicoTheme.typography.titleMedium` and `Color(0xFFFFDEAC)`. Its serif override maps to `fontFamily = FontFamily.Serif`. Inspect the enclosing Column when restoring the reading surface.

## Restoration notes and comments

The first example assumes explicit bodyMedium/labelSecondary. Use the second inside unchanged component slots. An explicitly designed surface title keeps its exact stronger token. Use ordinary body or label typography for other text.

`AcceptedReadingSurface` maps design tokens `title-medium` and `body-large-multiline` to `PicoTheme.typography.titleMedium` and `bodyLargeMultiline`, with named app colors supplied by the caller. It demonstrates an explicitly established content background, not a default fill for every page or grouping wrapper. Select the actual design's tokens instead of copying arbitrary font sizes/line heights. Use `WeightOverride` only for a supported source exception. See [Text and colors](../../common/text-and-colors.md#from-design-values-to-component-calls) for color ownership and window-material boundaries.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

`text-style` supplies the SDK style. When omitted, inherit the enclosing slot’s style. `min-lines` and `max-lines` use the effective line height. The preview supports Clip, Visible and end Ellipsis. Other native overflow modes require native verification.
