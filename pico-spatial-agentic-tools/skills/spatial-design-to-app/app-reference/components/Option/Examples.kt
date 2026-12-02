package com.example.appreference.option

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.GenericShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.paint
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*

@Composable
fun Choice(selected: Boolean, onSelected: (Boolean) -> Unit, label: String) {
    Option(selected = selected, onSelectChange = onSelected) { Text(label) }
}

@Composable
fun PlaybackOutput() {
    var output by remember { mutableStateOf("Headphones") }
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        for (name in listOf("Headphones", "Speakers")) {
            Choice(output == name, { if (it) output = name }, name)
        }
    }
}

@Composable
fun ExportContents() {
    var parts by remember { mutableStateOf(setOf("Captions")) }
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        for (name in listOf("Captions", "Chapters")) {
            Choice(name in parts, { parts = if (it) parts + name else parts - name }, name)
        }
    }
}

@Composable
fun Daylight(selected: Boolean, onSelected: (Boolean) -> Unit, sun: Painter) {
    Option(selected, onSelected, icon = {
        Icon(sun, contentDescription = null, modifier = Modifier.size(20.dp))
    }) { Text("Daylight") }
}

@Composable
fun InkFinish(label: String, selected: Boolean, onSelected: (Boolean) -> Unit) {
    Option(
        selected, onSelected,
        shape = RoundedCornerShape(8.dp),
        colors = OptionDefaults.optionColors(
            checkedContainerColor = Color(0xFF823D2B), checkedContentColor = Color(0xFFFFF7E5),
            unCheckedContainerColor = Color(0xFFF3E6CB), unCheckedContentColor = Color(0xFF523E2B),
        ),
    ) { Text(label) }
}

private val TrackShape = GenericShape { size, _ ->
    moveTo(size.width * 0.08f, 0f)
    lineTo(size.width, 0f)
    lineTo(size.width * 0.92f, size.height)
    lineTo(0f, size.height)
    close()
}

@Composable
fun RaceFormat(label: String, selected: Boolean, onSelected: (Boolean) -> Unit, track: Painter) {
    val fill = if (selected) Color(0xFF253638) else Color(0xFFD4D5CB)
    Option(
        selected, onSelected,
        modifier = Modifier.clip(TrackShape).background(fill)
            .paint(track, sizeToIntrinsics = false, contentScale = ContentScale.Crop, alpha = 0.85f),
        shape = TrackShape,
        contentPadding = PaddingValues(16.dp),
        colors = OptionDefaults.optionColors(
            checkedContainerColor = Color.Transparent, unCheckedContainerColor = Color.Transparent,
            checkedContentColor = Color(0xFFFFF5CA), unCheckedContentColor = Color(0xFF282B2B),
        ),
    ) { Text(label) }
}
