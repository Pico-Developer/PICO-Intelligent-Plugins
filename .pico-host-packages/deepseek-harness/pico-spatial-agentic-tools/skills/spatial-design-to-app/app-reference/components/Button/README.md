# Button — App restoration

Preview component: `sui-button`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `onClick`, `modifier`, `enabled`, `size`, `colors`, `leadingIcon`, `trailingIcon`, `contentPadding`, `shape`, `gap`, `interactionSource`, `content`.

Button defaults to Regular (minimum 81×48). Omitted sizes are not equal across families. For a coordinated group, explicitly pass each instance's accepted size using its own Defaults object; rows do not propagate it. Only omit size when the design leaves it unspecified and permits the component default. See [MixedIconActions](../IconButton/Examples.kt) for a Small command/toggle group with 18dp icons. Its size is an example choice, not a replacement default.

At the standard 48dp height, Regular renders a 24dp radius. Omit `shape` for the default contour. The current SDK passes 102dp to `RoundedCornerShape`, so a taller button can have a larger visible radius. Restore an explicit Preview `corner-radius` through `shape = RoundedCornerShape(radius.dp)`, importing `androidx.compose.foundation.shape.RoundedCornerShape`.

## Design to native mapping

| Design decision                   | Native implementation                                     |
| --------------------------------- | --------------------------------------------------------- |
| `text / default children`         | content; preserve explicit child structure                |
| `size`                            | ButtonDefaults.Max / Regular / Small / Min                |
| `corner-radius`                   | shape = RoundedCornerShape(radius.dp)                     |
| `shape-kind="rectangle"` / `"circle"` | `RectangleShape` / `CircleShape` passed to Button |
| `shape-kind="cut"` | `CutCornerShape(cut.dp)`; read cut from `corner-radius` or use 8dp |
| `shape-polygon` | Read the ordered percentage pairs from the Button. In `GenericShape`, scale x by width and y by height, move to the first vertex, line to each remaining vertex and close the path. Pass the result to `Button.shape`. |
| `disabled`                        | enabled = !disabled                                       |
| `slot="leading-icon" / slot="trailing-icon"`              | leadingIcon / trailingIcon lambdas                        |
| `container-color / content-color` | ButtonDefaults.buttonColors(containerColor, contentColor) |
| `content-padding` and per-side overrides | Pass `contentPadding = PaddingValues(...)`, preserving size and icon defaults on unspecified sides. |
| Button `gap="8"` | Pass `gap = 8.dp`. A gap on the parent belongs to its Row or Column. |
| `action="openRecordingPanel"` | Pass the screen callback as `Button(onClick = onOpenRecordingPanel)`. Read the bound handler when its behavior is needed. |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Button group layout

Restore the accepted group gap on its parent Row or Column using `Arrangement.spacedBy`; the design recommendation is 8dp. Horizontal peer buttons keep equal heights with an explicitly coordinated size tier. Vertical peer buttons keep equal widths within the accepted group width, using `Modifier.fillMaxWidth()` when the Preview stretches them to that width. Keep the group's actual width constraint and label-driven horizontal widths. Preserve complete labels and use the accepted stacking or wrapping arrangement when space is limited.

## Restoration notes and comments

Regular in the example is an example setting. Restore the accepted size; do not infer a new size. Button is a command, not a card, catalog tile or read-only detail container. Do not wrap ListItem in Button. Keep slot Text/Icons on component content color unless the design explicitly overrides them.

`ColoredCommand` in [Examples.kt](Examples.kt) passes the design's named background/foreground to `ButtonDefaults.buttonColors`. Child text and icons inherit that foreground; the SDK retains its enabled/disabled behavior. The color example keeps its explicit Regular size while changing colors. Use the accepted foreground/background pair; a background shown in a scene is not a Button property. Resolve any separately specified disabled appearance against the supported API rather than inventing a color parameter. See [Text and colors](../../common/text-and-colors.md#from-design-values-to-component-calls) for the design-value handoff.

The [slanted Save](../../../../pico-spatial-app-designer/design/design-reference/components/Button/preview.html#slanted-save) maps directly to `SlantedSave` in [Examples.kt](Examples.kt). For a button of width W and height H, its ordered vertices are (0.06W, 0), (W, 0), (0.94W, H), (0, H). Close the path and pass it as the Button shape. The coordinates stay relative to the physical top-left as the button resizes. Save uses default padding, colors and sizing. The recording console reuses this contour in both Button and Modifier.border. See RecordButton in the Kotlin example and the [pressed outline mapping](../../../../pico-spatial-app-designer/design/design-reference/modifiers.md#pressed-outline). Supply the ic_sound_wave painter and the caller’s callback that opens recording setup.


Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Retain Button's built-in interaction handling rather than adding a second clickable or hover wrapper. Web CSS focus rings and hover overlays are not native implementation instructions. For a restored custom shape, verify content clearance, visible feedback and enabled/disabled actions on the target runtime; Web checks alone do not establish native behavior.

Pass the owning screen's action to `onClick` (for example, `Button(onClick = onExport)`). The preview's status message only demonstrates activation. For decoration that responds to a press, observe the same source the Button receives:

```kotlin
// Inside a composable with an onExport callback.
// Import MutableInteractionSource and collectIsPressedAsState from
// androidx.compose.foundation.interaction, and remember from androidx.compose.runtime.
val source = remember { MutableInteractionSource() }
val pressed = source.collectIsPressedAsState()
Button(onClick = onExport, interactionSource = source) {
    Text(if (pressed.value) "Release to export" else "Export")
}
```

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.
