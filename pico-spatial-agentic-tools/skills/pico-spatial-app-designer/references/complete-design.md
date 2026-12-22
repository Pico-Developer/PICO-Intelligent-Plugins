# Complete design method

## Scope and existing decisions

Read this method as a reference for establishing a complete application design. With existing brand/style guidance or accepted designs, preserve those constraints and select useful knowledge rather than imposing the reference appearance. For visual decisions that remain open, use the theme selection guidance in the Designer Skill. Use the stages relevant to the decisions still open. Individual guides and examples can also support a direct project edit without starting a design handoff.

When preparing a 2D design deliverable, use these stages to establish missing decisions, compose and review the Preview, then finish with the [Preview region handoff](preview-region-handoff.md). Reuse accepted decisions when scope is local.

The linked design guides include both reusable knowledge and specific Spatial component, system-material and Preview conventions. Those conventions apply when adopting the corresponding method or component; they do not authorize replacing an existing design's backgrounds, typography, palette or artwork with reference defaults. Inspect a component's supported customization before selecting it. If it cannot express the required design, retain the design requirement and describe the limitation or choose an appropriate alternative; do not silently substitute the default appearance.

Record any platform or representation limits in the functional handoff.

The Preview, region index and their resources are not an exhaustive design deliverable list. Supplement them as needed with concept images, other views, spatial/interaction diagrams, behavior explanations and asset requirements. For 3D content, distinguish intended appearance and behavior, reusable assets, simplified representations and pending production. In a managed Dev Run, Designer communicates these requirements, P arranges asset production with A, and Builder integrates and verifies the actual result; completing this design method does not require Designer to produce every final 3D asset.

Record decisions and review outcomes in the existing design record; the complete package uses `design-doc.md`. Run the commands below from this Skill's `design/` directory, not from `references/`.

## Contents

