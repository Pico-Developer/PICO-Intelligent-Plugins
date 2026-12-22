# General design rules

These rules and recommendations apply to this Design-to-App Plan without changing SDK defaults. Mandatory background restrictions are stated below; recommended values remain optional. Record actual customizations on their owning elements in Preview.

## Content ownership and expression

Use the page responsibilities and content relationships established in Explore when writing copy and composing components. Apply the following rules while building the page.

### Place content with the subject it explains

Decide what a piece of content describes before choosing its location. Its placement should make that relationship clear.

| Content purpose                                            | Placement                                                                                                   |
| ---------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Identify or explain the current page or content scope      | Keep it in the owning page header, using the applicable TitleBar composition; a text title is optional.     |
| Name or explain a specific section                         | Place it with that section and the content it introduces.                                                   |
| Describe an object's properties or status                  | Place it in that object's item or detail region, with the subject identifiable.                             |
| Explain an operation's conditions or how to perform it     | Keep it near the relevant operation or target.                                                              |
| Explain an empty/error state or report an operation result | Show it in the affected content region or the appropriate feedback surface when that state or event occurs. |

For example, a browse page can begin with local categories and search in its header, followed by application collections. It does not need an application-name heading or a separate introductory body row. A detail page can instead use its object name and useful introduction in the header. See [TitleBar composition](components/TitleBar/README.md#page-compositions) for page ownership and supported arrangements.

A section heading must introduce an actual section. "Recommended apps" above a recommendation collection is valid. "No saved apps yet" belongs in the collection's empty state, and "Drag the model to see its back" belongs near the model interaction. These are not window subtitles. Omit the subtitle when the window needs no further explanation; keep an existing subtitle with its title when adding search.

### Merge repetition that adds no information

Do not repeat the same title in TitleBar and immediately below it. Also check structural duplication: a fixed application header followed by the current page's title, introduction and actions can create competing header layers even when their words differ. Avoid successive labels that restate the same object, selection or purpose in different words. A second region showing the same information needs a distinct contribution, such as additional detail, useful actions or context needed to understand it independently.

For example, a calendar highlights day 12 while its detail stacks "Selected date · 12", "October 12" and "Today's agenda". Use one detail title, "October 12 · Agenda", and begin the body with the agenda. Keep the date needed to identify the detail independently; remove the redundant selection explanation and synonymous headings.

List summaries and full details may coexist. Section headings, useful summaries, intentionally persistent navigation and object identification in a separate detail surface remain valid. Judge the information and role of each occurrence, rather than deleting every repeated word.

### Give copy a concrete purpose

Use copy to identify an object, explain a group, communicate a state, guide an operation or present requested business information. Do not invent slogans, welcome messages or generic descriptions merely to fill space. For example, omit an unsolicited "Make management more efficient" line when it conveys no specific information.

Make vague information meaningful instead of automatically deleting it. A status such as "Normal" needs an identifiable subject; place it with that subject or clarify what is normal. Keep design rationale, component names and implementation notes out of the product UI unless they are part of the requested product content.

For user-supplied copy, first correct placement or clarify meaning before considering removal. Preserve explicitly requested brand expression.

### Prioritize the current task

Give the current activity and its main controls the clearest reading priority. Keep supporting
metrics, upcoming steps and history subordinate through placement, whitespace, typography and
semantic color. Check their combined density at the intended window size; individually readable
cards can still compete when every region has a prominent heading, badge or accent. Summarize or
disclose occasional details when appropriate, preserving required information and access. For a
training panel, keep the current movement and training controls easy to find while heart rate,
progress and the timeline remain available without all receiving equal emphasis.

## Navigation and attached tools

Explore owns [navigation structure](../layout-2d.md#4-navigation-and-content-switching) and [task-tool selection](../layout-2d.md#task-tools-and-toolbar). Plan implements those decisions and the controls inside them. If an appropriate opportunity was missed or the structure needs to change, update the Explore record before continuing. Use these compositions without turning them into mandatory page templates:

| Page/task                                              | Consider                                      | Concrete composition                                                                                                                                                                                                                                                                                     |
| ------------------------------------------------------ | --------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Music app with Discover, Playlists and Library         | TabBar for app destinations                   | Icon + label for each destination; selection changes the page. Playback tools remain available through a Toolbar if playback spans those pages.                                                                                                                                                          |
| Store with Browse and My account                       | One TabBar with different destination layouts | Browse contains horizontal categories and a grid; My account contains a left sidebar and right page. Local switches affect only their own region.                                                                                                                                                        |
| Photo viewer with repeated zoom, rotate and comparison | Toolbar attached to the viewer window         | Main group: previous, next, rotate. Optional supporting group: compare or info. It stays available while inspecting the image.                                                                                                                                                                           |
| Editing or selection task                              | Toolbar with mixed content                    | Combine mode controls, relevant parameters, text commands and concise context such as selection count. Update content with the task; supporting content is optional.                                                                                                                                     |
| Library with many destinations and groups              | Full-height SideNavigation                    | Icon + label items on the left; a separate TitleBar above the right page. Global search lives in the sidebar; simple current-page search in that page's title region. Multiple query conditions can form a content-top query region; see [search placement](../layout-2d.md#search-and-query-placement). |
| A Wi-Fi settings row                                   | ListItem with trailing Switch                 | The action belongs beside that setting; it does not require a Toolbar.                                                                                                                                                                                                                                   |
| List/grid views of the same collection                 | SegmentControl                                | Switch the presentation of one collection; do not add another app-level navigation bar for this.                                                                                                                                                                                                         |

Preserve useful left/right layouts within a TabBar destination. Navigation and tools can coexist at different scopes; do not repeat the same destinations or operations in multiple places. The [TabBar](components/TabBar/README.md) and [Toolbar](components/Toolbar/README.md) guides describe task suitability and provide component composition previews. [SideNavigation](components/SideNavigation/README.md) supplies the sidebar composition details. Task-content suggestions do not replace the SDK's component sizing, spacing and composition rules.

TabBar and Toolbar are window fittings on native. Use the library elements in Web; do not replace them with a decorative capsule made from ordinary layout. Native attachment belongs to the WindowContainer. Web coordinates and offsets are preview geometry, not new native positioning parameters.

## Operation placement

- Put a back or close IconButton at the leading/top-left position of a task surface that has a title bar. Use back for returning within a flow and close for leaving the surface; specify which action it performs.
- Prefer the title bar's trailing region for a few page-level commands, such as creating or adding the objects managed by that page, as well as familiar auxiliary actions such as help or more. Use a text Button when the command needs a label. Give icon-only actions accessible names.
- Put form submissions in the form/task's action region, usually at the bottom right. Text length alone does not move a page command out of TitleBar; preserve its scope and accommodate its label. When Explore chose Toolbar for page-wide pending edits, preserve its Save/Apply/Discard group instead of duplicating it in the page. A short but consequential action such as Install can still belong in a local action region; text length alone does not decide priority.
- A Sheet already provides a title region and default leading close. Use those slots. A Subwindow accepts caller-composed content. Prefer TitleBar for a standard header. Compose a custom title region in the content slot when the design needs its own arrangement. A BasicSheet supplies only the surface, so its caller supplies the header and exit.
- Preserve AlertDialog's chosen caller-owned action layout and DatePickerDialog's native decision slots. Cancel/Delete or Cancel/Apply expresses a decision and can remain in the bottom row; do not force an extra title-bar close into every dialog family.

### Choose sizes for an operation group

Choose one application-wide tier for ordinary text Buttons. Prefer Regular (48 dp high) across pages, item actions, and temporary surfaces. Use the whole tier for height, typography, icon size, padding and shape, including when the button color varies. Use a different tier when a compact region or an independent larger action has a concrete need. Width can follow the label.

Choose a size tier for a group before configuring its controls. Peer actions in that group, including mixed Button, IconButton and ToggleIconButton instances, should have coordinated heights and icon sizes. Repeated items use the same sizing for equivalent actions. Different regions can use different tiers; physical placement on one row does not make unrelated controls one group. Label lengths can produce different widths. Express priority through supported visual treatments rather than arbitrarily enlarging one peer action.

| Tier    | Design recommendation                                                                                                                       |
| ------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Regular | Start here for ordinary operation groups without a compact-layout requirement.                                                              |
| Small   | Consider for tools or items with a compact-layout need. Follow the containing component's guidance, such as Small icon actions in TitleBar. |
| Min     | Use for a deliberately compact local action when recognition and operation remain clear, not merely because a component defaults to Min.    |
| Max     | Consider for an independent action region needing a larger presentation, not automatically for every primary action.                        |

These are design recommendations, not SDK default changes. Button defaults to Regular (minimum 81×48); IconButton to Regular (56×48); ToggleIconButton to Min (38×32). A layout/group does not propagate size: explicitly set the chosen tier on **each** control in a coordinated group. In particular, omitting size on both IconButton and ToggleIconButton produces different sizes. Use each family's corresponding icon-size guidance; an independent Icon's 24dp default does not automatically match its button.

### Button rows and compact regions

When there is room, align a single action or a group to the right, with a visible gap between buttons. In a narrow content region, let its primary button fill that region. For multiple buttons in a narrow region, choose equal widths or a vertical arrangement according to priority and label lengths; avoid overflowing or truncating a label.

```html
<!-- Wide content: the parent owns alignment and the 8px gap. -->
<div style="display:flex;justify-content:flex-end;gap:8px">
  <sui-button><sui-icon slot="leading-icon" name="ic_check" size="18"></sui-icon><sui-text text="Save"></sui-text></sui-button>
</div>
<!-- Compact content: one primary action fills its region. -->
<div style="width:280px;max-width:100%">
  <sui-button style="display:flex;width:100%"><sui-text text="Continue"></sui-text></sui-button>
</div>
```

### Avoid duplicate exits

This is a local composition rule, not an extra pre-design checklist. If the Sheet's top-left close and a bottom Cancel both discard the same changes and exit, use one exit. Keep Save at the bottom for submission. Decide whether an unsaved-change prompt is needed from the task. Keep two actions when they genuinely perform different operations.

## Backgrounds and colors

Use [CE-001: Background and content surface counterexamples](../counterexamples.md#ce-001-nested-application-backgrounds) for redundant layers, missing item surfaces, and missing backgrounds in a transparent Volume. Backgrounds help users recognize and read content units. Preserve user-supplied or explicitly accepted designs in their corresponding regions and apply the guidance below to newly authored surfaces.

For an application Preview, use the runtime's [Preview window helpers](runtime/README.md#application-preview-windows): `sui-preview-stage` supplies the browser backdrop and `sui-planar-window` supplies the main window material and radius. Pass the chosen window dimensions through page CSS; the shell has no fixed size or content padding. Avoid adding another page-authored background to reproduce that window material. An explicitly transparent window uses `background="transparent"`. These helpers do not replace the meaningful content backgrounds described below or alter Sheet/Subwindow materials.

When the design calls for a custom main-window background or material, compose it together with the applicable TabBar, Sheet, Dialog and Subwindow surfaces. Compare each rendered surface with the main window visible in the same scene. Tint, opacity and material strength can vary with the surface's role while keeping the backgrounds visually coherent.

An `AttachmentPanel` starts transparent. Follow the established app or scene style when choosing a background for its content root. Regular glass is a reference option for bounded information or controls when the existing style does not establish a background. A short label can stay transparent if it is readable against the scene. Keep the backing local to the panel and check foreground contrast and control states in context. See [AttachmentPanel](components/AttachmentPanel/README.md#transparent-default-and-recommended-background).

There are three separate things to draw:

1. **Window material:** the system surface behind the page, Sheet, dialog or toolbar. The browser's translucent fill is an approximation of that surface.
2. **Control surfaces:** ListItem, Button, TextField, selected navigation and other components already draw their own fill. Prefer their supported color parameters for a deliberate override.
3. **Application content:** photos, artwork and charts may need their own colors. Ordinary content-region backgrounds follow the rules below.

A decorative illustration or patterned background can be a reusable image asset. Keep it separate from ordinary content fills and system window material: save the artwork, then record where and how it is displayed. Do not flatten text, controls or interaction into a background image. See [application visual assets](runtime/README.md#application-visual-assets) for the file/Preview handoff and a book-cover example.

For a new or restyled planar window, declare the main-background owner before adding page fills.
Keep layout-only page organizers transparent across destinations; use the
[main-window guidance](surface-styling.md#main-window-declare-background-ownership) for shell settings and handoff.

For a supplied visual style, an app-owned surface root may carry its declared tint, border or
image over retained glass; see [surface styling](surface-styling.md). This is intentional surface
decoration with a native content-root mapping, not a second simulated glass layer. Other pages,
bodies and layout-only grouping containers remain transparent by default over an existing background that supports readability. Organize standalone statistics, explanations, previews and operation regions through spacing, alignment, headings and typographic hierarchy. For Volume content facing the environment directly, follow [Backgrounds for Volume 2D content](#backgrounds-for-volume-2d-content). Recommend a local background for repeated subregions such as calendar date cells, repeated cards and product-list items to clarify each item's extent and content ownership. Keep their enclosing layout transparent. Standard controls retain their built-in surfaces and states. Preserve backgrounds explicitly required by the user or established in an accepted design source; the agent's own draft or handoff does not establish an exception. Do not add a background merely because a region is described as independent, important or a focal area. Do not nest redundant application-authored backgrounds or use an image to bypass these rules.

For example, a calendar designed with individually filled date cells:

```text
Window: system-provided background
└── Calendar layout: transparent; arranges the cells
    ├── Date cell: base background
    ├── Date cell: base background
    └── Selected date: explicit selected-state background
```

Here the date cells are repeated subregions and their organizer is transparent. Simple text lists can remain transparent when spacing and alignment already distinguish their items. A layout-only Row, Column or wrapper remains transparent. For example, a Sheet → transparent form layout → TextField preserves the field's built-in surface without an extra filled form wrapper.

Use text emphasis deliberately: distinguish headings, body text and supporting explanations through typography, and avoid making ordinary text uniformly bold.

Do not add application-authored borders, outlines or strokes unless the user's supplied design
materials explicitly require them for the corresponding element. A meaningful group, selected
state, visual priority or high-contrast mode alone does not justify adding an outline. The agent's
own draft or handoff is not a supplied design requirement. For a required surface-root border,
follow [surface styling](surface-styling.md) and preserve its source-defined scope.

By default, express selection and emphasis through a supported fill or background highlight,
text/icon contrast, typography or a clear state marker. Use spacing and alignment to distinguish
groups, respecting the background rules above. In high-contrast mode, improve foreground/background
and control contrast while keeping states recognizable and the task hierarchy intact; do not add
outlines or increase border weight as the default treatment. Retain standard components' built-in
borders, error outlines and focus indicators without layering extra application-authored outlines
over them.

Do not simulate a native material with extra app-painted blur, borders or shadows on top of the native component. Do not give a transparent structural node a radius that is later interpreted as a new filled surface.

Choose the semantic role from [color-roles.json](color-roles.json), then use its mapped value from [tokens.json](tokens.json). Describe system colors by role/token name and reference the corresponding CSS variable in Web; do not hard-code copies of system HEX values in page styles. Use `labelPrimary` for normal foreground, supporting roles for secondary text, `labelPrimaryLight` on the appropriate dark control fill, and semantic error/alert/success colors for those meanings. Photos and charts do not need to be forced into control colors. Define separately named application colors for deliberate brand or content accents; do not globally redefine the system roles to color one region.

For a whole page or panel, choose its main surface and material in the context of the scene,
then coordinate its text, controls, interaction states and related dialogs. The direction should
be visible in the main interface. If only the controls carry a paper theme and the dominant gray
glass surface clashes with the paper scene, the panel still needs adaptation. System glass can
work when its tint and material fit the surrounding content. Keep a local change within its
requested scope.

Use the requested or established visual direction, or one grounded in the task. System roles
and component defaults are appropriate for a requested system look or a task with few style
cues. Record the source and scope of custom brand colors. Category colors belong to the items
they identify. An established scene style can guide a panel within that scene.
Follow [CE-005](../counterexamples.md#ce-005-unrequested-theme-replacement).

### Backgrounds for Volume 2D content

In Plan, give grouped explanations, lists and controls in a Volume a readable background. Use the
background already provided by the selected host when it supports the content. When ordinary 2D
content sits directly in a transparent Volume, design a background for the whole composition or the
content group. Use a system window material for a shared window background, or draw a color, image
or supported material on the application-owned content root at the intended scope. Carry the chosen
coverage and appearance into Preview and handoff. Layout-only descendants can stay transparent.

For an [AttachmentPanel](components/AttachmentPanel/README.md#transparent-default-and-recommended-background),
explicitly choose its background and use the documented content-root styling for any customization.
A [Subwindow](components/Subwindow/README.md) provides Regular glass and
supports a custom tint, border or image on its content root.

Keep short labels or other deliberately transparent content readable against the intended scene.
Make that choice explicit in the design. Treat the faint `sui-volume` fill as a Preview boundary aid.
See the [missing Volume background counterexample](../counterexamples.md#ce-001-nested-application-backgrounds).

### Button backgrounds on the actual surface

When styling an action, use a transparent background if its label, icon and position make it recognizable. Use a fill that clearly contrasts with the surrounding surface when the button needs a visible boundary or when its selected state or priority needs emphasis. Check the text and icon against the surface immediately behind them, including imagery or translucent material.

Keep the hit target and focus, hover and press feedback with either treatment. For toggles, compare the enabled off, enabled on and disabled states together. An outlined heart changing to a filled heart can convey selection on a transparent button.

### Icon color in a concrete component

An independent Icon uses the system primary foreground by default. The `tint` parameter selects a
specific color.

For single-color action icons in Button, IconButton, ToggleButton and ToggleIconButton, use the
control's supported icon parameter or slot so the icon inherits its content color. Set the
control's `content-color` when its foreground needs to change. The default dark Button gives both
the label and icon a white foreground and fades both when disabled. Give an individual Icon a
`tint` when it intentionally differs. See [Icon](components/Icon/README.md) for runnable examples.

Use a tintable Icon or inline SVG with `currentColor` for custom SVG artwork that needs to inherit
the control's foreground. An SVG loaded through `<img>` resolves its color within the image.
For a custom HTML button, let its label and single-color icon use the same button foreground.

The role descriptions explain when to choose each existing role; the role-to-token mapping and values are unchanged. Use the selected component's supported color parameters for explicit overrides. [Vibrant](vibrant.md) explains the scene-dependent native effect and preview differences.

## Spacing and alignment

Group strongly related content with smaller gaps, keep peer items consistently spaced, and use larger gaps to distinguish modules. Prefer spacing and headings over a divider between every group. Read the existing gap/padding token usage when choosing application-owned layout values; preserve documented component spacing. Judge the rendered grouping as well as the token values: headings should belong to their content, related information should remain connected, and accumulated insets should not make groups loose while crowding their neighbors.

- The parent layout owns the gap between siblings. Each component owns the padding inside its surface. For independent ListItems, use a parent gap of 8 and explicitly set each item's recommended internal padding to 16 on all four sides. The reference default end padding is 4; it remains 4 when not overridden.
- Below a normal page TitleBar, the recommended content padding is start/end/bottom 32 and top 0. Keep the 96-high TitleBar separate; adding another top 32 would double the intended separation. The first body child must not add that top gap back through margin, padding or a Spacer; preserve internal padding owned by a card/control. This is a page recommendation, not a blanket override for all controls or Sheet variants.
- In a sidebar/page composition, do not pad the entire root row. SideNavigation owns its horizontal 24; the right TitleBar owns its horizontal 24 and title inset; the right body owns its content padding. See the explicit [SideNavigation example](components/SideNavigation/preview.html).
- Use the reference 8/12/16 gap tokens and 8/16/24/32 inset tokens. Component-specific values and explicit recommendations, such as the SideNavigation item gap, remain as documented by that component.
- Align visible icon/text edges, including internal insets. Aligning only the outer boxes can leave the content misaligned. Preserve consistent widths and gutters in repeated groups.
- When a list or grid has column headings, align each heading with the actual text or icon below it. Share column widths and gaps between the header and rows, accounting for item padding. For example, if filenames start 16 inside each row, the Name heading must account for that inset too. Preserve this alignment when resizing; this does not require adding headings to every grid.
- In a calendar, centered weekdays and left-aligned date numbers inside padded cells do not share a content anchor merely because both rows have seven columns. Choose corresponding anchors and record them; see [CE-003](../counterexamples.md#ce-003-mismatched-column-anchors). Different content may use different justified alignment.
- A block spanning multiple grid rows has height `n × rowHeight + (n − 1) × gap`. Include the intervening gaps when aligning it to neighboring blocks.
- Keep fixed controls reachable and scroll long content deliberately. A narrower preview must not silently crop action labels or the only exit; choose a documented width, reflow or scrolling behavior.

### Body and bottom actions

Keep a deliberate gap between body content and its action buttons. Window-edge padding and the content-to-action gap are separate distances. When the body and actions share one content container, apply the window inset once:

```text
TitleBar
Content container: start/end/bottom 32, top 0
├── Body content
├── Gap chosen for the content/action relationship
└── Right-aligned button group
```

Do not add the same window inset again inside the action group. A separate bottom action region is useful when actions stay fixed while the body scrolls; it shares the body's horizontal alignment and owns the bottom window inset. Keep content-to-action separation in that arrangement too. Do not apply this page convention over the defaults of every Sheet or dialog.

## Nested corners

Do not nest redundant application-authored backgrounds. A declared surface-root tint may sit behind its meaningful content surfaces and controls. A cropped image or a standard control can still sit within a local content surface; preserve its intended shape and the control defaults. Where image and enclosing contours visually correspond, account for the inset when choosing the crop radius. A radius is not permission to add another background.

## Typography, controls and state

Use `<sui-text>` for application headings, descriptions, labels and readouts, including text inside custom cards. Choose an SDK `text-style` for standalone text; update the element’s `text` value when a readout changes. For caller-supplied text in a Button or ListItem slot, omit typography and color attributes to inherit the slot defaults, including interaction-state colors. Use dedicated string parameters such as Snackbar’s `message` or `description` where the component renders its own text. Reference-page navigation and example captions outside the application design may use HTML headings and paragraphs.

An explicit Figma style or user specification takes precedence for the affected text. Apply a matching SDK role when one exists. Express any specified differences through Text attributes such as `font-size`, `line-height`, `font-weight`, `letter-spacing`, `font-family` and `color`; keep the remaining role or slot properties inherited. For a specific brand font, record the source family, weight and required asset for restoration, and identify any Preview fallback. See the [supported families and examples](components/Text/README.md#examples).

The original component type roles stay in [tokens](tokens.json). Inherit standard component typography and color. Existing user/reference-backed exceptions must identify their source; the documented composition exceptions are the optional TitleBar primary-title weight and the short SideNavigation identity subtitle. These exceptions do not authorize changes to other subtitle, search or action styles. The recommended page TitleBar primary title uses weight 700 rather than the reference titleLarge 600; apply the weight to that title only. Page TitleBar subtitles stay at bodyMedium; the optional short SideNavigation identity subtitle uses the documented labelMedium composition. Actions and search text retain their own styles. Choose Body for descriptions and reading text, appropriate supporting styles for timestamps/counts, and title styles for actual headings. Use existing multiline variants for continuous paragraphs where available. Do not promote ordinary supporting information into a display heading or shrink a real component title to satisfy a separate body-size limit.

Use Button for actions, not as a wrapper around a complex content tile. Use the appropriate layout and interactive component when the target includes an image, several text lines or several independent controls. A custom interactive target's visible shape, clip, hover and click region should agree. Do not stack another hover effect on a built-in control that already has one.

### Hover for click targets

Every enabled click, selection or toggle target must have perceptible hover feedback. Use a component's existing feedback where provided; for custom regions use [spatialHoverEffect](runtime/README.md#spatialhovereffect) rather than writing another hover style. Hover and click apply to the same target and shape. Keep an ordinary read-only region free of feedback that suggests an action. Disabled targets must not show enabled hover feedback.

ListItem now includes whole-row hover in this Web bundle; do not add a separate helper call or outer hover wrapper. Button and other components with built-in feedback keep their existing treatment. Hover is a preview indication, not a reason to add arbitrary scale or Z offsets.

Record the hover requirement on the owning design node, together with its actual action. For a custom region, App restoration puts `.spatialHoverEffect()` on that component's Modifier, before its click/selection behavior. Built-in native components that already provide hover need no additional modifier. The Web helper's DOM argument is only an element reference; it is not a layout dimension, native argument or extra design node.

Show relevant selected, disabled, empty and long-content states. In a runnable design, navigation should change the shown page and task actions should have an observable result, not merely change their own highlight. Examples here demonstrate component behavior; application state and services still need the app implementation.

## Actual values in Preview

A recommendation becomes part of the design only when applied. Record the chosen value on the relevant component or layout rather than writing "use recommended/default style". For example:

| Design decision                  | Record                                                               |
| -------------------------------- | -------------------------------------------------------------------- |
| Recommended ListItem insets      | start 16, end 16, top 16, bottom 16; parent gap 8                    |
| Reference ListItem untouched     | omit padding overrides; referenced defaults apply                    |
| Recommended page title           | primary title weight 700; subtitle separately specified              |
| Recommended sidebar item         | min height 48; start 16; top/end/bottom 8; parent gap 4              |
| Toolbar with supporting controls | host window, task scope, main/supporting content and attachment kind |
| Chosen icon                      | stable catalog ID, resource path, size and default/explicit tint     |

The Web attribute names belong to this preview library; the native implementation uses the corresponding SDK arguments documented by the component.

## Custom color space

Select app-owned custom colors in Display-P3 during Plan. Define their names, channel values and alpha in the Preview source using `color(display-p3 r g b / a)` and apply them to their intended regions and states. Link to the Preview declarations when the handoff needs to identify a color. Continue using SDK semantic roles and inherited colors where the design does not customize them. Do not add a fill or tint merely because a custom color exists.
