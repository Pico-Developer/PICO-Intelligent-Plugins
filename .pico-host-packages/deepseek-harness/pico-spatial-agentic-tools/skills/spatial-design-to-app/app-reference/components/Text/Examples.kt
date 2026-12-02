package com.example.appreference.text

import androidx.compose.runtime.*
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight

@Composable
fun ContentText(text: String) {
    Text(text = text, style = PicoTheme.typography.bodyMedium,
        color = PicoTheme.colorScheme.labelSecondary)
}
@Composable
fun ComponentSlotText(text: String) {
    // Keep component-owned typography and foreground implicit.
    Text(text = text)
}
@Composable
fun WeightOverride(text: String) {
    // Only for a source-backed weight exception; otherwise select an existing type token.
    Text(text = text, fontWeight = FontWeight.Bold)
}

@Composable
fun AcceptedReadingSurface(title: String, body: String,
    background: Color, foreground: Color, modifier: Modifier = Modifier) {
    // This example assumes a source-backed content background, title-medium and
    // body-large-multiline. Pass design-owned bounds/insets through modifier.
    Column(modifier.background(background)) {
        Text(title, style = PicoTheme.typography.titleMedium, color = foreground)
        Text(body, style = PicoTheme.typography.bodyLargeMultiline, color = foreground)
    }
}

@Composable
fun PlainText() {
    // design-node: plain-text
    Text("Make room for what matters.")
}

@Composable
fun TrainExcerpt() {
    // design-node: train-excerpt
    Text(
        "The last train leaves from platform twelve just before midnight.",
        modifier = Modifier.width(220.dp), maxLines = 1, softWrap = false, overflow = TextOverflow.Ellipsis,
    )
}

@Composable
fun NightReading() {
    Column(
        Modifier.widthIn(max = 360.dp).fillMaxWidth().background(Color(0xFF24212B)).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        // design-node: reading-title
        Text("After the last train", style = PicoTheme.typography.titleMedium,
            color = Color(0xFFFFDEAC), fontFamily = FontFamily.Serif)
        // design-node: reading-body
        Text(
            "The station lights flickered on as the evening settled over the platform.",
            style = PicoTheme.typography.bodyLargeMultiline, color = Color(0xFFF0E7D9),
        )
    }
}
