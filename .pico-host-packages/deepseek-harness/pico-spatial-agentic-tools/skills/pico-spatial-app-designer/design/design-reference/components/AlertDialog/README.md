# AlertDialog

A modal window for a decision. `Thick` material from the system; radius 20 (`radiusExtraLarge`).

## Layout

- Default panel widths are 480dp for horizontal and 360dp for vertical. Height follows the content, with a 184dp default minimum and a maximum of the window height minus 64dp. Default padding is 32dp. For custom sizing, use `surface-width` or `surface-max-height` on the panel.
- Head: icon and title. Horizontal: a row with 12 gap and 8 vertical padding; vertical: a centered column. Title `headlineLarge` (24/30, 700) in `fillPrimary`.
- Missing icon/title regions occupy no space. Without an icon, the horizontal title aligns with the content's start edge. The caller owns the icon size: the `icon` shorthand uses the shared 24px fallback, or an explicit `icon-size`; an `icon` slot can supply its own sized `sui-icon`. The SDK decision example's 28dp icon is a recommended example choice, not an AlertDialog default.
- Content: 8 vertical padding, `labelSecondary`. The caller chooses its typography; the examples explicitly use `bodyMediumMultiline` (14/22).
- Buttons come 24 below the content. The supplied composition owns direction, alignment, width distribution and inter-button spacing. Direct buttons retain intrinsic widths and stack at the horizontal center, as children of the native outer Column do; they are not automatically an equal-width row.
- It is modal and, by default, not dismissed by outside tap or Back.

## When to use

- **Use for:** a decision the wearer must make before continuing, or an irreversible action to confirm.
- **Don't use for:** feedback that needs no answer (use `Snackbar`), a form or long content (use `Sheet`), a hint (use `Coachmark`), a list of commands (use `Menu`).
- **Alternatives:** `Sheet`, `Snackbar`, `Menu`.
- **Do:** name the action in the buttons (Delete, not OK); at most two buttons, primary on the right; say what cannot be undone.
- **Don't:** stack dialogs or ask for something the screen could undo.

## Web API

| SDK parameter | Web interface | Default |
| --- | --- | --- |
| `cornerRadius` | JS `cornerRadius` sets the panel's corner radius in preview px, corresponding to SDK dp. | 20 |
| `icon` | `slot="icon"`. Set the icon name, size and tint on the supplied `sui-icon`. | Empty |
| `title` | A direct child with `slot="title"`, containing Text or a custom layout. | Empty |
| `content` | `slot="content"` or unassigned children. This includes plain text. | Empty |
| `buttons` | `slot="buttons"` | Empty |
| `orientation` | JS `orientation` or the `orientation` attribute accepts `horizontal` or `vertical`. | `horizontal` |
| `padding` | JS `padding` accepts a number or an object with `top`, `end`, `bottom` and `start`. In HTML, use `padding` and optional `padding-top`, `padding-end`, `padding-bottom`, `padding-start` overrides. All apply to the whole dialog panel. | 32 on each side |
| `followViewpoints` | JS `followViewpoints` is a set of `Front`, `Right`, `Back` and `Left`. In HTML use `follow-viewpoints="all"` or a comma-separated list. An empty set represents no followed viewpoints. These are handoff values for the native Volume behavior. | All |

Dimensions are in preview px, corresponding to SDK dp. The inner body retains its default 8px vertical padding. The `hidden` attribute controls preview visibility. The shorthand attributes `icon`, `icon-size`, `title` and `message` remain available for existing HTML.

For a title, write `<sui-text slot="title" text="Trail saved"></sui-text>`. A direct child
such as `<div slot="title">…</div>` can supply a custom title layout. Both map to the SDK's
`title = { … }` composable slot. The `title="Trail saved"` attribute supplies a plain-text
title through a shorthand.

The [Advanced examples](preview.html#warm-style) put both body lines in one vertical flex container with `slot="content"`, which maps to a Compose `Column` inside `content`. See the [button content slot example](../../../counterexamples.md#ce-015-button-label-hidden-in-a-shorthand).

## Caller-owned action layouts

The [basic examples](preview.html#horizontal) use the standard AlertDialog slots and panel styling. Each example supplies its own layout for the 48dp Regular buttons. [Horizontal](preview.html#horizontal) places the icon beside the title. [Vertical](preview.html#vertical) places the icon above it. Choose the orientation and button layout based on the task, available space, and label lengths.

| Orientation | Case | Explicit Web layout | Consider for |
| --- | --- | --- | --- |
| Horizontal | Single full-width action | Button with `width:100%` | A prominent sole next step |
| Horizontal | Equal-width decision row | Full-width flex row with `gap:8px` and `flex:1;min-width:0` on each button | Two short decisions with enough horizontal space |
| Vertical | Stacked full-width decisions | Full-width flex column with `gap:8px` and `width:100%` on each button | A narrow action area or longer labels |

The dialog supplies 24px of space before the button group. Preserve the group's ID, `buttons` slot, alignment, button widths, and spacing during handoff. See the [native mappings and Kotlin examples](../../../../../spatial-design-to-app/app-reference/components/AlertDialog/README.md).

Text without an explicit override inherits the title slot's `headlineLarge`/`fillPrimary`, the content slot's `labelSecondary`, or its containing Button's typography/foreground. Set `text-style` or `color` only when the design chooses an override; independent Text keeps its existing defaults.

## BasicAlertDialog

`BasicAlertDialog` provides the modal window and material. Use it when the caller needs to lay out the entire panel, including the header, body, padding, and actions. For custom content within the standard layout, use the `AlertDialog` content slot.

## Plan dialog actions and dismissal

Preserve this family's native title hierarchy and the chosen caller-owned decision layout. Bottom Cancel/Delete or Cancel/Apply is a valid pair of decisions. The Sheet guidance about duplicate exits does not require removing a decision button or adding another TitleBar/close to these dialogs.

The horizontal and vertical examples are visible when the preview loads. A closing action such as **Continue** sets `hidden` and reveals a button to show the example again. An enabled outside click or Escape emits the preview's `dismiss-request` event. The task determines whether draft changes are discarded, applied or retained. See [native usage examples](../../../../../spatial-design-to-app/app-reference/components/AlertDialog/README.md#caller-owned-action-layouts) for system Back and outside clicks. In DatePickerDialog, keep negative/positive actions in their own slots and show the committed date outside the picker.

## Preview and shared rules

[Open this family’s preview](preview.html). See [general rules](../../general-rules.md), [local icons](../../assets/icons/README.md), and [browser/native limitations](../../runtime/README.md#browsernative-differences).

## Advanced style adaptation

[Advanced](preview.html#warm-style) shows how to adapt a standard AlertDialog to two
visual styles. Both examples use `surface-*` attributes to style the panel and keep the
standard slots and dimensions:

- **Warm calendar** pairs a cream-to-amber gradient with a terracotta action.
- **Lakeside trail guide** pairs a full-panel SVG with a deep-teal action and a 1dp border that follows the rounded corners.

Both examples align the action to the bottom right of the panel.

`sui-alert-dialog` supports [shared Modifier rules](../../modifiers.md) for width, maximum
height, tint or gradient, background image, and border. They apply to the panel over the
existing glass. See the [native entry and examples](../../../../../spatial-design-to-app/app-reference/components/AlertDialog/README.md#advanced-surface-styling).
