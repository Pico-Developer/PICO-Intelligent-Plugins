package com.example.appreference.linearprogress

import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import com.pico.spatial.ui.design.LinearProgressDefaults
import com.pico.spatial.ui.design.LinearProgressIndicator
import com.pico.spatial.ui.design.ProgressIndicatorEdgeStyle

@Composable
fun Progress(value: Float) {
    LinearProgressIndicator(progress = { value })
}

@Composable
fun FlatProgress() {
    LinearProgressIndicator(
        progress = { 0.6f },
        height = LinearProgressDefaults.Regular,
        edgeStyle = ProgressIndicatorEdgeStyle.Flat,
    )
}

@Composable
fun FilmExportProgress(progress: () -> Float) {
    LinearProgressIndicator(
        progress = progress,
        colors = LinearProgressDefaults.linearProgressColors(
            backgroundColor = Color(0xFF795B74),
            indicatorColor = Color(0xFFFFB677),
        ),
    )
}

@Composable
fun OfflineTrailProgress(progress: () -> Float) {
    LinearProgressIndicator(
        progress = progress,
        modifier = Modifier.fillMaxWidth(),
        colors = LinearProgressDefaults.linearProgressColors(
            backgroundColor = Color(0xFFB9D1BE),
            indicatorColor = Color(0xFF17664B),
        ),
    )
}
