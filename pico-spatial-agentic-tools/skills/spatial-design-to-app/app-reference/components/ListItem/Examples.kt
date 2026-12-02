package com.example.appreference.listitem

import androidx.compose.runtime.Composable
import androidx.compose.foundation.Image
import androidx.compose.foundation.border
import androidx.compose.foundation.shape.GenericShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.size
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.selected
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.Icon
import com.pico.spatial.ui.design.ListItem
import com.pico.spatial.ui.design.ListItemDefaults
import com.pico.spatial.ui.design.Switch
import com.pico.spatial.ui.design.Text

@Composable
fun Item(title: String, subtitle: String, onClick: () -> Unit) {
    ListItem(
        // Keep the actual row click on ListItem; built-in hover needs no wrapper.
        modifier = Modifier.clickable(onClick = onClick),
        headlineContent = { Text(title) },
        supportingContent = { Text(subtitle) },
    )
}
@Composable
fun ExplicitInsets(title: String) {
    // The example declares content-padding=16; it is not an implicit override.
    ListItem(headlineContent = { Text(title) }, padding = PaddingValues(16.dp))
}

@Composable
fun ItemWithTrailingControl(title: String, trailingContent: @Composable BoxScope.() -> Unit) {
    ListItem(
        headlineContent = { Text(title) },
        // Preserve BoxScope when forwarding the SDK slot through a wrapper.
        trailingContent = trailingContent,
    )
}

@Composable
fun SwitchItem(title: String, checked: Boolean, onCheckedChange: (Boolean) -> Unit,
    enabled: Boolean = true) {
    ItemWithTrailingControl(title = title) {
        // The switch owns its action; the row does not add a competing click.
        Switch(checked = checked, onCheckedChange = onCheckedChange, enabled = enabled)
    }
}

@Composable
fun ItemWithIcon(title: String, subtitle: String, icon: Painter, iconSize: Dp,
    onClick: () -> Unit) {
    ListItem(
        modifier = Modifier.clickable(onClick = onClick),
        headlineContent = { Text(title) },
        supportingContent = { Text(subtitle) },
        leadingContent = {
            // Load the accepted monochrome artwork and inherit the slot's state tint.
            Icon(painter = icon, contentDescription = null, modifier = Modifier.size(iconSize))
        },
    )
}

@Composable
fun ColoredSelectableItem(title: String, subtitle: String, selected: Boolean,
    normalBackground: Color, normalForeground: Color, normalSupporting: Color,
    selectedBackground: Color, selectedForeground: Color, selectedSupporting: Color,
    onSelect: () -> Unit) {
    val foreground = if (selected) selectedForeground else normalForeground
    ListItem(
        modifier = Modifier.semantics { this.selected = selected }.clickable(onClick = onSelect),
        // ListItem has no selected color argument; the app chooses its state palette.
        colors = ListItemDefaults.listItemColors(
            backgroundColor = if (selected) selectedBackground else normalBackground,
            headlineColor = foreground,
            supportingColor = if (selected) selectedSupporting else normalSupporting,
            leadingColor = foreground,
            trailingColor = foreground,
        ),
        headlineContent = { Text(title) },
        supportingContent = { Text(subtitle) },
    )
}

@Composable
fun PaperStock(paperSample: Painter) {
    val shape = RoundedCornerShape(16.dp)
    ListItem(
        headlineContent = { Text("Paper stock") },
        supportingContent = { Text("Warm white cotton") },
        leadingContent = { Image(paperSample, contentDescription = null, modifier = Modifier.size(48.dp)) },
        trailingContent = { Text("300 gsm") },
        padding = PaddingValues(start = 16.dp, top = 16.dp, end = 16.dp, bottom = 16.dp),
        colors = ListItemDefaults.listItemColors(
            backgroundColor = Color(0xFFFAEBD5),
            headlineColor = Color(0xFF482E22),
            supportingColor = Color(0xFF704C3B),
            trailingColor = Color(0xFF78351F),
        ),
        shape = shape,
        modifier = Modifier.border(1.dp, Color(0xFFBC9379), shape),
    )
}

private val ExportShape = GenericShape { size, _ ->
    val cut = size.width * 0.04f
    moveTo(cut, 0f)
    lineTo(size.width, 0f)
    lineTo(size.width - cut, size.height)
    lineTo(0f, size.height)
    close()
}

@Composable
fun ExportPreset(editor: Painter, arrow: Painter, showExportPreset: () -> Unit) {
    val amber = Color(0xFFFFCC7A)
    ListItem(
        headlineContent = { Text("Export preset") },
        supportingContent = { Text("4K · ProRes 422") },
        leadingContent = { Icon(editor, contentDescription = null, modifier = Modifier.size(28.dp)) },
        trailingContent = { Icon(arrow, contentDescription = null, modifier = Modifier.size(24.dp)) },
        colors = ListItemDefaults.listItemColors(
            backgroundColor = Color(0xFF202B39),
            leadingColor = amber,
            headlineColor = Color(0xFFFFF4DC),
            supportingColor = Color(0xFFCED8E5),
            trailingColor = amber,
        ),
        padding = PaddingValues(20.dp),
        shape = ExportShape,
        modifier = Modifier.border(1.dp, Color(0xFFBA9355), ExportShape).clickable(onClick = showExportPreset),
    )
}
