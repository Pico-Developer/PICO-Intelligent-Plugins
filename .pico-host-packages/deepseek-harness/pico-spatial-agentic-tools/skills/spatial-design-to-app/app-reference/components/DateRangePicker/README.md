# DateRangePicker — App restoration

Preview component: `sui-date-range-picker`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `onStartSelected`, `onEndSelected`, `modifier`, `state`, `dateFormatter`, `colors`, `headerStyle`.

## Design to native mapping

| Design decision   | Native implementation                        |
| ----------------- | -------------------------------------------- |
| `start / end`     | state from rememberDateRangePickerState      |
| `range events`    | onStartSelected(Long) / onEndSelected(Long?) |
| `header / colors` | headerStyle / colors                         |

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

Keep start and end separate; incomplete range end may be null. Validation of the final range follows the accepted action.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

The report picker uses one action for the range. A new start invokes `onStartSelected(start)` followed by `onEndSelected(null)`; completing the range invokes only `onEndSelected(end)`. For a single page update per selection, read the updated start from state in the end callback. The event fields `selectedStartDateMillis` and `selectedEndDateMillis` use UTC midnight. A new start can change the displayed month; an end preserves it.

Trail reservation sets `primaryContentColor`, `selectedDateBackgroundColor` and `rangeBackgroundColor`. Range endpoints use the normal date text for their month.
