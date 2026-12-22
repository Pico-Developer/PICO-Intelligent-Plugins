# Preview review

Review the current design against the original request, applicable constraints and accepted
sources. Cover the relevant 2D, 3D and mixed design materials, including artwork when it is part
of the delivery. Judge the visual quality, layout and consistency of the main interfaces in the
context of the user's task.

## Review sequence

For initial review, follow these steps in order. Use the detailed checks below as references within
these steps, not as a separate review sequence. Rechecks cover changes and their direct effects.

1. **Establish scope.** Read the request and handoff to identify the main pages, windows, dialogs
   and core tasks. Do not expand the scope with additional business branches or state scenarios.
2. **Judge the whole design.** Inspect complete views first. Assess task focus, content organization,
   composition, information density, visual hierarchy, text and image quality, and the intended
   product character before investigating local details or source.
3. **Check interface relationships and functional descriptions.** Check that product entries lead
   to the corresponding designed pages, menus and dialogs, with coherent content and styling.
   Use control notes and the handoff to understand intended behavior. Fixed samples and described
   business behavior are sufficient when the visual design is clear.
4. **Classify findings and conclude.** Use the applicable detailed checks to substantiate findings
   and apply the verdict boundary below. Lead the report with the overall design and core-task
   judgment, then distinguish required corrections, optional polish and implementation work.
   A line-by-line checklist transcript is not required.

## Verdict boundary

Report revision when a confirmed design defect materially affects the intended experience or
makes implementation ambiguous. If the available material reveals no such defect but a necessary
design judgment lacks evidence, report incomplete. Otherwise, report pass when the evidence
supports the design. Include confirmed defects and evidence gaps together with any verdict.
Record a limitation in simulated behavior for implementation when the materials show the
intended experience clearly. Apply the same boundary on initial review and recheck.

For a required correction, identify the concrete visual problem, core functional-description gap
or unresolved design decision and its effect on the overall design or core task. For example,
opening a different item's details warrants revision. Functional details already explained in
writing need no additional Preview views or executable logic when the core visual and interaction
design is clear. Exhaustive business boundaries and complete simulation logic are not acceptance
criteria. Keep minor polish separate from required corrections.

For example, a missing creation dialog or styling inconsistent with its main page warrants
revision. A Save button with a clear functional note does not require data persistence in Preview.
Do not request operation labs, business-branch views or executable business logic to establish
design completeness. Request another view only for a specific missing visual design judgment.

## Evidence and scope

Use the numbered checks in the six sections below to support the review sequence within the
agreed scope. Examples and counterexamples explain their conditions and boundaries; they
do not impose extra pages, components or features. Follow [review dispatch](preview-review-dispatch.md)
for initial review and scoped rechecks.

- For authored 2D pages and panels, inspect the supplied complete screenshots at the intended
  window size, including default and relevant open or expanded states. Check that each image
  matches the current design and depicts the state under review. Close-ups supplement the
  whole composition; include the main-window context when judging a dialog or Subwindow.
