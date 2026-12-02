package com.example.appreference.attachmentpanel

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.DpSize
import androidx.compose.ui.unit.dp
import com.pico.spatial.core.ecs.AttachmentPanelComponent
import com.pico.spatial.core.ecs.Entity
import com.pico.spatial.core.ecs.TransformComponent
import com.pico.spatial.core.math.Vector3
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*
import com.pico.spatial.ui.foundation.content.SpatialView
import com.pico.spatial.ui.foundation.content.panelSize
import com.pico.spatial.ui.foundation.material.backgroundMaterial
import com.pico.spatial.ui.platform.Material

@Composable
fun ScenePanel() {
    val owned = remember { arrayOfNulls<Entity>(1) }
    DisposableEffect(Unit) {
        onDispose { owned[0]?.destroy(); owned[0] = null }
    }
    val inspectionSize = panelSize(328.dp, Dp.Unspecified)
    SpatialView(attachments = {
        AttachmentPanel(
            id = "inspection-panel",
            size = inspectionSize,
            alignment = AttachmentPanelComponent.Alignment.CENTER_LEFT,
        ) {
            // The example explicitly chooses a material-backed panel.
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(32.dp))
                    .backgroundMaterial(enable = true, style = Material.Regular)
                    .padding(24.dp),
                verticalArrangement = Arrangement.spacedBy(14.dp),
            ) {
                Text("Inspect module", style = PicoTheme.typography.titleMedium)
                Text("Needs inspection", style = PicoTheme.typography.bodyMedium)
            }
        }
    }, initial = { content, attachments ->
        val group = Entity()
        owned[0] = group
        content.addEntity(group)
        attachments.entity("inspection-panel")?.let { panel ->
            panel.components[TransformComponent::class.java]?.setPosition(Vector3(0.4f, 0.2f, -1f))
            group.addChild(panel)
        }
    })
}

// Content-root styling from the wetland guide Preview.
@Composable
fun WetlandGuideContent() {
    val shape = RoundedCornerShape(26.dp)
    val darkGreen = Color(0xFF182A22)
    val background = Brush.linearGradient(
        0f to Color(0xFF26392F),
        0.78f to darkGreen,
        1f to darkGreen,
    )

    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(shape)
            .background(background)
            .border(1.dp, Color(0xFF4F6252), shape)
            .padding(28.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Text("Wetland garden", color = Color(0xFFF3EBDB))
        Text("Viewpoint · Boardwalk", color = Color(0xFFC3CCBC))
    }
}

/** Renders the Ginkgo or Lily artwork using the dimensions and assets from its Preview. */
@Composable
fun ArtworkPlaquePanel(
    id: String,
    panelDimensions: DpSize,
    captionDimensions: DpSize,
    board: ImageBitmap,
    caption: ImageBitmap,
    captionDescription: String,
    position: Vector3,
) {
    val size = panelSize(panelDimensions.width, panelDimensions.height)
    SpatialView(
        initial = { content, attachments ->
            attachments.entity(id)?.let { panel ->
                panel.components[TransformComponent::class.java]?.setPosition(position)
                content.addEntity(panel)
            }
        },
        attachments = {
            AttachmentPanel(
                id = id,
                size = size,
                alignment = AttachmentPanelComponent.Alignment.CENTER,
            ) {
                Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                    Image(
                        bitmap = board,
                        contentDescription = null,
                        modifier = Modifier.matchParentSize(),
                        contentScale = ContentScale.FillBounds,
                    )
                    Image(
                        bitmap = caption,
                        contentDescription = captionDescription,
                        modifier = Modifier.size(captionDimensions.width, captionDimensions.height),
                        contentScale = ContentScale.FillBounds,
                    )
                }
            }
        },
    )
}
