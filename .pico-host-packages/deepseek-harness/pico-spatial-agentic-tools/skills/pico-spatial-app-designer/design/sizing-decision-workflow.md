# 1. Sizing Decision Workflow

## 1.1 When to use this guide and what it covers

- Use this guide after Frame has selected the container. For Planar, read the [Planar Sizing Rules](sizing-planar.md); for Volume, read the [Volume Sizing Rules](sizing-volume.md); for Stage, read the [Stage Sizing Rules](sizing-stage.md). A 3D model can appear in any of these containers. When one is present, also read the [3D Model Sizing Rules](sizing-3d-model.md).
- Use this guide to make sizing decisions.
- The OS supports both **Container Resize**, which changes the space available for layout, and **Visual Scale**, which changes how large the window appears in space. The system has the final say on allowable size limits.

## 1.2 Decision process

- **Identify the container and the host for the task.** Distinguish Planar, Volume, and Stage. Record a 3D model separately as a content type that can appear in any container. Identify whether the content belongs to the Window Container, an Augment, the Caption Bar, or the Stage directly. Content inside the Window Container is clipped where it extends beyond its bounds.
- **Determine the Default size.** Consider the task, content proportions, primary controls, the information that must be visible at the same time, its density, and viewing comfort. Give the dimensions, units, and rationale.

  - Field-of-view guidance depends on the scenario: Core content should be arranged within the clear field of view: horizontally within ±33.5° (maximum not exceeding ±42°) and vertically within ±20° (maximum not exceeding ±22.5°). Secondary content should be placed in the peripheral area. The initial window position should be set farther away to reduce eye fatigue.

- **Determine the bounds.** Min is the smallest usable container in which the user can still complete the core task. For Max, weigh the benefit of additional space against the cost to viewing comfort. System limits are not recommended experience targets.
- **Describe four decisions separately in the existing design note:** size bounds, resize geometry (free, locked or disabled), content adaptation (reflow, fitting or scrolling), and viewing-distance scale. These are design requirements, not a JSON schema or Preview component attributes.
- **Describe the intended response to size changes.** Note which regions should reflow, expand, scroll or remain centered within a justified bound. Resizing does not require every element to scale with the window. Preview only implements the default size; the note guides native restoration.
- **Choose how the window scales with viewing distance.** Specify how a Planar or Volume window should appear as it moves closer or farther away.

| Mode          | When to use it                                                                                                                                                                                                                                                                        |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| fixed scale   | Follows real-world perspective: content appears larger up close and smaller farther away. Common in Volumes, typically for displaying 3D objects.                                                                                                                                     |
| dynamic scale | Keeps the content's angular size relatively stable for readability. Its physical size decreases as it moves closer and increases as it moves farther away. For Planar windows, prefer dynamic scale. When choosing fixed scale, explain its task benefit in the existing design note. |

## 1.3 Output

- Record the container, task, and task host; give the Default W × H [× D], units (dp or m), and rationale. Base Min on content usability. Record the application's recommended Max separately from any known system limits; unknown system limits remain unverified.
- Build the Preview at the selected default size only. Put size bounds, resize mode, content adaptation and viewing-distance scale in the existing design notes or `data-design-note` on the window. No separate sizing file, fixed JSON fields, alternate-size Preview or resize screenshot set is required.
- Review the default-size design and the recorded requirements using the [Planar Sizing Validation and Checks](sizing-planar.md#25-validation-and-checks) or [Volume Sizing Validation and Checks](sizing-volume.md#36-validation-and-checks). If a model is involved, also use the [3D Model Sizing Validation and Checks](sizing-3d-model.md#53-validation-and-checks). Give the next action. Report only the key issues without restating every rule.
