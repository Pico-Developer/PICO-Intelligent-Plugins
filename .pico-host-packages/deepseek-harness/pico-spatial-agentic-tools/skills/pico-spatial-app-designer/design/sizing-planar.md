# 2. Planar Sizing Decisions and Checks

## 2.1 Structure and inputs

- Define the Planar container's width (X) and height (Y). The Window Container has a fixed depth of 450 dp. Content that exceeds its width, height, or depth is clipped.
- **Content Container = Window Container + Augment + Caption Bar.** This describes composition; the dimensions are not added together. The Window Container holds the application's core content. Size it to fit within a comfortable field of view. Augments are generally attached around the window for navigation (a title bar or tab bar), controls (a toolbar), or supplementary information panels. Describe them separately.
- A Planar container can be resized. Determine the supported range from the content. When the window is resized, the content must scale automatically or adapt through responsive layout so the resize serves a purpose and does not leave large areas unused.
- Include units with all dimensions. Use dp primarily for 2D windows, page regions, and ordinary panels. For an embedded model, also read the [3D Model Sizing Rules](sizing-3d-model.md).

## 2.2 Default size

Choose Default based on the task's actual layout and information needs. Consult the relevant skill for exact padding, spacing, heights, fonts, icons, and layout implementation. The following recommendations are starting points, not mandatory SDK size classes:

| Candidate width × height | Suitable uses                                                                        |
| ------------------------ | ------------------------------------------------------------------------------------ |
| 880 × 600 dp             | Single-column settings, forms, articles, and simple detail pages.                    |
| 960 × 600 dp             | Categories alongside content, lists alongside details, and typical product browsing. |
| 1280 × 720 dp            | Information-rich split layouts, comparisons, and large images alongside information. |

### Candidate selection and departures

Use the table as a starting point for the task's layout and simultaneous information needs. Preserve explicit user dimensions and accepted existing designs. Adjust a candidate or choose a custom size when the content calls for it, recording a brief rationale in the existing design note. Produce only the selected default-size Preview; candidate comparison screenshots and proof of superiority are not required.

### Region allocation

- Choose the size based on the regions the task requires. Pages in the same window should generally use the Default window size, each with its own internal layout. The window can also change size as the required content expands or contracts. For example, enlarge it if several items must be visible together and the original size makes the information too dense to use.
- Use scrolling for long lists and documents. Total content length does not directly determine window size.
- Allocate width according to content. A list with summaries or status information needs more width than a region containing only short category names.

| Side navigation beside the main content                          | Suggested width (based on component dimensions) |
| ---------------------------------------------------------------- | ----------------------------------------------- |
| Navigation with short labels                                     | 272 dp                                          |
| Navigation with longer content, such as summaries or long titles | 316 dp                                          |

These are design targets, not mandatory component widths.

- For the Default, state the task, content proportions, primary controls, information that must be visible together, and its density. Give W × H, units, and rationale. Use real content to review the main pages at the selected default size.

## 2.3 Minimum and maximum window sizes

- **Min:** Derive the intended minimum from the space needed for the core task, essential information and controls. Record the bound and any fitting or scrolling requirement in the existing design note. When using a SpatialUI dialog or sheet, keep the minimum window size greater than 544 × 248 dp to avoid clipping.
- **Max:** Set Max according to the task benefit of the additional space. Avoid large areas of unnecessary whitespace, overstretched text or controls, and a window that spans so much of the field of view that browsing or operating it becomes less efficient. Whitespace around appropriately centered content is acceptable.
- The system determines the final allowable size limits. Record the application's recommended Min and Max separately from any known system bounds; unknown limits remain unverified. Base the recommendation on the actual content dimensions; system limits are not experience targets.

## 2.4 Resize geometry and content response

- For manual window resizing, choose a free aspect ratio, a locked aspect ratio, or no resizing. Record the chosen mode and its task-based rationale in the existing design note; native restoration maps it to the supported parameters.

| Type                | Selection criteria                                                                                                                                                                                                                                                                                                     |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Free aspect ratio   | [Design recommendation] For windows with adaptive layouts, freeform resizing is recommended when changing the window's aspect ratio improves content browsing, layout organization, or multitasking efficiency, provided the application can maintain content integrity and interaction usability.                     |
| Locked aspect ratio | [Design recommendation] For windows with fixed aspect-ratio constraints, aspect-ratio locked resizing is recommended when a window primarily displays content with a fixed composition, users mainly need to adjust its overall display size, and changing the aspect ratio provides little additional layout benefit. |
| Resizing disabled   | [Design recommendation] For windows that cannot safely adapt to size changes, a fixed window size may be used when the window cannot reliably support either freeform resizing or aspect-ratio locked resizing.                                                                                                        |

## 2.5 Validation and checks

- Review the Preview at the selected default size for usable content, reachable controls and unintended clipping.
- Record the intended Min/Max, resize mode, viewing-distance scale and necessary content response in the existing design notes or `data-design-note` on the window. Use positive dimensions with Min ≤ Default ≤ Max; locked resizing preserves the chosen aspect ratio, and disabled resizing uses one fixed size.
- Preview implements only Default. Do not create Min/Max variants, wide/short or narrow/tall demonstrations, or multi-size screenshot evidence. Notes describe native requirements and do not establish that native resizing has been verified.
