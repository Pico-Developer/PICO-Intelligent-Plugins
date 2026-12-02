# Review an application increment

Use this reference for independent application review. In a managed Dev Run, Critic reviews the candidate directly and applies the findings rules below. When delegating a specialist question, give the reviewer the relevant sections, original sources and actual candidate. In direct development, use the same rules when reviewing the implemented increment; reading this document does not start a Workflow. Reuse already-read guidance and compatible evidence.

Builder owns implementation, design restoration through `spatial-design-to-app`, necessary local development checks and candidate build/install/startup confirmation. Critic owns systematic functional, visual and requirement-based reliability acceptance and applicable audits; Builder need not run that acceptance round before handoff. Independent review examines the actual candidate rather than accepting Builder's completion narrative. No fixed report schema, finding count, screenshot quota or full-regression requirement applies.

## Establish the basis and coverage

Read the original request, explicit corrections, current implementation assignment, applicable design and actual project/evidence. Identify the pages, regions, states and user actions in scope, explicitly deferred work and remaining product obligations. A narrow task can be accepted without completing the whole product; it does not silently waive the design of regions it implements.

Use the current design entry: reviewed Preview, generated region index and functional handoff for Designer-delivered new or changed 2D interfaces, plus appearance images and spatial/behavior explanations for 3D. Include separate pages and 2D panels in 3D scenes. Compare matching revisions; resolve contradictions and missing required records as design gaps. Generated SVG/concept details remain provisional where corrected in Preview. For other existing designs, use the supplied authoritative materials without manufacturing formats. Consult native component guidance through `spatial-design-to-app` when needed.

Choose complementary review scopes covering consequential functional/interaction behavior, visual/spatial restoration and reliability/editability/persistence as applicable. Derive scenarios from actual requirements and affected behavior; save, restart recovery and continued editing are not universal checks. Give reviewers the requirements, task, design, candidate and evidence references, not just Builder's report. Share usable observations and coordinate device operations in non-overlapping slots. Do not assign every reviewer the whole journey; source-only reviewers need no device journey.

Reuse successful build/install records, logs, screenshots and existing operations when they apply to the actual candidate and matching design revision. A phase transition alone does not invalidate evidence or require rebuilding, reinstalling or repeating tool discovery. Independently inspect supplied evidence and operate key interactions or unresolved/high-risk paths. Relevant code, artifact, design or environment changes may invalidate affected evidence; replace that evidence without automatically repeating unrelated checks.

## Review functional behavior

Walk meaningful user actions through their real target, state change and visible outcome. Inspect applicable success, failure and recovery paths, state consistency across surfaces and continuity after navigation, save/reopen or process restart when required. Judge requested semantics rather than a state variable changing or a happy-path screenshot.

For create/edit work, check selection identity, the actual callback/form, save and cancel outcomes, independent editing and persistence where required. Empty handlers, permanently disabled future actions and read-only samples do not fulfill those operations. Distinguish real backend results, local management and explicitly identified demonstrations; unsupported success or invented data remains a defect.

Use actual application paths and supported public a11y operations through current pico-cli capabilities. Confirm the target package/candidate and readiness before observation. A runtime/input fault leaves the affected behavior unverified. Tests, logs and source can support a diagnosis but do not by themselves prove a user-visible interaction. Keep deliberately deferred functionality visible without treating it as delivered.

## Review design restoration and spatial experience

Actually view the design and corresponding running output or candidate screenshots. Compare the affected pages and states independently, rather than checking whether Builder attached an image or claimed agreement. Check:

- Region composition, hierarchy, order, dimensions/spacing, backgrounds/shapes and text hierarchy.
- Application icon/image presence, accepted artwork identity, resource slots and native component composition/behavior, including relevant initially hidden or hover states.
- Control states, selection and feedback; readability, reachability, occlusion and focus in the spatial composition.
- Shared visual direction across 2D panels and 3D content: palette, shape language, material character and detail/stylization.

Read each affected region's node implementation requirements through `spatial-design-to-app`'s region-reading procedure. Independently trace native calls through actual helpers and repeated-item rendering, slot ownership, every resource use at its node/slot/item position, and state/action bindings. A custom parent or slot does not waive nested native components. Imports, PicoTheme, absence of Material, copied assets and compilation do not prove compliance. Record unexplained component substitutions and missing resource uses as restoration defects. A Box showing a search placeholder fails a required SearchField's input behavior. Resolve concrete SDK conflicts with evidence rather than silently accepting a replacement or treating Builder's checklist as independent review.

