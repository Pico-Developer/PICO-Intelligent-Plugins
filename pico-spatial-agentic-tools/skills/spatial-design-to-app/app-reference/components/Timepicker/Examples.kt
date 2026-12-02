package com.example.appreference.timepicker

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*

@Composable
private fun WheelLabels(labels: List<String>, gap: Dp = 16.dp, color: Color = PicoTheme.colorScheme.labelTertiary) {
    Row(Modifier.width(416.dp), horizontalArrangement = Arrangement.spacedBy(gap)) {
        labels.forEach { label ->
            Text(label, modifier = Modifier.weight(1f), color = color, textAlign = TextAlign.Center)
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun BasicTimepickers(onHour: (Int) -> Unit, onMinute: (Int) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
        FlowRow(horizontalArrangement = Arrangement.spacedBy(32.dp), verticalArrangement = Arrangement.spacedBy(32.dp)) {
            DefaultTime()
            ReminderTime(onHour, onMinute)
        }
        FlowRow(horizontalArrangement = Arrangement.spacedBy(32.dp), verticalArrangement = Arrangement.spacedBy(32.dp)) {
            for (rows in listOf(5, 3)) {
                Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
                    Text("$rows rows · ${44 * rows}dp", style = PicoTheme.typography.titleMedium)
                    WheelLabels(listOf("Hours", "Minutes"))
                    Timepicker(
                        config = TimepickerConfig.create(
                            hour = TimepickerElement.hours("h"),
                            minute = TimepickerElement.minutes("min"),
                            rowNumber = rows,
                        ),
                    )
                }
            }
        }
    }
}

@Composable
fun DefaultTime() {
    Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Text("Default", style = PicoTheme.typography.titleMedium)
        WheelLabels(listOf("Hours", "Minutes", "Seconds"))
        Timepicker()
    }
}

@Composable
fun ReminderTime(onHour: (Int) -> Unit, onMinute: (Int) -> Unit) {
    var hour by remember { mutableStateOf<Int?>(null) }
    var minute by remember { mutableStateOf<Int?>(null) }
    Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Text("Reminder time", style = PicoTheme.typography.titleMedium)
        WheelLabels(listOf("Hours", "Minutes"))
        Timepicker(
            config = TimepickerConfig.create(
                hour = TimepickerElement.hours("h"),
                minute = TimepickerElement.minutes("min"),
            ),
            onHoursChanged = {
                hour = it
                onHour(it)
            },
            onMinutesChanged = {
                minute = it
                onMinute(it)
            },
        )
        if (hour != null && minute != null) {
            Text("Reminder time: " + hour.toString().padStart(2, '0') + ":" + minute.toString().padStart(2, '0'))
        }
    }
}

@Composable
fun DarkroomExposure(onMinute: (Int) -> Unit, onSecond: (Int) -> Unit) {
    Column(
        modifier = Modifier.background(Color(0xFF45222A), RoundedCornerShape(16.dp)).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Text("Exposure time", color = Color(0xFFF6DDCF), style = PicoTheme.typography.titleMedium)
        WheelLabels(listOf("Minutes", "Seconds"), gap = 12.dp, color = Color(0xFFDEC3C4))
        Timepicker(
            config = TimepickerConfig.create(
                minute = TimepickerElement.minutes("min"),
                second = TimepickerElement.seconds("s"),
            ),
            onMinutesChanged = onMinute,
            onSecondsChanged = onSecond,
            gap = 12.dp,
            colors = WheelPickerDefaults.wheelPickerColors(
                itemTextColor = Color(0xFFDEC3C4),
                selectedTextColor = Color(0xFF422618),
                selectedIndicatorColor = Color(0xFFEABD76),
            ),
        )
    }
}
