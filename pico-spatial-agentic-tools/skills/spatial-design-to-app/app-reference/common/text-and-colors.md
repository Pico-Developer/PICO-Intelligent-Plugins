# Text and color conversion

A token is a named style, not an LLM token. `bodyMedium` maps to `PicoTheme.typography.bodyMedium`; `labelSecondary` maps to `PicoTheme.colorScheme.labelSecondary`. Use the exact accepted token. Keep `PicoTheme { ... }` and its native ColorScheme unchanged; named custom design colors are separate app-owned values, not replacements for native roles.

## Native color and typography members

Access these native members through `PicoTheme.colorScheme` and
`PicoTheme.typography`. This table supplies API names, not new appearance
requirements or fixed RGB/font-size values.

| Color group | Native members                                                                            |
| ----------- | ----------------------------------------------------------------------------------------- |
| Fill        | `fillPrimary`, `fillSecondary`, `fillTertiary`, `fillLight`                               |
| Label       | `labelPrimary`, `labelSecondary`, `labelTertiary`, `labelQuaternary`, `labelPrimaryLight` |
| Hover/press | `lightenHover`, `lightenPressed`                                                          |
| Status      | `error`, `alert`, `passable`                                                              |
| Interaction | `interaction`                                                                             |
| Divider     | `dividerLine`                                                                             |

Use `error`, `alert` and `passable` for the native error, warning and success
roles where the design calls for them. `systemError`, `systemWarning`,
`systemSuccess`, `systemInfo` and `linePrimary` are common guessed names, not
members of this ColorScheme. There is no automatic `systemInfo` alias:
`interaction` is an interaction role, not a replacement for all informational
text or chart colors. Preserve the declared role or named application color.

| Typography group | Native members                                                                                  |
| ---------------- | ----------------------------------------------------------------------------------------------- |
| Body             | `bodyLarge`, `bodyLargeMultiline`, `bodyMedium`, `bodyMediumMultiline`, `bodySmall`, `bodyTiny` |
| Display          | `displayLarge`, `displayMedium`, `displaySmall`                                                 |
| Headline         | `headlineLarge`, `headlineMedium`, `headlineSmall`                                              |
| Label            | `labelLarge`, `labelMedium`, `labelSmall`                                                       |
| Title            | `titleLarge`, `titleMedium`, `titleSmall`                                                       |

For example, use `PicoTheme.colorScheme.error` and
`PicoTheme.typography.bodyMediumMultiline` when the design selects those roles.
Component slots continue to inherit their own styles where unspecified.

## Application colors

Inherit the existing application theme and its established colors; for a new app without a theme requirement, retain system roles and component defaults. Do not invent a palette during restoration. Use custom colors only for the declared brand or content purpose and owning region/state. Event categories, charts, artwork and 3D materials may have their own colors without changing the UI theme. An absent custom palette is valid.

For a declared Display-P3 color, import `androidx.compose.ui.graphics.Color` and `androidx.compose.ui.graphics.colorspace.ColorSpaces`. Define each accepted custom color once in `AppColors.kt` with its declared lowerCamelCase name. Use named channels (including alpha) so the style checker can verify it. The shared style gate expects the historical `fixed-figma-color` marker on the color call. Cite the Preview declaration when it defines the color, or the actual design source for a value outside the Preview.

```kotlin
object AppColors {
    val brandAccent = Color( // design-style: fixed-figma-color design-doc.md brandAccent=#123456
        red = 18 / 255f,
        green = 52 / 255f,
        blue = 86 / 255f,
        alpha = 255 / 255f,
        colorSpace = ColorSpaces.DisplayP3,
    )
}
```

For a color defined in the reviewed Preview, derive both the native declaration and the
`--design-color` input from the same Preview source. When the checker requires 8-bit hex channels,
round each declared channel multiplied by 255 and keep the declared color space. For example,
`color(display-p3 1 0.982 0.948 / .48)` yields `#FFFAF27A` in RGBA order and a named-channel
Display-P3 constructor with `255/255f`, `250/255f`, `242/255f` and `122/255f`.

For source-based work, retain the actual token names, values, alpha and known color space. Do not assume Display-P3 from an image sample. Use native roles for declared system roles. Functional notes and `--design-color` hex inputs use #RRGGBB or #RRGGBBAA; Kotlin integer colors use 0xAARRGGBB, so convert the channel order explicitly. For example, #FF000080 becomes 0x80FF0000. A P3 color instead uses the named-channel constructor above with the declared space.

## From design values to component calls

Keeping `PicoTheme` does not restrict application content to the default gray appearance. Native roles retain their meaning; separately named application colors implement established brand/content choices through supported component parameters. Do not interpret "do not copy Web hex" as permission to discard those colors: browser scenery and simulated glass are different from accepted application colors.

Use the existing design record to identify the color's value, color space, owning region and relevant state. Declare the named value once as above, then pass it to the actual call. For example, when the design assigns `brandAccent` to a command's background, the callable example becomes:

