# 5. General 3D Model Sizing Rules

## 5.1 Model presentation and interaction

- **Presentation scale and fitting:** Specify the model's real-world dimensions, presentation scale, and fitting method. Prevent changes to the container from stretching the model unintentionally.
- **Real-world scale:** Distinguish life-size presentation from an illustrative representation. Do not assume that every model must be shown at 1:1. Consider fixed scale when users need to see how large a real object is.
- **Available interactions:** Identify which operations the task calls for (rotation, movement, scaling, expansion, or animation), their allowed ranges, and the space to reserve for them. Not every model needs every operation.
- **Position tracking and annotations:** Specify what each location-specific annotation is anchored to and how it follows that anchor. Consider using an Attachment to pin 2D information to a particular part of the model. Use a separate host for information that users read independently; consider an Augment around the window.
- **Viewing and depth cues:** Choose an initial pose that shows the subject clearly. If users need to see other sides, give them a way to do so without having to walk around the model. They should be able to use it without extensive physical movement.

## 5.2 Host container boundaries

- **Planar:** The container has limited depth. An embedded model should neither intersect controls nor extend beyond the window bounds.
- **Volume:** Check the model against the container bounds for clipping, including while it is being manipulated.
- **Objects placed directly in Stage:** Record the dimensions, spacing, positions, and interaction space for the 3D model and the 2D information. Use their combined footprint to arrange the scene.

## 5.3 Validation and checks

- **Proportions and fitting:** Review the initial presentation and record the intended response to container changes in the existing design note. The presentation scale should suit the task, with no unintended stretching. Automatic fitting must not distort a life-size presentation.
- **Interaction and boundaries:** Check that there is enough room for the allowed operations, with no unintended clipping or obstruction of essential content or controls.
- **Annotations and viewing:** Verify that annotations use the correct anchors and follow them as intended. From the supported viewing directions, users should be able to recognize the model, read essential information, reach the controls, and complete the task without extensive physical movement.
- **Fit to the host:** For Planar and Volume, check the respective container bounds. For objects placed directly in Stage, check the combined footprint and its relationship to neighboring content; do not impose an additional Volume clipping box.

## Dimensions and local regions

Use meters for model dimensions and positions when physical scale matters, identifying the reference object or coordinate space. A model embedded in a page takes its display region from that page's layout, expressed in dp or as a proportion of the region; it does not inherit a standalone Volume size. Keep object dimensions, presentation scale and reserved interaction space distinct. When comparing real objects, state whether they use a shared presentation scale.

Preview shows the selected default-size composition only. Size-change requirements remain notes for native implementation, not additional design variants or a claim of verified behavior.
