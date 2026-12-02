# Mixed 2D/3D Layout Guide

## 1. Purpose and Scope

Use this guide during Explore, after Frame has established the content form, the primary role of 2D or 3D content, and the container.

Determine:

- The arrangement of 2D pages, panels, controls, and 3D subjects.
- Whether 2D content belongs to the page layout, is an attachment within 3D content, or appears outside an independent window.
- The scale, placement, alignment, and grouping agreements shared by interface and scene production.

| Scenario                                                         | What This Guide Covers                                                                                                                                                  |
| ---------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Models embedded in Planar pages**                              | The model's region within the page and its relationship to information and controls.                                                                                    |
| **Mixed content in Volume**                                      | The arrangement of the model, 2D interface, and required operations within the selected container.                                                                      |
| **3D-only Volume**                                               | Presentation scale, object arrangement, and required space.                                                                                                             |
| **Independent Planar or Volume windows used within Stage**       | The internal layout of those windows.                                                                                                                                   |
| **Models and supporting 2D interfaces placed directly in Stage** | Object and panel dimensions, their relative arrangement, and attachment behavior. Stage placement references and environment relationships come from `layout-stage.md`. |

Use `layout-stage.md` to determine scene resources, placement references, relationships to the environment, initial viewing arrangements, and any scene regions. Apply this guide to the relative layout of each model and its supporting interfaces. Use `layout-2d.md` for the internal organization of 2D pages and panels, including lists, grids, forms, navigation, and scrolling.

Carry forward Frame's task and primary-role decisions. For example, if Frame selected a page-led experience with supporting model inspection, allocate the model's page region according to that purpose.

Explore establishes design agreements. Plan composes Preview and records pending resource and interaction requirements. Compose App creates and integrates final 3D resources through the existing Editor workflow, then verifies the implementation. Exact component padding, spacing, typography, and icons belong to Plan.

## 2. Window and Content Dimensions

Read the [3D model sizing guide](sizing-3d-model.md) to determine model dimensions, presentation scale, reserved space, and units before arranging the content. Use the [Volume sizing guide](sizing-volume.md) for Volume window dimensions and the [Planar sizing guide](sizing-planar.md) for 2D window and page/panel dimension targets. Keep the chosen values in the shared design record.

## 3. Layouts for Models Embedded in Pages

Use these patterns when users primarily browse, read, or select through a page, while a model helps them understand appearance, structure, or results.

| Pattern                              | Suitable Tasks                                  | Layout Guidance                                                                                |
| ------------------------------------ | ----------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| **Information and model preview**    | Product details and object introductions.       | Give information and the model separate regions, with explicit priority and width allocation.  |
| **Model above, information below**   | Appearance inspection and object introductions. | Concentrate the model presentation above descriptions, properties, and actions.                |
| **Selection list and model preview** | Choosing products, models, or alternatives.     | Keep the selection region visible and show the current object beside it.                       |
| **Model within an article**          | Tutorials and structural explanations.          | Place the model near its explanation and organize it within the reading sequence.              |
| **Model preview within a card**      | Browsing multiple objects.                      | Define the model footprint, summary information, and whether direct manipulation is available. |

For the selected pattern, specify:

- The model region's location and target dimensions or proportions.
- Which objects appear and how many are visible at once.
- Whether the model uses actual scale or a scaled presentation.
- Whether controls appear in the information region, near the model, or in an on-demand interface.
- Whether the model scrolls with the page or remains visible while information scrolls separately.

A model region may also contain 2D attachments, such as part labels, local information cards, or controls. These attachments and the model jointly occupy the region. Apply the attachment guidance in Section 4.

Use `layout-2d.md` for the page structure. Plan implements the detailed components, padding, spacing, typography, and icons.

## 4. Layouts for 3D Subjects with Supporting 2D Interfaces

Use these patterns when users primarily observe or manipulate a 3D subject and the 2D interface supplies tools, selection, settings, or explanations.

These patterns also apply to subjects and interfaces placed directly in Stage. Use `layout-stage.md` to establish where the group belongs in the scene, then use this section to arrange the content within that group.

