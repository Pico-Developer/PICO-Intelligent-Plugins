# Link — App restoration

Preview component: `sui-link`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `onClick`, `modifier`, `enabled`, `size`, `shape`, `colors`, `trailingIcon`, `semanticsContent`, `contentPadding`, `interactionSource`, `content`.

## Design to native mapping

| Preview | SDK |
| --- | --- |
| `slot="content"`, trailing Icon in `slot="trailing-icon"` | `content` and optional `trailingIcon` |
| `href` or `action` | Supply the destination or named handler in `onClick`. |
| `disabled`, `semantic-label` | `enabled = !disabled`, `semanticsContent` |
| `size` | `LinkDefaults.Regular` (default) or `LinkDefaults.Max` |
| `container-color`, `content-color` | `LinkDefaults.defaultColors().copy(…)`. Override only the specified colors. |
| `corner-radius` or `shape-polygon`, `content-padding` | `shape` and `contentPadding`. Omitted padding depends on size and presence of a trailing icon. |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

Invoke the accepted action or destination. A label-only visual change does not implement navigation.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

The three scenes set the background on the parent and the foreground on the Link. Read the named content slot as the SDK BoxScope and keep the trailing icon separate. Bind each action to its caller callback, such as `openTrailNotes` for the walking guide.
