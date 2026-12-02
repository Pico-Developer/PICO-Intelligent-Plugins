package com.example.appreference.slider

import androidx.compose.runtime.*
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.graphics.Color
import kotlin.math.roundToInt
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*


@Composable
fun ValueSlider(value: Float, onChange: (Float) -> Unit, onFinished: () -> Unit) {
    Slider(value = value, onValueChange = onChange, onValueChangeFinished = onFinished, valueRange = 0f..1f)
}

@Composable
fun SliderSizes() {
    var small by remember { mutableFloatStateOf(0.4f) }
    var regular by remember { mutableFloatStateOf(0.4f) }
    var max by remember { mutableFloatStateOf(0.4f) }
    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        SliderExampleRow("Small") {
            Slider(value = small, onValueChange = { small = it }, sliderSpec = SliderDefaults.Small)
        }
        SliderExampleRow("Regular") {
            Slider(value = regular, onValueChange = { regular = it })
        }
        SliderExampleRow("Max") {
            Slider(value = max, onValueChange = { max = it }, sliderSpec = SliderDefaults.Max)
        }
        SliderExampleRow("Disabled") {
            Slider(value = 0.4f, onValueChange = {}, enabled = false)
        }
    }
}

@Composable
private fun SliderExampleRow(label: String, content: @Composable () -> Unit) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp)) {
        Box(Modifier.width(72.dp)) { Text(label) }
        content()
    }
}

@Composable
fun ReadingLight() {
    var brightness by remember { mutableFloatStateOf(40f) }
    Column(
        Modifier.background(Color(0xFFFBF3E6), RoundedCornerShape(14.dp)).padding(20.dp).width(240.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text("Brightness"); Text("${brightness.roundToInt()}%")
        }
        Slider(
            value = brightness, onValueChange = { brightness = it }, valueRange = 0f..100f,
            modifier = Modifier.fillMaxWidth(),
            colors = SliderDefaults.sliderColors(trackColor = Color(0xFFE3DDD2),
                progressColor = Color(0xFFAD7840), progressHighColor = Color(0xFF8E5628),
                thumbColor = Color(0xFF744A23), thumbHighColor = Color(0xFF583718)),
        )
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text("0%"); Text("100%")
        }
    }
}
