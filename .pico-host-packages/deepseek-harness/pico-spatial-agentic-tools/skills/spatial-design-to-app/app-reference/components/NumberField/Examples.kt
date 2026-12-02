package com.example.appreference.numberfield

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.Text
import com.pico.spatial.ui.design.PicoTheme
import androidx.compose.ui.graphics.Color
import com.pico.spatial.ui.design.NumberField
import com.pico.spatial.ui.design.NumberFieldDefaults

@Composable
fun NumberSizes() {
    var quantity by remember { mutableStateOf(3) }
    var smallQuantity by remember { mutableStateOf(3) }
    Row(horizontalArrangement = Arrangement.spacedBy(24.dp)) {
        NumberField(value = quantity, onValueChange = { quantity = it })
        NumberField(
            value = smallQuantity,
            onValueChange = { smallQuantity = it },
            size = NumberFieldDefaults.smallSize(),
        )
    }
}

@Composable
fun Weight() {
    var weight by remember { mutableStateOf(4.5) }
    NumberField(
        value = weight,
        onValueChange = { weight = it },
        valueRange = 0.0..5.0,
        stepLength = 0.5,
        fractionDigits = 1,
        unit = "kg",
    )
}

@Composable
fun RecordingTrack() {
    var gain by remember { mutableStateOf(-6) }
    Row(
        modifier = Modifier.widthIn(max = 420.dp).fillMaxWidth()
            .background(Color(0xFF171B30), RoundedCornerShape(12.dp)).padding(16.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text("Input gain", color = Color(0xFFF3F1FF), style = PicoTheme.typography.bodyLarge)
        InputGain(value = gain, setInputGain = { gain = it })
    }
}

@Composable
fun InputGain(value: Int, setInputGain: (Int) -> Unit) {
    NumberField(
        value = value,
        onValueChange = setInputGain,
        valueRange = -24..0,
        unit = "dB",
        colors = NumberFieldDefaults.numberFieldColors(
            backgroundColor = Color(0xFF37375D),
            focusedColor = Color(0xFF46466E),
            contentColor = Color(0xFFFAF9FF),
        ),
    )
}
