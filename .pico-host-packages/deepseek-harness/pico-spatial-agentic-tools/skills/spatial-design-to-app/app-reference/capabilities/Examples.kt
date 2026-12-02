package com.example.appreference.capabilities

import androidx.compose.runtime.*
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.size
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.unit.dp
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.input.pointer.pointerInput
import com.pico.spatial.core.ecs.Entity
import com.pico.spatial.core.ecs.InteractableComponent
import com.pico.spatial.core.ecs.CollisionComponent
import com.pico.spatial.core.ecs.resource.ShapeResource
import com.pico.spatial.core.ecs.resource.PhysicsMaterialResource
import com.pico.spatial.ui.foundation.content.SpatialView
import com.pico.spatial.ui.foundation.content.SpatialModelView
import com.pico.spatial.ui.foundation.content.Source
import com.pico.spatial.ui.foundation.gesture.*
import com.pico.spatial.ui.foundation.hover.spatialHoverEffect
import com.pico.spatial.ui.foundation.layout.depth
import com.pico.spatial.ui.foundation.layout.zOffset
import com.pico.spatial.ui.foundation.effect3d.rotate3D
import com.pico.spatial.ui.foundation.effect3d.scale3D
import com.pico.spatial.ui.foundation.geometry.Rotation3D
import com.pico.spatial.ui.foundation.geometry.RotationAxis3D
import com.pico.spatial.ui.geometry.Offset3D

@Composable
fun CustomTarget(onClick: () -> Unit, content: @Composable () -> Unit) {
    Box(Modifier.clip(RoundedCornerShape(16.dp))
        // Hover and click share this exact hit-target modifier chain.
        .spatialHoverEffect().clickable(onClick = onClick)) { content() }
}

@Composable
fun DepthContent(content: @Composable () -> Unit) {
    Box(Modifier.size(100.dp).depth(40.dp).zOffset { 12f }) { content() }
}

@Composable
fun TapTarget(onTap: (Entity?) -> Unit, content: @Composable () -> Unit) {
    val context = LocalContext.current
    Box(Modifier.size(200.dp).pointerInput(context) {
        detectSpatialTapGesture(context, targetedToEntity = TargetEntity.any()) { onTap(it.targetEntity) }
    }) { content() }
}

@Composable
fun DragTarget(onDeltaPixels: (Offset3D) -> Unit, content: @Composable () -> Unit) {
    val context = LocalContext.current
    Box(Modifier.size(200.dp).pointerInput(context) {
        detectSpatialDragGesture(context, targetedToEntity = TargetEntity.any()) {
            // Incremental pixel deltas: the app converts before updating meter-based ECS transforms.
            onDeltaPixels(it.dragAmount)
        }
    }) { content() }
}

@Composable
fun RotateTarget(content: @Composable () -> Unit) {
    val context = LocalContext.current
    var rotation by remember { mutableStateOf(Rotation3D.identity()) }
    Box(Modifier.size(200.dp).rotate3D { rotation }.pointerInput(context) {
        detectSpatialRotateGesture(context, constraintsRotationAxis = RotationAxis3D.Y) {
            rotation = rotation.rotateBy(it.rotation.toQuaternion())
        }
    }) { content() }
}

@Composable
fun ScaleTarget(content: @Composable () -> Unit) {
    val context = LocalContext.current
    var scale by remember { mutableFloatStateOf(1f) }
    Box(Modifier.size(200.dp).scale3D(scale).pointerInput(context) {
        detectSpatialScaleGesture(context) { scale *= it.scaleValue }
    }) { content() }
}

@Composable
fun AcceptedModel(assetPath: String) {
    SpatialModelView(source = Source.assets(assetPath), modifier = Modifier.size(200.dp))
}

@Composable
fun OwnedScene(onCreated: (Entity) -> Unit) {
    val owned = remember { arrayOfNulls<Entity>(1) }
    DisposableEffect(Unit) {
        onDispose {
            // Destroy caller-owned entities when this scene leaves composition.
            owned[0]?.destroy()
            owned[0] = null
        }
    }
    SpatialView(initial = { content, _ ->
        val group = Entity()
        owned[0] = group
        content.addEntity(group)
        onCreated(group)
    })
}

// Call on the actual rendered hit entity; collision radius is an accepted scene value in meters.
fun makeInteractable(entity: Entity, radiusMeters: Float) {
    entity.components.set(InteractableComponent())
    entity.components.set(CollisionComponent(
        collisionShape = listOf(ShapeResource.createSphere(radius = radiusMeters)),
        physicsMaterial = PhysicsMaterialResource(),
    ))
}

// Compose owns rotation/scale; the caller applies incremental translation in its own frame.
@Composable
fun TransformTarget(onDeltaPixels: (Offset3D) -> Unit, content: @Composable () -> Unit) {
    val context = LocalContext.current
    val onDelta by rememberUpdatedState(onDeltaPixels)
    var rotation by remember { mutableStateOf(Rotation3D.identity()) }
    var scale by remember { mutableFloatStateOf(1f) }
    Box(Modifier.size(200.dp).rotate3D { rotation }.scale3D(scale).pointerInput(context) {
        detectSpatialTransformGesture(context, targetedToEntity = TargetEntity.any()) {
            rotation = rotation.rotateBy(it.rotation)
            scale *= it.scaleValue
            onDelta(it.dragAmount)
        }
    }) { content() }
}
