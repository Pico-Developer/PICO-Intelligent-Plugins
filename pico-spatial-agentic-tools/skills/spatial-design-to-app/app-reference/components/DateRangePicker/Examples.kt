package com.example.appreference.daterangepicker

import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import com.pico.spatial.ui.design.DatePickerDefaults
import com.pico.spatial.ui.design.DateRangePicker
import com.pico.spatial.ui.design.rememberDateRangePickerState

@Composable
fun RangeSelection(initialStart: Long?, initialEnd: Long?, onStart: (Long) -> Unit, onEnd: (Long?) -> Unit) {
    val state = rememberDateRangePickerState(initialSelectedStartDateMillis = initialStart, initialSelectedEndDateMillis = initialEnd)
    DateRangePicker(onStartSelected = onStart, onEndSelected = onEnd, state = state)
}

@Composable
fun TrailReservation(initialStart: Long?, initialEnd: Long?, onRangeChanged: (Long, Long?) -> Unit) {
    val state = rememberDateRangePickerState(initialStart, initialEnd)
    DateRangePicker(
        state = state,
        onStartSelected = {},
        onEndSelected = { end ->
            state.selectedStartDateMillis?.let { start -> onRangeChanged(start, end) }
        },
        colors = DatePickerDefaults.datePickerColors().copy(
            primaryContentColor = Color(0xFF19392D),
            selectedDateBackgroundColor = Color(0xFF86C7A1),
            rangeBackgroundColor = Color(0xFFD6EBDE),
        ),
    )
}
