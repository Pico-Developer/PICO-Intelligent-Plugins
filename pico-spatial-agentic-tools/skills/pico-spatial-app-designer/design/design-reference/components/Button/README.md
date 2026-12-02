# Button

Buttons communicate actions users can take. Use navigation components for switching between application destinations.

## Sizes (dp = px)

- Max: min 104x56, radius 32, text 20/26 Medium, padding 24.
- Regular: min 81x48, visible radius 24 at standard height (full pill), `titleMedium` (16/20, 600), padding 20. Default.
- Small: min 69x40, radius 20, `labelLarge` (14/18, 600), padding 16.
- Min: min 57x32, radius 16, `labelMedium` (12/16, 600), padding 12.
- With a leading or trailing icon the minimum width and padding grow: width 120/104/85/71 and padding 24/24/20/16 (Max/Regular/Small/Min), gap 8/4/4/2. The SDK samples size icons 22/18/16/14.

Regular is the SDK default (minimum 81×48) and the recommended application-wide tier for ordinary text Buttons. Follow the [shared size guidance](../../general-rules.md#choose-sizes-for-an-operation-group) when a region calls for a different tier. Set size explicitly on each grouped instance, including color variants. Follow the per-tier icon sizes above. The [composition example](preview.html#application-button-size) uses Regular across action rows and a narrow region, with widths determined by their labels and layout.

## Shape

Buttons use the rounded shape documented for their size tier. At the standard 48dp height, Regular has semicircular ends with a visible radius of 24dp. For a taller button that must keep a fixed 24dp radius, specify `corner-radius="24"`. Use `corner-radius` for an explicit Preview override and restore it through the native Button `shape` parameter. Native Button also accepts custom shapes. Prefer the default shape unless the accepted visual direction calls for an override. For a custom contour, record its geometry, scaling behavior and content clearance; distinguish cut corners from slanted sides. Extra borders and textures are separate appearance details, not implied by the contour. See the [shape examples](preview.html#shapes) for explicit example choices.

| Basic Button shape | Web declaration | Compose Button argument |
| --- | --- | --- |
| Size default | Omit shape attributes | Omit `shape` |
| Uniform corners | `corner-radius="8"` | `shape = RoundedCornerShape(8.dp)` |
| Square corners | `shape-kind="rectangle"` | `shape = RectangleShape` |
| Capsule on a wide button | `shape-kind="circle"` | `shape = CircleShape` |
| Four equally cut corners | `shape-kind="cut" corner-radius="8"` | `shape = CutCornerShape(8.dp)` (8dp by default) |

In the [slanted Save example](preview.html#slanted-save), `shape-polygon="6% 0%, 100% 0%, 94% 100%, 0% 100%"` declares the outer contour directly on the button: the top-left corner starts 6% in from the left and the bottom-right corner ends 6% in from the right. See `SlantedSave` and `SlantedContour` in the [Kotlin example](../../../../../spatial-design-to-app/app-reference/components/Button/Examples.kt). Use three or more ordered x/y percentage pairs (0–100%) around a simple polygon. Use this attribute alone for the outer shape. Scale x by the button width and y by its height, connect the vertices in order, and close the path. The [recording console](preview.html#advanced) reuses these vertices for a 2dp border. Its idle lavender turns mint while pressed and fades with the disabled button. See the [pressed outline mapping](../../modifiers.md#pressed-outline).

## States

- Disabled: whole control at alpha 0.3, not clickable.
- Hover is the native spatial hover effect on a PICO device (gaze or ray), not a color; the web build draws the non-spatial fallback, 12% white. Pressed draws `lightenPressed` (12% white) under the content.
- For custom shapes, inspect hover, pressed, keyboard focus and disabled appearances against the actual contour. Keep focus visible without an unrelated rectangular frame or clipped feedback. Web feedback illustrates the design; it does not specify native spatial effects.

## When to use

- **Use for:** the action the wearer takes in a window: Continue, Save, Delete, Join. Choose size for the operation group using the [size guidance](../../general-rules.md#choose-sizes-for-an-operation-group); a primary action need not be larger than its peers.
- **Don't use for:** switching a setting on or off (use `Switch`), toggling a pressed state (use `ToggleButton`), navigation inside text (use `Link`), an icon-only action (use `IconButton`).
- **Alternatives:** `Link` for a quiet text action, `IconButton` for an icon, `ToggleButton` for a persistent on/off, `Chip` for a filter or tag action.
- **Do:** keep labels to a verb or one noun, sentence case; give peer buttons in one operation group the same size tier; put the primary action on the right in a dialog.
- **Don't:** mix sizes arbitrarily within one operation group; put two primary buttons side by side; truncate a label (strings ship in 30+ locales and the button grows).

## Web API

- `<sui-button>` attributes: `size` (`max`, `regular`, `small`, `min`), `text`, `disabled`, `leading-icon`, `trailing-icon` (built-in icon name), `container-color`, `content-color`, `corner-radius` (dp). In new Previews put the label in the default slot as `<sui-text text="Save"></sui-text>`. Use `slot="leading-icon"` and `slot="trailing-icon"` for icons and set their size for the Button tier. The runtime also accepts older shorthand.
- `content-padding="8"` sets all four sides to 8dp. Use `padding-start`, `padding-end`, `padding-top` or `padding-bottom` for individual sides. Map to Button `contentPadding`.
- `gap="8"` on the Button gives its content row an 8dp gap. Set the gap between two Buttons on their parent. Omit both overrides for tier defaults.
- The recording example declares `action="openRecordingPanel"` and binds its `click-action` event to the page function of that name. Use an action name to identify the callback when handing off a button.
- Events (bubbling `CustomEvent`, payload in `detail`): `click-action`.

## Plan composition: emphasis and color pairing

A view typically contains one or two prominently emphasized buttons. Reserve primary emphasis for actions that guide the current task or represent a positive action; competing primary buttons increase cognitive load.

Use these theme pairings as starting recommendations:

| Role                       | Background     | Foreground                                             |
| -------------------------- | -------------- | ------------------------------------------------------ |
| Primary action             | `fillPrimary`  | `labelPrimaryLight`                                    |
| Negative or warning action | `error`        | `labelPrimaryLight`                                    |
| Transparent action         | Transparent    | `labelPrimary`, checked against the underlying surface |

Choose treatment by the action's need for a recognizable boundary and its relative emphasis in the current task:

- **Contrasting fill:** makes a button boundary visible or draws attention to a priority action. Avoid competing strong treatments across the composition.
- **Transparent:** appropriate when context, label or icon, and placement already make the action recognizable. Preserve the full hit target and supported interaction feedback.

These are composition choices using supported color options, not new API variants. Action names such as Add, Update or Details do not determine the treatment, and the presence of an icon does not require a background. Keep actions with the same role and emphasis consistent in comparable contexts. Within a group, coordinate size, shape, spacing and state feedback while allowing deliberate differences in emphasis. Colors may follow the theme, user direction and scoped design intent; no treatment requires a fixed hue or a black-and-white palette. Follow the shared [button background guidance](../../general-rules.md#button-backgrounds-on-the-actual-surface).

The [style examples](preview.html#background-adaptation) pair 8dp rounded buttons and slate fills in a photo editor with pale and transparent capsule buttons in a dark player. Each scene places its action row at the bottom end with the primary action last.

Choose `container-color` and `content-color` together. When changing the fill, recheck the label and icon against the actual rendered surface. Strong fills can need light or dark foregrounds depending on their color. For transparent controls, choose a foreground readable against the underlying surface instead of automatically retaining white text from a dark-button treatment. For translucent fills, inspect the composited result over the intended material. Text and icons normally share the Button's content color; use the [shared icon-color guidance](../../general-rules.md#icon-color-in-a-concrete-component) for deliberate exceptions.

Inspect default, hover, pressed, focused and disabled appearances using the component's supported states. Enabled actions remain readable and identifiable, and disabled actions retain the documented disabled treatment. A transparent base does not remove the interaction feedback or change the control's semantics.

## Plan composition: alignment and compact widths

1. When grouping multiple buttons, use a default gap of 8dp between buttons. In a horizontal arrangement, all buttons in the group must have the same height. In a vertical arrangement, all buttons in the group must have the same width.
2. When the parent container is narrow, a single primary button should usually fill the available width.
3. The [Preview](preview.html#button-group-layout) includes horizontal and vertical groups with explicit Regular sizing.
4. Multiple buttons in a narrow region may share width or stack according to priority and label length.
5. Do not truncate button labels.

The parent layout owns the group gap and width allocation. Follow the shared [button rows and compact regions](../../general-rules.md#button-rows-and-compact-regions) guidance for alignment.

Use a leading or trailing slotted Icon for a local icon that shares the Button's content color. An explicitly tinted slotted Icon may differ intentionally. Keep rich multi-line content and multiple independent actions out of a Button shell. See [operation placement](../../general-rules.md#operation-placement).

## Preview and shared rules

[Basic usage](preview.html#native) covers sizes, icons, disabled state and theme color roles. [Group layouts](preview.html#application-button-size) compare equal height, equal width and fill width. [Button shapes](preview.html#shapes) varies only the contour. [Style adaptation](preview.html#background-adaptation) combines shape and color; [advanced customization](preview.html#advanced) shows the recording button in enabled and disabled states. See [general rules](../../general-rules.md), [local icons](../../assets/icons/README.md), and [browser/native limitations](../../runtime/README.md#browsernative-differences).
