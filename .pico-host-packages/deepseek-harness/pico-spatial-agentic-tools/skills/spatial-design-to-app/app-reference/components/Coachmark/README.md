# Coachmark — App restoration

Preview component: `sui-coachmark-box`, `sui-coachmark`, `sui-simple-coachmark`, `sui-rich-coachmark`, `sui-image-coachmark`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `coachmark`, `modifier`, `showCoachmark`, `direction`, `gap`, `content`, `text`, `button`, `backgroundColor`, `cornerSize`, `image`, `title`, `buttons`, `padding`.

## Design to native mapping

| Design decision             | Native implementation                                                          |
| --------------------------- | ------------------------------------------------------------------------------ |
| Box slots `content` / `coachmark` | Wrap the target in `CoachmarkBox.content` and build the bubble in `coachmark`. |
| `show-coachmark`, `direction`, `gap` | `showCoachmark` (true), logical `CoachmarkDirection` (ToEnd), `gap` (8.dp). |
| Simple slots `text`, `button` | Required text lambda and optional button. |
| Rich slots `content`, `image`, `title`, `buttons` | Required body and three optional slots. Place the actions directly in the SDK buttons RowScope. |
| Image slots `image`, `button` and attribute `padding` | Required image, optional overlay button and image inset (8.dp by default). |
| `background-color`, `corner-size` | Pass `backgroundColor` and `cornerSize` to the bubble. Slot content inherits the SDK default foreground. |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

Simple/Rich/ImageCoachmark are CoachmarkScope extensions, not unrelated root popups. Do not wrap the entire page when a specific control is the accepted target.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

## Style adaptation

- Orion observatory uses a Rich hint below the Constellation lines control. The title slot stacks the 252 × 76dp Orion belt chart above its heading. Three gold stars identify the belt.
- Audio editor uses an Image hint below the clip’s Trim end handle. The waveform illustration occupies the image slot with an explicit 0dp inset for edge-to-edge artwork. Its close icon occupies the button slot.
- Each target owns a separate CoachmarkBox, initially visible. Dismiss one guide and tap its target to reopen it.

[Examples.kt](Examples.kt) shows both boxes. Supply orion-belt.svg to the title chart, trim-waveform.svg to the image slot and the close glyph to the button.
