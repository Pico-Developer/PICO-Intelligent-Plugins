package com.example.appreference.wheelpicker

import androidx.compose.runtime.*
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*


@Composable
fun Wheel(labels: List<String>, initial: Int, onSelect: (Int) -> Unit) {
    if (labels.isEmpty()) return
    val visibleRows = minOf(7, labels.size)
    WheelPicker(
        count = labels.size,
        getItemText = { labels[it] },
        rowNumber = if (visibleRows % 2 == 0) visibleRows - 1 else visibleRows,
        initialSelectedIndex = initial.coerceIn(labels.indices),
        onSelectedChange = onSelect,
    )
}

@Composable
fun WeightComparison() {
    Row(horizontalArrangement = Arrangement.spacedBy(40.dp), verticalAlignment = Alignment.Top) {
        Column {
            Text("Default · 7 rows · 308dp")
            WeightWheel { }
        }
        Column {
            Text("Compact · 3 rows · 132dp")
            WeightWheel(rowNumber = 3) { }
        }
    }
}

@Composable
fun WeightWheel(rowNumber: Int = 7, showWeight: (Int) -> Unit) {
    var selected by remember { mutableIntStateOf(62) }
    Column {
        WheelPicker(
            count = 51,
            getItemText = { (40 + it).toString() },
            modifier = Modifier.width(128.dp),
            rowNumber = rowNumber,
            initialSelectedIndex = 22,
            semanticsContent = "Weight",
            rightText = { Text("kg") },
            onSelectedChange = { index ->
                selected = 40 + index
                showWeight(selected)
            },
        )
        Text("Selected weight: $selected kg")
    }
}

@Composable
fun FilmSpeedWheel(showFilmSpeed: (Int) -> Unit) {
    val speeds = listOf(100, 200, 400, 800, 1600)
    var selected by remember { mutableIntStateOf(speeds[2]) }
    Column(
        modifier = Modifier.background(Color(0xFF352B24), RoundedCornerShape(12.dp))
            .padding(horizontal = 28.dp, vertical = 16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        WheelPicker(
            count = speeds.size,
            getItemText = { speeds[it].toString() },
            modifier = Modifier.width(160.dp),
            rowNumber = 5,
            initialSelectedIndex = 2,
            semanticsContent = "Film speed",
            leftText = { Text("ISO") },
            colors = WheelPickerDefaults.wheelPickerColors(
                selectedTextColor = Color(0xFF462C20),
                selectedIndicatorColor = Color(0xFFF3C695),
                itemTextColor = Color(0xFFF1D7C0),
            ),
            onSelectedChange = { index ->
                selected = speeds[index]
                showFilmSpeed(selected)
            },
        )
        Text("ISO $selected", color = Color(0xFFFFEAD6))
    }
}
