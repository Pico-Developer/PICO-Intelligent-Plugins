# 2D Page Layout Guide

## 1. Purpose and Scope

Use this guide during Explore, after Frame has established the content form and container. Determine the page regions, content arrangement, navigation structure, and placement of supporting information at the chosen window size.

Explore starts from the main task and its visual focus, then establishes page structure and content relationships. Compose navigation, any page header, the body and supporting surfaces around that focus using the arrangement guidance below. Plan selects concrete controls and specifies exact padding, spacing, typography, icons, and visual details.

### Main content and spatial organization

Give the current task's main content and primary actions a clear visual emphasis and enough
space for reading and operation. Actively consider TabBar for switching between main pages,
Toolbar for operations specific to the current page's task, Subwindow for accompanying
details or tools, and suitable popups, Sheets or dialogs for temporary content. Use the
navigation, task-tool and supporting-content sections below to choose their roles.

Make required functions discoverable through useful entries and complete interactions. Show
supporting content when users need it, preserving its relationship with the main task.
Evaluate a default view that expands navigation, metrics, lists, details, logs and settings
together for competing emphasis and loss of usable main-content space. Simultaneous comparison
or monitoring views can serve the task when their roles, priorities and relationships are clear.

In the existing design record, explain the relevant window ownership, opening/closing behavior
and selection updates. Demonstrate those states in Preview, including whether the main content
remains usable when a supporting surface opens. Apply
[CE-012](counterexamples.md#ce-012-persistent-tools-and-duplicate-workspace-navigation)
while composing the layout. Select components for their actual task role, with no component quota.

## 2. Window Dimensions

Read the [Planar sizing guide](sizing-planar.md) to determine the window dimensions, units, and initial region allocations before arranging the content. Use those values from the shared design record throughout this guide.

## 3. Common Page Layout Patterns

After establishing the task's visual focus, select a pattern based on the content relationships. Patterns can be combined; the left/right examples below are options, not defaults for every category or selection. A compact selector above content may be sufficient.

| Pattern                                            | Suitable Tasks                                                                            | Example Region Arrangement                                                                                  |
| -------------------------------------------------- | ----------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| **Title and single content region**                | Settings, forms, articles, and simple details.                                            | Place the title above the main content. When no title is needed, let the content occupy the page directly.  |
| **Categories on the left, content on the right**   | Product browsing, resource libraries, and feature entry points.                           | Use a narrower category region and a larger content region.                                                 |
| **List on the left, primary content on the right** | Browsing documents or images where reading or viewing the selected item is the main task. | Keep the object list visible beside the main content. Auxiliary properties and inspectors follow Section 6. |
| **Side-by-side content**                           | Comparing two objects or their properties.                                                | Usually allocate equal widths and arrange corresponding information in the same order.                      |
| **Tools above, content below**                     | Search results, filtered lists, and resource grids.                                       | Place search, filtering, or sorting above the content they affect.                                          |

Use the [region allocation guidance](sizing-planar.md#region-allocation) for initial width allocations.

Additional rules:

- A category region may contain categories, a directory, or navigation. Name it according to its actual role.
- Compose each page's header and body together within their owning region. When using TitleBar, follow its [page ownership and composition](design-reference/components/TitleBar/README.md#page-compositions): page navigation and search can identify the scope without an extra text title. A sidebar/page pair places the page header above that page, not across both regions. A column or card does not automatically need its own TitleBar. See [CE-004](counterexamples.md#ce-004-competing-titles-and-redundant-context).
- Combine patterns when useful. For example, the right side of a category-and-content layout may contain tools above a product grid.
- Titles, sidebars, and tool regions are optional. Include them when the task needs them.

## 4. Navigation and Content Switching

Use the page relationships to determine the main destinations and local content changes.

Actively consider TabBar for a small set of stable main destinations that users revisit, and describe which destinations it switches between. Many or deeply grouped destinations may suit a side region; a single-task window may not need main-destination switching.

Give each top-level destination a main page with its own content and user task. Specify what users come to do there, which content supports that task and what deserves visual emphasis. The body should make the selected destination recognizable. Pages can share the window, visual style and base components while retaining content and composition suited to their own tasks.

| Form                                                   | Suitable Uses                                                                                 | Layout Rules                                                                                          |
| ------------------------------------------------------ | --------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| **TabBar above the window**                            | An application has several primary destinations that users need to switch between frequently. | Place it above the main window, outside the internal page layout.                                     |
| **Categories, navigation, or a list in a side region** | Users need to retain their choices or context while viewing related content.                  | Use one region of a split layout. The selected item determines the content shown in the other region. |
| **In-page content switching**                          | A page contains related content sets, such as Installed and Not Installed.                    | Associate the switching area with the content it changes.                                             |
| **Return to the parent page**                          | Users enter a separate detail page from a browsing or list page.                              | Keep a discoverable return path to the parent page.                                                   |

When several navigation levels are present, give each a clear responsibility:

```text
Top TabBar          → Switch primary application destinations
Side navigation     → Switch pages within the current destination
Local switching     → Switch content sets within the current page
```

Combine these forms as needed; an application does not need all of them. TabBar does not prescribe the layout within a destination. Preserve a useful sidebar or object list; do not duplicate the same destination set in both the TabBar and sidebar.

For example, a content app can use Home / Categories / Favorites:

- **Home:** featured content and recommendation sections.
- **Categories:** a category directory and the corresponding content list.
- **Favorites:** the user's saved items and actions for organizing them.

These pages can share card components and visual style. They should not all contain the same featured cards, category sidebar and content list with only a different page title. This example illustrates distinct content organization; it does not prescribe these three destinations for every app.

The main Tab changes the destination; the sidebar changes a page within that destination; local categories and filters change their own content region. These in-page regions remain inside the main window. Describe any selections that need to persist on return as part of the page relationships. A navigation sidebar is primary page structure, not a subordinate detail panel.

## 5. Content Arrangement and Scrolling

Use the main task's visual focus to decide what needs to be present, then group and order the
content. Page-level region arrangement and the arrangement of repeated items within a region
are separate decisions:

- Give a large primary surface, such as a web page, map, canvas, video or model preview, enough
  continuous space. Do not fragment it into dashboard cards to fill the window.
- Repeated objects in one collection can use a grid, list or table according to how users browse
  or compare them. A page can have vertically ordered sections containing multi-row card grids.
- For business sections with different responsibilities, first decide which need to be expanded.
  Prefer an order based on priority and reading flow, normally top to bottom, rather than a
  default multi-column workbench. Current route, traffic trends, incidents and recent decisions
  are distinct sections, not interchangeable collection items just because each has a heading.
- Put independent sections side by side when the task calls for comparison or joint observation.
  Sharing an app, heading level or card style is insufficient. Preserve clear priority and the
  [supporting-surface boundary](#6-supporting-information-and-temporary-content); this does not
  require moving useful navigation or every brief label out of the page.

These choices do not require all information to remain expanded in a vertical stack. Keep
occasional details available on demand and retain useful navigation/selection layouts for the task.

| Content Type                             | Suggested Arrangement     | What Explore Specifies                                                                                   |
| ---------------------------------------- | ------------------------- | -------------------------------------------------------------------------------------------------------- |
| Products, images, and resources          | Card grid.                | Information shown on each card, the relative emphasis of images and text, and the intended column count. |
| Records, files, and settings             | Vertical list.            | Primary information, supporting information, status, and actions for each item.                          |
| Parameters, properties, and explanations | Grouped information.      | Grouping, reading order, and the organization of labels and values.                                      |
| Information entry                        | Grouped form.             | Field order, grouping, and the location of submission actions.                                           |
| Object comparison                        | Aligned parallel content. | Corresponding fields appear in the same order to support comparison.                                     |

Use [CE-013](counterexamples.md#ce-013-repeated-status-and-duplicate-actions) when deciding which states and actions to repeat across a collection or its detail views.

Place actions according to their scope:

- Place page-level actions using the [TitleBar guidance](design-reference/components/TitleBar/README.md#when-to-use).
- Put filtering, sorting, and batch actions near the list they affect.
- Put actions for an individual object within its item or detail view.
- For page-wide pending edits, consider the Toolbar described below. Form submission can remain at the end of the form or in a fixed action area when that association is clearer; avoid duplicating it in both places.

### Search and query placement

Decide whether the collection needs keyword search before adding a search field. Small, stable collections that are easy to browse can use direct access. Search is useful for large or growing collections and when users regularly look up specific items. Consider whether the existing categories or groups already support the task. When search is present, keep its entry stable as the number of matches changes, including when no items match.

Choose the input component by purpose before placing it: SearchField finds content by a query; TextField collects a field value such as a name or title. State/category/time choices are filters and use suitable selection controls, not a SearchField merely because they narrow results.

| Scope and query needs                          | Preferred composition                                                                          |
| ---------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Global search across pages or categories       | SearchField in SideNavigation's header.                                                        |
| Simple search of the current page's collection | SearchField in that page's TitleBar title region.                                              |
| Search combined with filters                   | One query region above the affected results, grouping SearchField with the applicable filters. |

Use coordinated heights for related controls sharing a row. Give the search field a useful width, reserve room for filter labels and let space between groups flex. A result count can sit above the affected list or at the end of the query row when it fits comfortably. Label counts by what they measure, such as matches, collection total or the range currently displayed. See the [SearchField and SegmentControl composition](design-reference/components/SearchField/README.md#matching-heights-in-a-row).

In-page search is valid. Do not force a multi-condition query into TitleBar. Default to one entry for the same search task. Before adding a second SearchField, identify each field's searched objects, result region and reason users need both entries at the same time. Different placeholders, positions or searchable attributes alone do not establish separate tasks. When the body already has a query region, check whether TitleBar repeats that search. Record the reason for multiple entries in the existing design notes. For address/search input, use SearchField and define whether submission navigates to a supplied address or searches for the query.

Place creation of the current page's objects in TitleBar's trailing actions where practical. Keep item actions with their item, form submissions with their form, and actions on filtered results with the query/results region. A text label or its length alone does not determine placement. For example, a resource page can have Create in TitleBar, keyword/type/status controls above results, and Open on each result. A page needing only keyword search can keep search in TitleBar. See [TitleBar's slots and example](design-reference/components/TitleBar/README.md#page-compositions).

### Task tools and Toolbar

Define the page's content and task before deciding whether it needs a window-attached Toolbar. Use the Toolbar only for operations specific to that task, such as working on the current selection, changing a page mode or applying pending changes. It is useful when those operations need to remain available as content changes or scrolls. Describe the operations and their targets in the corresponding page description.

| Task           | Operations and content a Toolbar may carry                                                                              |
| -------------- | ----------------------------------------------------------------------------------------------------------------------- |
| Meeting        | Main content groups microphone, session modes and related controls; supporting content can hold the end-session action. |
| Music playback | Main content groups previous, play/pause and next; supporting content can group repeat, queue and favorite actions.     |
| Calendar       | Previous, Today and Next operate on the current calendar period. Place view selectors in the page.                      |

Editing, window-based 3D inspection/manipulation, selection/batch work and page-wide pending changes can also use Toolbar. Choose the actual task's controls rather than copying a complete example's feature list.

Keep main-page navigation in TabBar when it is the chosen navigation component. Keep operations that already have a suitable entry in the page at that entry. When the main page changes, update the Toolbar to serve the newly selected page's task or hide it when that page needs no Toolbar.

Keep single-item operations such as Open or Update associated with the item. A page with immediate per-field updates may not need a Toolbar; a task with page-wide pending changes may benefit from one.

Specify scrolling by region:

- Long lists, grids, and documents scroll as needed.
- Titles, navigation, and frequently used actions may remain visible.
- The panes of a split layout can scroll independently.
- Prefer one main scrolling region for a continuous reading flow.

Explore describes region relationships, content order, and which areas remain fixed or scroll. Plan specifies component heights, exact spacing, and padding.

## 6. Supporting Information and Temporary Content

The main window carries the current primary task. Persistent panels that support that content, such as object properties, inspectors, supplementary details and reference information, belong in a [Subwindow](design-reference/components/Subwindow/README.md). Needing to see both at once is not a reason to place subordinate information beside the primary content as a peer column inside the main window. Selection dependence and a shared lifecycle are compatible with a Subwindow.

Distinguish primary task content from supporting panels before choosing a multi-column layout. Side-by-side primary views can share the main window; an auxiliary panel remains subordinate even when it is visually distinct or needs frequent interaction.

| Information Need                                                                                                          | Possible Layout                                                               | Spatial Relationship to Specify                                                                                            |
| ------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Persistent object properties, inspectors, supplementary details or reference information used alongside the main content. | A Subwindow beside the main window.                                           | It sits outside the main window's content area, belongs to that window, and updates with the relevant object or selection. |
| A brief label or explanation belonging to an item or control.                                                             | Inline content beside that item or control, or a temporary popup when needed. | Keep its local association clear; it is not a separate persistent panel.                                                   |
| Additional actions, a short task, or confirmation information.                                                            | A temporary popup or dialog.                                                  | Position it relative to its trigger or the page, keeping information needed to complete the task visible.                  |

**Incorrect example:** An image editor puts its canvas, selected-object property inspector and supplementary reference information into three peer columns inside the main window. These regions are not all primary task content.

**Correct example:** Keep the canvas in the main window. Put the property inspector and related supporting information in a Subwindow that updates with the current selection, allowing users to continue editing the canvas.

**Boundary:** Two images being compared side by side are both primary task content and can stay in the main window. Navigation, inline labels and brief explanations do not need separate windows. Use Subwindow for an actual persistent supporting panel, not for every element below the page title.

In the current design record, specify:

- What information appears and which page or object it belongs to.
- Where it opens and whether users can continue interacting with the main content.
- How it updates when the page or selected object changes.
- When it closes.

Use these distinctions during Explore to establish the window relationship; Plan selects the detailed components and layout within each window.

## 7. Combined Example and Explore Output

Examples should show how dimensions, layout, and content work together. A fixed per-page task table is not required.

An application-management interface could use this structure:

```text
Window
└─ Specify the main window width, height, and unit

Above the window
└─ TabBar: primary application destinations

Inside the main window
├─ Categories or navigation on the left
│  └─ App Management, Downloads, Subscription History, etc.
└─ Content on the right
   ├─ Title: App Management
   ├─ Content switching: Installed / Not Installed
   ├─ Update information and an Update All action
   └─ Application list
      ├─ Icon, name, version, storage usage, and other relevant information
      ├─ Open, Update, and More actions on the corresponding items
      └─ Vertical scrolling
```

Explore then specifies the destination relationships, how additional actions open, and which page states should be retained.

The resulting design record should make clear:

- The window dimensions.
- Which pages are needed and what each contains.
- The layout and approximate space allocation of each page.
- The navigation and content-switching structure.
- Which regions scroll and which remain visible.
- Any attached panels, expandable regions, or temporary popups.
- The page and content relationships required by the current application.

Plan uses this record to select components and implement the detailed padding, spacing, typography, icons, and visual treatment.
