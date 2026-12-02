package com.example.appreference.scrollindicator

import androidx.compose.runtime.*
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.gestures.Orientation

@Composable
fun Scrolling(labels: List<String>) {
    val state = rememberScrollState()
    Box(Modifier.fillMaxWidth().height(216.dp)) {
        Column(Modifier.verticalScroll(state)) { labels.forEach { Text(it, modifier = Modifier.height(54.dp).padding(16.dp)) } }
        ScrollIndicator(state = state, orientation = Orientation.Vertical)
    }
}

@Composable
fun HorizontalCards(labels: List<String>) {
    val state = rememberScrollState()
    Box(Modifier.fillMaxWidth().height(216.dp)) {
        Row(Modifier.horizontalScroll(state), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            labels.forEach { Text(it, modifier = Modifier.size(152.dp, 192.dp).padding(16.dp)) }
        }
        ScrollIndicator(state = state, orientation = Orientation.Horizontal)
    }
}

@Composable
fun FilmContactSheet(prints: List<Pair<String, Painter>>) {
    val state = rememberScrollState()
    Column(Modifier.widthIn(max = 720.dp).fillMaxWidth().background(Color(0xFF352C29)).padding(20.dp)) {
        Text("Film contact sheet", color = Color(0xFFFFF1D8))
        Box(Modifier.fillMaxWidth().background(Color(0xFF29211F))) {
            Row(
                Modifier.horizontalScroll(state).padding(start = 12.dp, end = 12.dp, top = 12.dp, bottom = 32.dp),
                horizontalArrangement = Arrangement.spacedBy(10.dp),
            ) {
                prints.forEach { (label, painter) ->
                    Image(painter, label, Modifier.size(210.dp, 136.dp), contentScale = ContentScale.Crop)
                }
            }
            ScrollIndicator(
                state = state, orientation = Orientation.Horizontal,
                colors = ScrollIndicatorDefaults.scrollIndicatorColors(
                    trackColor = Color(0xFFD3C3AF), indicatorColor = Color(0xFFFFF2D9),
                    scrollMarksColor = Color(0xFFFFBD60), backgroundColor = Color(0xFF493A32),
                ),
            )
        }
    }
}
