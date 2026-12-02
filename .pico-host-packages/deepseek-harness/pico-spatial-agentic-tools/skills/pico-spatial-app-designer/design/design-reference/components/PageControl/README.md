# PageControl

| Web | SDK | Default or behavior |
| --- | --- | --- |
| `total-dots` | `totalDots: Int` | Required, greater than zero. |
| `current-index` | `currentIndex: Int` | Required, zero-based. Out-of-range indices are clamped for display. |
| `action` and `select.detail.index` | `onClickAction: (Int) -> Unit` | Required callback. Bind the named action on the page. Clicking the current dot does not dispatch. |
| `slot="select-icon"` | `selectIcon` | Optional. Only the current dot is replaced. A child Icon inherits the highlight color. |
| `selected-color`, `unselected-color` | `pageControlColors(highLightColor = …, normalColor = …)` | Theme labelPrimaryLight and fillSecondary. |
| `dot-radius`, `dot-space`, `vertical-padding` | `PageControlDefaults.Spec.copy(dotRadius = …, dotSpace = …, verticalPadding = …)` | Defaults 4, 12 and 8dp. Item width is twice (radius + dotSpace), height is twice (radius + verticalPadding). |
| `max-display-count` | `maxDisplayCount` | Default 9. The limit is at least 5; smaller page sets show only their actual dots. |
| `disabled` | `enabled = false` | Enabled by default. |

[Basic preview](preview.html) compares default dots, a selected icon, a sliding window for 14 pages, and a disabled control. The neutral backdrop makes the default light dots visible. The five-step example changes the displayed instruction when a dot is activated.

ProgressPageControl is a separate component with a progress value and no selected-icon slot.

## Wetland postcards

The three dots select Boardwalk, Creek Bank and Far Bank in that order. Each page pairs an image with its place name. The card owns the 16dp corners, dark teal background and cropped 2:1 photo. PageControl sits below the caption and overrides only the dot colors (selected `#FFE59A`, others `#71898B`).

The preview binds `action="showPostcard"` to the zero-based `select.detail.index`. In Compose, store that index once and use it for the image, caption and `currentIndex`. Use the existing boardwalk.webp, creek-bank.webp and far-bank.webp assets as painters.

## ProgressPageControl

Declare `total-dots`, zero-based `current-index` and `current-progress` explicitly. For example, index 2 and progress 0.5 mark page three as halfway through. The SDK reads `currentProgress = { 0.5f }` for a snapshot or a lambda reading observable playback state. The caller controls playback and page changes. The optional Preview action receives the clicked page index through the select event and maps to onClickAction(Int).

The current marker fills from one dot diameter at 0% to two at 100%. Selected-color paints the fill; unselected-color paints both the remaining track and other dots. The visible count defaults to 16. This variant has no selected-icon slot.

[Progress preview](preview.html#progresspagecontrol) includes three manual progress presets and a museum label with a static playback value.
