# Layout conversion

Read layout, hierarchy and state-specific changes from the actual design material. The table below maps the corresponding layout relationships to Native APIs. Preserve grouping wrappers that own layout. Do not insert wrapper padding, gaps or dimensions to make the result look balanced.

| Design decision                 | Compose implementation                                                                 |
| ------------------------------- | -------------------------------------------------------------------------------------- |
| column / row / stack            | Column / Row / Box preserving children order                                           |
| grid and columns                | corresponding grid or row grouping with declared column sizing; preserve equal columns |
| widthDp / heightDp              | declared width/height in dp; fixed differs from min/max                                |
| min/max dimensions              | widthIn / heightIn rather than silently fixing size                                    |
| numeric paddingDp               | padding(all = value.dp) on that owner                                                  |
| top/right/bottom/left paddingDp | absolutePadding(left, top, right, bottom); physical edges stay physical                |
| gapDp                           | parent Arrangement.spacedBy, not padding on every child                                |
| align                           | cross-axis alignment on the owning layout; row center is CenterVertically              |
| justify                         | main-axis arrangement, preserving declared distribution                                |
| grow / remaining space          | weight within the actual RowScope/ColumnScope                                          |
| marginTop=auto relationship     | consume remaining vertical space, not a guessed fixed gap                              |
| overflow                        | real scroll/lazy state for scroll; clip only when declared                             |
| appearance.opacity              | Modifier.graphicsLayer(alpha = acceptedOpacity) on the owning node                     |
| appearance.radiusDp             | component shape / cornerRadius; see [image clipping](resource-loading.md)              |

Preserve explicit design widths before choosing a search/filter composition. A fixed width maps to `width`, while a declared flexible remainder can map to `weight`. Do not substitute a minimum width or an elastic example for a fixed design width. When adapting the layout for a concrete window constraint, explain the adjustment and check the complete affected row. Trace size modifiers through extracted helpers to the actual component. See the [search/filter counterexample](restoration-counterexamples.md#search-field-squeezed-by-an-unbounded-segment-group).

For an unspecified value, use the recommendation documented by that component; where none is documented, preserve its Native baseline. Do not invent fill-parent or zero internal padding when the design does not establish it. Check layout relationships established by the Preview even when a property is implicit: ordinary auto-width block divs and flex-column stretch children can fill horizontally without an explicit width declaration. See the [Web fill counterexample](restoration-counterexamples.md#web-fills-the-width-native-shrinks-to-content). Read a component's own props for internal padding. `padding-end` changes only that edge; do not construct a PaddingValues that accidentally zeros undeclared edges. Native defaults and design recommendations are different things.

`Modifier.weight` is a `RowScope`/`ColumnScope` member extension, not a top-level import. Do not add `import androidx.compose.foundation.layout.weight`: it can resolve to an inaccessible internal property. Call it on the direct child inside the owning `Row`/`Column`, or give an extracted child function the actual scope receiver. For example:

```kotlin
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.ui.Modifier

@androidx.compose.runtime.Composable
fun RemainingRowSpace() {
    Row {
        Spacer(Modifier.weight(1f))
    }
}
```

For accepted visual opacity, including 0.3, use `Modifier.graphicsLayer(alpha = 0.3f)` with `androidx.compose.ui.graphics.graphicsLayer`. This restores that node's opacity through a graphics layer. Disabled feedback is a different concern: built-in controls own it, and custom disabled content uses `LocalDisableAlpha.current`. The shared style gate reserves literal `.alpha(0.3f)` for detecting hardcoded disabled feedback; use the explicit graphicsLayer mapping for design opacity.

## Ownership and comments

Keep TitleBar and SideNavigation outside ordinary body padding unless the design explicitly declares an outer inset. The body owns its accepted inset. Preserve the declared title/body gap; do not recreate a missing gap through Spacer, translation or wrapper padding. Parent sibling gap and component internal padding have separate owners. Restore domain_visual part layout as well as its fill and text.

For decorations, padding the container also shrinks a matchParentSize decoration. Keep the decoration over the outer bounds and pad only its content when that is the accepted relationship:

```kotlin
Box(modifier = modifier) {
    DecorationLayer(Modifier.matchParentSize()) // Covers the full outer bounds.
    Content(Modifier.padding(12.dp)) // Example explicit content inset.
}
```

This focused structural extract assumes app functions and an accepted decoration; it grants no new background. Follow [custom content restoration](custom-content.md) when selecting layouts and controls for a custom region. Restore its composition and appearance, then add hover/click on the actual target; SDK Button is not a generic interaction wrapper.

## Window content styling

The existing Column/Row/Box mappings also carry authored background, border, radius and image
decoration. No extra layout component is required. Reuse the appropriate root; do not force Box
or a new wrapper. See [surface decoration](surface-styling.md) for modifier order and coverage,
and [window backgrounds](../containers/planar.md) for
the distinction between app content decoration and native glass configuration.