```kotlin
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import com.example.appreference.button.ColoredCommand

@Composable
fun BrandAction(label: String, enabled: Boolean, acceptedForeground: Color, onClick: () -> Unit) {
    ColoredCommand(label = label, enabled = enabled,
        background = AppColors.brandAccent, foreground = acceptedForeground, onClick = onClick)
}
```

This uses `AppColors` defined above and the [Button example](../components/Button/Examples.kt), copied into the application's package. `acceptedForeground` is the design's paired foreground, not an instruction to force white or a default theme role onto every custom background. The example value is illustrative, not a new app palette.

The [navigation](../components/SideNavigation/Examples.kt) and [list](../components/ListItem/Examples.kt) examples take normal/selected palettes; the [text example](../components/Text/Examples.kt) maps selected typography tokens and accepts a content background/foreground. Pass only supported parameters and keep unspecified properties inherited.

Use the existing typography selection rules before applying overrides. Standard component slots inherit their styles; application text maps the selected token, including an existing multiline variant for paragraphs. An agent-authored size/line-height or font family without an applicable source exception is a design conflict to resolve, not a reason to copy arbitrary values or silently choose a different token.

An application content background is painted on its declared owner; a component surface uses its supported colors API; the system window material belongs to the container configuration. The text example is scoped to an established content surface and does not authorize new filled layout wrappers. Retain the selected material behavior and check the composition; do not automatically disable window material, repaint every wrapper or copy Web blur to achieve a custom color.

## Inheritance and partial overrides

When neither the design nor a documented component recommendation supplies a slot text style, write `Text(text)` and omit style/color so it inherits the owner. TitleBar primary-title weight and existing subtitle styling use the recommendations in its component material. Likewise omit Icon.tint when the owner supplies content color. Do not force white text because a control is selected. Customize state colors through the owner's colors API when provided and preserve each foreground/background pair.

If the design only sets the text weight to 700, set only `fontWeight=FontWeight.Bold` on that text. Do not change the parent TitleBar's text style, subtitle or search. For unspecified values, the documented TitleBar baseline recommends primary-title weight 700 and SideNavigation recommends item minimum height 48dp, including text-only items. These are deliberate restoration recommendations, not values inferred from an example or supplied automatically by the SDK. Explicit design values override only the corresponding property.

App-owned text uses its declared typography/color. Partial sizeSp, weight and lineHeightSp overrides change only those values. Keep textBehavior line limits, wrap and overflow; do not add ellipsis to every label. A TitleBar's primary/subtitle IDs identify actual descendants, not assumed child positions or invented subtitle slots. Restore explicit scoped style evidence as recorded; do not manufacture it.

For custom `content` and `domain_visual.parts`, explicit design colors, opacity and
state appearance take precedence over default theme values. Do not replace a blue
`pathAccent` plot with `labelSecondary` merely because it uses custom Box elements.
Map declared system roles to PicoTheme and declared application colors to app-owned
tokens; inherit or use defaults only for genuinely unspecified properties. Preserve
color space as well as channel values. A declaration check does not prove the token
is used by the intended region; see the [chart counterexample](restoration-counterexamples.md#declared-chart-color-replaced-by-a-text-role).

## Surfaces and traceability

Restore backgrounds, borders and material composition from the actual design, including state differences. Distinguish application content from component-owned surfaces and system window material; a brand color alone is not a reason to add a fill or border. Use the owning region to trace custom content and titles during review.

A part with only state fills gets no invented default fill. Keep semantic headings and their accepted typography; apply ordinary content rules to other text. Keep typography warnings and their design source for review; do not shrink accepted titles to clear a warning. Traceability is not proof of runtime rendering.

## Wide-gamut windows

When the design uses wide-gamut colors, on API 26+, request wide gamut for the Activity in the manifest with `android:colorMode="wideColorGamut"`. Augment, Subwindow and independent Dialog contents have their own Window; apply this helper at each content root. Import `ActivityInfo`, `Build`, `Window`, `View`, `LocalView`, `DisposableEffect`, and `DialogWindowProvider` from their Android / Compose packages. Do not substitute `activity.window` for the dialog window.

```kotlin
@Composable
fun EnableWideGamutWindow() {
    val view = LocalView.current
    DisposableEffect(view) {
        var current: View? = view
        var target: Window? = null
        while (current != null) {
            if (current is DialogWindowProvider) {
                target = current.window
                break
            }
            current = current.parent as? View
        }
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            target?.colorMode = ActivityInfo.COLOR_MODE_WIDE_COLOR_GAMUT
        }
        onDispose { }
    }
}

Subwindow {
    EnableWideGamutWindow()
    // Accepted content using AppColors / native roles / inherited colors.
}
```

Use the same helper inside Augment and independent Compose Dialog content. A normal in-window panel shares its host configuration. This requests wide-gamut output; confirm the result on the target PICO device. It does not change the meaning of sRGB colors or image assets.

## Focused color review

Check declared custom tokens for matching name, RGB, alpha and Display-P3 construction, and review call sites for colors or fills absent from the design. Do not ban sRGB throughout the project: SDK roles, default inheritance, existing unrelated resources and image colors are outside this custom-token check. Source checks do not establish the displayed color; use visual/runtime evidence when needed for the task.
