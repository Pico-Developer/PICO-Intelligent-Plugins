package com.example.appreference.sheet

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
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
import com.pico.spatial.ui.design.windows.HeadImageSheet
import com.pico.spatial.ui.design.windows.Sheet

// The caller stores the saved value. Closing discards the draft by leaving composition.
@Composable
fun ModeSheet(show: Boolean, savedMode: String, icon: @Composable (String) -> Painter, close: () -> Unit, saveMode: (String) -> Unit) {
    if (!show) return
    var draft by remember { mutableStateOf(savedMode) }
    Sheet(
        onDismissRequest = close,
        title = { Text("Choose a mode") },
        bottom = {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                Button(onClick = { saveMode(draft); close() }) { Text("Done") }
            }
        },
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            listOf("Reading" to "ic_book", "Cinema" to "ic_film", "Relax" to "ic_headset").forEach { (mode, glyph) ->
                Option(selected = mode == draft, onSelectChange = { draft = mode }, modifier = Modifier.fillMaxWidth(),
                    icon = { Icon(icon(glyph), null, Modifier.size(20.dp)) }, gap = 12.dp) {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = androidx.compose.ui.Alignment.CenterVertically) {
                        Text(mode)
                        if (mode == draft) Icon(icon("ic_check"), null, Modifier.size(18.dp))
                    }
                }
            }
        }
    }
}

@Composable
private fun ImageClose(cross: Painter, close: () -> Unit) {
    IconButton(
        onClick = close,
        size = IconButtonDefaults.Regular,
        colors = IconButtonDefaults.iconButtonColors(Color(0xBB243C40), Color(0xFFF5FAF8)),
    ) { Icon(cross, "Close") }
}

@Composable
fun PrintProof(cross: Painter, close: () -> Unit, approveProof: () -> Unit) {
    val radius = 20.dp
    Sheet(
        modifier = Modifier.width(480.dp).background(Color(0xFFF8F0E4), RoundedCornerShape(radius)),
        cornerRadius = radius,
        contentSpace = 24.dp,
        onDismissRequest = close,
        leadingAction = { PaperClose(cross, close) },
        title = { Text("Review print proof") },
        bottom = {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                Button(
                    onClick = { approveProof(); close() },
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF993D29), contentColor = Color.White),
                ) { Text("Approve proof") }
            }
        },
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("Copperplate No. 4", style = PicoTheme.typography.titleLarge, color = Color(0xFF342B25))
            Text("Warm white stock · Vermilion ink", color = Color(0xFF5D4B40))
        }
    }
}

@Composable
fun ExhibitionGuide(print: Painter, cross: Painter, close: () -> Unit, startTour: () -> Unit) {
    HeadImageSheet(
        contentSpace = 16.dp,
        modifier = Modifier.width(480.dp).background(Color(0xFFDEE8E4), RoundedCornerShape(20.dp)),
        headerImage = {
            Image(print, "Cyanotype print from the exhibition", Modifier.fillMaxWidth().height(180.dp), contentScale = ContentScale.Crop)
        },
        closeIcon = { ImageClose(cross, close) },
        onDismissRequest = close,
        title = { Text("Still waters", color = Color(0xFF233E40)) },
        bottom = {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                Button(
                    onClick = { startTour(); close() },
                    size = ButtonDefaults.Small,
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF395961), contentColor = Color(0xFFF5FAF8)),
                ) { Text("Start tour") }
            }
        },
    ) { Text("Gallery 2 · Cyanotype studies on paper", color = Color(0xFF425E5D)) }
}

@Composable
private fun PaperClose(cross: Painter, close: () -> Unit) {
    IconButton(onClick = close, size = IconButtonDefaults.Small,
        colors = IconButtonDefaults.iconButtonColors(Color.Transparent, Color(0xFF342B25))) {
        Icon(cross, "Close")
    }
}

@Composable
fun TrailMap(contours: Painter, cross: Painter, close: () -> Unit, openRoute: () -> Unit) {
    Sheet(
        modifier = Modifier.width(480.dp).clip(RoundedCornerShape(20.dp))
            .background(Color(0xFFF2F5E8))
            .paint(contours, sizeToIntrinsics = false, contentScale = ContentScale.Crop, alpha = 0.55f),
        cornerRadius = 20.dp,
        contentSpace = 24.dp,
        onDismissRequest = close,
        leadingAction = { PaperClose(cross, close) },
        title = { Text("Riverside trail") },
        bottom = {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                Button(onClick = { openRoute(); close() },
                    colors = ButtonDefaults.buttonColors(containerColor = Color(0xFF284C3D), contentColor = Color.White)) {
                    Text("Open route")
                }
            }
        },
    ) {
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text("North bank loop", style = PicoTheme.typography.titleLarge, color = Color(0xFF342B25))
            Text("6.4 km · Start at the stone bridge", color = Color(0xFF5D4B40))
        }
    }
}
