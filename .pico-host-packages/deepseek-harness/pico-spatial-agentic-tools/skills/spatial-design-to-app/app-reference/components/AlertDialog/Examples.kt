package com.example.appreference.alertdialog

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.MutableState
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.paint
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.DialogProperties
import com.pico.spatial.ui.design.Button
import com.pico.spatial.ui.design.ButtonDefaults
import com.pico.spatial.ui.design.PicoTheme
import com.pico.spatial.ui.design.Text
import com.pico.spatial.ui.design.windows.AlertDialog
import com.pico.spatial.ui.design.windows.BasicAlertDialog

@Composable
fun Confirm(show: Boolean, onConfirm: () -> Unit, onDismiss: () -> Unit) {
    if (!show) return
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text("Confirm") },
        content = {
            Text("Continue with this action?", style = PicoTheme.typography.bodyMediumMultiline)
        },
        buttons = { EqualWidthDecisionRow(onConfirm = onConfirm, onDismiss = onDismiss) },
    )
}

// Single action at the end: supply this composition in AlertDialog's buttons slot.
@Composable
fun SingleActionAtEnd(onAction: () -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.End,
    ) {
        Button(onClick = onAction, size = ButtonDefaults.Regular) { Text("Got it") }
    }
}

// Demonstrates system dismissal with visibility state owned by the caller.
@Composable
fun AlertDialogWithSystemDismissal(
    showDialog: MutableState<Boolean>,
    dismissOnBackPress: Boolean,
    dismissOnClickOutside: Boolean,
    title: @Composable (() -> Unit)? = null,
    content: @Composable (() -> Unit)? = null,
    buttons: @Composable (() -> Unit)? = null,
) {
    if (!showDialog.value) return

    AlertDialog(
        title = title,
        content = content,
        buttons = buttons,
        properties = DialogProperties(
            dismissOnBackPress = dismissOnBackPress,
            dismissOnClickOutside = dismissOnClickOutside,
        ),
        onDismissRequest = { showDialog.value = false },
    )
}

// Single full-width action.
@Composable
fun FullWidthAction(onAction: () -> Unit) {
    Button(
        modifier = Modifier.fillMaxWidth(),
        onClick = onAction,
        size = ButtonDefaults.Regular,
    ) { Text("Continue") }
}

// Equal-width decision row: these widths and the 8dp gap belong to this composition.
@Composable
fun EqualWidthDecisionRow(onConfirm: () -> Unit, onDismiss: () -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Button(
            modifier = Modifier.weight(1f),
            onClick = onDismiss,
            size = ButtonDefaults.Regular,
            colors = ButtonDefaults.buttonColors(
                containerColor = PicoTheme.colorScheme.fillSecondary,
                contentColor = PicoTheme.colorScheme.labelPrimary,
            ),
        ) { Text("Cancel") }
        Button(
            modifier = Modifier.weight(1f),
            onClick = onConfirm,
            size = ButtonDefaults.Regular,
        ) { Text("Confirm") }
    }
}

// Stacked full-width decisions; independent of AlertDialog's orientation argument.
@Composable
fun StackedDecisions(onConfirm: () -> Unit, onDismiss: () -> Unit) {
    Column(
        modifier = Modifier.fillMaxWidth(),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Button(
            modifier = Modifier.fillMaxWidth(),
            onClick = onConfirm,
            size = ButtonDefaults.Regular,
        ) { Text("Replace saved version") }
        Button(
            modifier = Modifier.fillMaxWidth(),
            onClick = onDismiss,
            size = ButtonDefaults.Regular,
            colors = ButtonDefaults.buttonColors(
                containerColor = PicoTheme.colorScheme.fillSecondary,
                contentColor = PicoTheme.colorScheme.labelPrimary,
            ),
        ) { Text("Keep saved version") }
    }
}

@Composable
fun GradientConfirmation(topColor: Color, bottomColor: Color, onDismiss: () -> Unit) {
    val cornerRadius = 20.dp
    val shape = RoundedCornerShape(cornerRadius)
    AlertDialog(
        modifier = Modifier.background(Brush.verticalGradient(0f to topColor, 1f to bottomColor), shape),
        cornerRadius = cornerRadius,
        title = { Text("Changes saved") },
        buttons = { SingleActionAtEnd(onDismiss) },
    )
}

@Composable
fun ArtworkConfirmation(
    artwork: Painter,
    imageAlpha: Float,
    borderColor: Color,
    onDismiss: () -> Unit,
) {
    val cornerRadius = 20.dp
    val shape = RoundedCornerShape(cornerRadius)
    AlertDialog(
        modifier = Modifier
            .clip(shape)
            .paint(
                painter = artwork,
                sizeToIntrinsics = false,
                contentScale = ContentScale.Crop,
                alpha = imageAlpha,
            )
            .border(1.dp, borderColor, shape),
        cornerRadius = cornerRadius,
        title = { Text("Collection updated") },
        buttons = { SingleActionAtEnd(onDismiss) },
    )
}

@Composable
fun BasicPreviewDialog(preview: @Composable () -> Unit, onDismiss: () -> Unit) {
    BasicAlertDialog(onDismissRequest = onDismiss) {
        Row(
            modifier = Modifier.width(480.dp).padding(24.dp),
            horizontalArrangement = Arrangement.spacedBy(16.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            preview()
            Column(Modifier.weight(1f)) {
                Text("Preview ready", style = PicoTheme.typography.headlineLarge)
                Text("Review the preview before continuing.")
                Spacer(Modifier.height(16.dp))
                SingleActionAtEnd(onDismiss)
            }
        }
    }
}
