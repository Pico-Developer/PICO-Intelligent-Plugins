package com.example.appreference.menu

import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.paint
import androidx.compose.ui.layout.ContentScale
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.unit.dp
import com.pico.spatial.ui.design.*
import com.pico.spatial.ui.design.menu.*
import com.pico.spatial.ui.design.windows.popup.HorizontalPlacement

@Composable
fun SortMenu(byDate: Boolean, setSortByDate: (Boolean) -> Unit) {
    var open by remember { mutableStateOf(false) }
    Box {
        Button(onClick = { open = true }) { Text(if (byDate) "Sort by date" else "Sort by name") }
        if (open) Menu(onDismissRequest = { open = false }) {
            MenuItem(title = { Text("Name") }, onClick = { setSortByDate(false); open = false })
            MenuItem(title = { Text("Modified date") },
                onClick = { setSortByDate(true); open = false })
        }
    }
}

@Composable
fun FileActionsMenu(arrow: Painter, folderIcon: Painter, labelIcon: Painter, moveFile: (String) -> Unit, labelFile: (String) -> Unit) {
    var open by remember { mutableStateOf(false) }
    var activeOwner by remember { mutableStateOf<String?>(null) }
    fun close() { activeOwner = null; open = false }
    Box {
        Button(onClick = { open = true }) { Text("File actions") }
        if (open) Menu(onDismissRequest = ::close) {
            MenuItem(
                title = { Text("Move to") },
                leadingIcon = { Icon(folderIcon, null, Modifier.size(20.dp)) },
                trailingIcon = { Icon(arrow, contentDescription = null, modifier = Modifier.size(20.dp)) },
                onClick = { activeOwner = if (activeOwner == "folders") null else "folders" },
                subMenu = {
                    if (activeOwner == "folders") SubMenu(
                        onDismissRequest = { activeOwner = null },
                        positionProvider = rememberSubMenuPositionProvider(HorizontalPlacement.toEndOf(offset = 8.dp)),
                    ) {
                        for (folder in listOf("Inbox", "Archive")) {
                            MenuItem(title = { Text(folder) }, onClick = { moveFile(folder); close() })
                        }
                    }
                },
            )
            MenuItem(
                title = { Text("Label as") },
                leadingIcon = { Icon(labelIcon, null, Modifier.size(20.dp)) },
                trailingIcon = { Icon(arrow, null, Modifier.size(20.dp)) },
                onClick = { activeOwner = if (activeOwner == "labels") null else "labels" },
                subMenu = {
                    if (activeOwner == "labels") SubMenu(
                        onDismissRequest = { activeOwner = null },
                        positionProvider = rememberSubMenuPositionProvider(HorizontalPlacement.toEndOf(offset = 8.dp)),
                    ) {
                        for (label in listOf("Draft", "Final")) {
                            MenuItem(title = { Text(label) }, onClick = { labelFile(label); close() })
                        }
                    }
                },
            )
        }
    }
}

@Composable
fun ScheduleMenu(calendar: Painter, moveToDay: (String) -> Unit) {
    var open by remember { mutableStateOf(false) }
    Box {
        Button(onClick = { open = true }) { Text("Change day") }
        if (open) Menu(onDismissRequest = { open = false },
            modifier = Modifier.background(Color(0xFFF8E8D2), RoundedCornerShape(20.dp))) {
            for (day in listOf("Monday", "Friday")) {
                MenuItem(title = { Text(day) },
                    leadingIcon = { Icon(calendar, null, Modifier.size(20.dp), tint = Color(0xFF714631)) },
                    contentColors = MenuItemDefaults.menuItemColors(titleColor = Color(0xFF482B1F)),
                    onClick = { moveToDay(day); open = false })
            }
        }
    }
}

// Compose at the Layers trigger while the caller's menu is open.
@Composable
fun AtlasMenu(contours: Painter, layers: List<Pair<String, Painter>>, current: String,
    check: Painter, select: (String) -> Unit, dismiss: () -> Unit) {
    Menu(onDismissRequest = dismiss, modifier = Modifier.clip(RoundedCornerShape(20.dp))
        .background(Color(0xFF263F39))
        .paint(contours, sizeToIntrinsics = false, contentScale = ContentScale.Crop, alpha = 0.44f)) {
        for ((name, icon) in layers) {
            val tint = when (name) {
                "Water" -> Color(0xFF96E0EB)
                "Trails" -> Color(0xFFF3C697)
                else -> Color(0xFFDCEAB9)
            }
            MenuItem(title = { Text(name) },
                leadingIcon = { Icon(icon, null, Modifier.size(20.dp), tint = tint) },
                trailingIcon = if (current == name) ({ Icon(check, null, Modifier.size(20.dp), tint = Color.White) }) else null,
                contentColors = MenuItemDefaults.menuItemColors(
                    titleColor = Color(0xFFF1F5E9),
                    containerColor = if (current == name) Color(0xFF506B56) else Color.Transparent),
                onClick = { select(name); dismiss() })
        }
    }
}

// The parent uses the selected print's same painter for the large proof.
@Composable
fun PrintToneMenu(prints: List<Pair<String, Painter>>, current: String,
    check: Painter, select: (String) -> Unit, dismiss: () -> Unit) {
    Menu(onDismissRequest = dismiss,
        modifier = Modifier.background(Color(0xFF322E32), RoundedCornerShape(20.dp))) {
        for ((name, proof) in prints) {
            MenuItem(title = { Text(name) },
                leadingIcon = { Image(proof, null, Modifier.size(48.dp, 32.dp), contentScale = ContentScale.Crop) },
                trailingIcon = if (current == name) ({ Icon(check, null, Modifier.size(20.dp), tint = Color.White) }) else null,
                contentColors = MenuItemDefaults.menuItemColors(titleColor = Color(0xFFF6F0E6),
                    containerColor = if (current == name) Color(0xFF514549) else Color.Transparent),
                onClick = { select(name); dismiss() })
        }
    }
}
