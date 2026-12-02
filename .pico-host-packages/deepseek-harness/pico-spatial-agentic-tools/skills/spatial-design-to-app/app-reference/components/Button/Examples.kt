package com.example.appreference.button

import androidx.compose.runtime.*
import androidx.compose.foundation.border
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.GenericShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*


@Composable
fun Command(label: String, enabled: Boolean, onClick: () -> Unit) {
    // Keep command content concise; restore rich items as their accepted component.
    Button(onClick = onClick, enabled = enabled, size = ButtonDefaults.Regular) { Text(label) }
}

@Composable
fun ColoredCommand(label: String, enabled: Boolean, background: Color, foreground: Color,
    onClick: () -> Unit) {
    // Keep the example's explicit Regular size while varying named colors.
    // Both examples use Regular (native default: minimum 81x48); use the design's tier.
    Button(
        onClick = onClick,
        enabled = enabled,
        size = ButtonDefaults.Regular,
        colors = ButtonDefaults.buttonColors(
            containerColor = background,
            contentColor = foreground,
        ),
    ) {
        // The component supplies both text color and any child Icon's tint.
        Text(label)
    }
}

// Shape-focused extracts: the caller owns the surrounding scene and its layout.
@Composable
fun RoundedCommand(
    label: String,
    enabled: Boolean,
    onClick: () -> Unit,
    leadingIcon: (@Composable () -> Unit)? = null,
) {
    Button(
        onClick = onClick,
        enabled = enabled,
        size = ButtonDefaults.Regular,
        shape = RoundedCornerShape(8.dp),
        colors = ButtonDefaults.buttonColors(
            containerColor = Color(0xFF384C69),
            contentColor = Color.White,
        ),
        leadingIcon = leadingIcon,
    ) {
        Text(label)
    }
}

// Match Preview's polygon(6% 0, 100% 0, 94% 100%, 0 100%).
// The slant scales with width and retains the accepted physical direction in RTL.
private val SlantedContour = GenericShape { size, _ ->
    val cut = size.width * 0.06f
    moveTo(cut, 0f)
    lineTo(size.width, 0f)
    lineTo(size.width - cut, size.height)
    lineTo(0f, size.height)
    close()
}

@Composable
fun SlantedSave(onClick: () -> Unit) {
    Button(onClick = onClick, shape = SlantedContour) { Text("Save") }
}

@Composable
fun RecordButton(waveIcon: Painter, enabled: Boolean, onClick: () -> Unit) {
    val source = remember { MutableInteractionSource() }
    val pressed by source.collectIsPressedAsState()
    val idle = Color(0xFFA99BC8)
    val borderColor = when {
        !enabled -> idle.copy(alpha = idle.alpha * LocalDisableAlpha.current)
        pressed -> Color(0xFF75F5DF)
        else -> idle
    }
    Button(
        onClick = onClick,
        enabled = enabled,
        interactionSource = source,
        shape = SlantedContour,
        modifier = Modifier.border(2.dp, borderColor, SlantedContour),
        colors = ButtonDefaults.buttonColors(
            containerColor = Color(0xFF432F59),
            contentColor = Color(0xFFFAF4FF),
        ),
        leadingIcon = { Icon(waveIcon, null, Modifier.size(18.dp)) },
    ) {
        Text("Start recording")
    }
}
