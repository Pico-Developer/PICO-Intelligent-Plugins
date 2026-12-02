package com.example.appreference.capabilities

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.TransformOrigin
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.foundation.hover.SpatialHoverEffectGroup
import com.pico.spatial.ui.foundation.hover.disableSpatialHoverEffect
import com.pico.spatial.ui.foundation.hover.spatialHoverEffect
import com.pico.spatial.ui.foundation.hover.spatialHoverEffectGroup
import com.pico.spatial.ui.foundation.hover.spring
import com.pico.spatial.ui.foundation.hover.tween
import com.pico.spatial.ui.graphics.SpatialHoverStyle

@Composable
fun PresetHoverTarget(
    enabled: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    style: SpatialHoverStyle = SpatialHoverStyle.Default,
    content: @Composable () -> Unit,
) {
    // Caller supplies accepted size/fill/clip. Hover and click share this hit target.
    Box(modifier.spatialHoverEffect(style = style, enabled = enabled)
        .clickable(enabled = enabled, onClick = onClick)) { content() }
}

@Composable
fun ExplicitHoverTarget(
    enabled: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit,
) {
    // All values below are explicit example decisions, not restoration defaults.
    val shape = RoundedCornerShape(16.dp)
    Box(modifier.clip(shape).disableSpatialHoverEffect(disabled = !enabled)
        .spatialHoverEffect { context ->
            animation(tween(durationMillis = if (context.isActive) 180 else 140)) {
                // Identical builder order for active and inactive evaluations.
                scale(if (context.isActive) 1.04f else 1f, origin = TransformOrigin.Center)
                alpha(if (context.isActive) 1f else 0.8f)
                offset(x = 0.dp, y = if (context.isActive) (-4).dp else 0.dp)
                rotate(if (context.isActive) 2f else 0f)
                clipShape(shape, size = context.size)
            }
        }.clickable(enabled = enabled, onClick = onClick)) { content() }
}

@Composable
fun SpringHoverTarget(
    enabled: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit,
) {
    Box(modifier.disableSpatialHoverEffect(disabled = !enabled)
        .spatialHoverEffect { context ->
            // Example spring choices; restore accepted damping/stiffness/delay.
            animation(spring(dampingRatio = 1f, stiffness = 1500f, delayMillis = 0)) {
                scale(if (context.isActive) 1.04f else 1f)
            }
        }.clickable(enabled = enabled, onClick = onClick)) { content() }
}

@Composable
fun GroupedHoverTarget(
    enabled: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    artwork: @Composable () -> Unit,
    caption: @Composable () -> Unit,
) {
    val group = remember { SpatialHoverEffectGroup.obtain() }
    // One accepted action region. Descendants respond together through the group.
    Column(modifier.spatialHoverEffectGroup(group)
        .disableSpatialHoverEffect(disabled = !enabled)
        .clickable(enabled = enabled, onClick = onClick)) {
        Box(Modifier.spatialHoverEffect()) { artwork() }
        Box(Modifier.spatialHoverEffect(style = SpatialHoverStyle.Highlight)) { caption() }
    }
}
