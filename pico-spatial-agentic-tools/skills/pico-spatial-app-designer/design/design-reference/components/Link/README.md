# Link

A text-style button: transparent container, `interaction` blue text, radius 4.

## Sizes
- Regular: min height 24, horizontal padding 4, `bodyMedium` (14/18, 500). Default.
- Max: min height 32, padding 6, `bodyLarge` (16/20, 500).
- With a trailing icon the end padding is 2 (Regular) or 3 (Max); the SDK sample uses a 16dp icon.

## States
- Disabled alpha 0.3. Hover is the native spatial hover effect on a PICO device (gaze or ray), not a color; the web build draws the non-spatial fallback, 12% white. Pressed draws `lightenPressed` (12% white) under the content.

## When to use
- **Use for:** a low-emphasis action or navigation that sits beside body text: Learn more, Terms, See all.
- **Don't use for:** the main action of a window (use `Button`), a destructive action, or anything that must be found at a glance.
- **Alternatives:** `Button` Min or Small for a bounded control, `ListItem` with a trailing arrow for a navigation row.
- **Do:** make the link text describe the destination ("Privacy policy", not "Click here").
- **Don't:** underline it (the blue is the cue) or set long sentences as a link.

## Web API

| Preview | SDK |
| --- | --- |
| `slot="content"`, usually `sui-text` | `content` in a BoxScope. Children share a Box. Text inherits the size tier and foreground. |
| `slot="trailing-icon"` | Optional `trailingIcon`. Place an Icon in this slot to use the icon-specific end padding. |
| `size="Regular"` or `Max`, `disabled` | `size` and `enabled = !disabled`. |
| `container-color`, `content-color` | `colors`, transparent fill and theme interaction color by default. |
| `corner-radius`, `shape-polygon`, `content-padding` | `shape` and `contentPadding`. Numeric padding applies to every edge. |
| `semantic-label` | `semanticsContent` on spatial devices. |
| `href` or a page handler for `click-action` | Navigate or invoke the caller's `onClick`. A named handler can be identified with `action`. |

The [preview](preview.html) shows both sizes, a trailing icon and a disabled action. Walking guide, print studio and listening room pair transparent Links with scene-specific foregrounds. Each action opens its own detail.
