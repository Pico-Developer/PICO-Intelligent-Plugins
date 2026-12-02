# Custom Hover

[Open the interactive Preview](preview.html). Read this guide when an application-owned interactive region needs pointing feedback. Inspect default, custom, grouped and disabled examples, then adjust the parameter lab. This is an effect attached to an existing target; it introduces no native component or extra design node.

## Choose the treatment

- Inherit the existing hover of built-in controls such as Button and ListItem. Do not add an outer effect to obtain the same feedback.
- For a custom clickable, selectable or toggleable region, start with native `Modifier.spatialHoverEffect()` (default preset), or select `SpatialHoverStyle.Highlight` when appropriate. The corresponding Web helper is described in [Runtime](../../runtime/README.md#spatialhovereffect).
- Use the custom DSL only for an explicit design need. Record both inactive and active values, the affected element and transitions. The lab's values are examples, not SDK defaults or approved comfort limits.
- Keep the visible shape, clip, pointing target and action region aligned. Ordinary read-only content should not imply an action. Disable feedback with the target and restore inactive values on exit.

## Native parameters

These capabilities are from `com.pico.spatial.ui.foundation.hover`. The Web lab exposes a useful subset; its slider limits are demonstration limits, not native constraints.

| Builder                                  | Meaning and units                                       | Default or supported behavior                                                                                                |
| ---------------------------------------- | ------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `scale(scale)` / `scale(scaleX, scaleY)` | Unitless scale; optional transform origin               | Origin defaults to center. Explicitly choose inactive and active values; no design recommendation range is established here. |
| `alpha(alpha)`                           | Opacity                                                 | Native clamps to 0–1.                                                                                                        |
| `offset(x, y)` / `offset(DpOffset)`      | Planar displacement in dp                               | X and Y default to 0dp. This DSL has no Z-offset parameter.                                                                  |
| `rotate(degree, origin)`                 | Rotation about Z in degrees                             | Origin defaults to center.                                                                                                   |
| `clipShape(shape, size, offset)`         | Rounded clipping shape, pixel `IntSize` and `IntOffset` | Offset defaults to zero. Native supports changing clip size and offset; the lab only demonstrates a full-size rounded clip.  |
| `animation(tween(...))`                  | Duration and delay in ms; cubic-bezier easing           | Explicit `tween()` defaults to 300ms, zero delay, FastOutSlowIn easing.                                                      |
| `animation(spring(...))`                 | Damping ratio, stiffness and delay in ms                | Native defaults use no-bounce damping and medium stiffness. Spring physics are not simulated in this Preview.                |

The DSL's unwrapped default animation is a 300ms linear tween. This differs from explicitly calling `tween()` with its easing default. Preset animations are system-owned; do not infer their values from either DSL default or the flat Web fallback.

Both active and inactive evaluations must declare the same number and types of builders, in the same order. Vary values rather than conditionally adding effects. Import `tween` and `spring` from the hover package, not Compose animation core.

```kotlin
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.foundation.hover.spatialHoverEffect
import com.pico.spatial.ui.foundation.hover.tween

// Inside a composable; onSelect is the application's callback.
Box(
    Modifier.size(240.dp, 144.dp)
       .clip(RoundedCornerShape(16.dp))
       .spatialHoverEffect { context ->
            animation(tween(durationMillis = 180)) {
                scale(if (context.isActive) 1.04f else 1f)
                offset(y = if (context.isActive) (-4).dp else 0.dp)
                alpha(if (context.isActive) 1f else 0.8f)
            }
        }
       .clickable(onClick = onSelect)
)
```

The dimensions and effect values above are explicit example choices. Keep native spatial hover as the effect implementation; browser pointer listeners in the Preview only simulate its appearance. Native hover runs outside the application process: do not put sound playback, business actions or vibration side effects in the DSL.

## Groups and disabled targets

Use `SpatialHoverEffectGroup.obtain()` with `spatialHoverEffectGroup(group)` when several descendants must respond together. The Preview's grouped image and caption demonstrate the visual intent, not system hit testing. A group can have trigger/responder roles; choose them only when the composition needs them. Disabling a group's association on a child does not remove a group inherited from its parent.

`spatialHoverEffect(enabled = false)` suppresses that preset modifier; `disableSpatialHoverEffect` provides subtree opt-out. Disable the action separately as well. Avoid accumulating another effect around a built-in control.

## Preview and design handoff

The default demo uses the existing approximately 12% white Web helper. The custom lab uses CSS transforms, opacity, rounded clipping and cubic-bezier transitions; px approximates dp here. It does not reproduce gaze/ray activation, compositor rendering, spatial hit testing, group arbitration or native spring physics. Focus and the pinned-state checkbox are inspection aids. Reduced-motion mode removes lab transitions.

Record on the owning target: default preset or custom treatment; inactive/active values and units; enter/exit timing; clip; group membership; disabled behavior and associated action. Preserve these decisions in the functional notes. Keep browser-only lab controls out of the application design. Native behavior remains unverified until device validation.

For application Preview usage of the default effect, follow [Runtime](../../runtime/README.md#spatialhovereffect). The parameter lab is a reference example, not an extension of `window.spatialHoverEffect(element)`.
