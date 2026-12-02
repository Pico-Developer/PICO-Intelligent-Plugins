# Toolbar

A window-attached operation area for the current content, selection, page task or ongoing session. Its content groups actions for that task.

## When to use

- **Use for:** browsing/viewing, editing, media playback, selection/batch actions and page-wide apply/save/reset. A window-based 3D task can use it for manipulation modes and parameters.
- **Don't use for:** switching app destinations or sections (use `TabBar` or `SideNavigation`), the window's own title actions (use `TitleBar`), a menu of commands (use `Menu`).
- **Alternatives:** `TitleBar` for window-level actions, `Menu` for overflow.
- **Do:** compose the actual task controls: text buttons, icon actions and on/off controls. Place SegmentControl, query inputs and standalone status/context text in their owning page or contextual surface. Select controls by meaning; icon-only buttons are one option, not the Toolbar template.
- Keep field/item-specific operations beside their subject when moving them obscures their target. Keep parameters and search in the content region they affect.

## Standard usage

The [standard usage preview](preview.html#default-and-usage) compares single and dual segments with the default geometry.

### Task composition and scope

Explore makes the [task-tool decision](../../../layout-2d.md#task-tools-and-toolbar) before arranging the body. Plan implements its operations, target, host window, visibility, state retention and mode/selection changes. If a suitable opportunity was omitted, correct the design record rather than quietly adding a decorative bar.

| Example | Main content                                         | Optional supporting content | Behavior to preserve                                                                                                    |
| ------- | ---------------------------------------------------- | --------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| Meeting | Microphone state, session modes and related controls | End-session action          | Controls affect the current session; ending it removes its tools.                                                       |
| Music   | Previous, play/pause and next                        | Repeat, queue and favorite  | Media changes update both information and controls; retain playback across destinations only when the task requires it. |

Both groups contain task actions. Keep current-object information and status in the owning content region. Keep related operations together; split only at a functional or priority boundary. Supporting content may be absent. Previous/next commands can change current content. Put mutually exclusive view or mode selectors in the page or an appropriate contextual surface. Do not place SegmentControl inside Toolbar.

Toolbar may belong to a single page or only to a selection; it need not persist across the app. For a shared session, keep its state and composition outside page switching. Preserve a useful left sidebar or object list while Toolbar operates on its current selection. Avoid duplicate page controls and do not invent features to fill available space.

### Recommended appearance

Let familiar toolbar actions share the bar background. On a dark bar, use transparent buttons with readable light icons or text. A selected tool can have its own contrasting fill. Set the button colors explicitly when composing the bar. See the shared [button background guidance](../../general-rules.md#button-backgrounds-on-the-actual-surface).

Use ToggleIconButton for persistent on/off state. A favorite can switch from an outlined to a filled heart. An end-session action can use a red supporting container with a light icon. Preserve hover, pressed, focused and disabled feedback.

For ordinary Button and IconButton actions in the recommended light Web composition, set `container-color="transparent"` and `content-color="var(--label-primary)"` on each control. Let text and tintable icons inherit its content color. For stateful controls, also set `checked-container-color` and `checked-content-color`; setting only the ordinary colors does not configure the checked state. Use the component's supported color attributes rather than adding another background around each button.

Use short task verbs for text buttons when an icon alone would be ambiguous. Choose emphasis from the operation’s role and consequence; reserve strong fills for an intentional primary or consequential action. Keep selection/status text in the owning content region and keep action labels concise. Preserve built-in hover, pressed and disabled feedback.

### Menus and contextual content

Use Menu for an input-device choice or a short list of More commands. Anchor it to its actual trigger; show the selected choice and execute the chosen item before closing. Use SpatialPopup for contextual content such as a playback queue, with a visible current track and actionable rows. Queue selection can keep the popup open while updating playback.

Use the components' outside-click and Escape dismissal. Clicking the active trigger closes its surface; opening another surface closes the previous one. Synchronize trigger emphasis and expanded state with dismissal, and close owned surfaces when changing examples or ending their session. Keep anchored surfaces outside clipped/material window wrappers so they follow the trigger correctly.

### Web API

Use `<sui-toolbar segmented>` for both single- and two-segment layouts. The `segmented` attribute selects the configurable Toolbar. The supporting slot determines whether a second segment appears.

| Layout       | Web composition                                                                           |
| ------------ | ----------------------------------------------------------------------------------------- |
| One segment  | Put all actions in the default slot.                                                      |
| Two segments | Put main actions in the default slot and give the supporting content `slot="supporting"`. |

- `for` identifies the window the Toolbar attaches to. `offset-x` and `offset-y` are browser preview controls.
- `container-color` sets the main segment background color; `supporting-container-color` sets the supporting segment background color.
- `disable-material-background` turns off glass on the main segment. Explicit segment background colors still apply.
- `corner-radius` and `item-padding` set the shell radius and internal padding in px on the main segment. See the [native parameter mapping](../../../../../spatial-design-to-app/app-reference/components/Toolbar/README.md#design-to-native-mapping).

### Plan composition and attachment

Each segment has a minimum height of 64, radius 32, padding 8, item gap 4 and minimum width 72 by default. The system owns the 16 gap between segments. Width is limited to the screen minus 64. Choose relevant controls or use contextual groups when the actions would overflow.

The Toolbar center aligns with the host window's bottom edge in both layouts. Native `Toolbar` attaches automatically when composed under its WindowContainer. Keep a session-wide Toolbar outside page-switch composition.

In [native restoration](../../../../../spatial-design-to-app/app-reference/components/Toolbar/README.md), always pass `contentConfiguration` explicitly. Default slot content maps to `content`, and the supporting slot maps to `supportingContent` when present.

## Meeting controls

The [meeting example](preview.html#session-tools) groups session controls in the main segment. End session has its own error-colored supporting segment. Its 56dp Regular button fits the default 72dp segment with 8dp on either side. Leaving hides the toolbar and rejoining restores it.

## Music player colors

The [music player](preview.html#music-playback) uses the amber album cover as its palette. The warm white window holds an apricot playback segment (`#F3D2A5`) with dark brown icons (`#492F23`). The supporting segment (`#59382B`) holds repeat, queue and favorite. Their icons are white at rest and dark brown on apricot when selected. Set each segment’s `backgroundColor` in its own configuration and each button’s colors on the button. Both segments retain the default material, dimensions and spacing.

## Advanced customization

The [film review preview](preview.html#advanced) puts selectable clip cards in the main slot and timecode and playback controls in the supporting slot. Toolbar manages attachment and segment placement. The content inside each slot draws its own cut corners, outline and background. Both panels use the same shape and height.

The example applies zero padding, zero radius and disabled material explicitly to both segments. Each slot panel uses its own content padding and draws its 10px cut corners and 1px outline.

## SDK parameters

| SDK parameter | Type | Default | Web and restoration |
| --- | --- | --- | --- |
| `content` | Composable RowScope slot | Required | Main actions in the default slot or `slot="content"`. |
| `contentConfiguration`, `supportingConfiguration` (segmented overload) | ToolbarSegmentConfiguration | Respective ToolbarDefaults configurations | `segmented` selects this overload. Each segment defaults to material on, transparent background, 32dp radius, 8dp padding, 4dp item gap and 72dp minimum width. `item-gap`, `item-padding`, `corner-radius`, `segment-min-width` and `disable-material-background` configure the main segment. The supporting segment has its own defaults and reads the corresponding `supporting-` attributes. `container-color` and `supporting-container-color` set their respective backgrounds. |
| `supportingContent` (segmented overload) | Nullable composable RowScope slot | null | `slot="supporting-content"` or the existing `slot="supporting"` adds the second segment. |
| `followViewpoints`, `focusable` | Set<ViewPoint>, Boolean | ViewPoint.All, true | Preserve explicit `follow-viewpoints` and `focusable` for the native spatial window. With `focusable="false"` the Web controls are inert. The browser demonstrates attachment and positioning in 2D. |
