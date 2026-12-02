package com.example.appreference.augment

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.paint
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*
import com.pico.spatial.ui.foundation.geometry.DpOffset3D
import com.pico.spatial.ui.foundation.geometry.NormalizedPoint3D
import com.pico.spatial.ui.foundation.window.Augment
import com.pico.spatial.ui.foundation.window.WindowSizeBehaviors
import com.pico.spatial.ui.foundation.window.AugmentContentAlignment

@Composable
fun Ornament(content: @Composable () -> Unit) {
    Augment(anchor = NormalizedPoint3D.TopFront, alignment = AugmentContentAlignment.BottomCenter,
        offset = DpOffset3D(0.dp, (-16).dp, 0.dp)) { content() }
}

@Composable
fun NightVisionStrip(content: @Composable RowScope.() -> Unit) {
    val shape = RoundedCornerShape(12.dp)
    Augment(
        anchor = NormalizedPoint3D.BottomFront,
        alignment = AugmentContentAlignment.TopCenter,
        offset = DpOffset3D(0.dp, 12.dp, 0.dp),
        cornerRadius = 12.dp,
        windowSizeBehaviors = WindowSizeBehaviors.MatchContainerWidth,
    ) {
        Row(
            Modifier.fillMaxWidth().background(Color(0xF2411D25), shape)
                .border(1.dp, Color(0x66F49A92), shape).padding(12.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically,
            content = content,
        )
    }
}

@Composable
fun OrionPanel(artwork: Painter, width: androidx.compose.ui.unit.Dp, content: @Composable ColumnScope.() -> Unit) {
    Augment(
        anchor = NormalizedPoint3D.RightFront,
        alignment = AugmentContentAlignment.CenterLeft,
        offset = DpOffset3D(12.dp, 0.dp, 0.dp),
        enableMaterialBackground = false,
        cornerRadius = 28.dp,
        windowSizeBehaviors = WindowSizeBehaviors.MatchContainerHeight,
    ) {
        Column(
            Modifier.width(width).fillMaxHeight().clip(RoundedCornerShape(28.dp))
                .paint(artwork, sizeToIntrinsics = false, contentScale = ContentScale.Crop, alpha = .94f)
                .padding(horizontal = 12.dp, vertical = 20.dp),
            verticalArrangement = Arrangement.SpaceBetween,
            content = content,
        )
    }
}
