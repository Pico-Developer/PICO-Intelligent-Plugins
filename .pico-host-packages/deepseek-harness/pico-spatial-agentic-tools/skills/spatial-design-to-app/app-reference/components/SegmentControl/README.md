# SegmentControl — App restoration

[Examples.kt](Examples.kt) shows the three presets, reading edition, postcard state and search compositions. [Shared layout conversion](../../common/layout.md) · [Resource loading](../../common/resource-loading.md)

| Web | Compose | Scope |
| --- | --- | --- |
| `size="Small / Regular / Rich"` | `size.height`, `containerCornerRadius()`, `itemContentPadding()`, `textStyle()` | Use one preset for all four. Small 40dp / 25dp / 12×8dp / labelMedium, Regular 48 / 24 / 12×11 / labelLarge, Rich 88 / 12 / 12×17 / labelLarge. Padding is horizontal × vertical. |
| Group children | `SegmentControl { SegmentItem(…) }` | SDK supplies an equal-width row. |
| Group `background-color`, `corner-radius` | `backgroundColor`, `cornerRadius` | Track defaults to fillTertiary. Items inherit the track radius. |
| Group `content-padding`, `item-space` | `contentPadding`, `itemSpace` | Inset of the track and space between options, both default to 4dp. |
| Item `selected`, group `action` + `select` | `selected`, `onClick` | Each group owns its selected index. Invoke its handler with the clicked index. |
| Item `slot="title"`, `slot="icon"`, `gap` | `title`, `icon`, `gap` | With an icon, stack icon above title, top-center, gap 4dp. Title alone is centered. |
| Item `text-style`, `content-padding`, `padding-start/end/top/bottom` | `textStyle`, `contentPadding: PaddingValues` | Text inherits the item's style. |
| Group `item-container-color`, `item-content-color`, `selected-item-container-color`, `selected-item-content-color` | `SegmentControlDefaults.colors(itemBackgroundColor, itemContentColor, selectedItemBackgroundColor, selectedItemContentColor)` | Defaults: transparent / labelTertiary and fillSecondary / labelPrimary. Item-local overrides use `container-color`, `content-color`, `selected-container-color`, `selected-content-color`. |

Rich gives a separate icon and title room to stack. For a one-line option, place a horizontal layout inside the title slot and leave the icon slot empty. The postcard uses a 16dp icon, a 4dp Row gap and centered vertical alignment. Neither group changes the other's selection. The card owns the lake image, time tint and weather overlay.

The compact `options` form uses `selected-index` and emits `select` with index and label value, as in the SearchField filter. Explicit item children use each item's `selected` and emit the clicked index. `disabled` is a Web extension. Native callers may supply `interactionSource` to observe interactions.

## Search field beside segments

Choose the composition from the design. `FixedSearchAndFilterRow` in [Examples.kt](Examples.kt) restores a design with explicit 320dp search and 360dp filter widths. `SearchAndFilterRow` restores a design that explicitly gives search the remaining space. These dimensions belong to their examples. Use the actual design values and preserve fixed versus flexible sizing.
The following 900px Preview matches the flexible `SearchAndFilterRow` example; these dimensions are example
requirements, not new component defaults. Search receives the remaining width,
the segment group receives 240, and the action keeps its content width. The group
must be bounded before its items divide that width. Pass the modifier through an
extracted helper; setting only its height does not constrain its width.

```html
<div class="search-row">
  <sui-search-field id="example-search" placeholder="Search nodes"></sui-search-field>
  <sui-segment-control
    id="example-filter"
    options="All,Ready,Error"
    selected-index="0"
    size="regular"
  ></sui-segment-control>
  <sui-button id="example-trace" size="small"><sui-text text="Trace"></sui-text></sui-button>
</div>
<style>
  .search-row {
    display: flex;
    width: 900px;
    align-items: center;
    gap: 8px;
  }
  #example-search {
    flex: 1;
    min-width: 0;
  }
  #example-filter {
    flex: 0 0 240px;
  }
  #example-trace {
    flex: none;
  }
</style>
```

Use the actual design's width bounds and supported window sizes; if the remaining
space cannot accommodate the search, resolve the design's narrow-layout behavior
rather than inventing a wrap rule. Preview checks do not verify Native measurement;
inspect the corresponding app row with all three controls visible.
