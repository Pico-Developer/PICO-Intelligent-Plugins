package com.example.appreference.capabilities

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import com.pico.spatial.ui.design.Button
import com.pico.spatial.ui.foundation.hover.spatialHoverEffect
import com.pico.spatial.ui.platform.LocalAudioEffectPlayer
import com.pico.spatial.ui.platform.SpatialAudioEffectPlayer
import com.pico.spatial.ui.platform.SpatialSoundEffect
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.launch

// Call only for accepted user operations, never from a state replay or composition body.
fun playSelectionChange(player: SpatialAudioEffectPlayer, before: Boolean, after: Boolean) {
    if (before != after) player.playSystem(
        if (after) SpatialSoundEffect.StateSelected else SpatialSoundEffect.StateUnselected
    )
}

fun playFunctionChange(player: SpatialAudioEffectPlayer, before: Boolean, after: Boolean) {
    if (before != after) player.playSystem(
        if (after) SpatialSoundEffect.StateOn else SpatialSoundEffect.StateOff
    )
}

@Composable
fun SelectionSoundTarget(
    selected: Boolean,
    enabled: Boolean,
    // Return the actual accepted selection synchronously; rejected changes return old state.
    requestSelection: (Boolean) -> Boolean,
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit,
) {
    val player = LocalAudioEffectPlayer.current
    val interactions = remember { MutableInteractionSource() }
    // Explicit custom-target choice: selection feedback only. Native hover remains.
    Box(modifier.spatialHoverEffect(enabled = enabled).clickable(
        enabled = enabled,
        interactionSource = interactions,
        indication = null,
        onClick = {
            val accepted = requestSelection(!selected)
            playSelectionChange(player, selected, accepted)
        },
    )) { content() }
}

// Remember one instance per actual gesture owner, keyed by the current player.
// Invoke only from gesture callbacks; this owns no object movement or business state.
class DragAudioFeedback(private val player: SpatialAudioEffectPlayer) {
    private var dragging = false
    private var step: Int? = null

    fun start(initialStep: Int) {
        if (dragging) return
        dragging = true
        step = initialStep
        player.playSystem(SpatialSoundEffect.OpDragBegin)
    }

    fun step(currentStep: Int) {
        if (!dragging || step == currentStep) return
        step = currentStep
        player.playSystem(SpatialSoundEffect.OpDragScale)
    }

    fun finish() {
        if (!dragging) return
        dragging = false
        step = null
        player.playSystem(SpatialSoundEffect.OpDragEnd)
    }

    fun cancel() {
        dragging = false
        step = null
        // App separately rolls back placement; cancellation emits no normal end sound.
    }
}

@Composable
fun rememberDragAudioFeedback(): DragAudioFeedback {
    val player = LocalAudioEffectPlayer.current
    return remember(player) { DragAudioFeedback(player) }
}

@Composable
fun SaveWithResultSound(
    // Supply the real operation. Return expected failures as Result.failure;
    // propagate coroutine cancellation rather than converting it into failure.
    save: suspend () -> Result<Unit>,
    modifier: Modifier = Modifier,
    label: @Composable () -> Unit,
) {
    val player = LocalAudioEffectPlayer.current
    val scope = rememberCoroutineScope()
    var pending by remember { mutableStateOf(false) }
    Button(modifier = modifier, enabled = !pending, onClick = {
        if (!pending) {
            pending = true
            scope.launch {
                try {
                    val result = save()
                    currentCoroutineContext().ensureActive()
                    val error = result.exceptionOrNull()
                    if (error is CancellationException) throw error
                    player.playSystem(if (result.isSuccess) SpatialSoundEffect.StateSuccess
                        else SpatialSoundEffect.StateFailure)
                    // Caller exposes visible success/error state and recovery in its UI.
                } finally {
                    pending = false
                }
            }
        }
    }) { label() } // Inherit the Button's press sound; add only the later result sound.
}
