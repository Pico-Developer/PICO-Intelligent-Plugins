package com.example.appreference.segmentslider

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.pico.spatial.ui.design.*
import kotlin.math.roundToInt

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun PositionExamples() {
    val labels = listOf("0", "1", "2", "3", "4")
    var position by remember { mutableIntStateOf(2) }
    FlowRow(horizontalArrangement = Arrangement.spacedBy(32.dp), verticalArrangement = Arrangement.spacedBy(32.dp)) {
        Column(Modifier.width(320.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text("4 segments · 5 positions")
                Text("Step $position")
            }
            SegmentSlider(initialStep = 2, segmentCount = 4, onStepChange = { position = it })
            RegularStepLabels(labels)
        }
        Column(Modifier.width(320.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Text("Disabled")
            SegmentSlider(initialStep = 2, segmentCount = 4, onStepChange = {}, enabled = false)
            RegularStepLabels(labels)
        }
    }
}

@Composable
fun ReaderTextSize() {
    val labels = listOf("Small", "Standard", "Large", "XL")
    val sizes = listOf(15, 18, 22, 28)
    var step by remember { mutableIntStateOf(1) }
    val ink = Color(0xFF372C26)
    Column(Modifier.width(380.dp).background(Color(0xFFF7EEDD), RoundedCornerShape(16.dp)).padding(24.dp)) {
        Text("The tide book", fontFamily = FontFamily.Serif, fontWeight = FontWeight.SemiBold,
            fontSize = 24.sp, color = ink)
        Spacer(Modifier.height(12.dp))
        Text("By morning the tide had erased our footprints. A line of shells marked the way back to the dunes.",
            fontSize = sizes[step].sp, lineHeight = (sizes[step] * 1.45f).sp, fontFamily = FontFamily.Serif, color = ink)
        Spacer(Modifier.height(20.dp))
        Box(Modifier.fillMaxWidth().height(1.dp).background(Color(0xFFCFBFA6)))
        Spacer(Modifier.height(14.dp))
        Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text("Text size", color = ink)
                Text(labels[step], color = Color(0xFF85422F))
            }
            SegmentSlider(
                initialStep = 1, segmentCount = labels.lastIndex, onStepChange = { step = it },
                modifier = Modifier.fillMaxWidth(),
                colors = SliderDefaults.sliderColors(
                    trackColor = Color(0xFFDFCEB5), segmentDotColor = Color(0xFF786047),
                    thumbColor = Color(0xFF934C32), thumbHighColor = Color(0xFF6E3424),
                ),
            )
            RegularStepLabels(labels, ink)
        }
    }
}

@Composable
private fun RegularStepLabels(labels: List<String>, color: Color = Color.Unspecified) {
    Layout(modifier = Modifier.fillMaxWidth(), content = {
        labels.forEach { Text(it, fontSize = 13.sp, color = color, maxLines = 1) }
    }) { measurables, constraints ->
        val items = measurables.map { it.measure(constraints.copy(minWidth = 0)) }
        val width = constraints.maxWidth
        val inset = 16.dp.toPx()
        val travel = (width - 2 * inset).coerceAtLeast(0f)
        layout(width, items.maxOf { it.height }) {
            items.forEachIndexed { index, label ->
                val center = inset + travel * index / labels.lastIndex
                label.placeRelative((center - label.width / 2f).roundToInt(), 0)
            }
        }
    }
}