For pages/components implemented or changed by this task, a design icon missing from the candidate must be included in `rework` and confirmed restored on recheck. Functional success, text-only component examples or a project note saying "add icons later" do not justify passing the omission. Missing or unloadable artwork remains an unresolved resource gap.

Inspect relevant details with closer/cropped or changed views where useful, retaining the overall composition. Account for version, data state, viewpoint, scale, lighting and native materials before attributing a mismatch to implementation. A design showing demo values and a runtime showing no samples may differ in data without justifying a missing metric card. An unrequested card-row-to-list conversion, missing navigation icons or substituted artwork are restoration defects within the assigned scope.

Preserve supported custom layouts and declared brand/content colors while checking default-theme inheritance. Reference defaults and personal taste are not universal acceptance criteria. Use applicable Designer counterexamples for concrete hierarchy or surface issues. A design-origin defect should be identified as such, not silently restyled or assigned to Builder to invent a replacement. A Web placeholder cannot prove required 3D appearance.

For a new application's final delivery or explicit launcher replacement, inspect actual artwork resources, layer order, SDF/Manifest integration through the launcher reference, and desktop output where appearance is claimed. Distinguish missing design artwork, missing engineering integration and unavailable observation. A scaffold icon or future-work note does not fulfill the requirement; carry an explicitly deferred launcher obligation to final delivery.

Ground visual conclusions in the pages, states and main regions actually compared, with design/runtime evidence references. Preserve known differences and limits: an unreadable image cannot confirm typography or physical-headset readability. Build, source/style checks and accessibility audits do not establish visual correspondence; optional validators supplement observation, and skipping an optional tool alone is not a defect.

For example: "Compared the overview's unbound-backend/no-active-profile state with Preview and runtime image X. Main and companion surfaces correspond; connection-card background, action arrangement and metric-region structure differ and require rework. Live sampling is explicitly deferred; the metric cards should show no samples. This view cannot establish small-text readability." Ordinary prose is sufficient.

## Complete the review and consolidate the batch

Complete the applicable checks and incorporate any delegated findings before issuing the consolidated verdict. Finding one defect sufficient for `rework` is not a reason to stop other feasible review or discard their findings. Identify multiple functional and restoration problems in the same round so Builder can repair the batch together; do not ration one known issue per round. This is not a promise to discover every latent defect.

When a launch/runtime failure prevents some checks, continue useful source or other independent review, collect what can be established and explicitly identify blocked coverage. Do not claim a complete runtime or visual review. A genuine reviewer/execution failure remains subject to the role's failure contract; missing evidence does not imply pass.

Account for every material finding from the independent reviews and your own inspection. Merge duplicates while retaining the affected behavior/region, evidence and disposition. Resolve material disagreements. Each finding must be included in rework, explicitly deferred with a basis in the actual task scope, or rejected with evidence explaining why it is unsupported. Do not drop visual findings because functional blockers already determine the verdict, or treat a deferred backend capability as a waiver of an assigned page's layout.

For example, one round finds that saving a second profile replaces the active profile, validation always succeeds, the connection card lacks its background/corners, actions have the wrong arrangement, and the metric grid is missing. Consolidate all five established defects into the same rework batch. Live traffic collection may remain deferred under the task, while metric cards retain the designed no-samples presentation. If an entire analytics page is explicitly outside this increment, carry that obligation forward with the scope basis; it is distinct from defects on the assigned overview.

Explain the requirement/design, observed result, evidence and expected correction for actionable findings. Separate established defects, unverified claims and suggestions; label a likely cause as a diagnosis rather than a proven fact. Prioritize dependent fixes where useful without losing the rest of the batch. Return one free-form consolidated review with the role's supported verdict; no mandatory headings or table are needed.

## Recheck the repaired batch

On return, examine how Builder addressed the full prior batch, retain unresolved findings and inspect new issues or related behavior affected by the repairs. Builder can use the existing reproduction evidence and local checks to repair; do not require it to perform a full acceptance round before your recheck. Reuse evidence that still applies; broaden checks only for relevant changes or unresolved concerns. Do not restart the entire unchanged journey after each local repair or silently forget earlier defects. Explain accepted deferrals or evidence-backed disagreement. Repeated failure does not justify lowering a valid standard or adding unsupported requirements.