- For 3D design, inspect the supplied appearance images, asset previews, scene notes and
  diagrams. Judge the shape, materials, scale, placement, occlusion and composition they show.
  See [3D design guidance](design-reference/3d-preview.md#appearance-and-spatial-design-materials).
- For mixed design, compare the 2D and 3D evidence together, including panel ownership and
  placement in scene context. Use actual rendering for authored interface details and designated
  appearance references for visual targets that have yet to be built.
- Use relevant Preview source or design notes to clarify structure, control scope and intended
  state relationships. Source supports structural judgments; images establish rendered
  appearance. For suspected clipping, inspect sizing, scroll regions and detail entries before
  judging reachability. Record a missing view when the available material cannot resolve it.

Judge a sketch or diagram by the relationship or intent it expresses. Minor roughness can remain
when it neither obscures that intent nor risks misleading implementation. Mark unobservable claims
as unverified and explain their impact. File checks and design summaries establish only the facts
they directly support.

Read the [design counterexamples](counterexamples.md) index, source conditions and relevant cases.
Use case IDs when applicable. An agent-generated draft alone does not establish an accepted design
exception. For content ownership, repetition and copy purpose, use
[general rules](design-reference/general-rules.md#content-ownership-and-expression).

## 1. Overall visual style consistency

- **1.1 — User and source direction.** Judge from the rendered design whether it expresses the
  requested, established or task-derived direction in the affected area. System defaults suit a
  requested system look or a task with few visual cues.
- **1.2 — Shared 2D and 3D direction.** Compare pages, UI panels, 3D content, artwork and the
  surrounding scene against their shared direction and task. Check palette, shape language,
  material character and level of detail/stylization. Allow differences suited to purpose and
  medium. Use appearance references when final 3D content is unavailable and state that limit.
- **1.3 — Pages and secondary surfaces.** Compare the main interface with other pages and open
  dialogs, Sheets, Subwindows, forms and details. Check color roles, typography, icon language,
  controls, shape, spacing, materials and interaction feedback. Include surfaces using system
  defaults; identify concrete mismatches rather than requiring identical treatments everywhere.
- **1.4 — Customized backgrounds in context.** When a theme covers a whole page or panel, check its dominant surface even if it still uses default glass. Flag themed controls on a glass background that clashes with the intended scene. Inspect the main surface in the same rendered scene as each applicable TabBar, open Sheet,
  Dialog and Subwindow. Check effective tint, opacity, material strength and overlay influence.
  Identify differences unrelated to the surface's role. Recheck affected combinations when a
  shared background or related surface changes.
- **1.5 — Theme and state roles.** Check foreground/background pairs and selected, disabled and
  error colors across surfaces. Check the purpose of custom colors against the source design, scene or task;
  category colors or artwork do not authorize global recoloring. Apply
  [CE-005](counterexamples.md#ce-005-unrequested-theme-replacement) without treating every
  non-system color as invalid.

## 2. Page tasks and responsibilities

- **2.1 — Main task.** Identify each page's main task from the request and design context. Inspect
  the whole composition and whether its content and operations make that task clear.
- **2.2 — Destination coverage.** Inspect supplied complete views for every in-scope navigation
  destination. A default-page screenshot does not cover other destinations. Report missing views
  together, naming the design judgment each would support.
- **2.3 — Meaningful page content.** Each destination presents appropriate actual content, not
  merely a changed heading, generic placeholders or implementation promises. Shared layouts can
  remain when each destination has its own content and purpose. Judge empty states in context.
- **2.4 — Page responsibilities.** Check page structure, content and relationships against the
  requirements and Explore. Compare default and relevant expanded states: the current object,
  task and primary operation remain identifiable. Multiple feature regions with equal prominence
  need a clear task-based reason.
- **2.5 — Navigation and action duplication.** Compare apparently duplicated information,
  destinations and controls by their purpose, target and scope, consulting source or handoff when
  unclear. Equivalent controls need a distinct user benefit. A current-location title and a
  navigation entry can each serve a purpose; an always-available entry need not keep its contents
  always visible. Apply [CE-012](counterexamples.md#ce-012-persistent-tools-and-duplicate-workspace-navigation).

## 3. Content and information organization

### Content accuracy

- **3.1 — Matching information.** Titles, images, object information and status descriptions match
  the content currently displayed.
- **3.2 — Meaningful assets.** Icons and images convey the intended meaning in the supplied views.
  For missing or inconsistent assets, cite the view and, where useful, the source or author's
  [resource preflight](../references/complete-design.md#3-plan). Resource checks support only
  the reference-validation facts they actually establish.

**Problem:** A furniture detail view is required to show images, price, dimensions and color options, but contains only a name and introduction. Or the user selects the gray variant while the image and details still show the white variant.

**Acceptable:** The detail view shows images, price and color options, while dimensions can be expanded on demand. Information throughout the view refers to the same product and selected color.

### Content hierarchy

- **3.3 — Overview and detail.** Overviews, list summaries, object details and further settings
  have a clear hierarchy. Do not flatten them into peer sections merely because they share card
  styles or heading levels. Deeper information can appear through selection, a detail view or
  expansion, with its owning object still identifiable.
- **3.4 — Disclosure.** Confirmations, short tasks and temporary settings appear after the relevant
  action instead of remaining expanded by default. Content that must be viewed or operated on
  together may remain simultaneous with clear priority and ownership.

**Problem:** A spatial app store's browse page expands the full description, all screenshots, version history and permission details under every application. Summaries used for browsing and comparison are mixed with information intended for detailed inspection.

**Acceptable:** The app list retains icons, names, brief information and primary actions. Selecting an app opens its complete content in the appropriate detail dialog, supporting window or detail page, following Explore's design.

**Boundary:** A difference in content hierarchy does not automatically require hiding content. A file list and the selected file's preview, or image thumbnails and the main image, can jointly serve the current task. Not every page needs a detail dialog or supporting window.

### Content ownership

- **3.5 — Page header.** Page-level context belongs in the owning page header rather than an extra
  introductory body section. Compare the header and body across TabBar/SideNavigation destinations:
  header scope, local switching, search, state and actions belong to the selected page. Local
  navigation/search can express the scope without a text title. Follow
  [TitleBar ownership and composition](design-reference/components/TitleBar/README.md#page-compositions).
- **3.6 — Sections and objects.** Section headings and descriptions identify actual sections.
  Object properties, instructions, status and feedback appear in the relevant region with a clear
  subject and target. Apply [CE-004](counterexamples.md#ce-004-competing-titles-and-redundant-context),
  including differently worded redundant header layers; preserve legitimate section titles and
  explicit source-backed compositions.

**Problem:** Every TabBar destination retains an application-name header and global metrics, then
adds a page title, introduction and actions in the body. Or a right-hand page's TitleBar spans
both that page and its SideNavigation, obscuring their different responsibilities.

**Acceptable: collection browsing**

```plaintext
Above the window: TabBar for main destinations
Current page
├─ Header: local categories + search
└─ Body: collection sections containing repeated app cards
```

**Acceptable: account management destination**

```plaintext
Sidebar: account identity + navigation
Adjacent page
├─ TitleBar: App Management + applicable page state/actions
├─ Local content switch: Installed / Not Installed
└─ Application list
```

The sidebar selection changes the adjacent page header and body together. A page that needs an
introduction keeps it in its header; omit it when it adds no useful context. These are alternative
compositions, not mandatory regions or controls for every page.

**Boundary:** “This week's picks” should remain a body section heading when it introduces a group of recommended apps. “No favorites yet” belongs to the favorites region's empty state. “Drag the model to view the back” is an instruction for the model. Do not move all such content into TitleBar.

### Repetition adds value

- **3.7 — Equivalent content.** Inspect the whole page and relevant expanded states for equivalent
  wording, status signals and actions. Consider whether merging or removing duplicates preserves
  the information, context and access users need.
- **3.8 — Repeated collections.** Inspect the cumulative effect across the collection, even when
  each component is individually valid and the handoff explains it. Apply
  [CE-013](counterexamples.md#ce-013-repeated-status-and-duplicate-actions).
- **3.9 — Necessary titles.** Consider merging or removing headings as well as adjusting their
  typography and spacing. Preserve titles identifying independently readable details and supporting
  information serving a distinct purpose.

**Problem:** After selecting the 12th in a calendar and opening its detail dialog, the dialog displays:

```plaintext
Selected date · 12
October 12
Daily schedule
...specific events...
```

Three successive labels repeat the same date and the purpose of its details, creating unnecessary hierarchy.

**Acceptable:**

```plaintext
Detail dialog title: October 12 · Schedule
Body: show the specific events directly
```

**Boundary:** The date can remain visible in both the calendar and the detail dialog so the dialog has a clear subject. A product name in a list and its detail title, or a list summary and a full description, may each serve a necessary purpose. Repeated wording alone does not establish a problem.

### Content purpose

- **3.10 — Search scope.** Compare multiple SearchFields by the objects and results they affect
  and why users need them simultaneously. Placement, placeholder text or searchable attributes alone
  do not justify separate entries. Report overlapping entries serving the same task.
- **3.11 — Search context.** Check whether search serves a lookup task given the collection's size,
  expected growth and categories. Keep its entry available in empty-result views. Counts refer to
  the affected collection and distinguish matches, total items and displayed range where applicable.
  See [search placement](layout-2d.md#search-and-query-placement).
- **3.12 — Useful copy.** Copy identifies objects, explains groups, describes state, guides actions
  or presents domain information. Avoid automatically added slogans, welcomes or filler. Hints and
  status messages identify their subject; isolated labels such as "Normal" or "Completed" do not
  leave their meaning ambiguous.
- **3.13 — Product content.** Design explanations, component names and implementation notes stay
  out of the product interface unless they are content the user requested.

**Problem:** A settings page adds “Make management more efficient” above its settings without conveying useful information. A device page shows “Normal” without indicating whether it describes connectivity, operation or another state.

**Acceptable:** Omit filler that conveys no information. Place status in the corresponding device region and state its actual meaning, such as “Connected.”

**Boundary:** Unclear content may be fixed by moving or clarifying it rather than deleting it. For user-provided copy, first correct its placement while preserving its meaning; retain explicitly requested brand expression.

## 4. Layout and spatial allocation

### Main workspace and supporting content

- **4.1 — Primary working space.** Give primary regions space appropriate to their task and content
  volume. Navigation, summaries, details and tools do not materially interfere with reading,
  editing or operating the main content. Explain the affected region and task impact.
- **4.2 — Parallel regions.** Determine why distinct sections need to be expanded and what
  comparison or joint operation their parallel placement supports. Matching card styles or headings
  alone do not justify a multi-column workbench. Lists and details or simultaneous references can
  be appropriate with clear priority and sufficient working space. Follow
  [task-led arrangement](layout-2d.md#5-content-arrangement-and-scrolling).
- **4.3 — Supporting windows.** Protect the main workspace from permanently expanded auxiliary
  tasks. Properties, inspectors and reference panels that persistently support primary content use
  Subwindow rather than peer columns inside the main window. Needing simultaneous visibility alone
  does not justify crowding the main page. Follow the
  [supporting-content boundary](layout-2d.md#6-supporting-information-and-temporary-content) and
  [CE-012](counterexamples.md#ce-012-persistent-tools-and-duplicate-workspace-navigation).
- **4.4 — Task-appropriate containers.** Evaluate spatial component roles even when the Preview
  has not used them: TabBar for stable main destinations, Toolbar for ongoing operations,
  Subwindow for accompanying details/tools, and suitable popups, Sheets or dialogs for temporary
  content. Select by role with no component quota. Judge placement, scale and occlusion in the
  supplied spatial views, including how UI panels belong to their objects and task.
  For Planar TabBar, trace the entire window shell and check the
  [attachment placement](design-reference/components/TabBar/README.md#placement).
  A bar inside the application background or positioned only above an inset page frame needs
  correction; selecting pages successfully does not establish correct window attachment.
- **4.5 — Standard and custom composition.** Check controls against the
  [SUI/custom guidance](../SKILL.md#compose-preview-from-component-knowledge) and
  [CE-010](counterexamples.md#ce-010-redrawing-controls-before-component-selection). A custom outer
  region does not justify redrawing suitable standard controls. Judge the requirement and capability
  conflict rather than counting SUI tags.
- **4.6 — Balanced allocation.** No large empty areas lack a purpose, no side is conspicuously
  empty while another is crowded, and small amounts of content are not stretched apart without
  reason. Preserve purposeful whitespace and space needed for viewing or manipulation.

**Problem:** A right-hand information region contains only two lines but occupies nearly half the window, leaving a very narrow product list on the left. Or a large gap separates the title from body content that is crowded against the bottom of the window.

**Acceptable:** Allocate space for the current task: the product list has enough room for browsing, supporting descriptions occupy an area suited to their content, and the title remains clearly associated with the body.

**Boundary:** Image display and model viewing or manipulation may need substantial space. Whitespace can also support reading. Judge empty space by its purpose and effect on other content, rather than trying to fill the page.

### Spacing and grouping

- **4.7 — Related elements.** Icons, text, descriptions and actions within an item stay associated,
  while different items remain distinguishable. A heading and its content are more closely
  associated than unrelated modules.
- **4.8 — Repeated spacing.** Spacing among similar modules is consistent. Accumulated nested
  padding does not make groups internally loose while crowding separate groups together. Inspect
  rendered relationships; documented gap/padding values alone do not establish clear grouping.

**Problem:** A product image is far from its name, while that name sits immediately beside the next product's image. Or settings within a group have large gaps while two settings groups have almost no separation, reversing the apparent grouping.

**Acceptable:** Each product image and name are easily recognized as one item, with clear separation from adjacent products. Settings within a group form a continuous whole, with distinguishable gaps between groups.

**Boundary:** Smaller spacing within a region than between regions is a useful clue, not a requirement that every internal gap be smaller than every external gap. For example, an image viewing area and its controls may intentionally have space between them. The question is whether spacing implies the wrong grouping.

### Corresponding content alignment

- **4.9 — Button size groups.** Compare ordinary text Buttons across pages and temporary surfaces
  against the [application size tier](design-reference/general-rules.md#choose-sizes-for-an-operation-group).
  Departures need a concrete layout reason.
- **4.10 — Shared control rows.** For SearchField and a segmented filter on one row, compare actual
  heights and space for the input, labels and result count. See the
  [query composition example](design-reference/components/SearchField/preview.html#segmented-filter).
- **4.11 — Visible anchors.** Similar items, image/text combinations and action areas have coherent
  edges or baselines. Headings align with the content they identify; internal padding does not
  create unintended offsets. Adjacent regions intended to share an arrangement account for their
  actual spacing and insets.
- **4.12 — Centered title groups.** For a TitleBar intended to center an icon/title group, compare
  the visible group against the bar's centerline. A centered full-width wrapper is insufficient.
  Apply [CE-009](counterexamples.md#ce-009-centered-title-container-with-start-aligned-content)
  to the Preview; no native application is required.
- **4.13 — Grids and calendars.** Compare heading and cell content anchors, column widths/gaps and
  actual insets. Centered weekdays over left-aligned padded dates need correction when they break
  correspondence. Apply [CE-003](counterexamples.md#ce-003-mismatched-column-anchors).

**Problem:** A column heading aligns with a card's outer border, but the card's internal padding offsets the actual text. Or one large card and two smaller cards beside it align at the top but not at the bottom because the gap between the smaller cards was not included.

**Acceptable:** Column headings and their text share a visible starting edge. A large card and a small-card group intended to form one arrangement align at both top and bottom after accounting for the gap.

**Boundary:** Different regions need not all have equal width or height, and multiline text need not be mechanically centered against single-line text. Address obvious misalignment that breaks correspondence while retaining purposeful differences. A shared grid or aligned outer borders alone do not prove that visible content is aligned.

## 5. Visual hierarchy and readability

### Emphasis and control recognition

- **5.1 — Clear visual focus.** Typography, placement, whitespace, backgrounds, badges and
  actions establish a focus appropriate to the task. Identify ordinary information and secondary
  actions whose emphasis competes with it. Check the combined information density at the intended
  window size: the current activity and main controls remain easy to find among metrics, upcoming
  steps and history. Apply [task priority](design-reference/general-rules.md#prioritize-the-current-task)
  while preserving required information and discoverable access to details. This does not require
  a particular color or a uniformly unboxed page.
- **5.2 — Action emphasis.** Apply the
  [Button emphasis guidance](design-reference/components/Button/README.md#plan-composition-emphasis-and-color-pairing).
  Compare soft, strong and transparent treatments by recognition and priority. Check both weak
  priority actions and too many equally strong actions competing across the composition. Keep
  comparable roles consistent while allowing deliberate differences within a group.
- **5.3 — Foreground/background pairing.** Inspect labels and icons on their actual default and
  applicable interaction surfaces, including transparency and translucency. Changing the background
  alone can leave unreadable foregrounds. Preserve supported custom colors; identify a concrete
  recognition/readability problem rather than personal styling preferences.
  For grouped 2D content in a Volume, check that Preview and handoff express the chosen background
  or intentional transparency, and that the text and controls stay readable against the intended
  scene. Treat the Volume outline and faint Preview fill as boundary aids. See the
  [Volume 2D background rules](design-reference/general-rules.md#backgrounds-for-volume-2d-content)
  and [CE-001](counterexamples.md#ce-001-nested-application-backgrounds).
- **5.4 — States and boundaries.** Selected, disabled and error treatments remain distinguishable.
  On custom backgrounds, choose text and nested control colors together: default fills can blend
  into their parent even with readable labels. Apply
  [CE-014](counterexamples.md#ce-014-default-action-fill-blends-into-its-parent).
  When high contrast is part of the reviewed scope, inspect default and high-contrast views, confirming each
  image's actual state. Selection and increased contrast follow the
  [state emphasis guidance](design-reference/general-rules.md#backgrounds-and-colors): prefer
  highlights, fills, text/icon contrast or state markers; check for added outlines without an
  explicit requirement in the user's supplied design materials. Check hierarchy as well as text, control and focus visibility; retain the
  accessibility function when correcting visual competition. Designer reviews the supplied Preview
  views and records missing design evidence needed to judge the affected states. After implementation,
  native visual acceptance compares runtime views of both states under
  [restoration verification](../../spatial-design-to-app/SKILL.md#verification).

**Problem:** A calendar uses equally strong filled Buttons for New event, Previous month, Today,
Next month and every row's Edit/Delete actions. Each is readable alone, but the whole view gives
all actions the same priority and obscures the task's visual focus.

**Acceptable:** Use the Button reference's supported soft, strong or transparent treatments to
express relative priority while retaining recognizable controls and readable labels.

**Boundary:** A page can have meaningful primary actions in different regions. Do not impose one
strong Button for the whole application, fixed colors, or a violation based only on default styles.
Judge their combined effect in the task context.

### Surface hierarchy and content boundaries

- **5.5 — Distinguishable items.** Inspect repeated content on its actual background. Transparent
  items remain distinguishable through layout; filled items have visible separation from the
  surface beneath and readable text. For application-authored outer card and internal row borders,
  verify that the user's supplied design materials explicitly require each treatment under
  [border guidance](design-reference/general-rules.md#backgrounds-and-colors). Remove unsupported
  outlines and preserve grouping and selection through spacing, alignment, highlights or state
  markers. Retain standard components' built-in borders and focus/error indicators; source-required
  outlines keep their intended scope and prominence.
- **5.6 — Redundant fills.** Inspect both nested fills and repeated large filled blocks that give
  statistics, supporting information and main content equal prominence. Follow the
  [shared background guidance](design-reference/general-rules.md#backgrounds-and-colors): standalone
  regions and organizing containers default to transparency over a readable background. Preserve
  standard control surfaces and established source/user exceptions; do not judge a composition by
  background count.
  For a suspected whole-page frame, trace the shell, application root and page organizer, including
  gradients, borders, shadows, pseudo-elements and padding that exposes the outer fill. Separate
  system material from application fills and apply [CE-001](counterexamples.md#ce-001-nested-application-backgrounds).
  When a page organizer duplicates the main background without a distinct content or action purpose,
  report a required correction: name the parent/child selectors, visible effect and owner to retain.
  Prefer a transparent organizer while preserving layout and local cards; recheck affected
  destinations, themes and applicable media branches. A matching agent-authored handoff is not an accepted exception.
- **5.7 — Useful local surfaces.** Distinguish transparent layout organizers from repeated cards,
  case items and date cells. Consider whether local backgrounds clarify object and action ownership,
  even if not already present or explicitly requested. Apply both sides of
  [CE-001](counterexamples.md#ce-001-nested-application-backgrounds): remove redundant outer fills
  and retain or restore useful item surfaces. Simple lists can remain unboxed when clearly grouped.
- **5.8 — Visible ownership.** Primary and supporting regions are visually identifiable. Titles,
  descriptions, images and actions belong visibly to their region rather than floating between
  groups or appearing split apart.

**Problem:** A “Recommended apps” heading sits between two app groups and is farther from the recommendations below, making it look like the end of the preceding list. Or action buttons sit between two content regions with no clear target.

**Acceptable:** The “Recommended apps” heading and its list form a clear group, separate from the preceding section. The action area is visually associated with the content it affects.

**Boundary:** Position, whitespace, alignment and heading hierarchy can distinguish regions; not every region needs a background, border or card. Content may belong to the correct region in the source while the rendered layout fails to communicate that relationship. That is still a layout problem.

### Content and action reachability

- **5.9 — Clipping and occlusion.** Required information is not accidentally truncated; containers
  do not clip icons, buttons or hints. Compare the complete page with relevant open surfaces.
- **5.10 — Long content.** Content beyond the visible region has an effective scroll region or an
  expected entry to the complete content. Read the relevant source when scroll sizing, clipping or
  fixed regions leave reachability unclear; request the specific missing view if still unresolved.
- **5.11 — Available actions.** Dialogs, supporting regions and fixed actions do not obscure
  necessary information or the only entry needed to complete the current task.

**Problem:** A detail dialog's body extends below its bottom without an effective scroll region, and its confirmation button is also clipped. Or a fixed Toolbar covers the last list item, with insufficient scroll range and bottom padding to reveal it fully.

**Acceptable:** Long text scrolls within a clear content region while required actions remain reachable. The fixed Toolbar and list leave enough room for the final item and its actions. Assess suspected problems using the supplied views and relevant source.

**Boundary:** A list extending beyond the first screen is normal if it can be scrolled. A shortened summary with access to full details, or an image cropped as designed, is not automatically a problem. Distinguish intentional omission or cropping from important content that cannot be accessed.

## 6. Task flow and state relationships

Use supplied views to inspect the main interfaces and their relationships. For example, a browser
needs representative webpage content; an address bar, history and bookmarks alone leave the main
experience undefined. Check Explore's [navigation](layout-2d.md#4-navigation-and-content-switching)
and [Toolbar](layout-2d.md#task-tools-and-toolbar) decisions in that context.

- **6.1 — Entries and targets.** Required information and actions have discoverable entries and
  clear targets. The depicted selection, detail or result shows what the user would see next.
- **6.2 — Forms and dialogs.** Assess the fields, layout and actions of designed creation/editing
  surfaces, including confirmation or error visuals when they need distinct design. Samples can
  establish their appearance without implementing submission or validation.
- **6.3 — Object/state correspondence.** Displayed objects, navigation destinations and necessary
  actions have clear intended targets. Use views, control notes and the handoff to clarify these
  relationships, including initially hidden designed surfaces. Displayed samples should agree.
- **6.4 — Context changes.** Navigation and state changes preserve clear relationships among
  affected content, selected objects and action targets in the supplied design. Request additional
  views only when a missing interface or visual element prevents judging that design.
- **6.5 — Useful actions.** Each control serves its current state. Prefer natural object/task
  entries; remove extra steps or panel switches without independent use. Different contexts can
  justify multiple entries. Apply
  [CE-011](counterexamples.md#ce-011-panel-controls-without-a-complete-task).

**Problem:** A page has a creation entry but supplies no design for its intended dialog. Provide
the dialog's main visual content and connect the entry to it. A representative form is sufficient;
creating and storing every possible item belongs to implementation.

**Boundary:** Use source to clarify consequential design questions, not to audit complete business
implementation. A depicted result establishes its design. Execution, persistence and native
behavior are implementation checks. When the design and intended result are clear, record limits
of Preview simulation for implementation rather than requiring production behavior in Preview.

## Report findings and verdict

Name the pages, states, appearance materials and numbered check groups actually inspected, along
with consequential coverage gaps or exclusions. Base visual conclusions on direct observation;
use source inspection and resource checks only within their scope.

For each finding, reference the applicable check numbers and counterexample IDs, the affected
location or relationship, the observation, its effect on the task/design intent and an observable
resolution condition. Merge duplicate findings supported by multiple checks. Include missing views
and the judgments they would support in the same report; missing evidence is not a passed check.
No separate checklist file is required.

Distinguish material findings, optional polish and implementation limitations. Apply the verdict
boundary above. On recheck, account for prior findings and inspect affected views and dependent
states, including the changed control's container and nearby regions. Refresh evidence invalidated
by changes and reuse observations that still apply.
