# Custom interaction hover

Built-in components provide their own interaction feedback. Do not add another hover wrapper to ListItem, Button or other controls that already own it. An app-owned custom clickable/selectable/toggleable region uses spatialHoverEffect on the same hit target, including when its accepted background is transparent.

Use [HoverExamples.kt](HoverExamples.kt) for complete imports and callable preset, custom, spring and group examples. The basic custom target also remains in [Examples.kt](Examples.kt). Keep shape/accepted fill → spatialHoverEffect → clickable order when these operations exist. Do not invent a fill or border to obtain hover. Preserve comments explaining the hit target and modifier order.

## Accepted design → Native mapping

Read the owning target's accepted treatment, inactive/active values, units, enter/exit transitions, clip, group and disabled behavior from the design material. Read the Preview and use the functional notes for intent. An omitted treatment on a custom interactive target uses the ordinary Native preset; loading these examples does not authorize custom animation values.

| Accepted decision             | Native restoration                                                                                                                                                            |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Default / Highlight preset    | `spatialHoverEffect()` / `spatialHoverEffect(style = SpatialHoverStyle.Highlight)`; style is from `com.pico.spatial.ui.graphics`                                              |
| Uniform / separate XY scale   | DSL `scale(value)` / `scale(x, y, origin)`; unitless, `TransformOrigin` uses fractions and defaults to center                                                                 |
| Opacity                       | `alpha(value)`; Native clamps to 0–1                                                                                                                                          |
| XY displacement               | `offset(x, y)` or `offset(DpOffset)`; dp, no Z parameter                                                                                                                      |
| Rotation                      | `rotate(degree, origin)`; degrees about Z, center origin by default                                                                                                           |
| Animated rounded clip         | `clipShape(RoundedCornerShape(...), size, offset)`; size is pixel `IntSize`, offset is pixel `IntOffset` (zero by default)                                                    |
| Tween                         | Hover-package `tween(durationMillis, delayMillis, easing)` or `bezier = CubicBezier(a,b,c,d)`; duration/delay in ms                                                           |
| Spring                        | Hover-package `spring(dampingRatio, stiffness, delayMillis)`; dimensionless damping, Native stiffness, delay in ms                                                            |
| Group membership              | Remember `SpatialHoverEffectGroup.obtain()`; attach `spatialHoverEffectGroup(group)` to related targets; use `group.behavior(Behavior.Trigger / Responder)` only if specified |
| Disabled preset               | `spatialHoverEffect(enabled = false)` plus disabled action                                                                                                                    |
| Disabled custom DSL / subtree | `disableSpatialHoverEffect(disabled = true)` plus disabled action; custom DSL overload has no enabled argument                                                                |

Use the shared layout conversion for accepted dimensions. Browser lab px only approximate dp. Convert a declared dp clip size/offset using current density; `context.size` already contains measured pixels. A full-size clip can use `context.size` directly. The ordinary `Modifier.clip` and a DSL animated clip have different roles: preserve the accepted resting shape and only animate the clip when specified.

## Animation and execution rules

Import `spring` / `tween` from `com.pico.spatial.ui.foundation.hover`, not Compose animation core. Explicit `tween()` defaults to 300ms, zero delay, FastOutSlowIn easing. Unwrapped DSL effects use a 300ms linear tween. Spring defaults are no-bounce damping and medium stiffness. Preset animations are system-owned; none of these defaults describe a preset's internal values. For an explicit cubic-bezier use the hover `CubicBezier` overload; avoid assuming arbitrary Compose easing functions are reproduced.

Each evaluation for active/inactive must declare the same number and types of effect builders in the same order. Branch on values, including transition parameters, rather than conditionally adding effects. On activation the active evaluation supplies the transition; on exit the inactive evaluation does. Examples' numeric values are demonstration choices, not global defaults or comfort limits.

Native hover executes outside the application process. Do not put audio, haptics or business actions in its DSL. Do not substitute hoverable plus animateFloatAsState, CSS listeners or a browser's pinned-state checkbox. Hover activation does not mean selected. Preserve action enablement independently of visual feedback.

Groups can connect artwork and caption without introducing another action. Disabling a child's group association with `enable = false` does not remove an inherited parent group. Validate actual hit testing, grouping and compositor animation on device; the browser reference does not reproduce them or spring physics.
