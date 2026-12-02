package com.example.appreference.link

import androidx.compose.runtime.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*


@Composable
fun ActionLink(label: String, onClick: () -> Unit) {
    Link(onClick = onClick, content = { Text(label) })
}

@Composable
fun TrailNotes(arrow: Painter, openTrailNotes: () -> Unit) {
    Link(
        onClick = openTrailNotes,
        colors = LinkDefaults.defaultColors().copy(contentColor = Color(0xFFB2EED1)),
        trailingIcon = { Icon(arrow, contentDescription = null, modifier = Modifier.size(16.dp)) },
        content = { Text("Trail notes") },
    )
}
