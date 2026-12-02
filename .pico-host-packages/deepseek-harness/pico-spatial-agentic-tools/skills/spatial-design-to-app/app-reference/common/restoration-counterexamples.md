# Restoration counterexamples

Read the cases relevant to the region before implementing it. Use the applicable design materials: extracted Figma structure and visual references, or reviewed Preview pages/states and functional notes, together with delivered resources; the examples identify restoration mistakes rather than new application defaults.

In a managed Dev Run, Builder applies the implementation guidance while reading and coding each region; Critic performs the systematic runtime comparisons described below. Builder may inspect a concrete problem during development without conducting a separate visual acceptance round. Standalone restoration retains applicable verification.

| Case                                                                                                  | Read when                                               |
| ----------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| [Text retained, composition flattened](#text-retained-composition-flattened)                          | Implementing cards, tool rows or tables                 |
| [Data retained, visual representation replaced](#data-retained-visual-representation-replaced)        | Implementing charts or other custom visuals             |
| [Delivered artwork left unused](#delivered-artwork-left-unused)                                       | Connecting icons and images                             |
| [Selected row actions made permanently visible](#selected-row-actions-made-permanently-visible)       | Restoring click-selected rows                           |
| [Explicit dialog color replaced by a default fill](#explicit-dialog-color-replaced-by-a-default-fill) | Restoring a designed dialog surface                     |
| [Outer size retained, inner bounds changed](#outer-size-retained-inner-bounds-changed)                | Translating layout constraints                          |
| [Gradient replaced by a uniform scrim](#gradient-replaced-by-a-uniform-scrim)                         | Restoring image readability overlays                    |
| [Weight used outside its owning Row or Column](#weight-used-outside-its-owning-row-or-column)         | Extracting layout helpers or fixing unresolved `weight` |

## Weight used outside its owning Row or Column

**Mistake:** An ordinary helper puts `.weight(1f)` on its root without a
RowScope/ColumnScope receiver. Calling the helper from a Row does not pass that
Kotlin receiver into its body:

```kotlin
@Composable
fun ChainCard(label: String) {
    Column(Modifier.weight(1f)) { Text(label) } // No owning scope here.
}
```

**Restore:** Read [layout conversion](layout.md). Allocate weight at the owning
Row/Column call site, pass the Modifier into the helper and apply it on its root.
An explicit scope receiver is also valid when the helper intentionally requires
that parent. Do not add a guessed top-level `weight` import.

```kotlin
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import com.pico.spatial.ui.design.Text

@Composable
fun ChainCard(label: String, modifier: Modifier = Modifier) {
    Column(modifier) { Text(label) }
}

@Composable
fun ChainRow() {
    Row {
        ChainCard("Target", Modifier.weight(1f))
        ChainCard("Decision", Modifier.weight(1f))
    }
}
```

**Check:** Compile the affected call site and helper together. Inspect receiver
scope and modifier forwarding before broad SDK discovery. Preserve layout meaning
while repairing imports: `fillMaxHeight` and `fillMaxSize` are different sizing
operations. If `fillMaxHeight` is unresolved, check its explicit
`androidx.compose.foundation.layout.fillMaxHeight` import before changing the
call just to make compilation pass.

## Text retained, composition flattened

**Mistake:** A proxy-group card's title, strategy and path remain as three lines, but its trailing current-node Chip, divider and selected appearance disappear. A node table retains values but loses its header and column anchors.

**What is lost:** Independent visual roles, information grouping, state emphasis and comparison across rows. Matching strings or control counts does not establish restoration.

**Restore:** Preserve the authored regions, parent/child order, slots, column geometry and text hierarchy from the applicable structure and visual reference. Check that every visible control and independent information element has its intended place. Resolve an incomplete design record through the existing handoff. See [layout conversion](layout.md).

## Data retained, visual representation replaced

**Mistake:** A grid-backed, two-line trend chart becomes a character sparkline, or its plot proportions and legend placement change substantially while the numbers remain correct.

**What is lost:** The designed representation, scale relationships and information hierarchy. Working state changes alone do not preserve these properties.

**Restore:** Combine the source design's structure, visual parameters and state descriptions with its corresponding visual reference (Figma, or reviewed Preview). Consult the matching page/state for proportions, density, hierarchy or motion not sufficiently conveyed by the record; surface material ambiguity rather than selecting a different representation. Choose the implementation method while preserving the design's key visual characteristics, then compare the corresponding running state.

## Delivered artwork left unused

**Mistake:** The delivered icon files exist, but navigation and action calls have only Text, or an application identity image uses only the launcher's foreground layer.

**What is lost:** Designed icon slots, state cues or the intended complete artwork. File existence is not evidence of use.

**Restore:** Connect the exact delivered artwork to the intended native slot, with the recorded dimensions, tint and state visibility. Follow [resource loading](resource-loading.md), then inspect the displayed result. If the file was never delivered, report and resolve that upstream gap through the existing resource path; do not silently omit the icon. The Designer's [missing-delivery case](../../../pico-spatial-app-designer/design/counterexamples.md#ce-006-preview-icons-without-delivered-files) describes that separate failure.

## Selected row actions made permanently visible

Clicking a row updates its `aria-selected` state. The design reveals its trailing
actions on selection:

```css
.tab-actions {
  opacity: 0;
}
.tab-row[aria-selected='true'] .tab-actions {
  opacity: 1;
}
```

Rendering the native actions permanently visible loses the selection condition.
Bind visibility to the clicked row's selection and retain the layout space
provided by the source opacity rule.

## Explicit dialog color replaced by a default fill

```css
.dialog-card {
  background: #f7f9fb;
}
```

Using `PicoTheme.colorScheme.fillLight` replaces the opaque design color with
a translucent fill that depends on the surface underneath. Apply the explicit
color to the card. Carry specified Button `container-color` and `content-color`
into the component's color parameters. Use the native defaults for unspecified
properties. See [text and colors](text-and-colors.md).

## Outer size retained, inner bounds changed

**Mistake:** A window matches the design dimensions, but a bounded content column expands to all available width, or proportional table columns become a flexible name column plus unrelated fixed widths.

**What is lost:** Content anchors, card proportions, wrapping and whitespace.

**Restore:** Carry the actual max/min bounds, alignment, column relationships and spacing into the layout. Compare internal regions as well as the window outline. Example values belong to their source design, not every application.

## Gradient replaced by a uniform scrim

**Mistake:** A banner's dark-to-transparent gradient becomes a fixed-width translucent rectangle, creating a hard vertical boundary over otherwise complete artwork. This is separate from artwork failing to cover the banner.

**Preview source:** The artwork overlay owns the gradient. The CSS supplies its exact stops:

```css
background: linear-gradient(
  90deg,
  rgba(15, 28, 43, 0.88) 0%,
  rgba(15, 28, 43, 0.34) 55%,
  rgba(15, 28, 43, 0) 77%
);
```

**Incorrect restoration:**

```kotlin
Box(Modifier.fillMaxHeight().fillMaxWidth(0.58f)
   .background(Color.Black.copy(alpha = 0.58f)))
```

**Restore:** Preserve direction, stop positions, colors, alpha and coverage. For the above source, use this overlay between the full-size image and foreground text in the banner's `Box`:

```kotlin
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color

@Composable
fun BoxScope.BannerReadabilityScrim() {
    val scrim = Color(0xFF0F1C2B) // Source-defined artwork overlay color.
    Box(Modifier.matchParentSize().background(Brush.horizontalGradient(
        0.00f to scrim.copy(alpha = 0.88f),
        0.55f to scrim.copy(alpha = 0.34f),
        0.77f to scrim.copy(alpha = 0.00f),
    )))
}
```

**Check:** Compare the corresponding runtime banner with the reviewed design for a continuous transition and unintended hard edges. Read the actual gradient in the region's CSS. If the required values cannot be recovered, resolve the design gap instead of substituting a uniform fill. These colors/stops belong to this example, not a global theme or default for every banner. Preserve an intentionally uniform scrim when that is what the source design specifies.

## Search field squeezed by an unbounded segment group

**Mistake:** A Row gives SearchField `weight(1f)` but places an unconstrained
SegmentControl beside it. SegmentItems divide the available width, leaving little
or no width for the search and trailing action. All controls exist in source, but
only the segments remain visible; a wrapping placeholder can also distort height.

A particularly misleading rewrite keeps `SearchField(modifier = Modifier.weight(1f), ...)` but
changes the sibling from `width(360.dp)` to `widthIn(min = 360.dp)`. The minimum
allows the segment group to grow and consume space the search depends on. A helper
that discards its incoming width modifier can produce the same failure.

**Restore:** If the design declares fixed search and filter widths, restore both
with `width`. Use `weight` only for a design-declared flexible remainder, with the
other children bounded accordingly. Pass the Modifier through every helper.
`widthIn` remains appropriate for actual design min/max constraints. Verify the
search input, filter labels and actions together in the affected Native page. See the paired
[search/filter example](../components/SegmentControl/README.md#search-field-beside-segments).
Check the Native row separately from Preview. In Preview, `options` is the accepted
SegmentControl attribute; `items` does not render its options. Fixing that Preview
error does not fix an independently incorrect Native width allocation.

## Web fills the width; Native shrinks to content

**Mistake:** A diagnostic card fills the Preview page but becomes a short card in
Compose. The Preview relies on normal CSS layout rather than an explicit width:

```html
<div class="page">
  <div class="diagnostic-card">Diagnostic context and actions</div>
</div>
```

An ordinary in-flow block `div` with auto width normally fills the containing block's
available width. Likewise, a flex column's default cross-axis stretch can fill an
auto-width child. A plain Compose Column does not supply that same horizontal
stretch to its children. Preserve the relationship explicitly:

```kotlin
Column {
    Card(Modifier.fillMaxWidth()) { /* Diagnostic context and actions */ }
}
```

Here Card is the application's helper and must forward its modifier. In a Column,
`weight(1f)` allocates remaining **height**, not horizontal fill. In a Row, weight
can allocate remaining width; it is not a universal translation of a block div.
`display:inline-block`, `width:fit-content`, bounded cards and explicit non-stretch
alignment may intentionally hug content. Do not make every Card fill the parent.
Measured equal edges are evidence to check with the parent CSS/design, not permission
to freeze the current pixel width as `widthDp`.

## Declared chart color replaced by a text role

**Mistake:** A `domain_visual` chart declares blue `pathAccent` bars and 0.42 opacity
for one series, but its boxes use `PicoTheme.colorScheme.labelSecondary`. The chart
keeps numbers and rectangles while losing series appearance.

**Restore:** Use the declared app-owned color on the corresponding parts, retaining
color space, opacity and state changes. Ordinary text may still use labelSecondary.
A token's declaration alone does not prove it is applied to the plot. Follow
[text and colors](text-and-colors.md); neither custom content nor domain visuals
have an implied monochrome component baseline.
