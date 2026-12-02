package com.example.appreference.capabilities

import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.key
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.Modifier
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.platform.LocalContext
import com.pico.spatial.core.ecs.CollisionComponent
import com.pico.spatial.core.ecs.Entity
import com.pico.spatial.core.ecs.InteractableComponent
import com.pico.spatial.core.ecs.TransformComponent
import com.pico.spatial.core.ecs.ViewCoordinateSpace
import com.pico.spatial.core.math.EulerAngles
import com.pico.spatial.core.math.Vector3
import com.pico.spatial.ui.foundation.content.SpatialView
import com.pico.spatial.ui.foundation.gesture.TargetEntity
import com.pico.spatial.ui.foundation.gesture.detectSpatialDragGesture
import com.pico.spatial.ui.geometry.Offset3D
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.Job
import kotlinx.coroutines.launch

// App-owned state, not an SDK Entity subclass. All entity mutations run on the main thread.
private class ModelOwner {
    var root: Entity? = null
    var loading: Job? = null
    var move: ((Offset3D) -> Unit)? = null

    fun owns(hit: Entity?): Boolean {
        val model = root ?: return false
        var candidate = hit
        while (candidate != null) {
            if (candidate.id == model.id) return true
            candidate = candidate.parent
        }
        return false
    }

    fun close() {
        loading?.cancel()
        move = null
        root?.destroy(true) // This owner also owns the loaded descendants.
        root = null
    }
}

private fun Entity.enableModelHits() {
    if (components.has(CollisionComponent::class.java)) {
        components.set(InteractableComponent())
    }
    children.forEach { it.enableModelHits() }
}

private fun Entity.setModelYaw(yawDegrees: Float) {
    val transform = components[TransformComponent::class.java]
        ?: TransformComponent().also { components.set(it) }
    transform.setEulerAngles(EulerAngles(0f, yawDegrees, 0f))
}

// modelUri is the delivered model URI (for example file:///.../model.usdz).
// Caller supplies accepted size/placement and reports failures in its normal UI.
// yawDegrees comes from the app's rotation action/state; it is not a per-frame state loop.
@Composable
fun OwnedModelScene(
    modelUri: String,
    yawDegrees: Float,
    initialPositionMeters: Vector3,
    onLoadFailure: (Throwable) -> Unit,
    modifier: Modifier = Modifier,
) {
    key(modelUri) {
        val context = LocalContext.current
        val scope = rememberCoroutineScope()
        val owner = remember { ModelOwner() }
        val currentYaw = rememberUpdatedState(yawDegrees)
        val currentFailure = rememberUpdatedState(onLoadFailure)
        DisposableEffect(owner) { onDispose { owner.close() } }

        SpatialView(
            modifier = modifier.pointerInput(context, owner) {
                detectSpatialDragGesture(
                    context,
                    targetedToEntity = TargetEntity.any { owner.owns(it) },
                ) { event ->
                    if (owner.owns(event.targetEntity)) owner.move?.invoke(event.dragAmount)
                }
            },
            initial = { content, _ ->
                // The model is a direct child of content, so its position uses this space.
                // Subtract converted points to transform a delta without adding the origin.
                owner.move = { pixels ->
                    owner.root?.components?.get(TransformComponent::class.java)?.let { transform ->
                        val origin = content.convertPosition(
                            Vector3(0f, 0f, 0f),
                            ViewCoordinateSpace.Local,
                            content.localSpatialCoordinateSpace,
                        )
                        val end = content.convertPosition(
                            Vector3(pixels.x, pixels.y, pixels.z),
                            ViewCoordinateSpace.Local,
                            content.localSpatialCoordinateSpace,
                        )
                        val position = transform.position
                        transform.setPosition(Vector3(
                            position.x + end.x - origin.x,
                            position.y + end.y - origin.y,
                            position.z + end.z - origin.z,
                        ))
                    }
                }
                owner.loading = scope.launch {
                    var loaded: Entity? = null
                    try {
                        val model = Entity.loadSuspend(modelUri)
                        loaded = model
                        model.setModelYaw(currentYaw.value)
                        model.components[TransformComponent::class.java]?.setPosition(initialPositionMeters)
                        // Generate collision on the actual mesh hierarchy, then enable its hit entities.
                        model.createCollisionShapes(true)
                        model.enableModelHits()
                        content.addEntity(model)
                        owner.root = model
                        loaded = null // Ownership transferred to owner.close().
                    } catch (cancelled: CancellationException) {
                        throw cancelled
                    } catch (failure: Exception) {
                        currentFailure.value(failure)
                    } finally {
                        loaded?.destroy(true)
                    }
                }
            },
            update = { _, _ -> owner.root?.setModelYaw(yawDegrees) },
        )
    }
}
