# Design counterexamples

Scan the index when composing or reviewing a design. Read the cases that match the current work and follow their linked guides for the general rules.

## Case index

| ID     | Case                                                                                         | Read when                                                                          |
| ------ | -------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| CE-001 | [Redundant backgrounds and missing content surfaces](#ce-001-nested-application-backgrounds) | Adding cards, grouping content or reviewing backgrounds for 2D content in a Volume |
| CE-002 | [Unsupported custom typography](#ce-002-unsupported-custom-typography)                       | Choosing fonts, text hierarchy or paragraph styles                                 |
| CE-003 | [Mismatched column anchors](#ce-003-mismatched-column-anchors)                               | Composing grids, calendars or column headings                                      |
| CE-004 | [Competing titles and redundant context](#ce-004-competing-titles-and-redundant-context)     | Assigning title, navigation and supporting-information roles                       |
| CE-005 | [Unrequested theme replacement](#ce-005-unrequested-theme-replacement)                       | Choosing application colors or extending an existing theme                         |
| CE-006 | [Preview icons without delivered files](#ce-006-preview-icons-without-delivered-files) | Handing off application icons or embedded artwork |
| CE-007 | [Full-width banner artwork confined to one column](#ce-007-full-width-banner-artwork-confined-to-one-column) | Composing a full-bleed image banner with overlaid text |
| CE-008 | [Overflow declared but content cannot scroll](#ce-008-overflow-declared-but-content-cannot-scroll) | Composing long content inside a fixed-height window |
| CE-009 | [Centered title container with start-aligned content](#ce-009-centered-title-container-with-start-aligned-content) | Centering a short TitleBar title with a decorative icon |
| CE-010 | [Redrawing controls before component selection](#ce-010-redrawing-controls-before-component-selection) | Choosing SUI components or custom HTML/CSS before composing Preview |
| CE-011 | [Panel controls without a complete task](#ce-011-panel-controls-without-a-complete-task) | Designing object details, task entries and panel lifecycles |
| CE-012 | [Persistent tools and duplicate workspace navigation](#ce-012-persistent-tools-and-duplicate-workspace-navigation) | Reviewing default window roles, competing regions and repeated navigation |
| CE-013 | [Repeated status and duplicate actions](#ce-013-repeated-status-and-duplicate-actions) | Composing repeated items and related surfaces that show the same information or operation |
| CE-014 | [Default action fill blends into its parent](#ce-014-default-action-fill-blends-into-its-parent) | Choosing action colors on a custom surface |
| CE-015 | [Button label hidden in a shorthand](#ce-015-button-label-hidden-in-a-shorthand) | Writing a Preview that exposes SDK content slots |
| CE-016 | [Slot layout hidden in a class](#ce-016-slot-layout-hidden-in-a-class) | Composing multiple children in a SUI content slot |

## Source conditions

Use the default correction unless a user-supplied or explicitly accepted design establishes an exception. Record its source and affected region in the design entry. An agent’s draft or first Preview needs explicit acceptance to qualify. Apply a later user correction to the region they specify.

## CE-001: Nested application backgrounds

Inspect painted surfaces in the rendered state, including gradients and pseudo-elements. System window material, artwork and built-in control states have distinct roles. Transparent layout nesting is fine.

| Visible mistake | Correction |
| --- | --- |
| The application root paints the main background; an inset, rounded page organizer paints another background around almost all the same content. | Keep the main background on its declared owner and make the page organizer transparent, retaining its spacing and useful local surfaces. Removing system glass alone leaves these two application fills nested. |
| Overview is transparent, but Details or Settings adds a filled whole-page wrapper merely because it is a different destination. | Share the main-background decision across destinations. Give an additional large surface a distinct content or action purpose before styling it; preserve explicit accepted design requirements. |
| A subscription section, its list and every item each have a filled background. | Let the section and list group content through spacing and headings. Keep the item surface that groups its content and actions. |
| Removing every fill leaves adjacent cards or calendar cells hard to distinguish. | Restore local surfaces where users need to recognize item boundaries. Simple lists can rely on spacing or separators. |
| Faint white rows disappear against a light window. | Use clear separators or a distinguishable fill with readable text. |
| Wall artwork shows through the title, steps and buttons in a transparent Volume. | Give the 2D group a shared backdrop, or use a window or content-root background when the model and UI share one. Check it against the same scene in Preview and carry the choice into handoff. |

Check relevant selected, expanded and error states. Keep controls live so their surfaces can be inspected. See [Backgrounds and colors](design-reference/general-rules.md#backgrounds-and-colors) and the [surface-hierarchy review](preview-review.md#surface-hierarchy-and-content-boundaries).

## CE-002: Unsupported custom typography

A reading page introduces a new font or sets body text to `17sp / 29sp` at weight 450 for an editorial look. Even with the platform font, that combination bypasses the existing type roles.

Choose the role by purpose. For a long paragraph, use an existing multiline variant such as `body-large-multiline` when appropriate. Let standard controls inherit their text styles. Use the same token in Preview and handoff, and scope any sourced override to the specified text and properties. See [Typography selection](design-reference/README.md#visual-foundations) and [Typography, controls and state](design-reference/general-rules.md#typography-controls-and-state).

## CE-003: Mismatched column anchors

A calendar has seven columns in both rows, yet centered weekdays sit to the right of the left-inset date numbers they identify. Different gaps shift the anchors further apart.

Share column widths and gaps. Give each weekday the same inset as its date numbers, or center both. Compare the rendered labels across populated rows, including both edge columns. Other cell content can use its own alignment. See [Layout and spacing](design-reference/general-rules.md).

## CE-004: Competing titles and redundant context

A network app repeats its name, global metrics and controls above every tab. The Proxies page then adds a second header before its node list.

Give the selected page ownership of its header. Proxies can show its scope and latency-test action in its TitleBar, with the group selector and node table below. In a sidebar layout, keep account identity with navigation. Search or a local switch may already identify a page. Keep genuine section headings, prominent reading titles and context needed to identify an independent detail window. See [TitleBar composition](design-reference/components/TitleBar/README.md#page-compositions), [content ownership](design-reference/general-rules.md#content-ownership-and-expression) and [Preview content review](preview-review.md#3-content-and-information-organization).

## CE-005: Unrequested theme replacement

A calendar uses blue for work events and orange for personal events, then applies those colors to every button, heading and selection state.

Keep event colors scoped to their categories. Use the calendar’s own theme for its controls and main surface. An event label describes the event category. Carry semantic color roles from Preview to native. Record the source, region and states for brand overrides and check custom foreground/background pairs in those states. Artwork, charts and 3D materials can retain their own colors. See [Backgrounds and colors](design-reference/general-rules.md#backgrounds-and-colors).

## CE-006: Preview icons without delivered files

A navigation icon renders from the Preview catalog, but the handoff contains only launcher layers and the name `ic_globe_orbits`. Builder needs the actual artwork.

Deliver the exact approved application icons, including inline SVG and hidden or changed-state variants, in the project's asset folder. Record each use and link the UI-icon and launcher directories from the design entry. Check that each use resolves to its file and flag any missing assets. Leave component-internal glyphs with the component. See [Asset delivery](../references/preview-region-handoff.md).

## CE-007: Full-width banner artwork confined to one column

A full-bleed banner places its image in the first of two grid columns. The image has `width:100%` and the text is absolutely positioned, leaving the second column empty.

Remove the unused column and let the image cover the banner bounds with text overlaid. Inspect the rendered edges before changing the artwork. Separate columns are appropriate for an intentional side-by-side composition. See [Space-allocation review](preview-review.md#main-workspace-and-supporting-content).

## CE-008: Overflow declared but content cannot scroll

A fixed-height window clips the last items even though its body declares `overflow:auto`. The body's direct parent, `.page`, is an unconstrained block, so the body grows with its contents.

For a flex layout, bound the visible page to the declared window height and give the body the remaining space. Preserve hidden-page states when applying the visible-page styles.

```css
.window { display: flex; flex-direction: column; overflow: hidden; } /* height set by the window design */
.page { display: flex; flex-direction: column; flex: 1; min-height: 0; }
.header { flex-shrink: 0; }
.body { flex: 1; min-height: 0; overflow-y: auto; }
```

Other bounded layouts can also scroll. Compare the start and end views of a long list. The header should stay visible and the final item should be reachable. See [Content reachability](preview-review.md#content-and-action-reachability).

## CE-009: Centered title container with start-aligned content

Two mistakes can leave a short title and decorative icon at the start of the bar:

- `alignment="center"` selects the normal title region. Use `alignment="center-in-bar"` for whole-bar centering.
- A `width:100%` flex row still places its children at the start. `align-items:center` centers them vertically. Size the icon/title group to its content, or explicitly center the children horizontally.

Keep the decorative icon in the title group and inspect the visible pair against the bar's centerline. Other compositions, such as search, may need the full width. See [TitleBar composition](design-reference/components/TitleBar/README.md#page-compositions) and [Alignment review](preview-review.md#corresponding-content-alignment).

## CE-010: Redrawing controls before component selection

A Preview draws buttons and inputs in generic HTML/CSS, then cites their appearance in the draft as the reason to keep them custom.

Read the candidate component README and Preview before fixing control details. Try suitable settings, slots or compositions. A custom row can keep its own layout and use a SUI action button. For a custom substitute, identify the specific missing capability or conflict with the source design. Inspect the actual controls in [Preview review](preview-review.md). See [SUI/custom composition](../SKILL.md#compose-preview-from-component-knowledge).

## CE-011: Panel controls without a complete task

A schedule-management calendar highlights a date and offers a separate “Schedule” button to reopen its panel, yet users have no path to create or edit events.

Let date selection open or reopen its schedule, put page-level creation in [TitleBar trailing actions](design-reference/components/TitleBar/README.md#when-to-use), and connect listed events to their detail/edit views. Follow those entries through the supplied designs. Functional notes can explain saving. Read-only products need no editing path, and an independently useful inspector can keep its visibility control. See [Task flow and state relationships](preview-review.md#6-task-flow-and-state-relationships).

## CE-012: Persistent tools and duplicate workspace navigation

A browser shows tabs, bookmarks, history and downloads alongside the page by default. Reading space shrinks, and the sidebar and body both switch the same workspace.

Give reading the main area, keep one workspace switcher and open occasional tools on demand. A current-workspace title can still orient users. Persistent panes make sense for simultaneous work: topology diagnosis may need both the topology and selected-node details. Verify that changing nodes updates the details and closing the companion preserves selection and view. See [Main workspace and supporting content](preview-review.md#main-workspace-and-supporting-content).

## CE-013: Repeated status and duplicate actions

Every empty calendar cell shows “Empty”, a gray dot and “No events”. An open day panel also repeats the visible month toolbar's “Today” action.

In a loaded month, keep empty dates selectable, highlight dates with events and put empty-day feedback in the selected day's details. Keep “Today” with month navigation while it remains available. Before removing a repeated label or action, check independent detail context, accessibility, loading/error feedback and access from views where the original action is unavailable. See [Repetition adds value](preview-review.md#repetition-adds-value) and [Content ownership](design-reference/general-rules.md#content-ownership-and-expression).

## CE-014: Default action fill blends into its parent

**Counterexample:** A dark result notice contains a Button with its default dark
fill. The white label remains readable, but the button surface blends into the
notice and its role as an action becomes less clear.

**Correction:** Choose the notice background and action colors together.
For example, use a light button surface and dark text to give the action a
clear boundary on a dark notice. Use the component's color parameters to
express the selected combination.

**Owning rule:** [Emphasis and control recognition](preview-review.md#emphasis-and-control-recognition).

## CE-015: Button label hidden in a shorthand

In an AlertDialog Preview, this supported Web shorthand displays the label but leaves the SDK Button content implicit:

```html
<sui-button slot="buttons" text="Done"></sui-button>
```

Expose the same structure as Compose `buttons = { Button(onClick = onDone) { Text("Done") } }`:

```html
<sui-button slot="buttons">
  <sui-text text="Done"></sui-text>
</sui-button>
```

The Button fills the dialog's named `buttons` slot. Its child Text fills the Button's default slot and inherits the button typography and color. See the [AlertDialog examples](design-reference/components/AlertDialog/preview.html) and [Button slots](design-reference/components/Button/README.md#web-api).

## CE-016: Slot layout hidden in a class

A wrapper such as `<div slot="content" class="inspection-content">` makes the reader look up a stylesheet to discover how its children are placed. For a caller-authored slot layout, put the direction, gap and any chosen alignment directly on the layout element:

```html
<div slot="content" style="display: flex; flex-direction: column; gap: 14px">
  <sui-text text="Inspect module"></sui-text>
  <sui-text text="Needs inspection"></sui-text>
</div>
```

The two children map to a Column with 14dp spacing. A single Text can fill the slot directly. When the slot already provides the intended layout, place its children directly in it. See the [AttachmentPanel guide](design-reference/components/AttachmentPanel/README.md#web-api-and-usage).

## Adding a case

Extend an existing case when the mistake and remedy match. Otherwise append a case with the next unused `CE-###` ID and add its index entry. Keep existing IDs and headings stable. Give one recognizable example, its correction and a relative link to the owning guide. Include a boundary, snippet or review check when it changes how the case is applied.
