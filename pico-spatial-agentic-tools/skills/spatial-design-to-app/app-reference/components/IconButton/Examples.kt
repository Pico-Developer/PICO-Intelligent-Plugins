package com.example.appreference.iconbutton

import androidx.compose.foundation.shape.GenericShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.paint
import androidx.compose.ui.layout.ContentScale
import androidx.compose.runtime.*
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter

@Composable
fun IconCommand(painter: Painter, label: String, onClick: () -> Unit) {
    // Minimal API example: omitted size uses Regular (56x48), unlike a toggle's Min.
    // The Icon inherits the button foreground; do not add a standalone labelPrimary tint.
    IconButton(onClick = onClick) { Icon(painter = painter, contentDescription = label) }
}

@Composable
fun MixedIconActions(
    commandIcon: Painter,
    commandLabel: String,
    onCommand: () -> Unit,
    toggleIcon: Painter,
    toggleLabel: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit,
) {
    // Example group: set each size; a Row does not normalize component defaults.
    // Use the design's tier and resources. Small uses 18dp sample icons in both families.
    Row(
        horizontalArrangement = Arrangement.spacedBy(8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        IconButton(onClick = onCommand, size = IconButtonDefaults.Small) {
            Icon(
                painter = commandIcon,
                contentDescription = commandLabel,
                modifier = Modifier.size(18.dp),
            )
        }
        ToggleIconButton(
            checked = checked,
            onCheckedChange = onCheckedChange,
            size = ToggleIconButtonDefaults.Small,
        ) {
            Icon(
                painter = toggleIcon,
                contentDescription = toggleLabel,
                modifier = Modifier.size(18.dp),
            )
        }
    }
}

@Composable
fun MixerAdd(icon: Painter, addTrack: () -> Unit) {
    IconButton(
        onClick = addTrack,
        size = IconButtonDefaults.Small,
        colors = IconButtonDefaults.iconButtonColors(Color(0xFF6543BA), Color(0xFFFFFFFF)),
    ) { Icon(icon, contentDescription = "Add track") }
}

private val FrameContour = GenericShape { size, _ ->
    moveTo(size.width * 0.15f, 0f)
    lineTo(size.width, 0f)
    lineTo(size.width * 0.85f, size.height)
    lineTo(0f, size.height)
    close()
}

@Composable
fun FrameStep(icon: Painter, nextFrame: () -> Unit) {
    IconButton(
        onClick = nextFrame,
        size = IconButtonDefaults.Small,
        shape = FrameContour,
        colors = IconButtonDefaults.iconButtonColors(Color(0xFFA74010), Color(0xFFFFF3D5)),
    ) { Icon(icon, contentDescription = "Next frame") }
}

@Composable
fun LocateOnMap(icon: Painter, contours: Painter, locate: () -> Unit) {
    val outline = RoundedCornerShape(35.dp)
    IconButton(
        onClick = locate,
        size = IconButtonDefaults.Small,
        shape = outline,
        modifier = Modifier.clip(outline)
            .paint(contours, sizeToIntrinsics = false, contentScale = ContentScale.Crop),
        colors = IconButtonDefaults.iconButtonColors(Color.Transparent, Color(0xFF105C48)),
    ) { Icon(icon, contentDescription = "Show current location") }
}
