# DatePicker — App restoration

Preview component: `sui-date-picker`.

## Native calls and required context

Read [Examples.kt](Examples.kt) for complete imports and callable examples. Functions assume an existing `PicoTheme` and the owning container; supply app state/callbacks rather than copying the example labels or dimensions.

Native argument names: `onDateSelected`, `modifier`, `state`, `dateFormatter`, `colors`, `headerStyle`.

## Design to native mapping

| Design decision            | Native implementation                     |
| -------------------------- | ----------------------------------------- |
| `selected / year + month` | rememberDatePickerState / DatePickerState |
| `date-select`              | action handler → onDateSelected(detail.selectedDateMillis), UTC midnight   |
| `header-style`, `year-switchable` | `HeaderStyle.Navigation(true)` by default, or `Navigation(false)` / `Dropdown` |
| `year-selection-skeleton` | `DatePickerDefaults.dateFormatter(yearSelectionSkeleton = …)` |
| Default colors | `DatePickerDefaults.datePickerColors()` |
| `primary-content-color` (alias `content-color`; ordinary dates and month/year title) | `primaryContentColor` |
| Weekday heading foreground | `weekTextColor` |
| Inactive date foreground | `inactiveDateColor` |
| Selected date background | `selectedDateBackgroundColor` |
| Today background / foreground | `todayBackgroundColor` / `todayTextColor` |
| Selected non-today foreground | `selectedNonTodayTextColor` |
| Range background | `rangeBackgroundColor` |

These fields belong to `DatePickerColors`. SDK 6.2 exposes the custom factory as
`DatePickerDefaults.datePikerColors(...)` (note the spelling), while the no-argument default
factory is `datePickerColors()`. Confirm the target SDK signature when using another version.
Only override the fields declared by the design. A coral `content-color` does not imply a coral
selection background, and setting `selectedDateBackgroundColor` does not restore ordinary date
or title foreground. Keep each state's foreground/background pair distinct.

Layout fields use the [shared layout conversion](../../common/layout.md). Restore accepted explicit values; preserve the referenced component baseline for omitted properties. A property override changes only that property. Example choices do not create new defaults.

## Restoration notes and comments

Do not invent a selectedDateMillis parameter on DatePicker. Preserve timezone/date-only semantics and nullability in domain state. An accepted dialog wrapper uses DatePickerDialog.

Preserve meaningful existing implementation comments when adapting the examples. Keep `// design-node: <node-id>` adjacent to the actual call when source mapping needs it; use the owning Preview ID. Traceability comments do not prove arbitrary behavior.

## State, resources and completion

Use the actual bound value and dispatch the accepted action. Restore every declared child, callback and visibility state, including initially hidden content. Follow the [state/action contract](../../common/state-and-actions.md) and [resource loading](../../common/resource-loading.md). Do not add interactions, fields or visual values merely because an example shows them. Report relevant missing mappings, conflicting guidance and additional SDK lookups with their resolution or remaining impact.

The base examples compare navigation and dropdown headers. See the [dialog examples](../DatePickerDialog/README.md) for draft and committed values.

Give Navigation and Dropdown independent states initialized to the same date (13 October 2026 in the Preview). Field visit places the heading above a pale green panel. The picker uses its default header and uses a mint selection with dark date text, including when today is selected. Unselected today uses white on deep green. Convert the initial date and displayed month separately to UTC midnight; an omitted displayed month defaults to the selected month or the current month. Custom formatter implementations remain app code.
