package com.example.appreference.datepickerdialog

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.paint
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.tokens.LocalTokensBearer
import com.pico.spatial.ui.design.windows.DatePickerDialog

@Composable
fun DefaultDateField(initialDate: Long, formatDate: (Long) -> String) {
    EditableDateField("Choose date", "Choose a date", initialDate, formatDate)
}

@Composable
fun BirthdayField(initialDate: Long, formatDate: (Long) -> String) {
    val radius = LocalTokensBearer.current.dimension.RadiusLarge
    EditableDateField(
        "Birthday", "Edit birthday", initialDate, formatDate,
        dialogModifier = Modifier.background(Color(0xECFFE5CF), RoundedCornerShape(radius)),
        headerStyle = HeaderStyle.Navigation(yearSwitchable = true),
        selectedFill = Color(0xFFEDBC98),
        saveFill = Color(0xFF77472F),
        confirmLabel = "Save",
    )
}

@Composable
fun DepartureField(initialDate: Long, formatDate: (Long) -> String, map: Painter) {
    val radius = 20.dp
    EditableDateField(
        "Departure", "Choose departure date", initialDate, formatDate,
        dialogModifier = Modifier.clip(RoundedCornerShape(radius))
            .paint(map, sizeToIntrinsics = false, contentScale = ContentScale.Crop),
        cornerRadius = radius,
        selectedFill = Color(0xFFAECFBA),
        saveFill = Color(0xFF31594E),
        cancelFill = Color(0xFF51695D),
        cancelText = Color.White,
        confirmLabel = "Save",
    )
}

@Composable
private fun EditableDateField(
    label: String,
    title: String,
    initialDate: Long,
    formatDate: (Long) -> String,
    dialogModifier: Modifier = Modifier,
    cornerRadius: Dp = LocalTokensBearer.current.dimension.RadiusLarge,
    headerStyle: HeaderStyle = HeaderStyle.Navigation(true),
    selectedFill: Color = Color.Unspecified,
    saveFill: Color = Color.Unspecified,
    cancelFill: Color = PicoTheme.colorScheme.fillTertiary,
    cancelText: Color = PicoTheme.colorScheme.labelPrimary,
    confirmLabel: String = "Confirm",
) {
    var saved by rememberSaveable(initialDate) { mutableLongStateOf(initialDate) }
    var open by rememberSaveable { mutableStateOf(false) }
    Row(
        Modifier.fillMaxWidth().clickable { open = true }.padding(16.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(label)
        Text(formatDate(saved))
    }
    if (open) {
        val draft = rememberDatePickerState(initialSelectedDateMillis = saved)
        DatePickerDialog(
            onDismissRequest = { open = false },
            modifier = dialogModifier,
            cornerRadius = cornerRadius,
            title = { Text(title) },
            negativeButton = {
                Button(
                    onClick = { open = false },
                    colors = ButtonDefaults.buttonColors(
                        containerColor = cancelFill,
                        contentColor = cancelText,
                    ),
                ) { Text("Cancel") }
            },
            positiveButton = {
                Button(
                    onClick = {
                        draft.selectedDateMillis?.let { saved = it }
                        open = false
                    },
                    colors = ButtonDefaults.buttonColors(
                        containerColor = saveFill,
                        contentColor = if (saveFill == Color.Unspecified) Color.Unspecified else Color.White,
                    ),
                ) { Text(confirmLabel) }
            },
        ) {
            DatePicker(
                state = draft,
                onDateSelected = {},
                headerStyle = headerStyle,
                colors = DatePickerDefaults.datePickerColors().copy(selectedDateBackgroundColor = selectedFill),
            )
        }
    }
}
