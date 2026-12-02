package com.example.appreference.switch

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*

@Composable
private fun StateCell(
    label: String,
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit,
    modifier: Modifier,
    enabled: Boolean = true,
) {
    Row(
        modifier.heightIn(min = 40.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Switch(
            checked = checked,
            onCheckedChange = onCheckedChange,
            enabled = enabled,
            modifier = Modifier.semantics { contentDescription = label },
        )
        Text(label)
    }
}

@Composable
fun SwitchStates() {
    var initiallyOff by remember { mutableStateOf(false) }
    var initiallyOn by remember { mutableStateOf(true) }
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(16.dp)) {
            StateCell("Initially off", initiallyOff, { initiallyOff = it }, Modifier.weight(1f))
            StateCell("Initially on", initiallyOn, { initiallyOn = it }, Modifier.weight(1f))
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(16.dp)) {
            StateCell("Disabled · off", false, {}, Modifier.weight(1f), enabled = false)
            StateCell("Disabled · on", true, {}, Modifier.weight(1f), enabled = false)
        }
    }
}

@Composable
fun SnapToGridSetting() {
    var snap by remember { mutableStateOf(true) }
    ListItem(
        modifier = Modifier.fillMaxWidth().toggleable(value = snap, role = Role.Switch, onValueChange = { snap = it }),
        headlineContent = { Text("Snap to grid") },
        trailingContent = { Switch(checked = snap, onCheckedChange = null) },
    )
}

@Composable
fun TrailMap(baseMap: Painter, contours: Painter) {
    var showContours by remember { mutableStateOf(true) }
    val paper = Color(0xFFF2EEDA)
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(paper)) {
        Box(Modifier.fillMaxWidth().aspectRatio(520f / 186f)) {
            Image(baseMap, "A trail crossing Alder Creek at North Fork",
                Modifier.matchParentSize(), contentScale = ContentScale.Fit)
            if (showContours) {
                Image(contours, null, Modifier.matchParentSize(), contentScale = ContentScale.Fit)
            }
        }
        ListItem(
            headlineContent = { Text("Show contours", color = Color(0xFF273E31)) },
            padding = PaddingValues(16.dp),
            colors = ListItemDefaults.listItemColors(backgroundColor = paper),
            trailingContent = {
                Switch(
                    checked = showContours,
                    onCheckedChange = { showContours = it },
                    modifier = Modifier.semantics { contentDescription = "Show contours" },
                    colors = SwitchDefaults.switchColors(
                        checkedTrackColor = Color(0xFF365D47), checkedThumbColor = Color(0xFFF7F5E8),
                        uncheckedTrackColor = Color(0xFFCCD4BF), uncheckedThumbColor = Color(0xFF435843),
                    ),
                )
            },
        )
    }
}
