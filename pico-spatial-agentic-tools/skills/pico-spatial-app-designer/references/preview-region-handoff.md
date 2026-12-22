# Preview region handoff

Use this procedure in Spatial App Development, Spatial Design to App and direct design tasks.
Apply the shared design and component guidance when composing the Preview. Complete design
critique using the current design materials, then publish the generated index and functional handoff.

1. Build the actual pages and applicable states. Preserve meaningful grouping, child order,
   supplied component slots and explicit overrides. Keep separate windows, hidden destinations,
   overlays and custom subregions discoverable. The scanner includes semantic sections and
   SpatialUI surfaces. Mark an otherwise ambiguous boundary with a short unique `data-region`
   attribute. Nodes inside the region receive snapshot-local keys automatically.
2. Deliver local resources. Write URLs in HTML relative to the Preview file, for example
   `<img src="assets/hero.svg">` for an image in the adjacent `assets/` directory. The
   scanner rejects `<base href>`; resolve affected URLs before removing it from a template.
   Put local subpage content in the main Preview HTML. The scanner rejects local `iframe src` references and local HTML pages embedded with `object data`.
   Put named catalog icon files in `assets/` beside the Preview,
   with the exact catalog name as the basename or declare its local file in the Preview's resource block. Use direct relative paths for custom artwork
   and preserve its format. Run `design/scripts/check_preview_resources.py` for literal
   JS/JSON resource fields, CSS imports and other declared resource checks. Note resolved
   artwork uses and assets selected by runtime logic in the existing handoff.
   For explicit names or runtime-selected assets, use a small source declaration:

   ```html
   <script type="application/json" id="preview-resources">
     { "icons": { "ICON7-P239": "assets/close.svg" }, "files": ["assets/dynamic-cover.svg"] }
   </script>
   ```

   Run the [Plan resource and index preflight](complete-design.md#3-plan) before returning authored
   artifacts; step 5 below generates the final index from the reviewed files.

3. Include the author's current screenshots for the pages and states needed for design
   critique. Follow [Plan deliverables](complete-design.md#plan-deliverables) for capture and
   [Preview review dispatch](../design/preview-review-dispatch.md) for the independent review.
   Identify unresolved design states and resources before handoff.
4. Link the reviewed Preview and index from one project-local Markdown handoff. Supplement them
   with implementation information the Preview cannot express or demonstrate, such as business
   rules behind simulated behavior, data scope, persistence, native window ownership, and
   platform actions. Use [functional notes](#functional-notes) to associate behavior with controls.
   For colors, styles, and states already defined in the Preview, link to the
   relevant region or source. Update the Preview itself when those decisions change. Include
   scene notes and appearance references for 3D where applicable. Link the actual content root or
   component surface carrying an authored tint, border or image, and its supported native styling
   entry when ownership is ambiguous. Glass simulation limitations do not make that decoration
   `Web only`; a main-window content tint must still be restored inside the native window.
5. From the installed Designer Skill, scan the reviewed source:

   ```bash
   node design/scripts/preview-regions.mjs scan --project /absolute/project --preview design/preview.html --handoff design/design-doc.md --out design/preview-regions.json
   ```

   Use project-relative paths for the three files. Regenerate older indexes with this scanner.
   Use `tree --project <project> --index <index>` on the same script to read the directory and check it against
   every delivered page and key state. The scanner resolves local HTML/CSS/module dependencies
   and explicit artwork uses. It preserves CSS rules and script sources for reading.
   Computed URLs, runtime-generated DOM and closed Shadow DOM require separate inspection.
   Fix broken references at the source and rescan when the Preview, dependencies or notes change.

   Region reads automatically join these facts to the shared native component catalog and
   expose per-node implementation policies, slot ownership and resource-use positions.
   Preserve meaningful `sui-*` tags inside custom layouts and slots; do not flatten them into
   anonymous shapes. No separate component checklist or authored implementation Spec is needed.
   Record behavior and runtime-selected resource uses that static source cannot establish in
   the existing functional handoff. Unknown component mappings remain explicit gaps.

6. In a managed Spatial App Development Workflow, register each authored Preview through the current Designer
   invocation using `pbc-design --preview <path> --index <path>`. Repeat both flags in
   matching order for multiple Previews. The gate rebuilds the index from the project and
   checks source and asset fingerprints. Designer confirms design review and handoff coverage.
   For direct app development or a standalone handoff, give the implementing Agent the
   project-relative paths of the reviewed Preview, its index, functional notes and actual review
   results. With no Designer invocation, do not call `pbc-design` or start a Run just to register
   these files.

For new launcher identity, deliver the original layers, inspected composite and layer order.
For source extraction, knowledge work and pure 3D with no authored 2D Preview, link the
actual materials. Describe 3D intent and spatial relationships alongside its appearance assets.

## Functional notes

Use `data-design-note` on a control or region for concise functional intent that Preview leaves
to implementation. For example:

```html
<sui-button id="save" data-design-note="Save the current form; Builder implements persistence."
  ><sui-text text="Save"></sui-text
></sui-button>
```

Describe the purpose, affected object and any settled design decisions. Static content needs no
note by default. Mark sample-data or simulated-behavior scope once on the relevant region; keep
longer cross-region rules in the existing handoff, associated with control IDs. These notes remain
outside visible product copy. Region reads preserve them as HTML attributes; ordinary HTML comments
are omitted from structural reads, so use the attribute for notes that Builder needs there.
