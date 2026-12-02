# 3D Preview authoring

Read this during exploration and Plan when the design contains models or scene attachments. A Web Preview may use HTML/SVG placeholders instead of real 3D assets. It must identify what should become 3D and preserve confirmed requirements that the picture cannot express.

## Appearance and spatial design materials

Use images during early exploration, before producing models: inspect existing references or
generate concept images to explore silhouette, proportions, materials, palette, scene composition
and the placement of 2D panels. Images can establish a design target without proving that a model
exists. Select a direction and state which features should be preserved; label unused alternatives,
illustrative details and superseded views so production does not combine conflicting concepts.

Before handing off 3D design, provide viewable evidence sufficient for the affected scope:

- Appearance references or concept views showing intended shape, style, material and key details.
- Layout views or diagrams explaining spatial relationships, useful viewpoints and panel placement.
- Necessary explanations of independently editable parts, selection, motion, follow behavior and
  meaningful changes of state. Add a side/detail/changed-state view when the main image cannot
  express an important requirement; no fixed image count or mandatory four-view set applies.
- Asset intent and reuse candidates, with known dimensions/units/reference frames and explicit
  unresolved details. Do not infer physical measurements from pixels or invent production features.

Reuse adequate existing images and inspect new ones. A prompt, unviewed file or Web placeholder
alone is not appearance evidence. Keep concept images distinct from production assets and from
native runtime proof. Use the existing design entry to link these materials and their scope/revision;
do not create a second asset registry. The existing design critique checks the selected appearance
and spatial arrangement; consistency review checks that the handoff preserves those decisions.

In a managed Dev Run, P decides reuse, adaptation or new production from these materials and
assigns A. A selects production methods and delivers actual assets; Builder owns application
integration and verifies scale, placement, interaction and persistence where relevant. Designer
does not need to generate final 3D assets first. Every delivered 2D panel Preview still needs its
generated region index and functional notes, including for multiple pages or panels in one scene.

## Compose the page

Load the shared runtime as described in [runtime](runtime/README.md). Give each model and panel a stable unique ID:

```html
<div id="character-model"><!-- Simplified character graphic --></div>
<sui-attachment-panel id="character-info-panel" background="material">
  <!-- Character information and actions -->
</sui-attachment-panel>
```

Do not infer native spatial parenting from this HTML. AttachmentPanel belongs inside the intended SpatialView scene; ordinary window content and Subwindow remain other choices. Explicit glass is recommended for information/action panels, while transparent labels remain possible. See [AttachmentPanel](components/AttachmentPanel/README.md).

## Preserve the design that cannot be drawn

Place one non-visible JSON block in the Preview. Keys must match element IDs. This block holds scene behavior and attachment notes:

```html
<script type="application/json" id="scene-design-notes">
  {
    "character-model": {
      "represents": "3D character model",
      "previewRepresentation": "Simplified placeholder; blue jacket is confirmed, facial details are not specified",
      "assetStatus": "to-create",
      "appearance": ["Stylized character wearing a blue jacket"],
      "behaviors": ["Rotate around the vertical axis", "Wave when Greet is activated"],
      "previewLimitations": [
        "Waving is not simulated; rotation only transforms the flat placeholder"
      ]
    },
    "character-info-panel": {
      "relationship": "Inside the character scene, to the right of the character; exact scene distance is not yet specified",
      "followBehavior": "Remain stationary when the character rotates"
    }
  }
</script>
```

For models, require nonempty `represents`, `previewRepresentation` and `assetStatus` (`to-create` or `available`). Optional `appearance`, `behaviors`, and `previewLimitations` are arrays of nonempty strings. Available resources additionally use `assetId`, resolved through the Preview resources and functional handoff; never invent a path for pending content. For attachments, require nonempty `relationship` and `followBehavior`. Write all descriptions in English. Escape `<` as `\u003c` if it occurs in JSON strings embedded in HTML.

Distinguish a pure placeholder (appearance still unspecified) from a simplified depiction of confirmed appearance. Only promise approved abilities; waving is an example, not a required model feature. Unknown details stay unknown. Existing delivered resources remain authoritative. Do not fabricate bones, animation controllers, dimensions or spatial coordinates to fill the record.

Keep notes aligned with visible layout and interaction code. Implement feasible Preview interactions; explicitly list omitted/simulated behavior. Do not display metadata as product copy. A separate example caption may explain its limitations.

## Hand off the scene and its Preview

Keep scene notes attached to their authored IDs. The region reader returns relevant
notes with the scene or its attached panel. Record the actual spatial units and
reference frames when confirmed. Use the [character example](../preview-examples/README.md#character-scene)
to check attachment relationships and unsimulated model behavior.

## Volume boundaries and dimensions

Inherit the container selected in Frame/Explore. For Volume, use [the shared `sui-volume` shell](runtime/README.md#volume-preview-boundary); do not hand-draw a separate boundary per page. Set width, height and depth explicitly in dp. Fill in dimensions that remain undecided during Plan and update the design record; do not silently switch the container type.

Its faint background, inset spatial outline and dimension caption identify the bounds. These are preview-only aids; the AttachmentPanel's explicitly selected glass is an actual design requirement. The shell renders width/height at 1dp = 1 CSS px. Its wireframe is schematic and does not encode a measurable physical depth. Do not maintain a second independent set of Web dimensions or convert these values to meters in Preview.

Read the three authored dimensions from the shell and restore those dp values in the native container. Keep browser-only stage decoration separate from app content.
