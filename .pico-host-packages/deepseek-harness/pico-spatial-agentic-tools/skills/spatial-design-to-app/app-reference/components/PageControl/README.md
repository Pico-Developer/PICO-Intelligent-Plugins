# PageControl — App restoration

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

Use the page index as the source of truth for both content and indicator. In the Preview, showStep receives the zero-based clicked index; the user-facing step number is index + 1. In Compose update the owner’s index in onClickAction, or navigate the existing pager. At zero pages omit the control. The SDK requires explicit values even though the preview runtime supplies fallbacks.

[Examples.kt](Examples.kt) shows the bound page, icon slot and long/disabled variants. Placement uses the [shared layout rules](../../common/layout.md). ProgressPageControl reads current-progress into its currentProgress lambda separately.

## Wetland postcards

The three dots select Boardwalk, Creek Bank and Far Bank in that order. Each page pairs an image with its place name. The card owns the 16dp corners, dark teal background and cropped 2:1 photo. PageControl sits below the caption and overrides only the dot colors (selected `#FFE59A`, others `#71898B`).

The preview binds `action="showPostcard"` to the zero-based `select.detail.index`. In Compose, store that index once and use it for the image, caption and `currentIndex`. Use the existing boardwalk.webp, creek-bank.webp and far-bank.webp assets as painters.

## ProgressPageControl

Declare `total-dots`, zero-based `current-index` and `current-progress` explicitly. For example, index 2 and progress 0.5 mark page three as halfway through. The SDK reads `currentProgress = { 0.5f }` for a snapshot or a lambda reading observable playback state. The caller controls playback and page changes. The optional Preview action receives the clicked page index through the select event and maps to onClickAction(Int).

The current marker fills from one dot diameter at 0% to two at 100%. Selected-color paints the fill; unselected-color paints both the remaining track and other dots. The visible count defaults to 16. This variant has no selected-icon slot.

MuseumAudioGuide in [Examples.kt](Examples.kt) takes the progress reader and page callback from its caller. The card owns the paper background; the indicator owns the two marker colors.