| Pattern                                       | 2D Content                                                  | Layout Guidance                                                                                            |
| --------------------------------------------- | ----------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| **Subject and compact action bar**            | A few frequent actions or panel entry points.               | Place it near the subject, usually in a horizontal arrangement, where it remains easy to find and operate. |
| **Subject and grouped toolbar**               | Editing, viewing, or manipulation tools.                    | Group tools by purpose and distinguish direct actions from controls that open more content.                |
| **Subject and information or settings panel** | Parameters, devices, properties, and explanations.          | Allocate a panel region and organize its content as grouped information, a list, or a form.                |
| **Selection panel and subject**               | Models, materials, alternatives, or parts.                  | Use a list, grid, or segmented control, with a clear relationship between the selection and the subject.   |
| **Object and local labels**                   | Part names, status, or brief explanations.                  | Keep labels concise and visibly associated with the corresponding object or part.                          |
| **Subject and on-demand panel**               | Detailed settings, supporting information, or a short task. | Open it from an identifiable entry point and retain the subject view needed for the task.                  |

Patterns can be combined. Specify actual content, such as “Expand, Reset, and Show Labels,” rather than only stating that a toolbar appears below the model.

### Decide Where the 2D Content Belongs

In Explore, choose where each group of supporting 2D content belongs. Choose `AttachmentPanel` for content positioned in the scene, `Subwindow` for an independent companion beside the Volume, or ordinary layout for content arranged together with the model inside the window. These approaches can be combined.

```text
Volume window
├─ Window content: compose according to the task
│  ├─ Ordinary 2D layouts and controls (optional)
│  └─ SpatialView (when a 3D scene is needed)
│     ├─ Models
│     └─ AttachmentPanel (when 2D content belongs in the scene)
└─ Subwindow (optional companion attached to the window)
```

For equipment inspection, parameters can sit directly beside the model region in ordinary layout, or in a separate Subwindow. A temperature label placed above a sensor in the scene uses AttachmentPanel with an explicit spatial position or entity relationship. SpatialView hosts that scene; it is not necessarily a visible frame. An attachment need not rotate with the model: specify which group or part owns it and which transforms it follows.