- [Managed Dev Designer](#managed-dev-designer)
- [Frame](#1-frame)
- [Explore](#2-explore)
- [Plan](#3-plan)
- [Critique](#4-critique)
- [Preview handoff](#5-preview-handoff)

## Managed Dev Designer

For new or revised designs in a managed Spatial App Development Workflow, the Designer owns
[Frame](#1-frame), [Explore](#2-explore), overall design decisions and final delivery. Reuse settled decisions for local
changes. Pure extraction, reference organization and knowledge work follow their source guidance.

Carry the user's constraints and the [Explore output](#output) into [Plan](#3-plan). At the start
of Plan, read [Plan deliverables](#plan-deliverables) to determine the materials needed for
this design. If a section lookup returns nothing, locate the actual heading and the next
heading of equal or higher level, then read that section. When selecting or adjusting components,
start from this Skill's [design reference](../design/design-reference/README.md) and follow its
[component reading guidance](../SKILL.md#read-the-relevant-materials).

The Designer produces the detailed design and functional notes, renders and inspects the
applicable screenshots or spatial views, and handles repairs directly by default. When delegating
a bounded task, share the relevant decisions and references, then inspect and integrate its output.

Dispatch the independent reviewer as soon as the current design materials meet the existing
review requirements, even while launcher artwork or its checks are pending. The Designer
completes required launcher artwork for final delivery. Follow [Preview review dispatch](../design/preview-review-dispatch.md)
for the initial review and rechecks. Give the independent reviewer the [Preview review](../design/preview-review.md)
link to read and apply the detailed criteria to the Plan materials. Confirm the verdict covers the current materials, address
findings that require correction or more evidence, and record implementation limitations for Builder.

## 1. Frame

Identify the user's core task, usage context, and spatial value. Read [Content Form and Container Selection](../design/container-selection.md) to determine the content form, the primary role of 2D or 3D, and the appropriate container.

Infer a suitable direction from the available context. Ask only when a critical ambiguity prevents a reasonable decision.

Record the decision and rationale using the guide's Frame output template, then continue to Explore for pages, layouts, and functional relationships.

## 2. Explore

When the user specifies an application-wide visual style, decide how the backgrounds and materials
of the main window, companion windows and applicable dialogs should express that style together.
Use this direction when choosing window containers and arranging the layout, and carry it into Plan.

Based on the requirements and Frame's decisions, determine the 2D pages, panels, 3D objects, and environment resources needed. Define their content, dimensions, layouts, and relationships as the basis for Plan's interface and scene production.

Use reference images or newly generated concept images early to explore 3D silhouette, proportions, materials, composition and panel placement; a finished model is not a prerequisite. Inspect the images and distinguish explored alternatives from the selected design target. Follow [3D design guidance](../design/design-reference/3d-preview.md#appearance-and-spatial-design-materials) to supplement what images cannot express. Reuse sufficient references rather than manufacturing a fixed number of views.

Give the content and controls people use for the page's main task enough space and visual emphasis.
When priorities are unclear, use a representative scenario from Frame's main task to work through
what users see on entry, what they use, and how the content changes after the main action when
applicable. Use that scenario to decide what belongs in the primary working area. Then apply the
[task-led content arrangement](../design/layout-2d.md#5-content-arrangement-and-scrolling)
to group and order that content, composing any page header together with its body. Do not choose
a multi-column shell before establishing the task's visual focus.

Prefer to show supporting details and tools when the user needs them, with brief status near the
relevant object or entry. Use a representative task to decide what opens on selection or action,
what needs to stay visible while the user continues the task, and what closes afterward. For any
supporting region that opens by default, record which task needs it on entry and why its chosen
placement gives the main task enough space. Follow the
[supporting-content guidance](../design/layout-2d.md#6-supporting-information-and-temporary-content).
Consider a popup for brief inspection and a closable Subwindow beside the main window when users
need the information while continuing to work there. Record ownership and state relationships in
the existing page/layout record, then show opening, closing and relevant updates in Preview.

### References

Read the relevant guides for the actual scenario. Combine them as needed and use the applicable sections. Establish dimension targets with the sizing guides, then use them while developing the layout; refine the shared record together as needed.

| Guide                                                                                  | When to Read                                                                                             |
| -------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| [Sizing decisions](../design/sizing-decision-workflow.md)                              | Choose dimensions after container selection; record resize requirements in the existing design notes.    |
| [Planar sizing](../design/sizing-planar.md)                                            | Select the default 2D window size and region dimensions.                                                 |
| [Volume sizing](../design/sizing-volume.md), [Stage sizing](../design/sizing-stage.md) | Size the selected host and allocate content space.                                                       |
| [3D model sizing](../design/sizing-3d-model.md)                                        | Record model dimensions, presentation scale, units and interaction space.                                |
| [layout-2d.md](../design/layout-2d.md)                                                 | When designing the internal layout of 2D pages or panels.                                                |
| [layout-mixed.md](../design/layout-mixed.md)                                           | When a page includes models, a Volume is used, or models and 2D interfaces need to be arranged together. |
| [layout-stage.md](../design/layout-stage.md)                                           | When using Stage to determine scene resources, placement in the environment, and viewing arrangements.   |

### Output

Record the following in the existing design record:

- **2D content:** Pages, panels, and action regions, including their content and dimensions. Record
  the main regions in reading order, what is visible by default or revealed on demand, and the
  task that requires any independent sections to be seen side by side.
- **Window sizing:** Preview shows the selected default size only. Record size bounds, resize mode, viewing-distance scale and necessary content adaptation in the existing design notes or the window's `data-design-note`. Do not create additional Preview sizes, resize screenshots or comparison evidence for this handoff.
- **3D content:** Required models and environment resources, including quantities, appearance references, dimensions or presentation scale, units, placement references, positions, orientations, grouping, and required changes or operations.
- **Relationships:** Necessary page navigation, opening and closing behavior, 2D/3D control or state updates, and state retention.

Do not add pages, supporting panels, or interactions merely to fill out the design. Use tables and sketches where useful.

### From Explore to Plan

Explore establishes page structure, content and functional relationships. Plan selects and configures components, including the controls within any chosen TabBar and Toolbar, typography, icons, exact padding and spacing, and implementation details, then arranges validation. Plan uses existing resources or placeholders and records creation/modification requirements. Record pending 3D resource requirements as part of the design result. Explore does not produce scenes.

## 3. Plan

Before choosing controls, briefly identify the visual direction and its scope in the existing plan. A weather panel added to a paper diorama can carry the scene’s paper surface, ink lettering and vermilion selection into the panel. For a new print-proofing tool, the stock samples and proofing activity can guide those choices. A general settings page with no such cues can use the system appearance.

Before composing a 2D Preview, apply Explore's
[content arrangement guidance](../design/layout-2d.md#5-content-arrangement-and-scrolling) to the
current page layout record. Carry forward the reading order and default visibility of its regions.
When Explore leaves the order open, arrange distinct sections from top to bottom by task priority
and reading flow. Before adding or changing a split between page sections, identify the comparison
or operation it supports and update the Explore record. The Designer owns that decision in managed
Dev. Within a section, use the arrangement that fits its content, such as aligned table columns or
a grid of related items.

Group content first through spacing, alignment, and heading hierarchy. Keep headings close to their
content and make the gap between groups clear. Keep layout-only organizers transparent over a
background that supports readability.
Apply [Backgrounds and colors](../design/design-reference/general-rules.md#backgrounds-and-colors)
when a local fill helps readers identify an item or state. Use standard controls for their sizing, slots and interactions, and apply the chosen appearance through their supported properties.

Before composing 2D content for a Volume, carry forward Explore's host decision and apply the
[Volume 2D background rules](../design/design-reference/general-rules.md#backgrounds-for-volume-2d-content).
If starting directly in Plan with the host undecided, use the
[mixed layout guide](../design/layout-mixed.md#decide-where-the-2d-content-belongs) to decide and record it.

Develop the layout selected in Explore into a concrete design. Start with [design-reference](../design/design-reference/README.md) to identify suitable components for page headers, navigation, containers and controls before writing custom HTML/CSS. Read the relevant README and Preview together, following the Skill's reading guidance; try configurations, slots or interactions when their behavior is unclear. Prefer existing components and their composition capabilities, using custom content where needed, as described in the Skill's SUI/custom composition guidance and [CE-010](../design/counterexamples.md#ce-010-redrawing-controls-before-component-selection). Follow the reference's [visual resource guidance](../design/design-reference/README.md#visual-resources-and-examples) and [icon guide](../design/design-reference/assets/icons/README.md). Define composition, visual properties, states and interactions, preserving component defaults except for explicit supported overrides.

Author application text in Preview with `<sui-text>`. Choose an SDK typography role for standalone text and inherit typography and state colors inside standard text slots. Honor explicit Figma or user typography on the same Text element: use the matching role when available and declare only the properties that differ from the role or slot. Follow the [typography rules](../design/design-reference/general-rules.md#typography-controls-and-state) and [Text examples](../design/design-reference/components/Text/README.md#examples).

When composing a list or navigation entry with a leading content slot, choose a familiar icon for a function, a swatch or thumbnail for an object whose appearance helps identify it, or text alone when the label suffices. When an operation needs brief result feedback, prefer a standard Snackbar. For example, show “Saved” after a save succeeds. For guidance, see [visual resources](../design/design-reference/README.md#visual-resources-and-examples) and [feedback and surface selection](../design/design-reference/README.md#interrupt-inform-point).

Compose any page title region around the current page's task, with its relevant scope, state,
search and actions updating with the page. Do not default to an application name, brand introduction
or global operating summary shared above every destination. Follow the
[TitleBar composition guide](../design/design-reference/components/TitleBar/README.md#page-compositions)
and [CE-004](../design/counterexamples.md#ce-004-competing-titles-and-redundant-context)
to avoid a fixed application header competing with a second page header; a text title is optional.

When Explore establishes a visual style, use it from the start when composing every affected page,
opened dialog, companion surface and 3D UI panel. Select components and configure their supported
backgrounds, borders, radii, artwork, foregrounds and interaction states using their README and
Preview. Aim for a coordinated whole; material strength and exact colors may vary with purpose.
Follow [surface styling](../design/design-reference/surface-styling.md) for app-owned content roots
and component-specific coverage. Keep related 3D appearance references consistent with this direction.
Do not finish the main page first and leave its secondary surfaces at unrelated defaults.

Optional SVG sketches and concept images guide layout, hierarchy and style. Their component details are provisional. Use the corresponding shared `sui-*` components and correct sketch errors according to the selected component's documented composition and behavior, including action positions and window ownership. Preserve useful custom compositions and supported brand styling without mislabelling them as standard components. A generated sketch is not an explicit user override. Update it or mark its reference scope after corrections so it cannot compete with the reviewed Preview.

For an application-owned custom pointing target, read [Custom Hover](../design/design-reference/effects/custom-hover/README.md) and consult its linked Preview before selecting a preset or explicit custom values; try the effect when needed to understand it. Inherit existing component hover where provided. When adding sound to custom interactions or application results, consult [UI Audio Feedback](../design/design-reference/effects/audio-feedback/README.md). Inherit standard component sounds and avoid duplicate feedback.

Actively select meaningful icons and prepare 2D visual assets, such as application icons, covers, thumbnails, preview images and illustrations, to suit the product's content. Reuse suitable resources or obtain/create the needed artwork; the absence of user-supplied images is not a reason to default to a text-only design. While authoring Preview, save reusable artwork as application asset files and use the same resources in the design handoff. Follow the [visual asset guide](../design/design-reference/runtime/README.md#application-visual-assets).

For a new application design or an explicit launcher-identity change, read [Application icon](../design/design-reference/app-icon.md) and deliver the actual layers, inspected composite and background-to-foreground order through the existing resource handoff. In managed Dev, the Designer completes this launcher artwork for final design delivery. Reuse suitable supplied brand artwork; a scaffold default or a note saying “if needed, Builder can create it” does not complete the design. Record files/order in design notes. Preserve existing launcher artwork for unrelated changes to an established application. Report missing artwork or inspection as incomplete design work; implementation owns SDF generation and Android configuration.

Prepare the Preview runtime from this loaded Skill's actual `design/design-reference/runtime/` location; do not assume the application contains `.trae/skills` or another Host-specific Skill directory. Copy the matching `tokens.css`, `components.js` and any required dependencies unchanged into the delivery’s `runtime/` directory (default `<target>/design/runtime/`), then use relative references from Preview. Reuse an existing copy only when it matches the selected reference version. This makes the Preview portable; copying runtime is a delivery convention, not a requirement imposed by resource containment checks.

Copy application resources into the project with their original bytes and formats. Use Preview-relative paths and declare catalog aliases or dynamically selected files in the Preview resource block.

For 3D content, provide viewable appearance images: reuse adequate existing references or generate missing concept views, and inspect them. Web placeholders alone do not establish the appearance design. Reuse suitable existing resources or use simplified placeholders in Preview, linked to those images. Create component-based Preview for any 2D panels/pages, optionally separately, while documenting their owner, placement and follow behavior in the overall scene. Record confirmed appearance, required capabilities, spatial relationships and resource references in `scene-design-notes`. Mark missing resources as `assetStatus: "to-create"`. Plan does not invoke Editor to produce final 3D resources. The design result must make each pending resource and its required appearance/behavior explicit. Reuse existing resources that satisfy the accepted design; record any required modifications explicitly rather than silently recreating them.

Check the Preview against the agreed layout and spatial relationships, including the main page
with each relevant secondary surface open. Describe Web approximations of specific rendering
mechanics (glass blur, environment mixing, spatial depth). Preserve authored application colors,
opacity, borders and artwork as native design requirements; do not downgrade them to `Web only`.

Keep stable unique IDs on interaction targets and anchors. The index supplies keys for unnamed descendants. Mark ambiguous region boundaries with a meaningful data-region.

Write these elements directly in static HTML, including initially hidden pages/states. JavaScript may update content, visibility and interactions. For example, six cards created only by JavaScript looked correct in the browser but failed `Preview needs exactly one element with id card-space-painter`. Author the cards in HTML first so both the static checker and browser can find them; HTML strings inside scripts or comments do not count.

For 3D content, read [3D Preview authoring](../design/design-reference/3d-preview.md). Preview may use simplified graphics to show model appearance, layout and interactions. Give each model region a stable ID and identify the 3D content it represents, confirmed appearance and required behavior. Reference available resources; explicitly mark resources not yet produced as to be created. Distinguish a placeholder from a simplified representation of approved appearance. Preserve confirmed behavior that Web cannot simulate in `scene-design-notes`; do not turn the placeholder into a final 2D asset. When using AttachmentPanel, show its content and chosen background and describe its spatial relationship to the model. Keep pending final resources distinguishable from the Preview representation in the delivered design information.

Inherit the container type and dimensions established in Frame/Explore; do not select them again while composing Preview. Use the matching runtime shell. For Volume, use the `sui-volume` component with explicit width, height and depth in dp. Complete missing dimensions in Plan and synchronize the design record; return any necessary container-type change to the upstream decision.

If the Planar design uses a TabBar, place it outside and above the `sui-planar-window` shell.
Reserve space in the external wrapper as shown in [TabBar placement](../design/design-reference/components/TabBar/README.md#placement).

Before returning Plan artifacts, run both checks for each authored Preview from this loaded Skill's
`design/` directory. Substitute the actual project, Preview and current nonempty handoff paths;
the scanner's `--preview`, `--handoff` and `--out` paths are project-relative. Create the project-local `.scratch/` directory for the temporary
preflight index before running the example:

```bash
python3 scripts/check_preview_resources.py /absolute/project/design/preview.html --target /absolute/project --json
node scripts/preview-regions.mjs scan --project /absolute/project --preview design/preview.html --handoff design/design-doc.md --out .scratch/preview-regions.preflight.json
```

The resource checker checks declared HTML image/icon paths, CSS image URLs and imports, and literal
resource fields/lists in inline or project-local JavaScript/JSON, including literal JSON fetches.
JavaScript assignment alone is not a reason to skip a declared resource. The index preflight also
resolves delivered icon files and name/ID mappings using the same scanner as final handoff.
Whoever produces the Preview fixes reported errors, reruns both checks until they pass and records
the artifact paths and commands/results in the existing handoff. Rerun after changing
the Preview, resources or handoff. Preflight does not approve or register final delivery; Designer
owns review and final handoff, including regenerating the index from the final reviewed files.

The checker uses the same real-file/project-containment rules as Preview index admission. The bundled component runtime and its byte-identical copies are recognized as external runtime dependencies. Images taken from the component library are application assets. The checker records network/data/blob URLs and computed resource expressions as observations. It checks local paths without fetching remote resources or executing application JavaScript. Preserve that scope when reporting the result.

### Plan deliverables

Preview focuses on the visual design of the main pages, windows, dialogs and applicable 2D/3D
visual assets. Use representative content to judge composition, hierarchy and consistency.
Connect product entries to their designed menus, dialogs or windows, with basic opening, closing
and navigation needed to view them. Fixed sample data and lightweight placeholders can express
the design; record their scope and intended behavior through the
[functional-note guidance](preview-region-handoff.md#functional-notes).

For example, a creation dialog needs its fields, buttons and layout, and should open from its
product entry. Submission, validation and saving belong to Builder. Images, icons and 3D appearance
need viewable visual materials; their associated business behavior can be described in notes.

Do not add operation labs, test-button panels, exhaustive state selectors or separate business
outcome views solely to demonstrate functionality. Add a view when it carries a distinct page,
dialog or visual element that needs design. Keep displayed samples coherent without implementing
the complete business logic behind them.

Carry the Preview, resources, design decisions and applicable scene notes into Critique.
Whoever produces the Preview captures and views key-state screenshots, retaining the
complete composition and relevant secondary surfaces. Include their paths, depicted states and
Preview revision, together with the working Preview entry and the launch/capture method actually
used. Save the current views used for handoff under the delivery’s `screenshots/` directory and link them from the functional notes. Reuse views that still match the reviewed design; trial captures can stay in the working directory. Designer passes these visual
materials through the existing handoff using [Preview review dispatch](../design/preview-review-dispatch.md).

Use the [Preview run and shutdown procedure](../design/preview-examples/README.md#run) when a server
is needed to capture views. Confirm the browser shows the intended page and that the relevant
components, fonts and images have rendered. Inspect the saved images for the intended state and
composition. Capture the states needed to communicate the design.

## 4. Critique

Provide the current design materials, including applicable 3D appearance references, through
[Preview review dispatch](../design/preview-review-dispatch.md). The independent reviewer follows
[Preview review](../design/preview-review.md) to judge the design against the requirements and
Explore decisions using the supplied views and relevant source.

Address design findings and missing views material to the handoff as a batch. Obtain an
independent recheck of the affected materials. Record the verdict and remaining limits in the
design handoff.

## 5. Preview handoff

Generate the index and link the functional notes using [Preview region handoff](preview-region-handoff.md).
Keep layout, styles, slots, artwork, state behavior and scene notes in their owning source.
Check the region directory against all delivered pages and important hidden or dynamic states.
Verify indexed files after changes and record implementation details and limits in the handoff.

Run commands shown in the stage references from the skill's `design/` directory; their relative resource paths are rooted there. Use the current `design/` references for design knowledge and `figma/` for Figma-specific interpretation. Application implementation knowledge lives in `spatial-design-to-app/app-reference/`. Web acceptance does not establish native behavior.

Carry the planned direction into Preview and preserve established brand colors and color spaces. When the chosen direction calls for new application colors and no source color space constrains them, select and declare Display-P3 from Plan onward (`theme.brandColorSpace: "display-p3"`, named `theme.brandColors`, #RRGGBB / #RRGGBBAA). Preview uses P3 CSS; Compose follows `spatial-design-to-app/app-reference/common/text-and-colors.md`. Record each color's purpose and owning region/state, preserving SDK roles and inheritance. Category colors and artwork do not authorize a global theme change. Figma extraction preserves the source color space when known; it does not convert source colors to P3 or invent a space.
