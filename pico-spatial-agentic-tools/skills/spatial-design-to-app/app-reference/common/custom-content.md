# Restore custom content

Use this guide for application-owned compositions and domain visuals. Read the region's Preview and functional notes, including its meaningful children, resources and relevant states. Direct supplied-source restoration uses the equivalent source structure and visual reference.

## Understand the whole region

`content` is an application-defined content unit, not an SDK component name. Its `purpose` can describe the composition, hierarchy and state intent; actual layout, appearance, text, assets and state changes belong in their fields. A click event or an HTML `<button>` does not select Native Button or its default appearance.

Locate the region by its stable Preview ID, then read its subtree. Identify primary and supporting content, visual markers, layout owners, independent actions and selection/loading/error changes. Reuse supplied artwork rather than redrawing a similar resource. Compare the actual composition before choosing implementation primitives.

Explicit design appearance takes precedence over defaults. Apply each declared
color, opacity and state to its owning content or visual part: system semantic
roles map to PicoTheme; named application colors remain separate app-owned values.
Use defaults only when the design and its established inheritance leave a property
unspecified. Do not replace declared chart/content colors with default text roles.
See [text and colors](text-and-colors.md) for the shared conversion contract.

## Restore the composition

| Design fact                                 | Implementation choice                                                    |
| ------------------------------------------- | ------------------------------------------------------------------------ |
| Row, column or stacking relationship        | Row, Column or Box preserving order, bounds and sizing relationships     |
| Separate title, supporting text or count    | Separate Text with its own typography, color and line behavior           |
| Image or Icon                               | Delivered resource with its declared size, fit/crop, tint and slot       |
| Simple visual marker or specialized drawing | Appropriate shape or drawing, preserving its recorded appearance         |
| Explicit `spatialui` child                  | Corresponding Native component with its supported props and slots        |
| Whole-region action                         | Click and hover on that region's actual hit target                       |
| Independent inner action                    | Separate target and callback with deliberate parent/child event handling |

Restore the region's layout and appearance first, then connect its interactions. Do not wrap a custom composition in SDK Button merely to obtain hover/click: its default fill, shape, padding, minimum dimensions and text treatment can replace the design. Preserve suitable SUI children inside an otherwise custom region.

Use [layout conversion](layout.md), [text and colors](text-and-colors.md) and [resource loading](resource-loading.md) for the API details. Apply parameters to their owners: parent gap is not child padding; a marker's tint is not the whole row's foreground; a supporting label is not a second title. Keep fixed, minimum, maximum and remaining-space dimensions distinct. Custom content has no implied Button/ListItem visual baseline.

## Connect state and interaction

Drive actual appearance and accessibility semantics from the same application state. `selected` semantics alone does not change a background, foreground or weight. Apply each declared `visualStates` difference to the owning node; text-state overrides merge with its base typography and partial overrides. Restore the base on deselection, and preserve simultaneous states affecting different parts.

Custom interactive regions can use Native spatial hover and click directly. Follow [custom hover](../capabilities/hover.md) and its callable examples: use the same actual hit target for hover/click, preserve shape and modifier order, and keep callbacks outside the hover DSL. Use the ordinary Native preset when custom feedback is unspecified; do not invent a fill to obtain hover. Only interactive regions need these behaviors. Existing SUI children keep their own feedback; avoid duplicate wrappers and callbacks. Preserve keyboard/focus, disabled behavior and accessible names/roles as applicable.

## Optional controller haptics

For an interaction that specifically calls for controller haptics, share the clickable's
interaction source. Use `controllerHapticFeedback` from
`com.pico.spatial.ui.foundation.haptic`, `MutableInteractionSource` from
`androidx.compose.foundation.interaction` and `LocalIndication` from
`androidx.compose.foundation`:

```kotlin
val interactionSource = remember { MutableInteractionSource() }
val actionModifier = Modifier.clickable(
    enabled = enabled,
    interactionSource = interactionSource,
    indication = LocalIndication.current,
    onClick = onClick,
).controllerHapticFeedback(interactionSource = interactionSource)
```

Apply this to the existing hit target, preserving its layout, shape and hover chain.
Here `enabled` and `onClick` are the region's existing state/action. Haptics are optional;
do not add another feedback wrapper around a native component that already owns it.

## Resolve missing information

- Use explicit design values and established inheritance from the matching revision.
- When a value is implicit in source, inspect that region's structure and computed styles in the relevant state. Resolve missing behavior from the functional notes or confirm the remaining decision.
- If sources conflict, resolve the revision/source conflict rather than silently choosing a default.
- If neither source defines the necessary result, identify the missing design decision and resolve it through the current handoff. Continue independent work.

Missing appearance information does not authorize substituting default Button. Conversely, an agent-generated Preview's unsupported styling does not authorize bypassing applicable design rules.

## Review the implementation

During acceptance review, compare the matching runtime state with Preview for structure, hierarchy, geometry, artwork, colors and state changes. Confirm hover/click hit targets where applicable. In a managed Dev Run, Critic owns this comparison after Builder implements the fully read region and delivers its candidate; standalone restoration retains the applicable comparison. Compilation, matching strings and control counts do not establish correspondence.
