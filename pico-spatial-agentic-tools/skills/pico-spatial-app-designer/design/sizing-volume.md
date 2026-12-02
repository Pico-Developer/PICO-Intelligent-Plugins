# 3. Volume Sizing Decisions and Checks

## 3.1 Structure and inputs

- Define the Volume container's width (X), height (Y), and depth (Z). Content inside the Window Container is clipped if it exceeds any of these dimensions.
- **Content Container = Window Container + Augment + Caption Bar.** This describes composition; the dimensions are not added together. The Window Container holds the application's core content. Size it to fit within a comfortable field of view. Augments are generally attached around the window. Use the face oriented toward the viewer as the reference depth; bring an Augment slightly forward if needed. Avoid placing it midway through the Volume unless necessary, as the model may obscure it. Common uses include navigation (a title bar or tab bar), controls (a toolbar), and supplementary information panels. Describe them separately.
- A Volume container can be resized. Determine the supported range from the content. When the window is resized, the content must scale automatically or adapt through responsive layout so the resize serves a purpose and does not leave large areas unused.
- Include units with all dimensions. Prefer physical units (meters, m) for Volume container dimensions. For an embedded model, also read the [3D Model Sizing Rules](sizing-3d-model.md).

## 3.2 Default size

- Derive the Default Volume size from the model's size in use, its presentation scale (often 1:1, though it can change as needed), its initial pose, internal content, and the space required for interaction. Do not apply a single preset to every Volume.
- **Explanatory information about the model:** Prefer an Attachment for 2D information that points to a specific part and must stay aligned with it. An Attachment follows the model and therefore belongs to the Window Container. Prefer a Subwindow, which belongs to an Augment, for supplementary content that users need to read, scroll, or interact with independently. Allocate space for the Attachment and fit it within the Window Container to avoid clipping.
- **Reduce unused space by adjusting the container first.** Reserve Volume space for a specific content or interaction need. For a static model with no rotation, movement, expansion, animation, or attached content, check for unnecessary empty space and tighten the container. The model does not have to fill it. Adjust the container first to preserve the model's proportions and real-world scale.

## 3.3 Minimum and maximum window sizes

- **Min:** Derive the intended minimum from the space needed for the core task, essential information and controls. Record the bound and any fitting or scrolling requirement in the existing design note. If the scenario requires a SpatialUI dialog or sheet, keep the minimum window size greater than 544 × 248 dp to avoid clipping.
- **Max:** Set Max according to the task benefit of the additional space. Avoid unnecessary expansion or a layout so large that it becomes difficult to use. Determine the range from the content and the task.
- The system determines the final allowable size limits. Record the application's recommended Min and Max separately from any known system bounds; unknown limits remain unverified. Base the recommendation on the actual content dimensions; system limits are not experience targets.

## 3.4 Resize geometry and content response

- **Treat model proportions and container proportions separately.** A change in container dimensions does not mean the model should stretch nonuniformly. Determine how model scale should respond to container size based on the content and the task. Avoid unintended stretching, clipping, and unused space.

## 3.5 Viewing directions

- **Available views:** Volume content can be viewed from the front, back, left, and right. An application need not support all four; choose the views that suit its use case. The default view is the front.
- **2D information and controls:** Essential information must be readable and controls reachable from the supported views. An Attachment can be configured to face the user at all times. An Augment can be configured to rotate as the viewpoint changes.

<a id="volume-sizing-checklist"></a>

## 3.6 Validation and checks

- Review the default-size presentation for content fit and usable supported views, within what the design materials actually show.
- Record the intended size range, model-scale response and necessary content adaptation in the existing design note. Preview only shows the selected default size; no alternate-size scenes or screenshots are required.
- Treat native clipping, viewpoint behavior and resize support as implementation requirements where the design materials cannot demonstrate them.

## Units and space allocation

Use one authoritative unit for each dimension. Prefer meters for an explicitly physical Volume extent; retain dp when it is the accepted representation. `WindowContainerSize` accepts dp and physical dimensions with a `LengthUnit`, and attachment `panelSize` supports dp and meters. Use the current UI context's conversion facilities rather than a universal dp-to-meter ratio.

Record container size, model presentation dimensions and space for internal panels or attachments separately. They share the container's available space; an attachment beside a model is not automatically outside it. Reserve space for the requested operations without making the model fill every available dimension. Describe external Augments separately.