Record the chosen host and any established visual requirements for each group. Plan carries those
decisions into Preview and applies the [Volume 2D background rules](design-reference/general-rules.md#backgrounds-for-volume-2d-content).
For scene attachments, use the [AttachmentPanel appearance guidance](design-reference/components/AttachmentPanel/README.md#transparent-default-and-recommended-background).

Similar-looking arrangements can use different hosting approaches:

| Hosting Approach                               | Suitable Uses                                                             | Spatial Agreement                                                                                  |
| ---------------------------------------------- | ------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| **A 2D region in the page**                    | Information or controls arranged alongside the model through page layout. | Specify the region, its dimensions, and its relationship to the model region.                      |
| **A 2D attachment within SpatialView**         | A panel, label, or action bar that forms part of the 3D content.          | Specify the attachment target, dimensions, placement, alignment, and transform-following behavior. |
| **An interface outside an independent window** | Supporting information beside the window or window-level navigation.      | Specify its placement relative to that window and its separate spatial footprint.                  |

“Place the panel to the right of the model” must also identify which hosting approach is intended.

The SDK's window-attached `TabBar`, `Toolbar`, and `Subwindow` require a `WindowContainer`. They can accompany an independent Planar or Volume window used within Stage. Apply the shared [navigation](layout-2d.md#4-navigation-and-content-switching) and [Toolbar decisions](layout-2d.md#task-tools-and-toolbar) to those windows during Explore, including model selection, manipulation modes and their parameters. A panel placed directly in the scene needs an explicit scene placement, for example through `AttachmentPanel`; Stage itself does not supply a main-window edge for these components.

### 2D Attachments within SpatialView

The SDK can use `AttachmentPanel` to add 2D content to the 3D entity structure. Design such attachments together with the model.

Specify:

- The information and controls displayed by the attachment.
- Whether it belongs to the display group, the whole model, or a particular part.
- Its target width and height, and its alignment reference, such as the center or an edge.
- Its position relative to the attachment target and its default orientation.
- How it responds when the object moves, rotates, or scales.

For example:

```text
Display group
├─ Model: rotates independently
└─ Control panel: remains stable relative to the display group
```

Or:

```text
Model part
└─ Name label: moves with the part
```

These arrangements express different behaviors. If the panel should keep facing the user, state that requirement explicitly; attaching it to a model does not itself specify that behavior.

Consider whether scaling the object should also scale the attachment's text and controls. Plan implements the entity hierarchy and transform behavior needed to satisfy the design.

For a group placed directly in Stage, use the scene placement reference from `layout-stage.md` and specify the attachment's position relative to that group or its objects. Positioning a group relative to the user's initial view does not imply that it continuously follows the user.

Use `layout-2d.md` for the attachment's internal lists, groups, and controls.

### Allocate Space According to the Hosting Approach

Apply the [host container boundaries](sizing-3d-model.md#52-host-container-boundaries) to the chosen model and panel arrangement.

## 5. Examples and Required Outputs

The following examples illustrate layout and the structure of a design record. Use the sizing guides for dimensions and numerical examples.

### Example A: A Furniture Detail Page in Planar

```text
Container
└─ Planar, using the selected 2D window dimensions

Page layout
├─ Top: Back control and product title
├─ Information region on the left
│  ├─ Name, price, and primary specifications
│  ├─ Color selection
│  └─ Favorite action
└─ Model preview region on the right
   ├─ Displays the current product
   ├─ Receives the main preview allocation
   └─ Uses the model fitting and depth requirements from the sizing record

Presentation behavior
├─ Long information scrolls independently on the left
├─ The model remains visible and supports rotation
├─ Changing the color updates the model material
└─ Dimension details open on demand, with their hosting location specified
```

For the actual design, also specify the model region's dimensions or proportions, asset units, and initial orientation.

### Example B: A Model and Internal Parameter Panel in Volume

Record the container, model region, and panel dimensions for this arrangement using the [host container boundaries](sizing-3d-model.md#52-host-container-boundaries), [Volume sizing guide](sizing-volume.md), and [Planar sizing guide](sizing-planar.md).

```text
Container
└─ Volume, using the recorded dimensions

Space allocation
├─ Model region on the left
├─ Parameter panel on the right
└─ Separation and boundary clearance from the sizing budget

Model
├─ Occupies the model region on the left
├─ Fits proportionally and initially presents its front
└─ Supports rotation for inspection

Parameter panel
├─ A 2D attachment within SpatialView
├─ Content: object name, grouped parameters, and Reset
├─ Located to the right of the model
├─ Vertically centered with the model region
├─ Faces the default viewing direction
└─ Remains stable while the model rotates independently

Content relationships
├─ Selecting another object updates the model and parameters
└─ Reset restores the model's default pose
```

### What Explore Delivers

Record the applicable information in the existing design record. A fixed task table for every page is not required.

| Design Object             | Required Information                                                                                                                                                                                                                                        |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Hosting and container** | Identify direct Stage content or an independent window. For Planar or Volume, record container type, dimensions, and units. For direct Stage content, record scene placement according to `layout-stage.md` and the local model/interface arrangement here. |
| **2D content**            | The actual content, layout, and target dimensions of pages, panels, and action regions.                                                                                                                                                                     |
| **3D subjects**           | Objects, quantities, appearance references, grouping, and scale or fitting requirements.                                                                                                                                                                    |
| **Spatial agreements**    | Reserved space, placement, alignment reference, and orientation.                                                                                                                                                                                            |
| **2D attachments**        | Attachment target or reserved location, hosting approach, and transform-following behavior.                                                                                                                                                                 |
| **Content relationships** | Required opening, closing, selection, control, updates, and state retention.                                                                                                                                                                                |

Keep one shared design record. When using Stage, determine scene resources through `layout-stage.md` and add the relevant dimensions and interface relationships from this guide without duplicating the inventory.

Plan composes the interface Preview and model placeholders using the shared dimensions, placement and identifiers. Record pending 3D objects, attachment locations and capabilities in the Preview scene notes and functional handoff. Compose App invokes Editor to produce missing resources and verifies the integrated presentation.
