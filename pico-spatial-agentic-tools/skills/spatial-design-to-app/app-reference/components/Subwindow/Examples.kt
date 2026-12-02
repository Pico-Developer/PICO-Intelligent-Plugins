package com.example.appreference.subwindow

import androidx.compose.foundation.Image
import androidx.compose.foundation.border
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.runtime.*
import kotlin.math.roundToInt
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.sp
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.windows.*

@Composable
fun Detail(
    show: Boolean,
    title: String,
    closeIcon: Painter,
    closeLabel: String,
    onClose: () -> Unit,
    titleWeight: FontWeight = FontWeight.Bold,
    titleAlignment: TitleAlignment = TitleAlignment.Center,
    contentModifier: Modifier = Modifier,
    titleColor: Color = Color.Unspecified,
    closeColors: ButtonColors = IconButtonDefaults.iconButtonColors(),
    placement: SubwindowPlacement = SubwindowPlacement.Default,
    footer: (@Composable () -> Unit)? = null,
    body: @Composable ColumnScope.() -> Unit,
) {
    if (show) Subwindow(placement = placement) {
        // Fill the native companion; content sizing does not configure its shell.
        Column(Modifier.fillMaxSize().then(contentModifier)) {
            // No outer padding: TitleBar owns its height and content insets.
            TitleBar(
                modifier = Modifier.fillMaxWidth(),
                titleAlignment = titleAlignment,
                title = { Text(title, fontWeight = titleWeight, color = titleColor) },
                leadingActions = {
                    // Supply the accepted close icon and localized accessible label.
                    // onClose owns visibility changes and any accepted focus restoration.
                    IconButton(onClick = onClose, size = IconButtonDefaults.Small, colors = closeColors) {
                        Icon(
                            painter = closeIcon,
                            contentDescription = closeLabel,
                            modifier = Modifier.size(18.dp),
                        )
                    }
                },
            )
            // Keep the close control visible while ordinary body content scrolls.
            // For a LazyColumn, replace this body region instead of nesting scroll owners.
            Column(
                modifier = Modifier
                    .weight(1f)
                    .fillMaxWidth()
                    .verticalScroll(rememberScrollState())
                    .padding(start = 32.dp, top = 0.dp, end = 32.dp, bottom = if (footer == null) 32.dp else 16.dp),
                content = body,
            )
            footer?.let { Row(Modifier.fillMaxWidth().padding(start = 32.dp, end = 32.dp, bottom = 32.dp), horizontalArrangement = Arrangement.End) { it() } }
        }
    }
}

@Composable
fun PhotoInspector(
    show: Boolean, closeIcon: Painter, close: () -> Unit,
    brightness: Float, adjustBrightness: (Float) -> Unit,
) {
    Detail(
        show = show, title = "Adjustments", closeIcon = closeIcon, closeLabel = "Close inspector",
        onClose = close, placement = SubwindowPlacement.Right,
        contentModifier = Modifier.background(Color(0xFFDFE7DA)), titleColor = Color(0xFF243B31),
        closeColors = IconButtonDefaults.iconButtonColors(
            containerColor = Color(0xFFC8D5C4), contentColor = Color(0xFF243B31),
        ),
        footer = {
            Button(
                onClick = { adjustBrightness(0.5f) }, size = ButtonDefaults.Small,
                colors = ButtonDefaults.buttonColors(
                    containerColor = Color(0xFF2D4038), contentColor = Color(0xFFEFF5E9),
                ),
            ) { Text("Reset") }
        },
    ) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
            Text("Brightness", color = Color(0xFF243B31))
            Text("${(brightness * 100).roundToInt()}%", color = Color(0xFF40574B))
        }
        Spacer(Modifier.height(16.dp))
        Slider(
            value = brightness, onValueChange = adjustBrightness, modifier = Modifier.fillMaxWidth(),
            colors = SliderDefaults.sliderColors(
                trackColor = Color(0xFFA8B9A4), progressColor = Color(0xFF47664E),
                progressHighColor = Color(0xFF36533E), thumbColor = Color(0xFFEFF5E9),
            ),
        )
    }
}

// Call in the owning Volume. The model renderer and the guide read the same selected layer.
@Composable
fun RidgeAtlas(paper: Painter, model: @Composable (waterways: Boolean) -> Unit) {
    var waterways by remember { mutableStateOf(false) }
    val ink = Color(0xFF283F36)
    val size = SegmentControlDefaults.Regular
    model(waterways)
    Subwindow {
        Box(Modifier.fillMaxSize().background(Color(0xFFF4F0DB))) {
            Image(paper, null, Modifier.matchParentSize(), contentScale = ContentScale.Crop)
            Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(32.dp)) {
                Text("Ridge\nfield guide", color = ink, fontSize = 44.sp, lineHeight = 45.sp,
                    letterSpacing = (-1.5).sp, fontFamily = FontFamily.Serif, fontWeight = FontWeight.Medium)
                Spacer(Modifier.height(18.dp))
                Column(Modifier.width(84.dp)) {
                    Row(Modifier.fillMaxWidth().height(6.dp).border(1.dp, ink)) {
                        Spacer(Modifier.fillMaxHeight().fillMaxWidth(0.5f).background(ink))
                    }
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                        listOf("0", "1 km").forEach { Text(it, color = ink, fontSize = 12.sp, fontFamily = FontFamily.Monospace) }
                    }
                }
                Spacer(Modifier.height(44.dp))
                Text("Map layer", color = ink, fontWeight = FontWeight.Bold)
                Spacer(Modifier.height(12.dp))
                SegmentControl(
                    modifier = Modifier.fillMaxWidth().height(size.height),
                    cornerRadius = size.containerCornerRadius(),
                    backgroundColor = Color(0xFFD5D9C6),
                ) {
                    listOf("Terrain", "Waterways").forEachIndexed { index, label ->
                        SegmentItem(
                            selected = waterways == (index == 1),
                            onClick = { waterways = index == 1 },
                            title = { Text(label) }, textStyle = size.textStyle(),
                            contentPadding = size.itemContentPadding(),
                            colors = SegmentControlDefaults.colors(
                                itemContentColor = Color(0xFF344C41),
                                selectedItemBackgroundColor = Color(0xFF324E42),
                                selectedItemContentColor = Color(0xFFFCF8E9),
                            ),
                        )
                    }
                }
                Spacer(Modifier.height(16.dp))
                Text(if (waterways) "Headwaters and tributaries" else "Ridgelines and elevation bands",
                    color = Color(0xFF40564A), fontSize = 14.sp)
            }
        }
    }
}
