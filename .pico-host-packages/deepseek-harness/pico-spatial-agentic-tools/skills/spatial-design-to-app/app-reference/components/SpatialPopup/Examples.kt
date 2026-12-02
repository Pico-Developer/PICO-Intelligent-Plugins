package com.example.appreference.spatialpopup

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.paint
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*
import com.pico.spatial.ui.design.windows.popup.HorizontalPlacement
import com.pico.spatial.ui.design.windows.popup.VerticalPlacement
import kotlin.math.roundToInt

@Composable
fun VolumePopup(volume: Float, onVolumeChange: (Float) -> Unit, speaker: Painter) {
    var open by remember { mutableStateOf(true) }
    Box {
        IconButton(onClick = { open = !open }) {
            Icon(speaker, contentDescription = "Adjust volume")
        }
        if (open) SpatialPopup(
            onDismissRequest = { open = false },
            popupPositionProvider = rememberSpatialPopupPositionProvider(
                verticalPlacement = VerticalPlacement.above(offset = (-8).dp),
            ),
        ) {
            Column(
                Modifier.width(360.dp).heightIn(min = 184.dp).padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp, Alignment.CenterVertically),
            ) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Text("Volume", style = PicoTheme.typography.titleMedium)
                    Text("${(volume * 100).roundToInt()}%")
                }
                SymbolSlider(
                    value = volume, onValueChange = onVolumeChange, modifier = Modifier.fillMaxWidth(),
                    icon = { Icon(speaker, contentDescription = null, modifier = Modifier.size(24.dp)) },
                )
            }
        }
    }
}

@Composable
fun PaperStock() {
    var open by remember { mutableStateOf(false) }
    Box {
        Button(
            onClick = { open = !open },
            size = ButtonDefaults.Small,
            colors = ButtonDefaults.buttonColors(
                containerColor = Color(0xFF724332), contentColor = Color(0xFFFFF8EB),
            ),
        ) { Text("Paper stock") }
        if (open) {
            SpatialPopup(
                onDismissRequest = { open = false },
                popupPositionProvider = rememberSpatialPopupPositionProvider(
                    horizontalPlacement = HorizontalPlacement.alignEnd(),
                    verticalPlacement = VerticalPlacement.below(offset = 8.dp),
                ),
                cornerRadius = 12.dp,
                defaultMinWidth = 240.dp,
                defaultMinHeight = Dp.Unspecified,
                disableMaterialBackground = true,
            ) {
                Column(
                    modifier = Modifier.width(240.dp).background(Color(0xFFFFFAEF)).padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(6.dp),
                ) {
                    Text("Cotton rag", style = PicoTheme.typography.titleMedium, color = Color(0xFF462F26))
                    Text("300 gsm · Natural white", style = PicoTheme.typography.bodyMedium, color = Color(0xFF695143))
                }
            }
        }
    }
}

@Composable
fun FileDetailsPopup(info: Painter, document: Painter) {
    var open by remember { mutableStateOf(false) }
    Box {
        Button(
            size = ButtonDefaults.Small, onClick = { open = !open },
            leadingIcon = { Icon(info, null, Modifier.size(16.dp)) },
        ) { Text("File details") }
        if (open) SpatialPopup(
            onDismissRequest = { open = false },
            popupPositionProvider = rememberSpatialPopupPositionProvider(
                horizontalPlacement = HorizontalPlacement.alignEnd(),
                verticalPlacement = VerticalPlacement.below(offset = 8.dp),
            ),
        ) {
            Column(
                Modifier.width(360.dp).heightIn(min = 184.dp).padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(16.dp, Alignment.CenterVertically),
            ) {
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(document, null, Modifier.size(24.dp))
                    Text("Scene notes.pdf", style = PicoTheme.typography.titleMedium)
                }
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    for ((label, value) in listOf("Format" to "PDF document", "Size" to "2.4 MB", "Version" to "3")) {
                        Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                            Text(label, Modifier.width(72.dp), style = PicoTheme.typography.bodySmall, color = PicoTheme.colorScheme.labelTertiary)
                            Text(value, style = PicoTheme.typography.bodySmall)
                        }
                    }
                }
            }
        }
    }
}

// Supply the full-color dress-circle artwork as the painter.
@Composable
fun TheatreSeatPopup(seatingPlan: Painter) {
    var open by remember { mutableStateOf(false) }
    Box {
        Button(
            size = ButtonDefaults.Small,
            colors = ButtonDefaults.buttonColors(containerColor = Color(0xFFFFC295), contentColor = Color(0xFF3E2031)),
            onClick = { open = !open },
        ) { Text("View seat") }
        if (open) SpatialPopup(
            onDismissRequest = { open = false },
            modifier = Modifier.clip(RoundedCornerShape(16.dp))
                .paint(seatingPlan, sizeToIntrinsics = false, contentScale = ContentScale.Crop),
            popupPositionProvider = rememberSpatialPopupPositionProvider(
                horizontalPlacement = HorizontalPlacement.alignEnd(),
                verticalPlacement = VerticalPlacement.below(offset = 8.dp),
            ),
            cornerRadius = 16.dp,
            defaultMinWidth = Dp.Unspecified,
            defaultMinHeight = Dp.Unspecified,
            disableMaterialBackground = true,
        ) {
            Column(
                Modifier.width(304.dp).heightIn(min = 136.dp).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(6.dp, Alignment.CenterVertically),
            ) {
                Text("Dress circle", style = PicoTheme.typography.headlineSmall, color = Color(0xFFFFF2DD))
                Text("Row B · Seat 12", style = PicoTheme.typography.bodyMedium, color = Color(0xFFFFCAA4))
            }
        }
    }
}
