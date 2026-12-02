# DatePicker

A month calendar. Width 416. Header 32 high, a 16 gap, the weekday row (32 high, 4 below), then 6 week rows of 32dp days with 4 between rows: 296 high in all.

## Layout and colors
- Header `Navigation` (default): minimum-size icon buttons (38x32, transparent, `labelPrimary`) for previous and next year and month, with the month and year centered in `bodyLarge`. Header `Dropdown`: a content-width pill aligned to the calendar's start edge (left in LTR), with `labelLarge` text and a 16dp arrow. It opens a `Sheet` titled "Select Month" with a year wheel (0 to 4999) and a month wheel; the order follows the locale and uses locale-appropriate year/month unit labels.
- Weekday names are narrow, in `bodyMedium` and `labelQuaternary`; they start on the locale's first day of the week.
- Days are 32dp circles in `bodyMedium`. Days of the neighboring months are shown in `labelQuaternary` and can be picked. Today: `fillPrimary` with `labelPrimaryLight`. Selected: a `fillSecondary` circle fades in on spring `rapid`.
- Hover is the native spatial effect on a PICO device; the web build approximates it with the non-spatial fallback (12% white). Pressed draws the 12% overlay.

## When to use
- **Use for:** choosing one date: birthday, deadline, appointment.
- **Don't use for:** a range (use `DateRangePicker`), a time (use `Timepicker`), a date typed faster than it is found (use `TextField`).
- **Alternatives:** `DateRangePicker`, `Timepicker`, `WheelPicker` for custom lists.
- **Do:** embed `DatePicker` directly in a page or form when there is room for the calendar; use `DatePickerDialog` for a modal selection flow, or `Sheet` when the surrounding task calls for one. Show the chosen date outside the calendar and use the dropdown header when jumping years is common.
- **Don't:** squeeze the full calendar into a small area or combine both header styles in one picker.

## Inline calendar and dialog

`DatePicker` is the calendar content. Both `Navigation` and `Dropdown` are valid inline variants: they stay in the normal page layout and do not create a modal surface. The month/year header belongs to the calendar; it is not a dialog title. Listen to `date-select` to use the inline selection in the page or form.

## Web API
- `selected="YYYY-MM-DD"` initializes the selected day (default empty). `year` and `month` together initialize the displayed month; they default to the selected month, or the current month for an empty selection.
- `header-style="Navigation"` (default) shows month and year arrows. `year-switchable="false"` removes the year arrows. `Dropdown` opens the year/month wheels.
- `year-selection-skeleton` supports `yMMMM` (default), `yMMM`, `yMM` and `yM` for the localized month heading. `locale` selects the preview language and week start. Custom formatter code belongs to the app.
- `primary-content-color` colors the month title and ordinary dates (`content-color` is also accepted). `week-text-color` colors weekday headings and `inactive-date-color` colors adjoining months. `today-background-color` and `today-text-color` style today; `selected-date-background-color` overlays the selected day. `selected-non-today-text-color` overrides its text only for a selected day other than today. `range-background-color` is visible only on a range picker.
- `action` names the page handler for `date-select`. The event supplies `detail.selectedDateMillis` (UTC midnight) alongside `date`, `year`, `month` and `day`.
## Preview and shared rules

[Open this family’s preview](preview.html). Navigation and Dropdown appear side by side and wrap on narrow screens. Both start on 13 October 2026. Field visit places the heading above a pale green panel. The picker uses its default header and uses a mint selection with dark date text, including when today is selected. Unselected today uses white on deep green. Calendar dimensions and internal spacing retain the SDK defaults. Any added Plan recommendation sets its overrides explicitly. See [general rules](../../general-rules.md), [local icons](../../assets/icons/README.md), and [browser/native limitations](../../runtime/README.md#browsernative-differences).

## DatePickerDialog

[Default usage and style adaptation](preview.html#date-picker-dialog-examples). Supply a picker in the required `content` slot. Optional slots are `title`, `negative-button` and `positive-button`. The button row aligns to the end with an 8dp gap.

The caller handles `dismiss-request` and controls visibility. Outside click and Escape (Preview equivalent of Back) each require an explicit opt-in. The 480dp panel uses Thickest material and the theme’s large radius. `corner-radius` overrides its radius; `follow-viewpoints` defaults to All and is passed to the native Volume.

Click the birthday row to edit its value on a tinted panel (`surface-tint`). Avoid `Dropdown` in styled dialogs because its year and month wheels use the SDK theme and can clash with the dialog colors. Departure uses a local map (`surface-image`, default cover) clipped to the panel radius. Save commits the current selection; Cancel discards it.
