---
name: checkbox
description: Apply PICO SpatialUI Checkbox and TriStateCheckbox design guidelines when choosing, styling, implementing, or reviewing checkboxes, including sizes, selection states, labels, and parent-child selection.
---

# Checkbox

Checkbox is a selection control that represents checked and unchecked states. It can be used for individual confirmations or presented in groups of options that can be selected simultaneously. When it controls a group of child options, a partially selected state can indicate that the child options have different selection states.

## Sizes

Two sizes are available: Regular and Small. Both have a 32dp interaction target, with glyph sizes of 18dp and 14dp, respectively.

## Styles

These are the default colors. For a custom style, follow [default and custom colors](../../README.md#default-and-custom-colors).

- Unchecked: a ring with a 1.5dp stroke in `labelSecondary`. Checked: a circle filled with `labelPrimary`, containing a checkmark in `labelPrimaryLight`. Indeterminate (`TriStateCheckbox`): the same fill with a horizontal bar.
- When checked, the content fades and scales in using the `instant` spring animation; when unchecked, it immediately switches back to the unchecked style.
- Hover uses the native spatial hover effect on a PICO device (gaze or ray), rather than a color. The Web version uses the non-spatial fallback: an overlay of white at 12% opacity. When pressed, `lightenPressed` (white at 12% opacity) is drawn beneath the content.

## When to use

### Use for

- Multiple non-exclusive options.
- Individual settings.
- Editable checklists.
- A parent control that manages its child options together, such as a "Select all" control with an indeterminate state (`TriStateCheckbox`).

### Don't use for

A toggle that takes effect immediately (use `Switch`), or selecting one of several mutually exclusive options (use `Option`).

### Alternatives

`Switch`, `Option`; use `ToggleableChip` for tag-like multi-select.

### Recommended practices

Pair the checkbox with a text label that is also clickable; use the indeterminate state for partial selection.

## Web API

- `sui-checkbox` uses `checked` for a Boolean selection. `sui-tri-state-checkbox` uses `state="off|on|indeterminate"`.
- Both support `content-size="regular|small"` (default Regular), `disabled`, `background-color`, `content-color` and `border-color`. Place a visible label in a sibling `sui-text`. Supply its accessible name via `semantic-label`.
- Events: `checked-change` (`detail.checked`, `detail.state`).

Use `background-color` for the selected or indeterminate disc, `content-color` for its checkmark or horizontal bar, and `border-color` for the unchecked ring. Choose them together against the actual page background. Keep the ring and selected symbol visible, and preserve the distinction between unchecked, checked, indeterminate and disabled states.

In the [album sample](preview.html#captions), `checked` supplies the initial selection and `action="setIncludeCaptions"` identifies the page callback. The page passes `event.detail.checked` to that function to update the export summary. The [checkmark comparison](preview.html#checkmark-colors) keeps the same green disc and varies only `content-color`.

## Preview and shared rules

[Checkbox](preview.html#checkbox) compares sizes and Boolean states, then uses warm colors for independent photo-album options. [TriStateCheckbox](preview.html#tri-state-checkbox) shows a teal audio-export panel with a select-all control. The SDK displays the supplied state and calls the owner’s onClick handler on activation. The page derives its state from Vocals and Drums. A mixed parent selects all tracks on activation. Clicking the label and clicking the circle each toggle once.

See [general rules](../../general-rules.md), [local icons](../../assets/icons/README.md), and [browser/native limitations](../../runtime/README.md#browsernative-differences).

The audio-export preview binds the parent’s `checked-change` event to the page function named by `action="toggleAllTracks"`. Its `aria-controls="vocals drums"` identifies the two track checkboxes. Derive the parent state from their selected count. Activating an all-selected parent clears its children; activating an empty or mixed parent selects them all.
