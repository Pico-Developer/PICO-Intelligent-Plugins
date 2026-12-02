package com.example.appreference.capabilities

import androidx.compose.runtime.Composable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.foundation.layout.*

@Composable
fun ConstrainedDepth(content: @Composable () -> Unit) {
    Box(Modifier.size(100.dp).depthIn(min = 10.dp, max = 50.dp)) { content() }
}

@Composable
fun RequiredDepth(content: @Composable () -> Unit) {
    Box(Modifier.size(100.dp).requiredDepth(30.dp)) { content() }
}

@Composable
fun DepthStack(back: @Composable () -> Unit, front: @Composable () -> Unit) {
    Box3D(depthAlignment = DepthAlignment.DepthCenter) {
        Box(Modifier.size(100.dp).depth(20.dp)) { back() }
        Box(Modifier.size(80.dp).depth(10.dp)) { front() }
    }
}

@Composable
fun FrontAlignedDepth(content: @Composable () -> Unit) {
    Box(Modifier.size(100.dp).requiredDepth(100.dp)
        .padding3D(back = 10.dp, front = 10.dp)
        .alignDepth(DepthAlignment.DepthFront)) { content() }
}

// Preserve the measured dimensions and place at the local origin.
fun Modifier.measureAndPlace3D(): Modifier = layout3D { measurable, constraints ->
    val placeable = measurable.measure(constraints)
    layout(placeable.width, placeable.height, placeable.depth) {
        placeable.place3D(0, 0, 0)
    }
}
