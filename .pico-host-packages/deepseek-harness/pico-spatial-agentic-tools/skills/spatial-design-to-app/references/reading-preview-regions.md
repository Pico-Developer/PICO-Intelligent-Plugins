# Read a reviewed Preview by region

Use the reviewed Preview index and its functional handoff. From the installed Designer Skill run
`node <designer>/design/scripts/preview-regions.mjs <operation> --project <project> --index <index> --session <task-id>`.
Use one session name throughout a restoration, and a new name for an independent Builder or review.
The reader verifies the indexed files and keeps its read history beside the index.

| Operation                         | Returned material                                                                                                                                                                                                    |
| --------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `tree`                            | Windows, navigation, pages, ownership, hidden flags, projected content sizes and source entries.                                                                                                                     |
| `expand n42`                      | Immediate region choices and their current content sizes. A leaf region can expose its direct elements.                                                                                                              |
| `size n42`                        | Character count of the next ordinary read, including its final newline. For oversized selections, `contentChars` also gives the pending content size. Directory, expansion and estimates leave the selection unread. |
| `read n42`                        | Ordered content, ancestor layout, applicable CSS, native component references, resource bindings and a short JS lookup or fallback.                                                                                  |
| `read '#element-id'`              | Read any indexed element directly, including a referenced submenu, template or separate overlay. Keep its original parent and owning window.                                                                         |
| `read-full n42`                   | Read pending content after an oversized selection runs out of unread child choices. Previously supplied content stays deduplicated.                                                                                  |
| `js n42`                          | Candidate JS excerpts for this region grouped by file, with handles and lengths. Listing leaves the region and code unread.                                                                                          |
| `reread n42`                      | Complete content and styles for this selection in the same session, including previously supplied descendants.                                                                                                       |
| `source <handle-or-indexed-file>` | Exact script excerpt, CSS rule or indexed text file. JS excerpts link candidate definitions and target/data IDs.                                                                                                     |

Read the intended region. Above **10,000 characters** of pending content, ordinary `read`
returns unread children and their content sizes. Read a child and repeat until its content fits.
A directory response leaves the region unread. If the remaining content has no unread
child choices, the reader shows its size and a `read-full` command. When assembling
a parent after its children, use ordinary `read`. The reader places an `<already-read key="…"/>` marker at each
supplied child's original position and returns the outer layout and remaining content. When the
last listed child has been read, `remaining` describes what an ordinary parent read would supply.
If your task covers the whole parent, follow that hint with `read <parent-key>` to collect the remaining content or layout.
If a parent response was truncated, expand its directory and use `reread` on the missing child. A full parent reread sends every child again.

## Build from the returned material

- The `html` field is the selected subtree in source order. Substitute template calls
  such as `«T0["18.4 Mbps"]»` using `templates.T0` and its zero-based slots `«0»`, `«1»`.
  Ancestor opening tags preserve outer layout and window ownership.
- The `css` object lists matched selectors and declarations in authored order. The number in each CSS rule ID preserves its order across reads. Each shared
  rule is supplied on first use. Inline styles stay on their elements. For full provenance,
  query the CSS rule ID. Open a selector or dynamic-content hint by its hint ID.
- Preserve text readability when translating status controls to native components.
  Keep the Preview’s effective text color, including inherited color, on the
  original background. Apply each status color to the part it styles in the
  Preview, such as a dot, icon, border, background, or label. If a linked CSS
  rule supplies that color and its target is unclear, read that rule before
  choosing the native colors.
- Preserve how the Preview allocates space within a row or column. Identify
  which children fit their content, which have a fixed size, and which receive
  the remaining space. Apply sizing, alignment, and spacing to the corresponding
  native child or container.
- Use the implementation policy for each node’s tag. For a mapped native component or window, read the
  catalog-linked README and Kotlin example and use that component inside its native owner. Reuse
  those references across regions. Keep app-owned layout, surfaces and nested native controls.
  Bind original resources at their node, slot and item position. Resolve unknown mappings through
  the component catalog or targeted SDK lookup.
- When implementing a click, switch or submit action, open the region’s `js` command. Use `source <handle>` to read the relevant code and connect the resulting state to the functional design. If no candidates were found, consult the application scripts in `tree` and the functional handoff. Follow a referenced definition or data
  element when needed. Static associations are candidates. Indexed application source remains
  available for delegated events, generated nodes and unresolved references.
- Start with the shared shell, navigation and window ownership. Then implement each assigned
  region with its state and callbacks. Use the reviewed Preview for appearance and demonstrated
  transitions. Use the functional handoff, feature brief and target project's existing interfaces
  for persistence, platform actions and business behavior behind simulated controls.
- For a full-app restoration, cover the initial view, reachable destinations, window relationships
  and interaction states. Reading in pieces preserves this scope. Trace bindings in the
  implementation, record unfinished pages or actions in the existing handoff, and follow the
  workflow's existing runtime validation and independent review.
