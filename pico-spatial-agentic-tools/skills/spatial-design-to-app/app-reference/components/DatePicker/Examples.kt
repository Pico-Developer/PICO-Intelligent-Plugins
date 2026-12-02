package com.example.appreference.datepicker

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.graphics.Color
import com.pico.spatial.ui.design.*


@Composable
fun DateSelection(initialDate: Long?, onSelected: (Long) -> Unit) {
    val state = rememberDatePickerState(initialSelectedDateMillis = initialDate)
    DatePicker(onDateSelected = onSelected, state = state)
}

// Supply 13 October 2026 at UTC midnight to match the Preview.
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun HeaderComparison(initialDate: Long?, onSelected: (Long) -> Unit) {
    FlowRow(
        horizontalArrangement = Arrangement.spacedBy(32.dp),
        verticalArrangement = Arrangement.spacedBy(32.dp),
    ) {
        DateSelection(initialDate, onSelected)
        DatePicker(
            state = rememberDatePickerState(initialSelectedDateMillis = initialDate),
            onDateSelected = onSelected,
            headerStyle = HeaderStyle.Dropdown,
        )
    }
}

@Composable
fun FieldVisitDate(initialDate: Long?, onSelected: (Long) -> Unit) {
    Box(Modifier.background(Color(0xFFE7EFE8), RoundedCornerShape(16.dp)).padding(20.dp)) {
        DatePicker(
            state = rememberDatePickerState(initialSelectedDateMillis = initialDate),
            onDateSelected = onSelected,
            colors = DatePickerDefaults.datePickerColors().copy(
                primaryContentColor = Color(0xFF203E35),
                weekTextColor = Color(0xFF476458),
                inactiveDateColor = Color(0xFF4A6156),
                todayBackgroundColor = Color(0xFF235B49),
                todayTextColor = Color.White,
                selectedDateBackgroundColor = Color(0xFFA7D5B7),
            ),
        )
    }
}
