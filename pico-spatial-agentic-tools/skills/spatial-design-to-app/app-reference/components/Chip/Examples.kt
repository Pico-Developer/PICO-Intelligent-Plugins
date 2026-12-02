package com.example.appreference.chip

import androidx.compose.runtime.*
import androidx.compose.foundation.shape.GenericShape
import androidx.compose.ui.graphics.Color
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*


@Composable
fun Chips(label: String, selected: Boolean, visible: Boolean, onClick: () -> Unit, onRemove: () -> Unit) {
    Chip(label = { Text(label) }, onClick = null)
    ButtonChip(label = { Text(label) }, onClick = onClick)
    ToggleableChip(label = { Text(label) }, isToggleOn = selected, onClick = onClick)
    RemovableChip(label = { Text(label) }, onLeadingClick = onClick,
        onTrailingRemoveClick = onRemove, visible = visible)
}

private val StudioContour = GenericShape { size, _ ->
    moveTo(size.width * 0.06f, 0f)
    lineTo(size.width, 0f)
    lineTo(size.width * 0.94f, size.height)
    lineTo(0f, size.height)
    close()
}

@Composable
fun StudioLabel() {
    Chip(
        label = { Text("Studio A") },
        onClick = null,
        shape = StudioContour,
        colors = ChipsDefaults.chipColors(
            backgroundColor = Color(0xFFB6DBD9),
            contentColor = Color(0xFF193A42),
        ),
    )
}
