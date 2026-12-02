package com.example.appreference.snackbar

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.Button
import com.pico.spatial.ui.design.ButtonDefaults
import com.pico.spatial.ui.design.Icon
import com.pico.spatial.ui.design.Text
import com.pico.spatial.ui.design.windows.LocalSnackbarHostState
import com.pico.spatial.ui.design.windows.SnackbarHost
import com.pico.spatial.ui.design.windows.SnackbarDuration
import com.pico.spatial.ui.design.windows.SnackbarResult
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch

// Call inside the window's PicoTheme. Pass the check and undo icons and the full-color paper-stock artwork.
@Composable
fun SnackbarExamples(libraryLink: String, checkCircle: Painter, paperStock: Painter, undo: Painter) {
    // All three triggers share a window here. A standalone example can wrap just its trigger.
    SnackbarHost { SnackbarTriggers(libraryLink, checkCircle, paperStock, undo) }
}

@Composable
private fun SnackbarTriggers(libraryLink: String, checkCircle: Painter, paperStock: Painter, undo: Painter) {
    val host = LocalSnackbarHostState.current
    val scope = rememberCoroutineScope()
    val clipboard = LocalClipboardManager.current
    var saved by remember { mutableStateOf(false) }
    var queued by remember { mutableStateOf(false) }

    var saveNotice by remember { mutableStateOf<Job?>(null) }
    var proofNotice by remember { mutableStateOf<Job?>(null) }

    Column(verticalArrangement = Arrangement.spacedBy(24.dp)) {
        Row(horizontalArrangement = Arrangement.spacedBy(24.dp)) {
            // design-node: copy-link
            Button(size = ButtonDefaults.Small, onClick = {
                val copied = runCatching { clipboard.setText(AnnotatedString(libraryLink)) }.isSuccess
                scope.launch {
                    if (copied) {
                        // design-node: link-copied
                        host.show("Link copied")
                    } else {
                        // design-node: copy-failed
                        host.show("Could not copy link")
                    }
                }
            }) { Text("Copy link") }

            // design-node: save-library
            Button(size = ButtonDefaults.Small, onClick = {
                if (saveNotice?.isActive == true) return@Button
                saved = true
                saveNotice = scope.launch {
                    // design-node: saved-notice
                    val result = host.show(
                        message = "Saved to library",
                        leadingIcon = { Icon(checkCircle, null, Modifier.size(24.dp)) },
                        action = "Undo",
                    )
                    if (result == SnackbarResult.ActionPerformed) saved = false
                }
            }) { Text(if (saved) "Show saved notice" else "Save to library") }
        }

        Row(
            modifier = Modifier.background(Color(0xFFF6ECDD), RoundedCornerShape(12.dp)).padding(20.dp),
            horizontalArrangement = Arrangement.spacedBy(16.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Image(paperStock, null, Modifier.size(32.dp))
            Text("Botanical proof · A4", color = Color(0xFF402D25))
            // design-node: queue-proof
            Button(
                size = ButtonDefaults.Small,
                colors = ButtonDefaults.buttonColors(
                    containerColor = Color(0xFF76442E), contentColor = Color.White,
                ),
                onClick = {
                    if (proofNotice?.isActive == true) return@Button
                    queued = true
                    proofNotice = scope.launch {
                        // design-node: proof-queued
                        val result = host.show(
                            message = { Text("Proof queued") },
                            description = { Text("Botanical proof · A4") },
                            leadingIcon = { Image(paperStock, null, Modifier.size(32.dp)) },
                            trailingActions = {
                                Button(
                                    onClick = { performAction() },
                                    size = ButtonDefaults.Min,
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = Color(0xFF633928),
                                        contentColor = Color(0xFFFFF5E7),
                                    ),
                                    leadingIcon = { Icon(undo, null, Modifier.size(14.dp)) },
                                ) { Text("Undo") }
                            },
                            duration = SnackbarDuration.custom(5_000),
                            enableBackgroundMaterial = false,
                            backgroundColor = Color(0xFFF3DBB9),
                        )
                        if (result == SnackbarResult.ActionPerformed) queued = false
                    }
                },
            ) { Text(if (queued) "Show queued notice" else "Queue proof") }
        }
    }
}
