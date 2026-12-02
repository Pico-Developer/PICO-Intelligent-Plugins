package com.example.appreference.symbolslider

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.graphics.ColorMatrix
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import java.util.Locale
import kotlin.math.pow
import kotlin.math.roundToInt

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun VolumeExamples(mute: Painter, speaker: Painter) {
    var regular by remember { mutableFloatStateOf(0f) }
    var max by remember { mutableFloatStateOf(0.5f) }
    FlowRow(horizontalArrangement = Arrangement.spacedBy(24.dp), verticalArrangement = Arrangement.spacedBy(24.dp)) {
        Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Regular")
            SymbolSlider(value = regular, onValueChange = { regular = it },
                icon = { Icon(if (regular > 0f) speaker else mute, null, Modifier.size(24.dp)) })
        }
        Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Max")
            SymbolSlider(value = max, onValueChange = { max = it }, sliderSpec = SliderDefaults.Max,
                icon = { Icon(if (max > 0f) speaker else mute, null, Modifier.size(24.dp)) })
        }
        Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Disabled")
            SymbolSlider(value = 0.5f, onValueChange = {}, enabled = false,
                icon = { Icon(speaker, null, Modifier.size(24.dp)) })
        }
    }
}

@Composable
fun DarkroomExposure(print: Painter, sun: Painter) {
    var ev by remember { mutableFloatStateOf(0f) }
    val factor = 2f.pow(ev)
    val filter = ColorFilter.colorMatrix(ColorMatrix().apply { setToScale(factor, factor, factor, 1f) })
    val rounded = (ev * 10).roundToInt() / 10f
    val readout = (if (rounded > 0f) "+" else "") + String.format(Locale.ROOT, "%.1f EV", rounded)
    val paper = Color(0xFFFFF5E9)
    Column(Modifier.width(360.dp).clip(RoundedCornerShape(16.dp)).background(Color(0xFF24211F))) {
        Image(print, "Silver print of a boardwalk", Modifier.fillMaxWidth().height(156.dp),
            contentScale = ContentScale.Crop, colorFilter = filter)
        Column(Modifier.padding(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text("Exposure", color = paper)
                Text(readout, color = paper)
            }
            SymbolSlider(
                value = ev, onValueChange = { ev = it }, valueRange = -2f..2f,
                modifier = Modifier.fillMaxWidth(), icon = { Icon(sun, null, Modifier.size(24.dp)) },
                colors = SliderDefaults.sliderColors().copy(
                    trackColor = Color(0xFF63584C), progressColor = Color(0xFFE0A867),
                    progressHighColor = Color(0xFFF1BD80), thumbColor = Color(0xFFFFF3DC),
                    thumbHighColor = Color.White, symbolColor = Color(0xFF362719),
                ),
            )
        }
    }
}
