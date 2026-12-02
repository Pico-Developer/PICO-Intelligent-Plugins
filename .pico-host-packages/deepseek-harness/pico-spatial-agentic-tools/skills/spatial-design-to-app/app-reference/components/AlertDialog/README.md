# AlertDialog — App restoration

Preview component: `sui-alert-dialog`, `sui-basic-alert-dialog`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `modifier`, `cornerRadius`, `properties`, `onDismissRequest`, `icon`, `title`, `content`, `buttons`, `orientation`, `padding`, `followViewpoints`, `dialogContent`.

## Design to native mapping

| Web declaration or behavior | SDK entry | Restoration |
| --- | --- | --- |
| `<sui-text slot="title" text="Trail saved">` | `title = { Text("Trail saved") }` | The child supplies the title content. A custom layout assigned to this slot is restored inside the same lambda. |
| `<sui-icon slot="icon" …>` | `icon = { Icon(…) }` | Restore the supplied artwork and explicit size. |
| `<div slot="content">…</div>` or children with no slot | `content = { … }` | Restore the body text and layout here. |
| `<div slot="buttons">…</div>` | `buttons = { Row(…) { … } }` or `Column` | Preserve the supplied group's direction, alignment, widths, and gaps. |
| `orientation="vertical"` | `orientation = Orientation.Vertical` | Changes panel width and icon/title arrangement. |
| `hidden`, added or removed by page logic | Caller visibility state and `if (showDialog)` | Show or remove the dialog based on that state. |
| A button's `click-action` handler closes the dialog | That Button's `onClick` callback | Perform the accepted action and update visibility state. |
| `dismiss-on-click-outside` / `dismiss-on-escape` with a `dismiss-request` handler | `DialogProperties` and `onDismissRequest` | Outside click and Web Escape correspond to the configured native outside-click and system Back triggers. |
| `<sui-basic-alert-dialog>…</sui-basic-alert-dialog>` | `BasicAlertDialog(dialogContent = { … })` | Restore all supplied children as a caller-owned layout. |

`title="Trail saved"` is a plain-text shorthand for the title slot. Restore it as
`title = { Text("Trail saved") }`. Use an explicit `slot="title"` child when authoring
title content or a custom title layout. The native type is `@Composable (() -> Unit)?`.

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

Confirm/cancel update actual app state. Native slots own their default styling. Do not wrap with another TitleBar or material shell unless it is accepted custom content.

## Caller-owned action layouts

The [Designer guide](../../../../pico-spatial-app-designer/design/design-reference/components/AlertDialog/README.md) shows three standard action layouts. [Examples.kt](Examples.kt) also shows a single end-aligned action for the styled dialogs.

| Case                         | Kotlin example          | Layout                                                            |
| ---------------------------- | ----------------------- | ----------------------------------------------------------------- |
| Single action at the end     | `SingleActionAtEnd`     | Full-width Row with `Alignment.End`; intrinsic button width       |
| Single full-width action     | `FullWidthAction`       | Button with `Modifier.fillMaxWidth()`                             |
| Equal-width decision row     | `EqualWidthDecisionRow` | Full-width Row, `spacedBy(8.dp)`, each Button `weight(1f)`        |
| Stacked full-width decisions | `StackedDecisions`      | Full-width Column, `spacedBy(8.dp)`, each Button `fillMaxWidth()` |

Bind each supplied button's `onClick` to its design action. If that action closes the dialog, update the state that controls composition. Omit `properties` and `onDismissRequest` when neither system Back nor outside clicks are meant to dismiss the dialog. The SDK disables both triggers by default.

`AlertDialogWithSystemDismissal` shows how to pass the design's Back and outside-click settings to `DialogProperties`. Both enabled triggers call the same `onDismissRequest`. The example sets the caller's visibility state to `false` in that callback. Supply the authored title, content, and buttons through their slots. See [Examples.kt](Examples.kt).

`Confirm` demonstrates supplying a complete group through `buttons = { EqualWidthDecisionRow(...) }`. These are explicit example choices, not layouts selected by AlertDialog or by counting buttons. Restore the actual group's Preview layout; preserve custom widths and gaps when the design chooses them. Two bare Button calls become centered children of the dialog's outer Column, not an equal-width row.

AlertDialog already adds 24dp before a supplied buttons group. The group owns the space between buttons; do not duplicate the dialog's spacing. `orientation = Orientation.Vertical` changes dialog width and the icon/title arrangement; use an explicit Column when the design also requires vertically stacked buttons.

AlertDialog does not resize the supplied icon. Restore an accepted icon size with `Modifier.size(...)`; the SDK sample uses 28dp, while Icon's fallback for artwork without an intrinsic size is 24dp. The Web `icon-size` is a size on the supplied icon, not a native AlertDialog argument. Use the delivered painter/resource and retain its actual artwork.

Plain Text in the title slot inherits `headlineLarge`/`fillPrimary`; content inherits `labelSecondary`, while its typography remains caller-owned. Buttons provide their own text style and foreground. Keep that inheritance when no override is declared; the examples explicitly choose `bodyMediumMultiline` for the body.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

## Advanced surface styling

Apply the [shared Modifier mappings](../../../../pico-spatial-app-designer/design/design-reference/modifiers.md)
through `AlertDialog(modifier = …)` on the root content Column. Use the dialog's
`cornerRadius` for the decoration shape. Keep the default dimensions when the design omits
size overrides.

[Examples.kt](Examples.kt) illustrates two modifier chains:

- `GradientConfirmation` applies a vertical gradient to the panel.
- `ArtworkConfirmation` clips a cropped artwork painter to the panel, applies alpha to the
  image, and draws a 1dp border along the panel shape.

Use the design's actual values and artwork in the app. The shared Modifier document above
defines drawing order. See [resource loading](../../common/resource-loading.md) for packaging
and loading the artwork as a painter.

## BasicAlertDialog

Use `BasicAlertDialog` when the caller owns the entire inner layout. `BasicPreviewDialog`
in [Examples.kt](Examples.kt) places a preview beside a column with its own heading, body, and action.
